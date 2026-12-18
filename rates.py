"""Analytical prevalence reweighting. No incident or experiment data are read."""

import argparse
import json
import math
from fractions import Fraction
from pathlib import Path


def probability(value: float) -> None:
    if isinstance(value, bool) or not math.isfinite(value) or not 0 <= value <= 1:
        raise ValueError("Probability must be finite and between zero and one")


def count(value: int) -> None:
    if type(value) is not int or value < 0:
        raise ValueError("Counts must be nonnegative integers")


def precision(prevalence: float, recall: float, fpr: float) -> float | None:
    for value in (prevalence, recall, fpr):
        probability(value)
    numerator = prevalence * recall
    denominator = numerator + (1 - prevalence) * fpr
    return numerator / denominator if denominator else None


def binomial_cdf(k: int, n: int, p: float) -> float:
    if p == 0 or k >= n:
        return 1.0
    if p == 1:
        return 0.0
    terms = [math.lgamma(n + 1) - math.lgamma(j + 1) - math.lgamma(n - j + 1)
             + j * math.log(p) + (n - j) * math.log1p(-p) for j in range(k + 1)]
    largest = max(terms)
    return min(1.0, math.exp(largest) * math.fsum(math.exp(t - largest) for t in terms))


def fpr_upper_95(fp: int, negative_n: int) -> float | None:
    """Rule of three for zero hits; exact one-sided binomial bound otherwise."""
    count(fp)
    count(negative_n)
    if fp > negative_n:
        raise ValueError("FP count exceeds the negative denominator")
    if negative_n == 0:
        return None
    if fp == 0:
        return min(1.0, 3 / negative_n)
    if fp == negative_n:
        return 1.0
    low, high = fp / negative_n, 1.0
    for _ in range(80):
        mid = (low + high) / 2
        if binomial_cdf(fp, negative_n, mid) > 0.05:
            low = mid
        else:
            high = mid
    return high


def confusion_report(tp: int, fn: int, fp: int, tn: int, prevalence: float = 0.001) -> dict:
    for value in (tp, fn, fp, tn):
        count(value)
    probability(prevalence)
    positive_n, negative_n = tp + fn, fp + tn
    test_prevalence = positive_n / (positive_n + negative_n) if positive_n + negative_n else None
    recall = tp / positive_n if positive_n else None
    fpr = fp / negative_n if negative_n else None
    upper = fpr_upper_95(fp, negative_n)
    reweighted = precision(prevalence, recall, fpr) if recall is not None and fpr is not None else None
    conservative = precision(prevalence, recall, upper) if recall is not None and upper is not None else None
    return {"tp": tp, "fn": fn, "fp": fp, "tn": tn, "positive_n": positive_n, "negative_n": negative_n,
            "test_prevalence": test_prevalence, "test_precision": tp / (tp + fp) if tp + fp else None,
            "recall": recall, "fpr_point": fpr, "deployment_prevalence": prevalence,
            "reweighted_precision_point": reweighted, "fpr_upper_95": upper,
            "fpr_upper_method": "approximate rule of three" if fp == 0 and negative_n else "exact one-sided Clopper-Pearson" if negative_n else "unavailable",
            "reweighted_precision_at_fpr_upper": conservative,
            "uncertainty_scope": "FPR-only sensitivity at point recall; not a joint precision confidence interval",
            "reweight_scope": "analytical transport under unchanged class-conditional rates; not sampled deployment precision"}


def illustration() -> dict:
    recall, fpr, target, prevalence = 0.5, 0.01, 0.8, 0.001
    scenarios = [{"scenario": name, "assumed_prevalence": p, "precision": precision(p, recall, fpr)}
                 for name, p in (("balanced evaluation", 0.5), ("quiet personal wiki", 0.0001),
                                 ("mid-size registry", 0.001), ("package index", 0.01))]
    upper = fpr_upper_95(0, 100)
    p, r, q = (Fraction(str(v)) for v in (prevalence, recall, target))
    exact_max_fpr = p * r * (1 - q) / (q * (1 - p))
    max_fpr = float(exact_max_fpr)
    return {"computed_by": "rates.py", "status": "illustrative assumptions; no experiment conducted",
            "assumed_recall": recall, "assumed_fpr": fpr, "scenarios": scenarios,
            "prevalence_for_precision_80": target * fpr / (recall * (1 - target) + target * fpr),
            "zero_fp_sensitivity": {"status": "hypothetical; not an observed negative sample",
                                    "negative_n": 100, "fp": 0, "fpr_upper_95": upper,
                                    "fixed_recall": recall,
                                    "precision_at_upper": precision(prevalence, recall, upper) if upper is not None else None,
                                    "note": "Distinct from the assumed 1% FPR scenario; these are not one confidence interval"},
            "sample_size": {"labelled_pilot_n": 200, "agent_n": 100, "other_automation_n": 100,
                            "test_prevalence": 0.5, "analytical_deployment_prevalence": prevalence,
                            "target_precision": target, "fixed_recall": recall, "required_fpr_max": max_fpr,
                            "zero_fp_rule_of_three_min_negatives": math.ceil(3 / exact_max_fpr),
                            "scope": "Conditional precision justification, not a power calculation or guaranteed achievable FPR"}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = json.dumps(illustration(), indent=2, allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    print(report, end="")


if __name__ == "__main__":
    main()
