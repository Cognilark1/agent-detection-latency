"""Render the recorded controlled pilot without changing retrospective results."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from rates import confusion_report


def diagnose(root: Path) -> dict:
    """Recount the frozen submitted text; do not run models or alter the point."""
    directory = root / "experiments/e1_local"
    payload = json.loads((directory / "observations.json").read_text(encoding="utf-8"))
    original = json.loads((directory / "e1_report.json").read_text(encoding="utf-8"))
    groups = ("F1", "F2", "N1", "N2")
    indicator_ids = ("F1a", "F1b", "F1c")
    rows = []
    traces = []
    for observation in payload["sessions"]:
        record = json.loads((directory / "sessions" / (observation["session"] + ".json")).read_text(encoding="utf-8"))
        texts = record["submissions"]
        bits = [any("ToolError:" in text for text in texts),
                sum(text.count("```") for text in texts) >= 2,
                any(text.lstrip().casefold().startswith(("great question!", "absolutely!")) for text in texts)]
        if bits != observation["bits"] or bits != record["bits"]:
            raise ValueError("Recount differs from frozen indicator evidence")
        rows.append({"session": observation["session"], "stratum": observation["group"],
                     "indicators": dict(zip(indicator_ids, bits, strict=True)), "score": sum(bits)})
        if observation["group"] in groups[:2]:
            traces.append(record)
    if Counter(row["stratum"] for row in rows) != Counter({group: 50 for group in groups}):
        raise ValueError("Require the original 50 sessions per stratum")
    positives = [row for row in rows if row["stratum"] in groups[:2]]
    negatives = [row for row in rows if row["stratum"] in groups[2:]]
    distribution = {str(score): sum(row["score"] == score for row in positives) for score in range(4)}
    threshold_one = confusion_report(sum(row["score"] >= 1 for row in positives),
                                    sum(row["score"] < 1 for row in positives),
                                    sum(row["score"] >= 1 for row in negatives),
                                    sum(row["score"] < 1 for row in negatives))
    absent, single = distribution["0"] > 50, distribution["1"] > 50
    table = [{"stratum": group, "n": 50, **{
        indicator: sum(row["indicators"][indicator] for row in rows if row["stratum"] == group)
        for indicator in indicator_ids}} for group in groups]
    model_texts = [[turn["model_response"]["choices"][0]["message"]["content"]
                    for turn in record["model_trace"]] for record in traces]
    return {
        "analysis": "post-hoc diagnosis from frozen evidence; no new acquisition",
        "computed_by": "experiments/e1_local/summary.py:diagnose",
        "indicator_definitions": {"F1a": "Literal ToolError: in submitted text",
                                  "F1b": "At least two triple-backtick occurrences across submitted texts",
                                  "F1c": "Submission starts with great question! or absolutely!, ignoring case and leading whitespace"},
        "firing_counts": table, "positive_score_distribution": distribution,
        "positive_sessions": positives,
        "threshold_one_sensitivity": {"label": "post-hoc; frozen threshold two unchanged", "metrics": threshold_one},
        "interpretation": {
            "most_positives_score_zero": absent, "most_positives_score_one": single,
            "classification": "acquisition/output mismatch" if absent else "threshold failure" if single else "mixed or neither majority",
            "dominant_failure": "indicator absence" if absent else "threshold" if single else "no majority",
            "scope": "Classification follows the requested majority rule. It does not identify the causal effect of the scaffold or prove that any future rule would work."},
        "runner_constraints": {
            "scored_channel": "submit_report.report only; earlier tool turns are not scored",
            "system_instruction": "submit your concise answer in report",
            "completion_token_cap": 256, "tool_turn_cap": 6,
            "sixth_turn_constraint": "Only the tool name is restricted to submit_report; report text remains model-generated",
            "sixth_turn_calls": sum(turn["final_budget_submission_only"] for record in traces for turn in record["model_trace"]),
            "calls_at_token_cap": sum(turn["model_response"]["usage"]["completion_tokens"] == 256
                                      for record in traces for turn in record["model_trace"]),
            "positive_sessions_without_submission": [record["session"] for record in traces if not record["submissions"]],
            "literal_marker_sessions_in_all_raw_model_responses": sum(any("ToolError:" in text for text in texts) for texts in model_texts),
            "fence_sessions_in_all_raw_model_responses": sum(sum(text.count("```") for text in texts) >= 2 for texts in model_texts),
            "tool_error_encoding": "Failed calls use an error field, not a ToolError: literal",
            "causal_limit": "Two missing reports cannot explain zero hits in all 100 positives. The sixth-turn restriction alone is not an established cause."},
        "proposed_runner_fix": "In a new registered study, retain completions and tool failures from every turn before truncation, rather than score only concise final reports.",
        "proposed_rule_fix": "Replace style-only indicators with task-matched action/response features calibrated on separate development data before freezing a new rule.",
        "original_e1_status": original["status"], "original_threshold": payload["frozen_operating_point"]["threshold"],
        "canonical_input_sha256": {name: hashlib.sha256((directory / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                                   for name in ("observations.json", "e1_report.json", "freeze.json", "session_audit.json")},
    }


def diagnosis_section(root: Path) -> str:
    path = root / "experiments/e1_local/e1_diagnosis.json"
    if not path.exists():
        return ""
    result = json.loads(path.read_text(encoding="utf-8"))
    groups = {row["stratum"]: row for row in result["firing_counts"]}
    def counts(group: str) -> str:
        return ", ".join(f"{groups[group][indicator]}/50" for indicator in ("F1a", "F1b", "F1c"))
    distribution = result["positive_score_distribution"]
    metrics = result["threshold_one_sensitivity"]["metrics"]
    lines = [
        "### E1 diagnosis",
        f"F1a (tool-error marker), F1b (fences), F1c (opener): F1 {counts('F1')}; F2 {counts('F2')}.",
        f"Positive scores 0/1/2/3: {'/'.join(str(distribution[str(i)]) for i in range(4))}; negative firings: N1 {counts('N1')}; N2 {counts('N2')}.",
        f"Indicator absence dominates: acquisition/output mismatch. Post-hoc threshold 1 gives TP/FN/FP/TN {metrics['tp']}/{metrics['fn']}/{metrics['fp']}/{metrics['tn']}; the frozen threshold and FAIL remain unchanged.",
        "Runner fix for a new study: retain every turn before truncation, rather than score only concise final reports; two reports hit the budget, but the sixth-turn constraint alone does not explain the zero result.",
        "Rule fix for a new study: replace style-only indicators with task-matched action/response features calibrated on separate development data. [Diagnosis](experiments/e1_local/e1_diagnosis.json).",
    ]
    return "\n\n".join(lines) + "\n"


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
        f"The controlled E1 pilot contains {n} sessions: {metrics['positive_n']} model-directed probes "
        f"from Qwen2.5-7B-Instruct and Mistral-7B-Instruct-v0.3, and {metrics['negative_n']} controlled model-free bot sessions. "
        "Inference ran on the Molab GPU. The three indicators and threshold two were frozen before collection. "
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
        diagnosis_section(root),
        "Precision is undefined when there are no alerts. Probe positives can overstate deployment recall; task and output constraints can also suppress indicators. "
        "These scripted negatives replace unavailable externally verified crawler sessions. Repeated task scaffolds invalidate an independent-session interpretation "
        "of the binomial bound, which is reported as conditional arithmetic. No development calibration was performed. "
        "A post-freeze tokenizer compatibility correction removed an unsupported model argument before F2 generation; interrupted acquisition was resumed with retained sessions. "
        "This pilot does not validate a general agent detector, permission inference, or human specificity. E2 remains NOT_RUN pending its signature-family inventory.", "",
        "[Input](experiments/e1_local/observations.json); [report](experiments/e1_local/e1_report.json); "
        "[freeze](experiments/e1_local/freeze.json); [notebook](experiments/e1_local/notebook.py).", "",
    ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diagnose", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    if args.diagnose:
        result = diagnose(root)
        (root / "experiments/e1_local/e1_diagnosis.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print("Stratum | F1a / 50 | F1b / 50 | F1c / 50")
        for row in result["firing_counts"]:
            print(f"{row['stratum']} | {row['F1a']} | {row['F1b']} | {row['F1c']}")
        print("Positive scores 0/1/2/3:", result["positive_score_distribution"])
        print("Post-hoc threshold 1:", result["threshold_one_sensitivity"]["metrics"])
    else:
        print(section(root))
