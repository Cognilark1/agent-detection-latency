"""Measure name dependence and a name-invariant behavioral operating point."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from analysis.fetch import ROOT
from analysis.recall_v5 import FOUR_RULES, metrics, proportional
from analysis.rev1_semantics import ArchiveText

BEHAVIOR_RULES = [rule for rule in FOUR_RULES if rule != "S2"]


def scored(rows: list[dict], mode: str) -> list[dict]:
    if mode not in ("S2-alone", "S2-removed", "composite"):
        raise ValueError("Unknown ablation")
    return [{"edit_id": row["edit_id"], "label": row["label"], "set": row["set"],
             "signal": row["rules"]["S2"] if mode == "S2-alone" else
             proportional(row["rules"], BEHAVIOR_RULES if mode == "S2-removed" else FOUR_RULES, .5)["signal"]}
            for row in rows]


def evaluate(rows: list[dict]) -> dict:
    variants = []
    for mode in ("S2-alone", "S2-removed", "composite"):
        output = scored(rows, mode)
        primary = [r for r in output if r["set"] in ("positive", "A")]
        variants.append({"variant": mode, "rules": ["S2"] if mode == "S2-alone" else BEHAVIOR_RULES if mode == "S2-removed" else FOUR_RULES,
                         "threshold": 1 if mode == "S2-alone" else "max(2, ceil(0.5 * observable))",
                         "metrics": metrics(primary), "controls": {s: metrics([r for r in output if r["set"] == s]) for s in ("A", "B1", "B2")}})
    before, after = scored(rows, "composite"), scored(rows, "S2-removed")
    hits = {r["edit_id"] for r in before if r["set"] == "positive" and r["signal"] is True}
    survivors = {r["edit_id"] for r in after if r["set"] == "positive" and r["signal"] is True}
    name_hits = {r["edit_id"] for r in rows if r["set"] == "positive" and r["rules"]["S2"] is True}
    # Change only the name indicator on A; preserve bodies, clocks and corpus labels.
    challenge = [{**r, "rules": {**r["rules"], "S2": True}} if r["set"] == "A" else r for r in rows]
    masked = [{**r, "rules": {**r["rules"], "S2": False}} for r in rows]
    behavior = scored(rows, "S2-removed")
    return {"status": "POST_HOC_NOT_VALIDATED", "variants": variants,
            "composite_hits_with_S2": len(hits & name_hits), "composite_hits_requiring_S2": len(hits - survivors),
            "retained_hits_without_S2": sorted(hits & survivors), "lost_hits_without_S2": sorted(hits - survivors),
            "new_hits_without_S2": sorted(survivors - hits),
            "name_counterfactual": {"kind": "synthetic metadata intervention, not newly acquired observations",
                "A_name_rule_forced_true": metrics([r for r in scored(challenge, "composite") if r["set"] == "A"]),
                "S2_removed_A": metrics([r for r in scored(challenge, "S2-removed") if r["set"] == "A"]),
                "behavior_predictions_invariant_to_name_mask": behavior == scored(masked, "S2-removed")
                    and behavior == scored(challenge, "S2-removed")},
            "scope": "Same positive revisions and A; B1/B2 separate. Composite is E1b, not session E1. Removal changes rule membership; the minimum threshold remains two. S3 observability and S1 acquisition uncertainty persist. A name mutation is a counterfactual, not deployment FP evidence. No new independent labels or field recall."}


def build(root: Path = ROOT) -> dict:
    path = root / "data/signature_scores.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    report = evaluate(rows)
    original = json.loads((root / "data/e1b_revisions.json").read_text(encoding="utf-8"))
    if report["variants"][2]["metrics"] != original["E1b"]["metrics"]:
        raise ValueError("Composite no longer matches the published E1b")
    source = root / "raw/collusion.html"
    parser = ArchiveText()
    parser.feed(source.read_bytes().decode("utf-8"))
    text = re.sub(r"\s+", " ", "".join(parser.visible))
    quotes = ["self-identifying as from OpenAI", "only includes content we believe is from AI agents"]
    if any(quote not in text for quote in quotes):
        raise ValueError("Selection interpretation lacks its source quotation")
    report.update({"source_canonical_sha256": hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                   "selection_evidence": {"source_url": "https://collusion.wiki/", "raw_path": "raw/collusion.html",
                       "raw_sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "quotes": quotes,
                       "exclusive_OpenAI_name_filter": "not established: source also uses IP, task and activity evidence; exported names include other patterns"}})
    return report


def section(root: Path = ROOT) -> str:
    report = json.loads((root / "data/selection_v6.json").read_text(encoding="utf-8"))
    count = report["composite_hits_with_S2"]
    necessary = report["composite_hits_requiring_S2"]
    total = report["variants"][2]["metrics"]["tp"]
    lines = ["## Selection dependence", "",
        "The corpus is source-selected on agent attribution that includes self-identification as OpenAI. Names such as OpenAI* are therefore part of the selection evidence, not an independent agent identity test. The export is not documented as an exclusive OpenAI* filter.", "",
        f"S2 appears in {count}/{total} composite hits; removing S2 loses {necessary}/{total}. S2-alone recall measures name-rule matching, while the composite requires another cue. Unlabelled-agent deployments should expect lower recall absent independently validated behavioral signals; this cohort does not measure deployment recall.", "",
        "|Variant|TP/positive n|Recall|FP/A n|", "|---|---|---|---|"]
    for row in report["variants"]:
        m = row["metrics"]
        lines.append(f"|{row['variant']}|{m['tp']}/{m['agent_n']}|{m['recall']}|{m['fp']}/{m['human_n']}|")
    lines += ["", "S2-removed scores S1/S3/S7 at the same minimum threshold two and is invariant to name substitution. S3 remains low-observability. S1 A retains its published 2/100 observed firings; the rev-1 audit marks creation-text comparison unmeasured because cmd=full supplies history, while 1.1 text matches the frozen body and differs from 1.2. [Ablation and metadata challenge](data/selection_v6.json); [rev-1 audit](data/rev1_semantics.json).", ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    report = build()
    (ROOT / "data/selection_v6.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"recall": {v["variant"]: v["metrics"]["recall"] for v in report["variants"]},
                      "S2_present": report["composite_hits_with_S2"], "S2_required": report["composite_hits_requiring_S2"],
                      "name_counterfactual": report["name_counterfactual"]}))


if __name__ == "__main__":
    main()
