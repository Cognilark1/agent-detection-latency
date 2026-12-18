"""Registered post-hoc repeats and randomized tool/profiler contrasts."""

import cProfile
import hashlib
import json
import platform
import random
import sqlite3
import subprocess
import threading
import time
from http.server import ThreadingHTTPServer
from pathlib import Path
from statistics import median

from experiments.runtime.benchmark import DIRECTORY, ROOT, Handler, run, tools
from experiments.runtime.client import replay_stream
from experiments.runtime.independent import bootstrap, distribution
from experiments.runtime.telemetry import Recorder


def main() -> None:
    path = DIRECTORY / "audit/repetition_contract.json"
    contract = json.loads(path.read_text(encoding="utf-8"))
    output = DIRECTORY / "audit/repeated"
    if output.exists():
        raise FileExistsError("audit repeats are preserved; choose a new registered study")
    output.mkdir()
    runs = [run(output / f"fixture-{i}", contract["pairs_per_fixture_run"]) for i in range(contract["fixture_runs"])]
    rng = random.Random(contract["seed"])
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    recorder = Recorder(output / "tool_spans.jsonl")
    base = f"http://127.0.0.1:{server.server_port}"
    tool_rows = []
    try:
        for _ in range(contract["tool_warmup_pairs"]):
            tools(base, recorder, False)
            tools(base, recorder, True)
        for pair in range(contract["tool_pairs"]):
            order = [False, True]
            rng.shuffle(order)
            for position, parallel in enumerate(order):
                tool_rows.append({"pair": pair, "position": position, **tools(base, recorder, parallel)})
    finally:
        export = recorder.close()
        server.shutdown()
        server.server_close()
        thread.join()
    database = DIRECTORY / "results/fixture/fixtures.sqlite"
    connection = sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)
    profile_rows = []
    try:
        def replay():
            for _ in range(contract["replays_per_profile_arm"]):
                body = connection.execute("SELECT body FROM fixtures WHERE request_key=?", ("stream-0",)).fetchone()[0]
                replay_stream(body)
        replay()
        for pair in range(contract["profile_pairs"]):
            order = [False, True]
            rng.shuffle(order)
            for position, profiled in enumerate(order):
                start = time.perf_counter_ns()
                if profiled:
                    cProfile.Profile().runcall(replay)
                else:
                    replay()
                profile_rows.append({"pair": pair, "position": position, "profiled": profiled,
                                     "total_ms": (time.perf_counter_ns() - start) / 1e6})
    finally:
        connection.close()
    def contrast(rows, field, count):
        values = [next(r["total_ms"] for r in rows if r["pair"] == i and r[field]) -
                  next(r["total_ms"] for r in rows if r["pair"] == i and not r[field]) for i in range(count)]
        return {"n": count, "median_true_minus_false_ms": median(values), "raw_deltas_ms": values,
                "arms": {str(arm): distribution([r["total_ms"] for r in rows if r[field] is arm]) for arm in (False, True)},
                "block_sensitivity": bootstrap(values, min(5, count))}
    result = {"label": contract["label"], "fixture_runs": [{"status": r["status"], "summary": r["summary"], "export": r["export"], "overhead": r["overhead"]} for r in runs],
              "tools": contrast(tool_rows, "parallel", contract["tool_pairs"]),
              "profile": contrast(profile_rows, "profiled", contract["profile_pairs"]), "tool_export": export,
              "gates": {"all_fixture_gates": all(r["status"] == "PASS" for r in runs),
                        "tools_equal": all(r["result"] == ["a", "b"] for r in tool_rows),
                        "tool_export_integrity": export["dropped"] == export["export_errors"] == 0},
              "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip(),
              "contract_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
              "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "python": platform.python_version(), "system": platform.system(),
              "scope": "Repeatability and randomized fixture contrasts on one host. No production, detector or cross-model qualification."}
    (output / "tools.json").write_text(json.dumps(tool_rows, indent=2) + "\n", encoding="utf-8")
    (output / "profiles.json").write_text(json.dumps(profile_rows, indent=2) + "\n", encoding="utf-8")
    (output / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if all(result["gates"].values()) else 1)


if __name__ == "__main__":
    main()
