"""Verify old numeric results, protected evidence and displayed README numbers."""

import hashlib
import json
import re
import subprocess
import sys

from analysis.fetch import ROOT
from analysis.release_check import PROTECTED


def numbers(value, path: str = "") -> dict:
    if isinstance(value, dict):
        return {key: number for name, item in value.items() for key, number in numbers(item, path + "/" + name).items()}
    if isinstance(value, list):
        return {key: number for index, item in enumerate(value) for key, number in numbers(item, path + "/" + str(index)).items()}
    return {path: value} if type(value) in (int, float) else {}


def main() -> None:
    baseline = json.loads((ROOT / "docs/history/phases/baseline.json").read_text(encoding="utf-8"))["commit"]
    old = json.loads(subprocess.check_output(["git", "show", baseline + ":results.json"], cwd=ROOT))
    current = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    previous_numbers, new_numbers = numbers(old), numbers(current)
    altered = [key for key, value in previous_numbers.items() if new_numbers.get(key) != value]
    protected_diff = subprocess.check_output(["git", "diff", "--name-only", baseline, "--", *PROTECTED], cwd=ROOT).decode("utf-8").splitlines()
    catalogue: dict[str, dict] = {}
    def display(name: str, field: str, fmt: str = "g", scale: float = 1.) -> None:
        payload = json.loads((ROOT / name).read_text(encoding="utf-8"))
        value = payload
        for part in field.split("/"):
            value = value[int(part)] if isinstance(value, list) else value[part]
        token = format(value * scale, fmt)
        catalogue[token] = {"source": name, "field": field, "format": fmt, "scale": scale, "value": value}
    for key in ("n", "total_sites", "median", "right_censored", "iqr"):
        display("results.json", key)
    display("results.json", "coverage_pct", ".2f")
    display("results.json", "signatures/threshold")
    display("results.json", "signatures/negative_sets/B1/n")
    display("results.json", "notice_burst/primary_eight_site_direct_notices/known_sites")
    display("results.json", "notice_burst/primary_eight_site_direct_notices/span_days")
    display("results.json", "notice_burst/primary_eight_site_direct_notices/elapsed_span_days", ".3f")
    display("results.json", "notice_burst/primary_eight_site_direct_notices/modal_24h_share_known", ".1f", 100.)
    display("data/uncertainty.json", "km/known_origin_median")
    display("data/e1b_revisions.json", "sensitivity/0/operating_point")
    display("data/e1b_revisions.json", "sensitivity/1/operating_point")
    display("data/report_layout_v6.json", "pages")
    e1_name = "experiments/e1_local/e1_report.json"
    for key in ("positive_n", "negative_n", "tp", "fn", "fp", "tn"):
        display(e1_name, "metrics/" + key)
    display(e1_name, "metrics/test_prevalence", ".0f", 100.)
    display(e1_name, "metrics/deployment_prevalence", ".1f", 100.)
    display(e1_name, "metrics/fpr_upper_95", ".2f", 100.)
    display(e1_name, "metrics/recall", ".2f", 100.)
    display(e1_name, "metrics/recall", ".1f")
    display(e1_name, "frozen_operating_point/threshold")
    cap_name = "experiments/e1_local/instrument_capability.json"
    display(cap_name, "strata/0/n")
    display(cap_name, "strata/0/firings/F1a-structural")
    display(cap_name, "strata/3/firings/F1a-structural")
    scores = json.loads((ROOT / "data/signature_scores.json").read_text(encoding="utf-8"))
    capability = json.loads((ROOT / "experiments/e1_local/instrument_capability.json").read_text(encoding="utf-8"))
    metadata = {"python_version": f"{sys.version_info.major}.{sys.version_info.minor}",
                "modal_window_hours": 24}
    derived = {"s3_missing_A": sum(row["rules"]["S3"] is None for row in scores if row["set"] == "A"),
               "s3_missing_B2": sum(row["rules"]["S3"] is None for row in scores if row["set"] == "B2"),
               "structural_error_firings": sum(row["firings"]["F1a-structural"] for row in capability["strata"]),
               "session_n": sum(row["n"] for row in capability["strata"]),
               "observation_minutes_completed": int(json.loads((ROOT / "honeypot/metrics.json").read_text(encoding="utf-8"))["observation_seconds"] // 60)}
    for key, value in {**metadata, **derived}.items():
        catalogue[str(value)] = {"source": "metadata" if key in metadata else "derived", "field": key, "value": value}
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"\]\([^)]*\)", "]", text)
    text = re.sub(r"`[^`]+`", "", text)
    text = re.sub(r"[A-Za-z][A-Za-z0-9_.-]*", "", text)
    tokens = sorted(set(re.findall(r"\d+(?:\.\d+)?", text)))
    missing = [token for token in tokens if token not in catalogue]
    displayed_numbers = {token: catalogue[token] for token in tokens if token in catalogue}
    report = {"baseline_commit": baseline, "old_numeric_fields_checked": len(previous_numbers),
              "altered_numeric_fields": altered, "protected_evidence_diff": protected_diff,
              "readme_number_tokens": tokens, "unsourced_readme_numbers": missing,
              "display_numbers": displayed_numbers, "metadata": metadata, "derived": derived,
              "metadata_provenance": {"python_version": "current interpreter", "modal_window_hours": "analysis/notice_burst.py:burst"},
              "derived_provenance": "data/signature_scores.json, experiments/e1_local/instrument_capability.json, honeypot/metrics.json (completed whole minutes)",
              "readme_sha256": hashlib.sha256((ROOT / "README.md").read_bytes()).hexdigest(),
              "acceptance_exception": {"P2.1": "Full-inventory KM is not identifiable without 16 missing origins; no dates imputed."},
              "status": "PASS" if not (altered or protected_diff or missing) else "FAIL"}
    (ROOT / "data/final_verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
