"""Post-hoc revision-indicator sensitivity; never replace the frozen session E1."""

import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

from analysis.fetch import ROOT
from analysis.signatures import RULES, prediction

FOUR_RULES = ["S1", "S2", "S3", "S7"]


def proportional(rules: dict, scored_rules: list[str], fraction: float) -> dict:
    if fraction not in (.5, .6) or not scored_rules or len(set(scored_rules)) != len(scored_rules):
        raise ValueError("Use distinct rules and an explicit 0.5/0.6 operating point")
    values = [rules.get(name) for name in scored_rules]
    if not all(value is None or type(value) is bool for value in values):
        raise ValueError("Indicator values must be boolean or null")
    observable = sum(value is not None for value in values)
    hits = sum(value is True for value in values)
    threshold = max(2, math.ceil(fraction * observable))
    return {"hits": hits, "observable": observable, "threshold": threshold,
            "signal": None if observable < 2 else hits >= threshold,
            "reason": "Fewer than two observable rules" if observable < 2 else None}


def metrics(rows: list[dict]) -> dict:
    agents = [r for r in rows if r["label"] == "agent"]
    humans = [r for r in rows if r["label"] == "human"]
    tp, fn = (sum(r["signal"] is v for r in agents) for v in (True, False))
    fp, tn = (sum(r["signal"] is v for r in humans) for v in (True, False))
    ua, uh = sum(r["signal"] is None for r in agents), sum(r["signal"] is None for r in humans)
    return {"tp": tp, "fn": fn, "fp": fp, "tn": tn, "agent_n": len(agents), "human_n": len(humans),
            "agent_abstentions": ua, "human_abstentions": uh,
            "recall": tp / (tp + fn) if tp + fn else None,
            "precision": tp / (tp + fp) if tp + fp else None,
            "fpr": fp / (fp + tn) if fp + tn else None,
            "recall_full_lower_bound": tp / len(agents) if agents else None,
            "recall_full_upper_bound": (tp + ua) / len(agents) if agents else None,
            "scope": "Source-label recovery, positive revisions plus A only; abstentions excluded from conditional rates and retained in full-sample bounds"}


def evaluate(rows: list[dict], scored_rules: list[str]) -> list[dict]:
    if len({(r["set"], r["edit_id"]) for r in rows}) != len(rows):
        raise ValueError("Revision identifiers must be unique within sets")
    output = []
    for operating_point in (.5, .6, "fixed-3"):
        scored = []
        active = RULES if operating_point == "fixed-3" else scored_rules
        for row in rows:
            if row["label"] not in ("agent", "human") or row["set"] not in ("positive", "A", "B1", "B2"):
                raise ValueError("Unexpected revision label or set")
            if operating_point == "fixed-3":
                lower, upper, signal = prediction(row["rules"])
                score = {"signal": signal, "hits": lower, "observable": sum(row["rules"].get(n) is not None for n in active),
                         "threshold": 3, "score_upper": upper}
            else:
                score = proportional(row["rules"], active, float(operating_point))
            scored.append({"edit_id": row["edit_id"], "set": row["set"], "label": row["label"], **score})
        primary = [r for r in scored if r["set"] in ("positive", "A")]
        output.append({"operating_point": operating_point, "scored_rules": list(active), "metrics": metrics(primary),
                       "controls": {name: metrics([r for r in scored if r["set"] == name]) for name in ("A", "B1", "B2")},
                       "observable_distribution": {str(k): v for k, v in Counter(r["observable"] for r in primary).items()}, "scores": scored})
    return output


def build(root: Path, *, drop_s6: bool = False) -> dict:
    rows = json.loads((root / "data/signature_scores.json").read_text(encoding="utf-8"))
    results = json.loads((root / "results.json").read_text(encoding="utf-8"))
    e1 = json.loads((root / "experiments/e1_local/e1_report.json").read_text(encoding="utf-8"))
    rules = FOUR_RULES if drop_s6 else list(RULES)
    sensitivity = evaluate(rows, rules)
    frozen = sensitivity[-1]["metrics"]
    original = results["signatures"]["determinate_score_bounds"]
    if any(frozen[k] != original[k] for k in ("tp", "fn", "fp", "tn", "recall", "precision")):
        raise ValueError("Fixed-three comparator differs from the frozen revision analysis")
    source_paths = ("data/signature_scores.json", "results.json", "experiments/e1_local/e1_report.json")
    report = {"analysis": "post-hoc, same retained evidence; no new acquisition", "computed_by": "analysis/recall_v5.py",
              "source_sha256": {p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in source_paths},
              "source_canonical_sha256": {p: hashlib.sha256((root / p).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in source_paths},
              "scored_rules": rules, "s3_observability": "low: unavailable in A 94/100 and B2 100/100; unknown rules excluded only in proportional variants",
              "S6": {"role": "descriptive" if drop_s6 else "scored", "published_hits": results["signatures"]["per_signature_recall"]["S6"]["true_positives"],
                     "published_agent_n": results["signatures"]["sampled_agent_n"]},
              "E1": {"name": "E1 (frozen session pilot)", "rules": "three submission indicators", "threshold": 2,
                     "status": e1["status"], "metrics": e1["metrics"]},
              "frozen_revision_composite": {"rules": list(RULES), "threshold": 3,
                                           "complete_evidence": results["signatures"]["primary_complete_evidence"],
                                           "determinate": original},
              "sensitivity": sensitivity,
              "scope": "Changing the revision rules does not change session E1. No independent holdout, population manual labels, deployment validation or causal missingness explanation. Fixed-three retains five rules; comparison with four-rule variants changes both rule membership and threshold."}
    if drop_s6:
        report["E1b"] = {"name": "E1b (post-hoc four-rule revision sensitivity)", "status": "POST_HOC_NOT_VALIDATED",
                         "unit": "saved revision, not session", "metrics": sensitivity[0]["metrics"],
                         "rules": FOUR_RULES, "threshold": "max(2, ceil(0.5 * observable))"}
        four_fixed = [{"label": r["label"], "signal": sum(r["rules"].get(n) is True for n in FOUR_RULES) >= 3}
                      for r in rows if r["set"] in ("positive", "A")]
        report["matched_four_rule_fixed3_observed_hits"] = metrics(four_fixed)
    return report


def same_recorded(fresh: dict, recorded: dict) -> bool:
    """Keep acquisition byte hashes; compare canonical source content across OSes."""
    return ({k: v for k, v in fresh.items() if k != "source_sha256"} ==
            {k: v for k, v in recorded.items() if k != "source_sha256"})


def report_section(root: Path) -> str:
    path = root / "data/e1b_revisions.json"
    if not path.exists():
        return ""
    report = json.loads(path.read_text(encoding="utf-8"))
    lines = ["\n## Post-hoc revision indicator sensitivity", "",
             "E1b uses four revision rules S1/S2/S3/S7, with S6 retained as descriptive. It does not re-run the three-indicator session E1. Missing rules leave the proportional denominator; fewer than two observable rules cause abstention. S3 remains low-observability in A 94/100 and B2 100/100.", "",
             "| Variant / unit | TP / FN / FP / TN | Recall | Precision | Status |",
             "| --- | --- | --- | --- | --- |"]
    for name in ("E1", "E1b"):
        row = report[name]
        m = row["metrics"]
        lines.append(f"| {row['name']} | {m['tp']} / {m['fn']} / {m['fp']} / {m['tn']} | {m['recall']} | {m.get('precision', m.get('test_precision'))} | {row['status']} |")
    lines += ["", "| Revision operating point | Scored rules | TP / agent n | Recall (determinate) | FP / A n | Abstained agents |",
              "| --- | --- | --- | --- | --- | --- |"]
    for row in report["sensitivity"]:
        m = row["metrics"]
        lines.append(f"| {row['operating_point']} | {len(row['scored_rules'])} | {m['tp']}/{m['agent_n']} | {m['recall']} | {m['fp']}/{m['human_n']} | {m['agent_abstentions']} |")
    lines += ["", "The fixed-3 row keeps the frozen five-rule score bounds; it is not a threshold-only comparison with the four-rule variants. A, B1 and B2 remain separate. B1 is a single-author control, not a population. These are same-data source-label recovery rates, not deployment recall or validation of agent identity. [Replay and full scores](data/e1b_revisions.json).", ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drop-s6", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or ROOT / ("data/e1b_revisions.json" if args.drop_s6 else "data/revision_sensitivity_v5.json")
    report = build(ROOT, drop_s6=args.drop_s6)
    output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"post_hoc": True, "rules": report["scored_rules"], "recall": {str(r["operating_point"]): r["metrics"]["recall"] for r in report["sensitivity"]},
                      "E1": report["E1"]["status"], "E1b": report.get("E1b", {}).get("status")}))


if __name__ == "__main__":
    main()
