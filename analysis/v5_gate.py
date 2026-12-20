"""Validate additive v5 artifacts; do not promote a research FAIL to PASS."""

import argparse
import json
from pathlib import Path

from analysis.fetch import ROOT
from analysis.acceptance import limitations_table_ok
from analysis.recall_v5 import FOUR_RULES, build, same_recorded
from analysis.v5_checks import check_frozen_commit
from analysis.v5_report import B1_NOTE, SELF_FAILURE_NOTE, b1_evidence, hf_evidence, hf_paragraph
from protocol_gate import numeric_claims


def published_numbers_retained(name: str, prior: str, current: str) -> bool:
    if name == "README.md":
        # The removed fellowship problem number was an application label, not a measurement.
        prior = prior.replace("[M3 proposal](M3_BRIEF.md) maps the recorder and disclosure study to problem 08.", "")
    return numeric_claims(prior) <= numeric_claims(current)


def evaluate(root: Path = ROOT) -> dict:
    report = build(root, drop_s6=True)
    five = build(root)
    writeup = (root / "WRITEUP.md").read_text(encoding="utf-8")
    readme = (root / "README.md").read_text(encoding="utf-8")
    b1 = json.loads((root / "data/b1_control_v5.json").read_text(encoding="utf-8"))
    hf = json.loads((root / "data/hf_interval_v5.json").read_text(encoding="utf-8"))
    negative = json.loads((root / "data/spec_negative_v5.json").read_text(encoding="utf-8"))
    table_rows = {line.split("|")[1].strip() for line in writeup.splitlines() if line.startswith("|")}
    gates = {
        "writeup_within_unchanged_registered_word_limit": len(writeup.split()) <= 1800,
        "registered_limitations_table_retained": limitations_table_ok(writeup),
        "frozen_evidence_and_existing_results_match_source_commit": check_frozen_commit(),
        "five_rule_sensitivity_replays": same_recorded(five, json.loads((root / "data/revision_sensitivity_v5.json").read_text(encoding="utf-8"))),
        "E1_and_E1b_replay_without_conflating_units": same_recorded(report, json.loads((root / "data/e1b_revisions.json").read_text(encoding="utf-8")))
            and report["E1"]["status"] == "FAIL" and report["E1"]["threshold"] == 2 and report["E1"]["metrics"]["recall"] == 0.0
            and report["E1b"]["rules"] == FOUR_RULES and report["E1b"]["status"] == "POST_HOC_NOT_VALIDATED",
        "three_sensitivity_rows_and_original_fixed_three": [r["operating_point"] for r in report["sensitivity"]] == [.5, .6, "fixed-3"]
            and len(report["sensitivity"][-1]["scored_rules"]) == 5,
        "S6_descriptive_and_S3_observability_explicit": report["S6"]["role"] == "descriptive" and "94/100" in report["s3_observability"]
            and "100/100" in report["s3_observability"],
        "B1_is_single_author_control": b1 == b1_evidence(root) and b1["label"] == "single-author control" and b1["identified_author_n"] == 1
            and b1["n"] == 7 and b1["population"] is False and B1_NOTE in writeup and "single-author control" in readme.casefold(),
        "negative_interval_dedicated_paragraph": hf == hf_evidence(root) and hf["hf_notice_minus_lab_days"] == -3.0
            and "## Negative notice-to-lab-alert interval" in writeup and hf_paragraph(root) in writeup,
        "later_spec_failure_front_page": SELF_FAILURE_NOTE in readme and SELF_FAILURE_NOTE in writeup
            and writeup.index(SELF_FAILURE_NOTE) < writeup.index("## what is unmeasured")
            and {r["detector"] for r in negative["detectors"]} == {"d_anchor_inference", "d_mean_only"}
            and all(r["status"] == "FAIL" for r in negative["detectors"]),
        "both_variants_and_sensitivity_in_writeup": all(s in writeup for s in (
            "E1 (frozen session pilot)", "E1b (post-hoc four-rule revision sensitivity)"))
            and {"0.5", "0.6", "fixed-3"} <= table_rows,
    }
    # The old write-up is archived in Git; preserve all prose numeric claims.
    import subprocess
    plan = json.loads((root / "plan_v5.json").read_text(encoding="utf-8"))
    parent = plan["source_commits"]["agent-detection-latency"]
    for name in ("README.md", "WRITEUP.md", "PROTOCOL.md", "SOURCE_STRENGTH.md"):
        old = subprocess.check_output(["git", "show", parent + ":" + name], cwd=root).decode("utf-8")
        gates["published_numbers_retained_" + name] = published_numbers_retained(name, old, (root / name).read_text(encoding="utf-8"))
    return {"status": "PASS" if all(gates.values()) else "FAIL", "gate_kind": "additive_replay_and_document_integration",
            "gates": gates, "failed_gates": [k for k, v in gates.items() if not v],
            "E1": report["E1"], "E1b": report["E1b"],
            "revision_recall": {str(r["operating_point"]): r["metrics"]["recall"] for r in report["sensitivity"]},
            "fixed3_complete_evidence_recall": report["frozen_revision_composite"]["complete_evidence"]["recall"],
            "scope": "Integration PASS is not research performance PASS. Reused revision labels are not independently validated agent identities or deployment rates. Frozen session E1 remains FAIL. Original acquisition byte hashes are retained; canonical UTF-8 LF source hashes support replay across checkout line endings."}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "verification/v5/public_acceptance.json")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        report = evaluate()
    except (OSError, KeyError, ValueError, TypeError) as error:
        report = {"status": "FAIL", "error": str(error)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report if args.json else {k: report.get(k) for k in ("status", "revision_recall", "E1", "E1b", "failed_gates")}))
    if report["status"] != "PASS":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
