"""Conditional uncertainty and missing-origin survival audit; no evidence imputation."""

import csv
import json
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

from analysis.fetch import ROOT
from analysis.identifiability import clocks


def wilson(hits: int, n: int) -> dict:
    if not 0 <= hits <= n:
        raise ValueError("invalid binomial counts")
    if not n:
        return {"hits": hits, "n": n, "estimate": None, "lower": None, "upper": None}
    z = NormalDist().inv_cdf(.975)
    p, denom = hits / n, 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    radius = z * ((p * (1 - p) + z * z / (4 * n)) / n) ** .5 / denom
    return {"hits": hits, "n": n, "estimate": p, "lower": max(0., centre - radius),
            "upper": min(1., centre + radius), "method": "two-sided 95% Wilson"}


def kaplan_meier(observations: list[tuple[float, bool]]) -> tuple[list[dict], float | None]:
    if any(not np.isfinite(t) or t < 0 for t, _ in observations):
        raise ValueError("KM needs finite nonnegative durations")
    remaining, survival, median = len(observations), 1., None
    curve: list[dict] = []
    for t in sorted({t for t, _ in observations}):
        events = sum(duration == t and event for duration, event in observations)
        censored = sum(duration == t and not event for duration, event in observations)
        survival *= 1 - events / remaining
        curve.append({"exposure_days": t, "at_risk": remaining, "disclosures": events,
                      "censored": censored, "survival_undisclosed": survival})
        if median is None and survival <= .5:
            median = t
        remaining -= events + censored
    return curve, median


def composite(rows: list[dict], rules: tuple[str, ...]) -> dict:
    selected = [row for row in rows if row["set"] in ("positive", "A")
                and all(row["rules"][rule] is not None for rule in rules)]
    tp = fp = fn = tn = 0
    for row in selected:
        hit = sum(row["rules"][rule] for rule in rules) >= 3
        if row["set"] == "positive":
            tp += hit
            fn += not hit
        else:
            fp += hit
            tn += not hit
    return {"rules": list(rules), "threshold": 3, "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": wilson(tp, tp + fp), "recall": wilson(tp, tp + fn),
            "s3_observability": "low: unavailable in A 94/100 and B2 100/100; B2 excluded from classifier"}


def calculate(root: Path) -> tuple[dict, list[dict]]:
    frame = clocks(root)
    # Explicit observation close: latest frozen publication, not a claimed monitoring end.
    with (root / "data/notice_events.csv").open(encoding="utf-8", newline="") as handle:
        close = max(row["notice_date"][:10] for row in csv.DictReader(handle))
    last = pd.Timestamp(close, tz="UTC")
    known = frame[frame["footprint"].notna()]
    elapsed: pd.Series = known["notice"].fillna(last) - known["footprint"]
    durations = (elapsed.dt.total_seconds() / 86400).tolist()
    observations = list(zip(durations, known["notice"].notna().tolist(), strict=True))
    curve, median = kaplan_meier(observations)
    paired = frame.dropna(subset=["notice", "footprint"])
    elapsed = paired["notice"] - paired["footprint"]
    values = (elapsed.dt.total_seconds() / 86400).to_numpy(dtype=float)
    rng = np.random.default_rng(20261218)
    boot_median = np.median(rng.choice(values, size=(10000, len(values)), replace=True), axis=1)
    covered = (frame["notice"].notna() & frame["footprint"].notna()).to_numpy(dtype=float)
    boot_coverage = np.mean(rng.choice(covered, size=(10000, len(frame)), replace=True), axis=1)
    scores = json.loads((root / "data/signature_scores.json").read_text(encoding="utf-8"))
    all_rules = ("S1", "S2", "S3", "S6", "S7")
    common = [row for row in scores if all(row["rules"][rule] is not None for rule in all_rules)]
    e1 = json.loads((root / "experiments/e1_local/e1_report.json").read_text(encoding="utf-8"))["metrics"]
    return {"analysis": "post-hoc conditional uncertainty; frozen estimates unchanged", "computed_by": "analysis/uncertainty.py",
            "km": {"observation_close": close, "close_basis": "latest retained public event; not proof of continuous monitoring",
                   "known_origin_n": len(known), "disclosures": sum(event for _, event in observations),
                   "conventional_censored_n": sum(not event for _, event in observations),
                   "missing_origin_n": len(frame) - len(known), "known_origin_median": median,
                   "full_inventory_median": None, "full_inventory_status": "NOT_IDENTIFIABLE",
                   "reason": "16 missing starts are not ordinary right-censoring; no elapsed risk time exists. "
                             "All 14 known-origin sites disclosed. KM median is the first time survival reaches 0.5 (101); "
                             "complete-case median averages the middle two order statistics (102)."},
            "bootstrap": {"resamples": 10000, "seed": 20261218, "method": "percentile 95%; independent site resampling",
                          "median_days": {"estimate": float(np.median(values)), "lower": float(np.quantile(boot_median, .025)),
                                          "upper": float(np.quantile(boot_median, .975))},
                          "coverage": {"estimate": float(covered.mean()), "lower": float(np.quantile(boot_coverage, .025)),
                                       "upper": float(np.quantile(boot_coverage, .975))}},
            "composites": {"with_s3_complete": composite(common, all_rules),
                           "without_s3_same_cohort": composite(common, ("S1", "S2", "S6", "S7")),
                           "without_s3_four_rule_observable": composite(scores, ("S1", "S2", "S6", "S7"))},
            "e1_intervals": {"precision": wilson(e1["tp"], e1["tp"] + e1["fp"]),
                             "recall": wilson(e1["tp"], e1["positive_n"]), "fpr": wilson(e1["fp"], e1["negative_n"]),
                             "specificity": wilson(e1["tn"], e1["negative_n"]),
                             "original_one_sided_fpr_upper": e1["fpr_upper_95"]},
            "scope": "Intervals condition on selected sites/labels and independence. Shared anchors, campaigns and repeated task "
                     "scaffolds violate independence; bounds do not include source or label error or establish deployment rates."}, curve


def report_section(root: Path) -> str:
    path = root / "data/uncertainty.json"
    if not path.exists():
        return ""
    r = json.loads(path.read_text(encoding="utf-8"))
    def bounds(row: dict) -> str:
        return "undefined" if row["lower"] is None else f"{row['lower']:.4f}\u2013{row['upper']:.4f}"
    b, e = r["bootstrap"], r["e1_intervals"]
    lines = ["", "## Statistical uncertainty", "",
             f"Known-origin KM median: {r['km']['known_origin_median']:g} days versus complete-case 102: first survival crossing versus middle-pair average. All 14 disclosed; zero conventional censoring. "
             "Full-inventory KM is unidentified: 16 origins are missing, not elapsed right-censoring. [Curve](data/km_curve.csv).", "",
             f"Seeded percentile bootstrap (10000, seed 20261218): median 95% bounds {bounds(b['median_days'])} days; "
             f"coverage {bounds(b['coverage'])}. Wilson E1 recall/FPR: {bounds(e['recall'])}; specificity {bounds(e['specificity'])}. "
             "E1 precision is undefined; original one-sided FPR upper 0.03 remains alongside.", "",
             "| Composite, threshold 3 | TP/FN/FP/TN | Precision 95% | Recall 95% | S3 observability |",
             "| --- | --- | --- | --- | --- |"]
    for name, c in r["composites"].items():
        matrix = "/".join(str(c[k]) for k in ("tp", "fn", "fp", "tn"))
        lines.append(f"| {name} | {matrix} | {bounds(c['precision'])} | {bounds(c['recall'])} | Low: A 94/100, B2 100/100 missing |")
    lines += ["", "Without-S3 results are post-hoc; the frozen threshold remains. Intervals are conditional: repeated task scaffolds, "
              "shared anchors and selected labels violate independence. [Analysis](data/uncertainty.json).", ""]
    return "\n".join(lines)


def main() -> None:
    result, curve = calculate(ROOT)
    (ROOT / "data/uncertainty.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    with (ROOT / "data/km_curve.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["exposure_days", "at_risk", "disclosures", "censored", "survival_undisclosed"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(curve)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
