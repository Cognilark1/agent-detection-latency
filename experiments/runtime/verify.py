"""Reconcile archived performance results with raw attempts and pinned code."""

import hashlib
import json
import math
import subprocess

from experiments.runtime.benchmark import DIRECTORY, ROOT
from experiments.runtime.independent import distribution
from experiments.runtime.client import FixtureStore, replay_stream
from experiments.runtime.diagnostics import timeline


def main() -> None:
    fixture = DIRECTORY / "results/fixture"
    summary = json.loads((fixture / "summary.json").read_text(encoding="utf-8"))
    rows = [json.loads(line) for line in (fixture / "turns.jsonl").read_text(encoding="utf-8").splitlines()]
    spans = [json.loads(line) for line in (fixture / "spans.jsonl").read_text(encoding="utf-8").splitlines()]
    model = json.loads((DIRECTORY / "results/local_model/summary.json").read_text(encoding="utf-8"))
    stress = json.loads((DIRECTORY / "results/diagnostics/stress.json").read_text(encoding="utf-8"))
    cache = json.loads((DIRECTORY / "results/local_model/cache_audit.json").read_text(encoding="utf-8"))
    checks = {
        "fixture_gate": summary["status"] == "PASS" and all(summary["gates"].values()),
        "raw_attempts": len(rows) == summary["summary"]["attempts"] == 202,
        "success_and_error_cohorts": sum(r["ok"] for r in rows) == 200 and sum(not r["ok"] for r in rows) == 2,
        "percentiles_match_raw": all(math.isclose(value, summary["summary"]["success_total"][key], rel_tol=1e-12)
                                     for key, value in distribution([r["total_ms"] for r in rows if r["ok"]]).items()),
        "trace_count": len(spans) == summary["export"]["written"],
        "bounded_burst_accounting": stress["written"] + stress["dropped"] == stress["attempted"] and stress["memory_preview_n"] <= stress["capacity"],
        "local_smoke": len(model["rows"]) == 10 and all(r["ok"] and r["quality_pass"] for r in model["rows"]),
        "no_invented_engine_clocks": all(r[key] is None for r in rows + model["rows"] for key in ("engine_queue_ms", "engine_prefill_ms", "engine_decode_ms", "engine_ttft_ms", "token_tpot_ms")),
        "cache_log_preserved": cache["server_log_sha256"] == hashlib.sha256((DIRECTORY / "results/local_model/server.log").read_bytes()).hexdigest(),
    }
    partition = timeline(spans)
    checks["timeline_no_double_count"] = math.isclose(partition["root_elapsed_ms"], partition["partition_sum_ms"]) and partition["clock_anomalies"] == 0
    checks["timeline_archive_matches"] = partition == json.loads((fixture / "timeline.json").read_text(encoding="utf-8"))
    store = FixtureStore(fixture / "fixtures.sqlite")
    try:
        checks["fixture_replay"] = all(replay_stream(store.get(f"stream-{i}")[1]) == "OK" for i in range(100))
    finally:
        store.close()
    for label, report in (("fixture", summary), ("model", model)):
        checks[label + "_code_pinned"] = all(
            hashlib.sha256(subprocess.check_output(["git", "show", report["source_commit"] + ":experiments/runtime/" + name], cwd=ROOT)).hexdigest() == digest
            for name, digest in report["code_sha256"].items())
        checks[label + "_contract_pinned"] = hashlib.sha256(subprocess.check_output(
            ["git", "show", report["source_commit"] + ":experiments/runtime/contract.json"], cwd=ROOT)).hexdigest() == report["contract_sha256"]
    audit = json.loads((DIRECTORY / "source_audit.json").read_text(encoding="utf-8"))
    checks["source_snapshots"] = all(hashlib.sha256((ROOT / r["readme_path"]).read_bytes()).hexdigest() == r["sha256"]
                                     for r in audit["repositories"] if "readme_path" in r)
    metrics = json.loads((fixture / "metrics.json").read_text(encoding="utf-8"))["resourceMetrics"][0]["scopeMetrics"][0]["metrics"]
    checks["metrics_include_all_attempts"] = sum(int(p["count"]) for p in metrics[0]["histogram"]["dataPoints"]) == len(rows)
    result = {"status": "PASS" if all(checks.values()) else "FAIL", "checks": checks,
              "scope": "Archive reconciliation, not model quality or deployment qualification."}
    (DIRECTORY / "verification.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)


if __name__ == "__main__":
    main()
