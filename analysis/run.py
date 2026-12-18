"""Replay the frozen study; preserve acceptance failure as the exit code."""

import subprocess
import sys

from analysis.fetch import ROOT


def main() -> None:
    for name in ("dataset", "verify", "exposure", "prepare_edits", "fp_corpus", "signatures",
                 "notice_burst", "operator_metrics", "postures", "source_strength", "deep_audit",
                 "identifiability", "uncertainty", "rev1_semantics", "selection_v6", "writeup", "report_layout_v6", "acceptance"):
        result = subprocess.run([sys.executable, "-m", "analysis." + name], cwd=ROOT, check=False)
        if result.returncode:
            raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
