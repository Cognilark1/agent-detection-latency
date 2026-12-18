"""Retain real phase outputs and the exact v6 evidence baseline."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from analysis.fetch import ROOT
from analysis.v5_checks import frozen_snapshot


def check_frozen(root: Path = ROOT) -> bool:
    plan = json.loads((root / "plan_v6.json").read_text(encoding="utf-8"))
    return (frozen_snapshot() == plan["frozen_evidence"]
            and hashlib.sha256((root / "results.json").read_bytes()).hexdigest() == plan["frozen_results_sha256"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["PH49", "PH50", "PH51", "PH52", "PH53"])
    args = parser.parse_args()
    folder = ROOT / "verification/v6"
    folder.mkdir(parents=True, exist_ok=True)
    commands = [["-m", "ruff", "check", "."],
                ["-m", "mypy", "analysis", "honeypot", "tests", "experiments", "e1.py", "e2.py", "rates.py", "protocol_gate.py", "test_offline.py"],
                ["-m", "unittest", "discover", "-s", "tests", "-v"], ["-m", "unittest", "test_offline", "-v"]]
    with (folder / (args.phase + ".txt")).open("a", encoding="utf-8", newline="\n") as log:
        for command in commands:
            output = subprocess.run([sys.executable, *command], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=180)
            log.write(f"command: {subprocess.list2cmdline([sys.executable, *command])}\n"
                      + output.stdout.decode("utf-8", errors="replace") + f"\nexit: {output.returncode}\n\n")
            log.flush()
            print(json.dumps({"phase": args.phase, "command": command, "exit": output.returncode}), flush=True)
            if output.returncode:
                raise SystemExit(output.returncode)
        intact = check_frozen()
        log.write(f"frozen_evidence_and_results_unchanged: {intact}\n")
        if not intact:
            raise ValueError("Frozen evidence or original results changed")


if __name__ == "__main__":
    main()
