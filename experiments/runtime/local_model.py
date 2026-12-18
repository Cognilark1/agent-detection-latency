"""Optional reduced local-model timing; uses an existing owned llama.cpp binary."""

import argparse
import hashlib
import json
import socket
import subprocess
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from experiments.runtime.benchmark import DIRECTORY, paired_overhead, summarize
from experiments.runtime.client import FixtureStore, replay_stream, stream
from experiments.runtime.telemetry import Recorder


def run(binary: Path, model: Path, output: Path) -> dict:
    if output.exists():
        raise FileExistsError("choose a new output directory to preserve earlier measurements")
    contract = json.loads((DIRECTORY / "contract.json").read_text(encoding="utf-8"))
    options = contract["optional_local_model"]
    if not binary.is_file() or not model.is_file():
        raise ValueError("requires an existing binary and model; no automatic downloads")
    output.mkdir(parents=True, exist_ok=True)
    with socket.socket() as allocator:
        allocator.bind(("127.0.0.1", 0))
        port = allocator.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    command = [str(binary.resolve()), "-m", str(model.resolve()), "--host", "127.0.0.1", "--port", str(port),
               "-c", "3072", "-t", "4", "-ngl", "0", "--parallel", "1"]
    rows = []
    enabled = Recorder(output / "spans.jsonl")
    disabled = Recorder(output / "disabled.jsonl", enabled=False)
    store = FixtureStore(output / "fixtures.sqlite")
    payload = {"messages": [{"role": "user", "content": "Reply with the single word OK. Do not add anything else."}],
               "temperature": options["temperature"], "max_tokens": options["max_tokens"], "stream": True, "seed": contract["seed"]}
    with (output / "server.log").open("w", encoding="utf-8") as log:
        process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            deadline = time.monotonic() + 120
            while True:
                if process.poll() is not None:
                    raise ValueError("owned model server exited; retained server.log records the failure")
                try:
                    with urllib.request.urlopen(base + "/health", timeout=2) as response:
                        if response.status == 200:
                            break
                except (OSError, urllib.error.URLError):
                    pass
                if time.monotonic() >= deadline:
                    raise TimeoutError("owned model server did not become ready")
                threading.Event().wait(.2)
            for _ in range(options["warmup_requests"]):
                stream(base + "/v1/chat/completions", disabled, payload=payload, timeout=60, model=model.stem)
            start = time.perf_counter_ns()
            for pair in range(options["pairs"]):
                for instrumented in ((False, True) if pair % 2 == 0 else (True, False)):
                    row, body = stream(base + "/v1/chat/completions", enabled if instrumented else disabled, payload=payload, timeout=60, model=model.stem)
                    try:
                        text = replay_stream(body) if row["ok"] else ""
                    except (ValueError, TypeError, IndexError, AttributeError) as error:
                        text = ""
                        row.update({"ok": False, "error_type": type(error).__name__})
                    row.update({"pair": pair, "scenario": "stream", "instrumented": instrumented,
                                "quality_pass": row["ok"] and text.strip() == options["expected_text"]})
                    rows.append(row)
                    store.put(f"model-{pair}-{instrumented}", row["http_status"], body)
            seconds = (time.perf_counter_ns() - start) / 1e9
        finally:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
            export = enabled.close()
            disabled.close()
            store.close()
    with model.open("rb") as handle:
        model_hash = hashlib.file_digest(handle, "sha256").hexdigest()
    gates = {"all_attempts_present": len(rows) == options["pairs"] * 2,
             "quality": all(row["ok"] and row["quality_pass"] for row in rows) and bool(rows),
             "request_slos": all(row["first_content_ms"] is not None and row["first_content_ms"] <= options["slo_ms"]["first_content"]
                                 and row["total_ms"] <= options["slo_ms"]["total"] for row in rows) and bool(rows),
             "export_integrity": export["dropped"] == 0 and export["export_errors"] == 0}
    result = {"status": "PASS" if all(gates.values()) else "FAIL", "gates": gates,
              "scope": "reduced CPU smoke timing; tiny repeated task, not AA full-context, held-out quality or production benchmark",
              "reduced": True, "summary": summarize(rows, seconds, contract | {"client_slo_ms": options["slo_ms"]}), "export": export,
              "slo_ms": options["slo_ms"],
              "overhead": paired_overhead(rows, contract["seed"]), "model_sha256": model_hash,
              "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(), "request": payload,
              "packaged_library_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted(binary.parent.iterdir())
                                          if path.is_file() and (path.suffix.lower() in (".dll", ".dylib") or ".so" in path.name)},
              "library_manifest_scope": "Packaged libraries at execution time; no attestation of system libraries or historical DLL state.",
              "context_tokens": 3072, "cache_state": "Repeated prompt after one warmup; internal cache hits not observed",
              "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=DIRECTORY).decode().strip(),
              "contract_sha256": hashlib.sha256((DIRECTORY / "contract.json").read_bytes()).hexdigest(),
              "code_sha256": {name: hashlib.sha256((DIRECTORY / name).read_bytes()).hexdigest() for name in ("local_model.py", "client.py", "telemetry.py")},
              "engine_breakdown": "NOT_RUN; server phase instrumentation absent", "rows": rows}
    (output / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=DIRECTORY / "results/local_model")
    args = parser.parse_args()
    result = run(args.binary, args.model, args.output)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
