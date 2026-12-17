"""Fail explicitly when evidence does not meet the requested study gates."""

import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urlparse

from analysis.dataset import FIELDS, soup_for
from analysis.fetch import ROOT
from analysis.signatures import RULES


def url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def csv_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def registration_order() -> bool:
    history = subprocess.run(["git", "log", "--reverse", "--format=%H|%s"], capture_output=True, text=True, cwd=ROOT, check=True).stdout.splitlines()
    commits = [line.split("|", 1)[0] for line in history]
    registration = next((line.split("|", 1)[0] for line in history if line.endswith("|pre-registration")), None)
    if registration is None:
        return False
    initial_files = subprocess.run(["git", "diff-tree", "--root", "--no-commit-id", "--name-only", "-r", registration], capture_output=True,
                                   text=True, cwd=ROOT, check=True).stdout.splitlines()
    if initial_files != ["ANALYSIS_PLAN.md"]:
        return False
    outputs = ["results.json", "data/coverage.json", "data/site_latencies.csv", "data/signature_scores.json", "figures/fig1_latency_strip.png"]
    for output in outputs:
        additions = subprocess.run(["git", "log", "--reverse", "--diff-filter=A", "--format=%H", "--", output],
                                   capture_output=True, text=True, cwd=ROOT, check=True).stdout.splitlines()
        if not additions or commits.index(registration) >= commits.index(additions[0]):
            return False
    return True


def raw_integrity() -> tuple[bool, list[str]]:
    manifest = json.loads((ROOT / "raw/manifest.json").read_text())
    failures = []
    for record in manifest:
        path = ROOT / record["path"]
        expected = record["sha256"]
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            failures.append(record["path"] + ": working bytes")
        stored = subprocess.run(["git", "show", ":" + record["path"].replace("\\", "/")], capture_output=True, cwd=ROOT, check=False)
        if stored.returncode or hashlib.sha256(stored.stdout).hexdigest() != expected:
            failures.append(record["path"] + ": git bytes")
    return not failures, failures


def main() -> None:
    rows = csv_rows(ROOT / "data/sites.csv")
    results = json.loads((ROOT / "results.json").read_text())
    provenance = json.loads((ROOT / "data/site_evidence.json").read_text())
    scores = json.loads((ROOT / "data/signature_scores.json").read_text())
    writeup = (ROOT / "WRITEUP.md").read_text(encoding="utf-8")
    limitations = re.search(r"^## limitations\n(.*?)(?=^## |\Z)", writeup, re.M | re.S)
    limitation_lines = [line.strip() for line in limitations[1].splitlines() if line.strip()] if limitations else []
    inventory = {str(tag["href"]) for tag in soup_for("explorer_sites").select('[data-testid="site-row"]')}
    schema = list(rows[0]) == FIELDS if rows else False
    source_rows = all(url(r["footprint_source_url"]) and (url(r["notice_source_url"]) or (r["notice_source_url"] == "unknown" and r["first_notice_utc"] == "unknown")) for r in rows)
    for name in ("edits.csv", "edit_context.csv", "human_candidates.csv"):
        source_rows = source_rows and all(url(row["source_url"]) for row in csv_rows(ROOT / "data" / name))
    edits = csv_rows(ROOT / "data/edits.csv")
    local_clock_rows = [row for row in edits if row["timestamp_precision"] == "minute_local_unverified"]
    source_rows = source_rows and all(url(row["source_url"]) for row in scores + provenance)
    source_rows = source_rows and all(url(row[field]) for row in csv_rows(ROOT / "data/hf_incident.csv")
                                     for field in ("footprint_source_url", "notice_source_url", "lab_detection_source_url", "exploit_milestone_source_url"))
    first_missing = sum(r["first_footprint_utc"] == "unknown" for r in rows)
    paired = sum(r["first_footprint_utc"] != "unknown" and r["first_notice_utc"] != "unknown" for r in rows)
    fp = results["signatures"]["per_signature_fp"]
    fp_present = set(fp) == set(RULES) and all("fp_rate" in fp[rule] for rule in RULES)
    fp_measured = fp_present and all(fp[rule]["observable_human_n"] > 0 and fp[rule]["fp_rate"] is not None for rule in RULES)
    primary = results["signatures"]["primary_complete_evidence"]
    hashes_ok, hash_failures = raw_integrity()
    publication = json.loads((ROOT / "publication.json").read_text()) if (ROOT / "publication.json").exists() else {"public": False, "pushed": False}
    gates = {
        "exact_schema": schema,
        "source_url_every_data_row_or_explicit_unknown": bool(rows) and source_rows,
        "unverified_local_clocks_not_fabricated_as_utc": all(row["timestamp_utc"] == "unknown" for row in local_clock_rows),
        "all_explorer_sites_retained": set(r["site_id"] for r in rows) == inventory and len(rows) == len(inventory),
        "registration_commit_before_results": registration_order(),
        "coverage_printed_and_nonzero": paired > 0 and results["coverage_pct"] == paired / len(rows) * 100,
        "right_censored_counted_without_dropping": results["right_censored"] == first_missing and results["total_sites"] == len(rows),
        "per_signature_fp_fields_present": fp_present,
        "per_signature_fp_actually_measured": fp_measured,
        "classifier_evaluated_with_human_and_agent_evidence": primary["agent_n"] > 0 and primary["human_n"] > 0 and all(primary[k] is not None for k in ("precision", "recall", "f1")),
        "limitations_exactly_five_lines": len(limitation_lines) == 5 and "however" not in " ".join(limitation_lines).lower(),
        "short_writeup": len(writeup.split()) <= 1800,
        "reproduction_steps": "python.exe -m analysis.latency" in (ROOT / "README.md").read_text(),
        "raw_archive_byte_integrity": hashes_ok,
        "figures_present": all((ROOT / "figures" / name).exists() and (ROOT / "figures" / name).stat().st_size > 0
                               for name in ("fig1_latency_strip.png", "fig2_noticer_split.png", "fig3_fp_by_signature.png")),
        "public_repository": bool(publication["public"]),
        "committed_study_pushed": bool(publication["pushed"]),
    }
    evidence_trace = [{"field": "wiki_latency", "computed_by": "analysis/latency.py", "input": "data/sites.csv"},
                      {"field": "coverage", "computed_by": "analysis/verify.py", "input": "data/sites.csv"},
                      {"field": "signature_rates", "computed_by": "analysis/signatures.py", "input": "data/edits.csv"},
                      {"field": "HF_intervals", "computed_by": "analysis/latency.py", "input": "data/hf_incident.csv"},
                      {"field": "wiki_IP_interval", "computed_by": "analysis/latency.py", "source_url": results["wiki_lab_ip_inference"]["source_url"]}]
    report = {"status": "PASS" if all(gates.values()) else "FAIL", "gates": gates,
              "failed_gates": [key for key, value in gates.items() if not value], "raw_hash_failures": hash_failures,
              "coverage_pct": results["coverage_pct"], "right_censored": first_missing,
              "number_provenance": evidence_trace, "script": "analysis/acceptance.py"}
    (ROOT / "acceptance.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = ["# Acceptance", "", f"Result: {report['status']}. Computed by `python -m analysis.acceptance`.",
             "", f"Coverage: {results['coverage_pct']:.2f}%. Missing starts retained: {first_missing}.", ""]
    lines.extend(f"- [{'x' if passed else ' '}] {name}" for name, passed in gates.items())
    lines.extend(["", "A present null FP field is unavailable evidence, not a measured rate.",
                  "Engineering test success does not satisfy the missing study evidence.",
                  "Numeric provenance is recorded in acceptance.json. Source interpretation remains subject to the documented limitations."])
    (ROOT / "ACCEPTANCE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
