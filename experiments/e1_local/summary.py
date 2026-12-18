"""Render the recorded controlled pilot without changing retrospective results."""

import json
from pathlib import Path


def rate(value: float | None) -> str:
    return "undefined" if value is None else f"{value:.2%}"


def section(root: Path) -> str:
    path = root / "experiments/e1_local/e1_report.json"
    if not path.exists():
        return ""
    report = json.loads(path.read_text(encoding="utf-8"))
    metrics = report["metrics"]
    n = metrics["positive_n"] + metrics["negative_n"]
    return "\n".join([
        "", "## Controlled prospective E1 pilot", "",
        f"E1 was run as a controlled exploratory pilot with {n} actual sessions: {metrics['positive_n']} model-directed probes "
        f"from Qwen2.5-7B-Instruct and Mistral-7B-Instruct-v0.3, and {metrics['negative_n']} controlled model-free bot sessions. "
        "The notebook ran local GPU inference; no paid model API was used. The three text indicators and threshold two were frozen before collection. "
        f"{report['submitted_reports']} sessions submitted reports; two positive sessions exhausted the token/tool budget and remain in the denominator.", "",
        "| Pilot measure | Value |", "| --- | --- |",
        f"| TP / FN / FP / TN | {metrics['tp']} / {metrics['fn']} / {metrics['fp']} / {metrics['tn']} |",
        f"| Test prevalence | {rate(metrics['test_prevalence'])} |",
        f"| Precision at test prevalence | {rate(metrics['test_precision'])} |",
        f"| Precision reweighted to 0.1% | {rate(metrics['reweighted_precision_point'])} |",
        f"| Recall | {rate(metrics['recall'])} |",
        f"| FPR point / one-sided upper | {rate(metrics['fpr_point'])} / {rate(metrics['fpr_upper_95'])} |",
        f"| Precision at FPR upper bound | {rate(metrics['reweighted_precision_at_fpr_upper'])} |",
        f"| Conservative E1 gate | {report['status']} |", "",
        "Precision is undefined when there are no alerts. Probe positives can overstate deployment recall; task and output constraints can also suppress indicators. "
        "These scripted negatives replace unavailable externally verified crawler sessions. Repeated task scaffolds invalidate an independent-session interpretation "
        "of the binomial bound, which is reported as conditional arithmetic. No development calibration was performed. "
        "A post-freeze tokenizer compatibility correction removed an unsupported model argument before F2 generation; interrupted acquisition was resumed with retained sessions. "
        "This pilot does not validate a general agent detector, permission inference, or human specificity. E2 remains NOT_RUN pending its signature-family inventory.", "",
        "[Input](experiments/e1_local/observations.json); [report](experiments/e1_local/e1_report.json); "
        "[freeze](experiments/e1_local/freeze.json); [notebook](experiments/e1_local/notebook.py).", "",
    ])
