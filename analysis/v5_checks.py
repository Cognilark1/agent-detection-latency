"""Retain exact phase outputs and protect the v5 frozen evidence baseline."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

PUBLIC = Path(__file__).resolve().parents[1]
PRIVATE = PUBLIC.parent / "agent-runtime-private"


def frozen_snapshot() -> dict:
    names = subprocess.check_output(["git", "ls-files"], cwd=PUBLIC, text=True).splitlines()
    protected = [n for n in names if n.startswith(("raw/", "experiments/e1_local/sessions/")) or n in (
        "data/sites.csv", "data/notice_events.csv", "experiments/e1_local/observations.json",
        "experiments/e1_local/e1_report.json", "experiments/e1_local/freeze.json", "experiments/e1_local/session_audit.json")]
    hashes = {n: hashlib.sha256((PUBLIC / n).read_bytes()).hexdigest() for n in protected}
    return {"files": len(hashes), "aggregate_sha256": hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()}


def check_frozen() -> bool:
    plan = json.loads((PUBLIC / "plan_v5.json").read_text(encoding="utf-8"))
    return (frozen_snapshot() == plan["frozen_evidence"] and
            hashlib.sha256((PUBLIC / "results.json").read_bytes()).hexdigest() == plan["frozen_results_sha256"])


def check_frozen_commit() -> bool:
    """Portable Git content comparison; local phase checks also require exact bytes."""
    plan = json.loads((PUBLIC / "plan_v5.json").read_text(encoding="utf-8"))
    parent = plan["source_commits"]["agent-detection-latency"]
    paths = ["raw", "experiments/e1_local/sessions", "experiments/e1_local/observations.json",
             "experiments/e1_local/e1_report.json", "experiments/e1_local/freeze.json",
             "experiments/e1_local/session_audit.json", "data/sites.csv", "data/notice_events.csv", "results.json"]
    return subprocess.run(["git", "diff", "--quiet", parent, "--", *paths], cwd=PUBLIC).returncode == 0


def run(phase: str, root: Path) -> None:
    if root.resolve() not in (PUBLIC.resolve(), PRIVATE.resolve()):
        raise ValueError("Only the two named project roots may be checked")
    targets = (["analysis", "honeypot", "tests", "experiments", "e1.py", "e2.py", "rates.py", "protocol_gate.py", "test_offline.py"] if root == PUBLIC else
               ["runtime_control", "experiments", "tests", "analysis", "detectors", "harness", "corpus", "stage_gate.py", "check_project.py"])
    if root == PRIVATE and (root / "integration_gate.py").exists():
        targets.append("integration_gate.py")
    commands = [(root, ["-m", "ruff", "check", "."]), (root, ["-m", "mypy", *targets]),
                (root, ["-m", "unittest", "discover", "-s", "tests", "-v"]),
                (PUBLIC, ["-m", "unittest", "test_offline", "-v"])]
    folder = root / "verification/v5"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / (phase + ".txt")).open("a", encoding="utf-8", newline="\n") as log:
        for cwd, args in commands:
            command = [sys.executable, *args]
            result = subprocess.run(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=180)
            raw = result.stdout.decode("utf-8", errors="replace")
            log.write(f"command: {subprocess.list2cmdline(command)}\ncwd: {cwd}\n{raw}\nexit: {result.returncode}\n\n")
            log.flush()
            print(json.dumps({"phase": phase, "command": args, "exit": result.returncode}), flush=True)
            if result.returncode:
                raise SystemExit(result.returncode)
        if not check_frozen():
            raise ValueError("Frozen evidence or existing results changed")
        log.write("frozen_evidence_and_existing_results_unchanged: true\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase")
    parser.add_argument("--repo", choices=("public", "private"), default="public")
    args = parser.parse_args()
    run(args.phase, PUBLIC if args.repo == "public" else PRIVATE)
