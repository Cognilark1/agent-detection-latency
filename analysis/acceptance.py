"""Fail explicitly when evidence does not meet the requested study gates."""

import csv
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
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
    manifest = json.loads((ROOT / "raw/manifest.json").read_text(encoding="utf-8"))
    failures = []
    queries = []
    for record in manifest:
        path = ROOT / record["path"]
        expected = record["sha256"]
        if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            failures.append(record["path"] + ": working bytes")
        queries.append(":" + record["path"].replace("\\", "/"))
    # One git process, rather than one process for every archived source.
    stored = subprocess.run(["git", "cat-file", "--batch"], input=("\n".join(queries) + "\n").encode(),
                            capture_output=True, cwd=ROOT, check=False)
    cursor = 0
    for record in manifest:
        end = stored.stdout.find(b"\n", cursor)
        header = stored.stdout[cursor:end].split()
        cursor = end + 1
        if len(header) != 3 or header[1] != b"blob":
            failures.append(record["path"] + ": git bytes missing")
            continue
        size = int(header[2])
        body = stored.stdout[cursor:cursor + size]
        cursor += size + 1
        if hashlib.sha256(body).hexdigest() != record["sha256"]:
            failures.append(record["path"] + ": git bytes")
    return not failures, failures


def plan_v2_order() -> bool:
    log = subprocess.run(["git", "log", "--reverse", "--format=%H|%s"], capture_output=True, text=True, cwd=ROOT, check=True).stdout.splitlines()
    amendment = next((i for i, line in enumerate(log) if line.endswith("|plan v2")), None)
    acquisition = next((i for i, line in enumerate(log) if "|phase 10:" in line), None)
    return amendment is not None and acquisition is not None and amendment < acquisition


def human_set_valid(rows: list[dict], name: str) -> bool:
    def eligible_time(row: dict) -> bool:
        try:
            stamp = datetime.fromisoformat(row["timestamp_utc"].replace("Z", "+00:00"))
        except (KeyError, ValueError):
            return False
        if stamp.tzinfo is None:
            return False
        stamp = stamp.astimezone(timezone.utc)
        return name != "A" or datetime(2025, 1, 1, tzinfo=timezone.utc) <= stamp < datetime(2026, 5, 1, tzinfo=timezone.utc)

    return len(rows) >= 50 and len({r["edit_id"] for r in rows}) == len(rows) and all(
        r["label"] == "human" and r["text"] != "unknown" and url(r["source_url"]) and url(r["label_source_url"])
        and eligible_time(r) and (name != "A" or r["site_id"] == "dse") for r in rows)


def main() -> None:
    from datetime import datetime, timezone
    from analysis.notice_burst import burst
    from analysis.signatures import rule_rates
    rows = csv_rows(ROOT / "data/sites.csv")
    results = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    scores = json.loads((ROOT / "data/signature_scores.json").read_text(encoding="utf-8"))
    provenance = json.loads((ROOT / "data/site_evidence.json").read_text(encoding="utf-8"))
    events = csv_rows(ROOT / "data/notice_events.csv")
    postures = csv_rows(ROOT / "data/disclosure_postures.csv")
    sets = {name: csv_rows(ROOT / f"data/fp_set_{name.lower()}.csv") for name in ("A", "B")}
    writeup = (ROOT / "WRITEUP.md").read_text(encoding="utf-8")
    limitations = re.search(r"^## limitations\n(.*?)(?=^## |\Z)", writeup, re.M | re.S)
    table = [line.strip() for line in limitations[1].splitlines() if line.strip().startswith("|")] if limitations else []
    inventory = {str(tag["href"]) for tag in soup_for("explorer_sites").select('[data-testid="site-row"]')}
    source_rows = bool(rows) and all(url(r["footprint_source_url"]) and (url(r["notice_source_url"]) or
                       (r["notice_source_url"] == "unknown" and r["first_notice_utc"] == "unknown")) for r in rows)
    source_rows = source_rows and all(url(r["source_url"]) for r in events + postures + scores + provenance)
    for path in ("edits.csv", "edit_context.csv", "human_candidates.csv", "fp_archive_metadata.csv", "fp_set_a.csv", "fp_set_b.csv", "fp_rates_a.csv", "fp_rates_b.csv"):
        source_rows = source_rows and all(url(r["source_url"]) for r in csv_rows(ROOT / "data" / path))
    source_rows = source_rows and all(url(r[field]) for r in csv_rows(ROOT / "data/hf_incident.csv") for field in
                                     ("footprint_source_url", "notice_source_url", "lab_detection_source_url", "exploit_milestone_source_url"))
    edits = csv_rows(ROOT / "data/edits.csv")
    first_missing = sum(r["first_footprint_utc"] == "unknown" for r in rows)
    paired = sum(r["first_footprint_utc"] != "unknown" and r["first_notice_utc"] != "unknown" for r in rows)
    signatures = results["signatures"]
    separate_tables = all(set(signatures["negative_sets"][name]["per_signature_fp"]) == set(RULES) and
                          signatures["negative_sets"][name]["n"] == len(sets[name]) and
                          signatures["negative_sets"][name]["per_signature_fp"] == rule_rates([r for r in scores if r["set"] == name])
                          for name in ("A", "B"))
    fp_measured = separate_tables and all(info["observable_human_n"] > 0 and info["fp_rate"] is not None
                           for name in ("A", "B") for info in signatures["negative_sets"][name]["per_signature_fp"].values())
    primary = signatures["primary_complete_evidence"]
    hashes_ok, hash_failures = raw_integrity()
    publication = json.loads((ROOT / "publication.json").read_text(encoding="utf-8"))
    honeypot = json.loads((ROOT / "honeypot/attempt.json").read_text(encoding="utf-8"))
    verified = publication.get("verified_commit", "unknown")
    published_commit = subprocess.run(["git", "cat-file", "-e", verified + "^{commit}"], capture_output=True, cwd=ROOT, check=False).returncode == 0
    generated_burst = burst(events, len(rows))
    asn = results.get("asn_unmeasured_per_edit", {})
    brief = (ROOT / "M3_BRIEF.md").read_text(encoding="utf-8")
    audit_path = ROOT / "data/deep_audit.json"
    deep = json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else {}
    gates = {
        "exact_schema": bool(rows) and list(rows[0]) == FIELDS,
        "source_url_every_data_row_or_explicit_unknown": source_rows,
        "unverified_local_clocks_not_fabricated_as_utc": all(r["timestamp_utc"] == "unknown" for r in edits if r["timestamp_precision"] == "minute_local_unverified"),
        "all_explorer_sites_retained": {r["site_id"] for r in rows} == inventory and len(rows) == len(inventory),
        "registration_commit_before_results": registration_order(), "plan_v2_before_new_measurements": plan_v2_order(),
        "coverage_printed_and_nonzero": paired > 0 and results["coverage_pct"] == paired / len(rows) * 100,
        "right_censored_counted_without_dropping": first_missing == results["right_censored"] and len(rows) == results["total_sites"],
        "set_a_at_least_50_sourced_human_revisions": human_set_valid(sets["A"], "A"),
        "set_b_at_least_50_sourced_human_revisions": human_set_valid(sets["B"], "B"),
        "separate_a_b_fp_tables": separate_tables,
        "per_signature_fp_actually_measured": fp_measured,
        "classifier_evaluated_on_positive_plus_a_only": signatures["evaluation_scope"] == "positive + A only; never pool B" and primary["agent_n"] > 0 and primary["human_n"] > 0 and all(primary[k] is not None for k in ("precision", "recall", "f1")),
        "six_scored_rules_without_asn": RULES == ["S1", "S2", "S3", "S4", "S6", "S7"] and signatures["scored_rules"] == RULES and all(set(r["rules"]) == set(RULES) for r in scores),
        "s5_marked_unmeasured": asn.get("status") == "unmeasured" and asn.get("scored") is False and url(asn.get("source_url", "unknown")),
        "operator_deletion_schema_present": bool(rows) and "operator_deletion_start" in rows[0],
        "operator_metrics_distinct": isinstance(results.get("operator_attribution"), dict) and isinstance(results.get("operator_awareness_days"), dict) and "count" in results["operator_attribution"] and "observations" in results["operator_awareness_days"],
        "notice_events_and_burst_computed": bool(events) and results["notice_burst"]["first_notices"] == generated_burst and generated_burst["span_days"] is not None and generated_burst["modal_24h_share_known"] is not None,
        "three_sourced_postures_with_explicit_unknowns": len(postures) == 3 and {r["posture"] for r in postures} == {"victim_disclosed", "self_audited", "volunteer_archaeology"} and all(r["first_footprint_utc"] and r["latency_days"] for r in postures),
        "limitations_exactly_five_table_rows": len(table) == 7 and table[0].startswith("| Limitation |") and "however" not in " ".join(table).lower(),
        "short_writeup": len(writeup.split()) <= 1800,
        "m3_brief_300_words_with_program_source": len(brief.split()) == 300 and "https://m3fellowship.com/" in brief,
        "reproduction_steps": "python.exe -m analysis.run" in (ROOT / "README.md").read_text(encoding="utf-8"),
        "raw_archive_byte_integrity": hashes_ok,
        "independent_arithmetic_and_source_audit": bool(deep.get("consistency_checks")) and all(deep["consistency_checks"].values()),
        "figures_present": all((ROOT / "figures" / name).exists() and (ROOT / "figures" / name).stat().st_size > 0 for name in ("fig1_latency_strip.png", "fig2_noticer_split.png", "fig3_fp_by_signature.png")),
        "public_repository": publication.get("public") is True and publication.get("pushed") is True and published_commit and verified == publication.get("remote_commit"),
        "honeypot_attempt_auditable": honeypot.get("status") in ("deployed", "attempted") and bool(honeypot.get("attempt_id")) and url(honeypot.get("source_url", "unknown")),
        "deployed_honeypot_observed_for_90_minutes": honeypot.get("status") != "deployed" or (honeypot.get("verified_external") is True and honeypot.get("observation_complete") is True and honeypot.get("observation_seconds", 0) >= 5400),
    }
    stamp = datetime.now(timezone.utc).isoformat()
    report = {"status": "PASS" if all(gates.values()) else "FAIL", "version": 2, "recorded_utc": stamp,
              "gates": gates, "failed_gates": [key for key, passed in gates.items() if not passed],
              "raw_hash_failures": hash_failures, "coverage_pct": results["coverage_pct"], "right_censored": first_missing,
              "fp_set_sizes": {name: len(sets[name]) for name in ("A", "B")}, "script": "analysis/acceptance.py",
              "number_provenance": [{"field": key, "computed_by": script, "input": source} for key, script, source in (
                  ("latency", "analysis/latency.py", "data/sites.csv"), ("FP", "analysis/signatures.py", "data/fp_set_a.csv and data/fp_set_b.csv"),
                  ("operator", "analysis/operator_metrics.py", "data/sites.csv"), ("burst", "analysis/notice_burst.py", "data/notice_events.csv"),
                  ("postures", "analysis/postures.py", "data/disclosure_postures.csv"), ("honeypot", "honeypot/metrics_v2.py", "honeypot/log.jsonl"))]}
    archive = ROOT / "history/runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    archive.mkdir(parents=True, exist_ok=True)
    text = json.dumps(report, indent=2) + "\n"
    (archive / "acceptance.json").write_text(text, encoding="utf-8")
    (archive / "results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    if audit_path.exists():
        (archive / "deep_audit.json").write_text(audit_path.read_text(encoding="utf-8"), encoding="utf-8")
        (archive / "DEEP_AUDIT.md").write_text((ROOT / "DEEP_AUDIT.md").read_text(encoding="utf-8"), encoding="utf-8")
    with (ROOT / "history/acceptance.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"recorded_utc": stamp, "status": report["status"], "snapshot": str(archive.relative_to(ROOT)).replace("\\", "/"), "failed_gates": report["failed_gates"]}) + "\n")
    (ROOT / "acceptance.json").write_text(text, encoding="utf-8")
    lines = ["# Acceptance", "", f"Result: {report['status']}. Computed by `python -m analysis.acceptance`.", "",
             f"Coverage: {results['coverage_pct']:.2f}%. Missing starts retained: {first_missing}.", ""]
    lines += [f"- [{'x' if passed else ' '}] {name}" for name, passed in gates.items()]
    lines += ["", "Missing FP evidence is unknown. Engineering checks cannot substitute for research evidence.",
              "Previous FAIL outputs are retained in history/phase8 and history/acceptance.jsonl.", "Numeric provenance: acceptance.json."]
    (ROOT / "ACCEPTANCE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("status", "failed_gates", "coverage_pct", "right_censored", "fp_set_sizes", "raw_hash_failures")}, indent=2))
    raise SystemExit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
