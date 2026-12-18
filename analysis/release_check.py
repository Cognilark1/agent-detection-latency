"""Check successful reproduction of the frozen, failed research pilot."""

import json
import subprocess

from analysis.fetch import ROOT
from protocol_gate import evaluate

PROTECTED = ["experiments/e1_local/observations.json", "experiments/e1_local/e1_report.json",
             "experiments/e1_local/freeze.json", "experiments/e1_local/session_audit.json",
             "experiments/e1_local/sessions", "raw", "data/sites.csv", "data/notice_events.csv"]


def main() -> None:
    corpus = json.loads((ROOT / "acceptance.json").read_text(encoding="utf-8"))
    report = evaluate(ROOT)
    checks = {"corpus_pass": corpus["status"] == "PASS", "preservation_pass": report["preservation"] == "PASS",
              "capability_pass": report["indicator_capability"]["status"] == "PASS",
              "E1_frozen_FAIL": report["research_gates"]["E1"]["status"] == "FAIL",
              "E2_NOT_RUN": report["research_gates"]["E2"]["status"] == "NOT_RUN",
              "frozen_evidence_unchanged": subprocess.run(["git", "diff", "--exit-code", "HEAD", "--", *PROTECTED], cwd=ROOT).returncode == 0}
    print(json.dumps(checks, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)


if __name__ == "__main__":
    main()
