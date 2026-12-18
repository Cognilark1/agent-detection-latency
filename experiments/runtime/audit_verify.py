"""Check repeated raw attempts, randomized assignment and immutable original results."""

import hashlib
import json
import math
import random
import sqlite3
import subprocess
from statistics import median

from experiments.runtime.benchmark import DIRECTORY, ROOT
from experiments.runtime.client import replay_stream
from experiments.runtime.independent import distribution


def main() -> None:
    folder = DIRECTORY / "audit"
    summary = json.loads((folder / "repeated/summary.json").read_text(encoding="utf-8"))
    contract = json.loads((folder / "repetition_contract.json").read_text(encoding="utf-8"))
    checks = {}
    for i in range(contract["fixture_runs"]):
        run = folder / f"repeated/fixture-{i}"
        report = json.loads((run / "summary.json").read_text(encoding="utf-8"))
        rows = [json.loads(s) for s in (run / "turns.jsonl").read_text(encoding="utf-8").splitlines()]
        spans = (run / "spans.jsonl").read_text(encoding="utf-8").splitlines()
        values = distribution([r["total_ms"] for r in rows if r["ok"]])
        checks[f"fixture_{i}_raw_counts"] = len(rows) == 202 and sum(r["ok"] for r in rows) == 200 and report["status"] == "PASS"
        checks[f"fixture_{i}_percentiles"] = all(math.isclose(value, report["summary"]["success_total"][key], rel_tol=1e-12) for key, value in values.items())
        checks[f"fixture_{i}_trace_count"] = len(spans) == report["export"]["written"] and report["export"]["dropped"] == report["export"]["export_errors"] == 0
        keys = [r["request_key"] for r in rows if r["scenario"] == "stream"]
        checks[f"fixture_{i}_separate_attempt_keys"] = len(keys) == len(set(keys)) == 200
        db = sqlite3.connect((run / "fixtures.sqlite").resolve().as_uri() + "?mode=ro", uri=True)
        try:
            checks[f"fixture_{i}_raw_responses"] = all(
                hashlib.sha256(replay_stream(db.execute("SELECT body FROM fixtures WHERE request_key=?", (r["request_key"],)).fetchone()[0]).encode()).hexdigest() == r["response_sha256"]
                for r in rows if r["scenario"] == "stream")
        finally:
            db.close()
    rng = random.Random(contract["seed"])
    for name, field, count in (("tools", "parallel", contract["tool_pairs"]), ("profiles", "profiled", contract["profile_pairs"])):
        rows = json.loads((folder / f"repeated/{name}.json").read_text(encoding="utf-8"))
        matches = True
        differences: list[float] = []
        for pair in range(count):
            order = [False, True]
            rng.shuffle(order)
            selected = sorted((r for r in rows if r["pair"] == pair), key=lambda r: r["position"])
            matches &= len(selected) == 2 and [r[field] for r in selected] == order
            differences.append(next(r["total_ms"] for r in selected if r[field]) - next(r["total_ms"] for r in selected if not r[field]))
        key = "profile" if name == "profiles" else name
        checks[name + "_randomization_and_roster"] = matches and len(rows) == count * 2
        checks[name + "_paired_median"] = math.isclose(median(differences), summary[key]["median_true_minus_false_ms"], abs_tol=1e-12)
    checks["contract_recorded_before_runs"] = hashlib.sha256(subprocess.check_output(
        ["git", "show", summary["source_commit"] + ":experiments/runtime/audit/repetition_contract.json"], cwd=ROOT)).hexdigest() == summary["contract_sha256"]
    protected = ["experiments/runtime/results", "experiments/runtime/historical_timing.json", "results.json",
                 "experiments/e1_local/observations.json", "experiments/e1_local/e1_report.json", "experiments/e1_local/freeze.json",
                 "experiments/e1_local/session_audit.json", "experiments/e1_local/sessions", "raw", "data/sites.csv", "data/notice_events.csv"]
    checks["original_evidence_unchanged"] = not subprocess.check_output(["git", "diff", "--name-only", "07ea7e3", "--", *protected], cwd=ROOT).strip()
    result = {"status": "PASS" if all(checks.values()) else "FAIL", "checks": checks,
              "scope": "Independent arithmetic, randomized assignment and evidence integrity; not universal correctness or independent field replication."}
    (folder / "verification.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)


if __name__ == "__main__":
    main()
