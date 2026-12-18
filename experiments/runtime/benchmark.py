"""Owned HTTP/SSE workload, paired instrumentation overhead and independent tools."""

import argparse
import contextvars
import hashlib
import json
import os
import platform
import random
import subprocess
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np

from experiments.runtime.client import FixtureStore, replay_stream, stream
from experiments.runtime.telemetry import Recorder
from experiments.runtime.metrics import save

ROOT = Path(__file__).resolve().parents[2]
DIRECTORY = ROOT / "experiments/runtime"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/tool/"):
            time.sleep(.006)
            body = json.dumps({"value": self.path.rsplit("/", 1)[-1]}).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/chat/error":
            self.send_error(503, "controlled error")
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(b'data: {"choices":[{"delta":{"role":"assistant"}}]}\n\n')
        self.wfile.flush()
        if self.path != "/chat/empty":
            for text in ("O", "K"):
                time.sleep(.003)
                self.wfile.write(("data: " + json.dumps({"choices": [{"delta": {"content": text}}]}) + "\n\n").encode())
                self.wfile.flush()
        self.wfile.write(b"data: [DONE]\n\n")
        self.wfile.flush()

    def log_message(self, format, *args):
        pass


def distribution(values: list[float]) -> dict:
    return {"n": len(values), **{f"p{q}_ms": float(np.quantile(values, q / 100)) if values else None for q in (50, 95, 99)}}


def summarize(rows: list[dict], seconds: float, contract: dict) -> dict:
    successes = [row for row in rows if row["ok"]]
    failed = [row for row in rows if not row["ok"]]
    slo = contract["client_slo_ms"]
    good = [row for row in successes if row["quality_pass"] and row["first_content_ms"] is not None
            and row["first_content_ms"] <= slo["first_content"] and row["total_ms"] <= slo["total"]]
    return {"attempts": len(rows), "successes": len(successes), "failures": len(failed),
            "quality_passes": sum(row["quality_pass"] for row in rows),
            "success_total": distribution([row["total_ms"] for row in successes]),
            "failure_total": distribution([row["total_ms"] for row in failed]),
            "client_first_content": distribution([row["first_content_ms"] for row in successes if row["first_content_ms"] is not None]),
            "content_goodput_rps": len(good) / seconds if seconds > 0 else None,
            "slo_qualifying_requests": len(good), "measured_window_seconds": seconds,
            "token_goodput_rps": None, "scope": "Per-request first-content and total SLO with exact fixture quality. No token-clock SLO or deployment throughput inference."}


def tools(base_url: str, recorder: Recorder, parallel: bool) -> dict:
    def call(name: str) -> str:
        with recorder.span("runtime.execute_tool " + name, {"runtime.operation.name": "execute_tool", "runtime.tool.name": name}):
            with urllib.request.urlopen(base_url + "/tool/" + name, timeout=5) as response:
                return json.loads(response.read())["value"]
    start = time.perf_counter_ns()
    with recorder.span("runtime.tools", {"runtime.operation.name": "read_only_tools"}):
        if parallel:
            with ThreadPoolExecutor(max_workers=2) as executor:
                futures = [executor.submit(contextvars.copy_context().run, call, name) for name in ("a", "b")]
                result = [future.result() for future in futures]
        else:
            result = [call(name) for name in ("a", "b")]
    return {"parallel": parallel, "total_ms": (time.perf_counter_ns() - start) / 1e6, "result": result,
            "scope": "Only independent read-only owned fixture tools; no side-effect speculation."}


def paired_overhead(rows: list[dict], seed: int) -> dict:
    pairs: dict[int, dict[bool, float]] = {}
    for row in rows:
        if row["scenario"] == "stream":
            pairs.setdefault(row["pair"], {})[row["instrumented"]] = row["total_ms"]
    differences = np.asarray([pair[True] - pair[False] for pair in pairs.values() if set(pair) == {False, True}])
    if not len(differences):
        return {"n": 0, "median_ms": None, "lower_95_ms": None, "upper_95_ms": None}
    rng = np.random.default_rng(seed)
    medians = np.median(rng.choice(differences, size=(1000, len(differences))), axis=1)
    return {"n": len(differences), "median_ms": float(np.median(differences)),
            "lower_95_ms": float(np.quantile(medians, .025)), "upper_95_ms": float(np.quantile(medians, .975)),
            "scope": "Paired, seeded ordering; includes asynchronous writer contention. Negative differences are retained; no universal overhead percentage."}


def run(output: Path, pairs: int | None = None, endpoints: list[str] | None = None, metrics_endpoints: list[str] | None = None) -> dict:
    if output.exists():
        raise FileExistsError("choose a new output directory to preserve earlier measurements")
    contract_path = DIRECTORY / "contract.json"
    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    count = contract["pairs"] if pairs is None else pairs
    output.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    enabled, disabled = Recorder(output / "spans.jsonl", endpoints=endpoints), Recorder(output / "disabled.jsonl", enabled=False)
    store = FixtureStore(output / "fixtures.sqlite")
    rows = []
    rng = random.Random(contract["seed"])
    try:
        for _ in range(contract["warmup_pairs"]):
            stream(base + "/chat/stream", disabled)
            stream(base + "/chat/stream", enabled)
        start_ns = time.time_ns()
        start = time.perf_counter_ns()
        for pair in range(count):
            order = [False, True]
            rng.shuffle(order)
            for instrumented in order:
                row, body = stream(base + "/chat/stream", enabled if instrumented else disabled)
                text = ""
                try:
                    if row["ok"]:
                        text = replay_stream(body)
                except (ValueError, TypeError, IndexError, AttributeError) as error:
                    row.update({"ok": False, "error_type": type(error).__name__})
                key = f"stream-{pair}-{instrumented}"
                row.update({"pair": pair, "instrumented": instrumented, "scenario": "stream", "quality_pass": row["ok"] and text == "OK", "request_key": key})
                rows.append(row)
                store.put(key, row["http_status"], body)
                if instrumented == order[0]:
                    store.put(f"stream-{pair}", row["http_status"], body)
        for scenario in ("empty", "error"):
            row, body = stream(base + "/chat/" + scenario, enabled)
            row.update({"pair": -1, "instrumented": True, "scenario": scenario, "quality_pass": False})
            rows.append(row)
            store.put(scenario, row["http_status"], body)
        window = (time.perf_counter_ns() - start) / 1e9
        comparisons = [tools(base, enabled, parallel) for parallel in (False, True) for _ in range(10)]
        replay_start = time.perf_counter_ns()
        replay_hashes: list[str | None] = []
        for i in range(count):
            try:
                replay_hashes.append(hashlib.sha256(replay_stream(store.get(f"stream-{i}")[1]).encode()).hexdigest())
            except (ValueError, TypeError, IndexError, AttributeError):
                replay_hashes.append(None)
        replay_ms = (time.perf_counter_ns() - replay_start) / 1e6
    finally:
        export = enabled.close()
        disabled.close()
        store.close()
        server.shutdown()
        server.server_close()
        thread.join()
    report = summarize(rows, window, contract)
    metric_report = save(rows, output / "metrics.json", start_ns, metrics_endpoints)
    limits = contract["ci_gates"]
    gates = {"successful_pairs": report["successes"] == count * 2 and count >= limits["minimum_successful_pairs"],
             "quality": report["quality_passes"] == count * 2,
             "latency_budget": report["success_total"]["p95_ms"] is not None and report["success_total"]["p95_ms"] <= limits["max_p95_fixture_total_ms"],
             "failure_controls": report["failures"] == limits["required_failure_cases"],
             "export_integrity": export["dropped"] <= limits["max_export_drops"] and export["export_errors"] == 0 and metric_report["export_errors"] == 0,
             "deterministic_replay": all(value == hashlib.sha256(b"OK").hexdigest() for value in replay_hashes),
             "tools_equivalent": all(row["result"] == ["a", "b"] for row in comparisons)}
    result = {"mode": "owned loopback fixture benchmark; no LLM inference", "status": "PASS" if all(gates.values()) else "FAIL",
              "gates": gates, "summary": report, "overhead": paired_overhead(rows, contract["seed"]), "export": export, "metrics": metric_report,
              "tools": {str(parallel): distribution([r["total_ms"] for r in comparisons if r["parallel"] is parallel]) for parallel in (False, True)},
              "replay": {"n": count, "total_ms": replay_ms, "mean_ms": replay_ms / count},
              "environment": {"python": platform.python_version(), "system": platform.system(), "cpu_count": os.cpu_count()},
              "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip(),
              "contract_sha256": hashlib.sha256(contract_path.read_bytes()).hexdigest(),
              "code_sha256": {name: hashlib.sha256((DIRECTORY / name).read_bytes()).hexdigest() for name in ("benchmark.py", "client.py", "telemetry.py", "metrics.py")},
              "reduced": count != contract["pairs"], "engine_breakdown": "NOT_RUN; no trusted engine clocks",
              "external_validation": "NOT_RUN; no deployment, model quality, 10k-trace/s or AA benchmark claim"}
    (output / "turns.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    (output / "tools.json").write_text(json.dumps(comparisons, indent=2) + "\n", encoding="utf-8")
    (output / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if report["success_total"]["p95_ms"] is not None and not gates["latency_budget"] and replay_hashes[0] is not None:
        from experiments.runtime.diagnostics import profile_replay
        profile_replay(output / "fixtures.sqlite", output / "regression_profile.json", "stream-0")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DIRECTORY / "results/fixture")
    parser.add_argument("--pairs", type=int)
    parser.add_argument("--otlp-endpoint", action="append")
    parser.add_argument("--otlp-metrics-endpoint", action="append")
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.serve:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
        try:
            server.serve_forever()
        finally:
            server.server_close()
        return
    if args.pairs is not None and args.pairs <= 0:
        parser.error("pairs must be positive")
    report = run(args.output, args.pairs, args.otlp_endpoint, args.otlp_metrics_endpoint)
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
