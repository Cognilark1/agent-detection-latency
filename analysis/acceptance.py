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


def limitations_table_ok(writeup: str) -> bool:
    section = re.search(r"^## limitations\n(.*?)(?=^## |\Z)", writeup, re.M | re.S)
    table = [line.strip() for line in section[1].splitlines() if line.strip().startswith("|")] if section else []
    return bool(len(table) == 7 and table[0].split("|")[1].strip() == "Limitation"
                and "however" not in " ".join(table).lower())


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
    # Original output names remain evidence of registration order in git history.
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
    """Historical v2 gate retained for regression and audit."""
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


def corpus_v3_valid(rows: list[dict], name: str) -> bool:
    if len({r["edit_id"] for r in rows}) != len(rows):
        return False
    for row in rows:
        try:
            stamp = datetime.fromisoformat(row["timestamp_utc"].replace("Z", "+00:00"))
        except (KeyError, ValueError):
            return False
        cutoff = datetime(2026, 5, 11 if name == "A" else 1, tzinfo=timezone.utc)
        if stamp.tzinfo is None or stamp >= cutoff or row.get("set") != name:
            return False
        if row.get("engine") != ("MediaWiki" if name == "B2" else "ProWiki"):
            return False
        if not all(url(row.get(k, "unknown")) for k in ("source_url", "label_source_url", "history_source_url")):
            return False
        if row.get("label") != "human" or row.get("text") in (None, "", "unknown"):
            return False
        if name != "B2" and row.get("version") != "1.1":
            return False
        if hashlib.sha256(row["text"].encode("utf-8")).hexdigest() != row.get("rev1_text_hash"):
            return False
    return True


def corpus_provenance(sets: dict[str, list[dict]]) -> bool:
    from analysis.fp_corpus import first_body
    from analysis.fp_acquire import parse_archive
    records = {r["url"]: r for r in json.loads((ROOT / "raw/manifest.json").read_text(encoding="utf-8")) if r["success"]}
    for name, rows in sets.items():
        for row in rows:
            history = records.get(row["history_source_url"])
            label = records.get(row["label_source_url"])
            if history is None or label is None:
                return False
            if name == "B2":
                payload = json.loads((ROOT / history["path"]).read_text(encoding="utf-8"))
                revisions = [v for p in payload.get("query", {}).get("pages", {}).values() for v in p.get("revisions", [])]
                matched = [v for v in revisions if str(v["revid"]) == row["version"] and v.get("user") == row["username"] and v.get("timestamp") == row["timestamp_utc"] and v.get("slots", {}).get("main", {}).get("*") == row["text"]]
                users = json.loads((ROOT / label["path"]).read_text(encoding="utf-8")).get("query", {}).get("users", [])
                if not matched or not any(u.get("name") == row["username"] and u.get("userid") and "bot" not in u.get("groups", []) for u in users):
                    return False
            else:
                body = records.get(row["source_url"])
                if body is None or first_body(body) != row["text"]:
                    return False
                site = row["edit_id"].split(":", 1)[0]
                from urllib.parse import quote
                meta = parse_archive((ROOT / history["path"]).read_bytes(), site, quote(row["page_name"], encoding="latin1"), history["url"], history["path"])
                if not any(v["version"] == "1.1" and v["timestamp_utc"] == row["timestamp_utc"] and v["username"] == row["username"] for v in meta):
                    return False
    return True


def plan_v3_order() -> bool:
    log = subprocess.run(["git", "log", "--reverse", "--format=%H|%s"], capture_output=True, text=True, cwd=ROOT, check=True).stdout.splitlines()
    amendment = next((i for i, line in enumerate(log) if line.endswith("|plan v3")), None)
    acquisition = next((i for i, line in enumerate(log) if "|phase 29:" in line), None)
    return amendment is not None and acquisition is not None and amendment < acquisition


def main() -> None:
    from datetime import datetime, timezone
    from analysis.notice_burst import burst
    from analysis.signatures import rule_rates, rule_recall
    rows = csv_rows(ROOT / "data/sites.csv")
    results = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    scores = json.loads((ROOT / "data/signature_scores.json").read_text(encoding="utf-8"))
    provenance = json.loads((ROOT / "data/site_evidence.json").read_text(encoding="utf-8"))
    events = csv_rows(ROOT / "data/notice_events.csv")
    postures = csv_rows(ROOT / "data/disclosure_postures.csv")
    sets = {name: csv_rows(ROOT / f"data/fp_set_{name.lower()}.csv") for name in ("A", "B1", "B2")}
    writeup = (ROOT / "WRITEUP.md").read_text(encoding="utf-8")
    inventory = {str(tag["href"]) for tag in soup_for("explorer_sites").select('[data-testid="site-row"]')}
    source_rows = bool(rows) and all(url(r["footprint_source_url"]) and (url(r["notice_source_url"]) or
                       (r["notice_source_url"] == "unknown" and r["first_notice_utc"] == "unknown")) for r in rows)
    source_rows = source_rows and all(url(r["source_url"]) for r in events + postures + scores + provenance)
    for path in ("edits.csv", "edit_context.csv", "human_candidates.csv", "fp_archive_metadata.csv", "fp_set_a.csv", "fp_set_b1.csv", "fp_set_b2.csv", "fp_rates_a.csv", "fp_rates_b1.csv", "fp_rates_b2.csv", "signature_recall.csv"):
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
                          for name in ("A", "B1", "B2"))
    fp_honest = separate_tables and all(info["total_human_n"] == len(sets[name]) and
                           info["observable_human_n"] + info["unavailable_human_n"] == len(sets[name]) and
                           (info["population_fp_rate"] is None if info["unavailable_human_n"] or not len(sets[name]) else info["population_fp_rate"] == info["false_positives"] / len(sets[name]))
                           for name in sets for info in signatures["negative_sets"][name]["per_signature_fp"].values())
    primary = signatures["primary_complete_evidence"]
    positives = [r for r in scores if r["set"] == "positive"]
    complete_positives = [r for r in positives if all(v is not None for v in r["rules"].values())]
    recalls_honest = signatures.get("per_signature_recall") == rule_recall(positives) and signatures.get("per_signature_recall_complete_evidence") == rule_recall(complete_positives)
    b1 = signatures.get("b1_provenance", {})
    b1_honest = b1.get("revision_source_urls") == sorted({r["source_url"] for r in sets["B1"]}) and b1.get("identity_source_urls") == sorted({r["label_source_url"] for r in sets["B1"]}) and b1.get("shared_authors_with_a") == sorted({r["username"] for r in sets["A"]} & {r["username"] for r in sets["B1"]}) and b1.get("shared_identity_sources_with_a") == sorted({r["label_source_url"] for r in sets["A"]} & {r["label_source_url"] for r in sets["B1"]})
    hashes_ok, hash_failures = raw_integrity()
    publication = json.loads((ROOT / "publication.json").read_text(encoding="utf-8"))
    honeypot = json.loads((ROOT / "honeypot/attempt.json").read_text(encoding="utf-8"))
    verified = publication.get("verified_commit", "unknown")
    published_commit = subprocess.run(["git", "cat-file", "-e", verified + "^{commit}"], capture_output=True, cwd=ROOT, check=False).returncode == 0
    from analysis.notice_burst import PRIMARY_SITES
    generated_burst = burst([r for r in events if r["precision"] != "approximate_anchor" and r["site_id"] in PRIMARY_SITES], len(PRIMARY_SITES))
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
        "plan_v3_before_corpus_method": plan_v3_order(),
        "coverage_printed_and_nonzero": paired > 0 and results["coverage_pct"] == paired / len(rows) * 100,
        "right_censored_counted_without_dropping": first_missing == results["right_censored"] and len(rows) == results["total_sites"],
        "v3_set_a_minimum_and_precision_label": corpus_v3_valid(sets["A"], "A") and (len(sets["A"]) >= 50 or len(sets["A"]) >= 20 and primary["precision"] == "insufficient n"),
        "v3_b1_b2_minimum_without_statistical_pooling": len(sets["B1"]) + len(sets["B2"]) >= 20 and all(corpus_v3_valid(sets[n], n) for n in ("B1", "B2")),
        "corpus_body_history_and_account_provenance": corpus_provenance(sets),
        "separate_a_b1_b2_fp_tables": separate_tables,
        "per_signature_missing_evidence_not_counted_negative": fp_honest,
        "per_signature_recall_with_separate_positive_denominators": recalls_honest,
        "b1_revision_venue_and_shared_identity_evidence_reported": b1_honest and "not independent" in writeup,
        "coordination_scope_and_unmeasured_relay_specificity": signatures.get("signature_scope") == "candidate coordination signatures; not a general agent detector" and signatures.get("relay_specificity") == "unmeasured: no independent relay/non-relay labels" and "This has not been measured here" in writeup,
        "classifier_evaluation_scope_positive_plus_a": signatures["evaluation_scope"] == "positive + A only; never pool B1/B2",
        "five_scored_rules_without_s4_or_asn": RULES == ["S1", "S2", "S3", "S6", "S7"] and signatures["scored_rules"] == RULES and all(set(r["rules"]) == set(RULES) for r in scores),
        "s4_marked_unmeasured_in_fp_corpus": signatures["s4_status"] == "unmeasured_in_fp_corpus" and signatures["s4_scored"] is False and all(r["descriptive_s4"] == "unmeasured_in_fp_corpus" for r in scores if r["set"] != "positive"),
        "s5_marked_unmeasured": asn.get("status") == "unmeasured" and asn.get("scored") is False and url(asn.get("source_url", "unknown")),
        "operator_deletion_schema_present": bool(rows) and "operator_deletion_start" in rows[0],
        "operator_metrics_distinct_and_inventory_denominator": isinstance(results.get("awareness_to_disclosure_days"), dict) and "count" in results["operator_attribution"] and results["operator_attribution"]["denominator"] == len(rows),
        "direct_eight_site_burst_and_denominators": bool(events) and all(results["notice_burst"]["primary_eight_site_direct_notices"][k] == v for k, v in generated_burst.items()) and generated_burst["known_sites"] > 0 and generated_burst["modal_24h_share_known"] is not None,
        "exposure_named_and_awareness_schema_present": results.get("measure") == "exposure_days" and "awareness_to_disclosure_days" in rows[0],
        "three_sourced_postures_with_explicit_unknowns": len(postures) == 3 and {r["posture"] for r in postures} == {"victim_disclosed", "self_audited", "volunteer_archaeology"} and all(r["first_footprint_utc"] and r["exposure_days"] for r in postures),
        "limitations_exactly_five_table_rows": limitations_table_ok(writeup),
        "short_writeup": len(writeup.split()) <= 1800,
        "m3_brief_300_words_with_program_source": len(brief.split()) == 300 and "https://m3fellowship.com/" in brief,
        "rival_explanations_present": all(term in writeup for term in ("Victim investigation capacity", "Journalist interest", "Incident severity", "consistent with")),
        "source_strength_labeled_inline": bool(results.get("source_strength")) and all(item["label"] == "single-source" and item["source_urls"] for item in results["source_strength"]) and "single-source" in writeup,
        "reproduction_steps": "python.exe -m analysis.run" in (ROOT / "README.md").read_text(encoding="utf-8"),
        "raw_archive_byte_integrity": hashes_ok,
        "independent_arithmetic_and_source_audit": bool(deep.get("consistency_checks")) and all(deep["consistency_checks"].values()),
        "figures_present": all((ROOT / "figures" / name).exists() and (ROOT / "figures" / name).stat().st_size > 0 for name in ("fig1_exposure_strip.png", "fig2_noticer_split.png", "fig3_fp_by_signature.png")),
        "public_repository": publication.get("public") is True and publication.get("pushed") is True and published_commit and verified == publication.get("remote_commit"),
        "honeypot_attempt_auditable": honeypot.get("status") in ("deployed", "attempted") and bool(honeypot.get("attempt_id")) and url(honeypot.get("source_url", "unknown")),
        "deployed_honeypot_observed_for_90_minutes": honeypot.get("status") != "deployed" or (honeypot.get("verified_external") is True and honeypot.get("observation_complete") is True and honeypot.get("observation_seconds", 0) >= 5400),
    }
    stamp = datetime.now(timezone.utc).isoformat()
    report = {"status": "PASS" if all(gates.values()) else "FAIL", "version": 3, "recorded_utc": stamp,
              "gates": gates, "failed_gates": [key for key, passed in gates.items() if not passed],
              "raw_hash_failures": hash_failures, "coverage_pct": results["coverage_pct"], "right_censored": first_missing,
              "fp_set_sizes": {name: len(sets[name]) for name in ("A", "B1", "B2")}, "script": "analysis/acceptance.py",
              "gate_scope": "Registered v3 corpus and reporting requirements; not a certificate of manual-human ground truth or general detector validity.",
              "detector_validation": "unvalidated: selected authors, weak B2 labels and incomplete chronology",
              "coordination_validation": "unvalidated: no independent relay/non-relay labels; per-rule recall measures source-label recovery",
              "number_provenance": [{"field": key, "computed_by": script, "input": source} for key, script, source in (
                  ("exposure", "analysis/exposure.py", "data/sites.csv"), ("FP", "analysis/signatures.py", "data/fp_set_a.csv and data/fp_set_b1.csv and data/fp_set_b2.csv"),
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
