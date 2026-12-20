"""Verify audit completeness and report layout without changing frozen performance."""

import argparse
import json
import subprocess
from pathlib import Path

from analysis.acceptance import limitations_table_ok
from analysis.fetch import ROOT
from analysis.report_layout_v6 import validate as validate_layout
from analysis.rev1_semantics import replay as replay_revision
from analysis.selection_v6 import build as build_selection
from analysis.source_tiers_v6 import build as build_tiers
from analysis.v5_gate import evaluate as evaluate_v5, published_numbers_retained
from protocol_gate import research_not_run


def read(root: Path, name: str):
    return json.loads((root / name).read_text(encoding="utf-8"))


def evaluate(root: Path = ROOT) -> dict:
    revision = replay_revision(root)
    selection = build_selection(root)
    tiers = build_tiers(root)
    layout = validate_layout(root)
    text = (root / "WRITEUP.md").read_text(encoding="utf-8")
    legacy = evaluate_v5(root)
    research = research_not_run(root)
    expected_rows = {v["variant"] for v in selection["variants"]}
    table_rows = {line.split("|")[1].strip() for line in text.splitlines() if line.startswith("|")}
    gates = {
        "short_writeup": len(text.split()) <= 1800,
        "actual_four_page_pdf_matches_report_source": layout["pages"] == 4,
        "rev1_semantics_recorded_and_rederived": revision == read(root, "data/rev1_semantics.json")
            and all(r["success"] and not r["challenge"] for r in revision["requests"].values()),
        "historical_version_matches_frozen_body_and_differs_from_later_version": revision["page_matches_frozen_rev1"]
            and revision["requested_versions_have_different_text"] is True,
        "history_not_misrepresented_as_creation_text": revision["status"] == "UNMEASURED"
            and revision["text_equal"] is None and revision["requests"]["full"]["rcs_history"] is True
            and "cmd=full supplies history" in text,
        "three_way_recall_rederived_and_before_results": selection == read(root, "data/selection_v6.json")
            and expected_rows <= table_rows and text.index("## Selection dependence") < text.index("## results"),
        "name_invariant_behavioral_path_and_challenge_recorded": selection["name_counterfactual"]["behavior_predictions_invariant_to_name_mask"]
            and selection["name_counterfactual"]["A_name_rule_forced_true"]["fp"] > selection["name_counterfactual"]["S2_removed_A"]["fp"],
        "three_tier_components_and_counts_rederive": tiers == read(root, "data/source_tiers_v6.json")
            and set(tiers["counts"]) == {"single-source", "corroborated", "replicated"}
            and sum(tiers["counts"].values()) == len(tiers["rows"]),
        "five_limitations_and_two_prospective_paragraphs": limitations_table_ok(text)
            and len([p for p in text.split("## Prospective test\n", 1)[1].split("\n## ", 1)[0].strip().split("\n\n") if p.strip()]) == 2,
        "prior_v5_integrity_and_frozen_E1_retained": legacy["status"] == "PASS" and legacy["E1"]["status"] == "FAIL",
        "research_outcomes_replayed_without_promotion": research["E1"]["status"] == "FAIL" and research["E2"]["status"] == "NOT_RUN",
    }
    plan = read(root, "plan_v6.json")
    for name in ("README.md", "WRITEUP.md", "PROTOCOL.md", "SOURCE_STRENGTH.md"):
        prior = subprocess.check_output(["git", "show", plan["source_commit"] + ":" + name], cwd=root).decode("utf-8")
        gates["published_numbers_retained_" + name] = published_numbers_retained(name, prior, (root / name).read_text(encoding="utf-8"))
    return {"status": "PASS" if all(gates.values()) else "FAIL", "gate_kind": "audit_integrity_and_report_construction",
            "gates": gates, "failed_gates": [k for k, v in gates.items() if not v], "pages": layout["pages"],
            "recall": {r["variant"]: r["metrics"]["recall"] for r in selection["variants"]},
            "source_tier_counts": tiers["counts"], "rev1_creation_comparison": revision["status"],
            "E1": research["E1"]["status"], "E2": research["E2"]["status"],
            "scope": "Audit/report gate, not improved deployment validation. cmd=full is history, not a creation-body oracle. Name mutation is synthetic metadata intervention. Every published measurement and the frozen E1 FAIL remain."}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "verification/v6/acceptance.json")
    args = parser.parse_args()
    try:
        report = evaluate()
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        report = {"status": "FAIL", "error": str(error)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "gates"}))
    if report["status"] != "PASS":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
