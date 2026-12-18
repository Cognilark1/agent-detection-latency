"""Independent arithmetic and source checks. No measurement helpers are called."""

import csv
import gzip
import hashlib
import json
import re
import statistics
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "f35e87b4d5979539a2de3e936bfe3f9d04886a78"
REPO = "https://github.com/Cognilark1/agent-detection-latency"
EXPLORER = "https://collusion.wiki/explorer/sites/"
EXPORT = "https://collusion.wiki/explorer/download/revisions.jsonl.gz"


class InventoryParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows: list[dict] = []
        self.row: dict | None = None
        self.depth = 0
        self.fields: list[tuple[int, str]] = []

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if self.row is None:
            if tag == "a" and attr.get("data-testid") == "site-row":
                self.row = {"site_id": attr["href"], "source_url": EXPLORER}
                self.depth = 1
            return
        if tag in {"br", "img", "input", "hr", "meta", "link"}:
            return
        self.depth += 1
        for field in ("row-date", "row-n", "row-wiki", "row-credit"):
            if field in (attr.get("class") or "").split():
                self.fields.append((self.depth, field))

    def handle_data(self, data):
        if self.row is not None:
            for _, field in self.fields:
                self.row[field] = self.row.get(field, "") + data

    def handle_endtag(self, tag):
        if self.row is None or tag in {"br", "img", "input", "hr", "meta", "link"}:
            return
        if self.depth == 1:
            self.rows.append(self.row)
            self.row = None
        self.fields = [(depth, field) for depth, field in self.fields if depth != self.depth]
        self.depth -= 1


def rows(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def stamp(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return result.replace(tzinfo=timezone.utc) if result.tzinfo is None else result.astimezone(timezone.utc)


def describe(values):
    values = sorted(values)
    if not values:
        return dict.fromkeys(("median", "q1", "q3", "iqr", "min", "max"), None) | {"n": 0}
    q1, _, q3 = statistics.quantiles(values, n=4, method="inclusive") if len(values) > 1 else [values[0]] * 3
    return {"n": len(values), "median": statistics.median(values), "q1": q1, "q3": q3,
            "iqr": q3 - q1, "min": values[0], "max": values[-1]}


def cluster(events, total):
    first: dict[str, dict] = {}
    for row in events:
        value = stamp(row["notice_date"])
        if row["site_id"] not in first or value < stamp(first[row["site_id"]]["notice_date"]):
            first[row["site_id"]] = row
    times = sorted(stamp(r["notice_date"]) for r in first.values())
    if not times:
        return {"known_sites": 0, "span_days": None, "modal_24h_sites": 0}, first
    best = max(sum(start <= value < start + timedelta(days=1) for value in times) for start in times)
    return {"known_sites": len(times), "span_days": (times[-1].date() - times[0].date()).days,
            "elapsed_span_days": (times[-1] - times[0]).total_seconds() / 86400,
            "modal_24h_sites": best, "modal_24h_share_all": best / total,
            "modal_24h_share_known": best / len(times)}, first


def temporal(row, context):
    """Brute-force windows, independent of the scoring implementation's deque."""
    precision = row["timestamp_precision"]
    local = precision == "minute_local_unverified"
    key = "timestamp_local" if local else "timestamp_utc"
    if row.get(key, "unknown") == "unknown" or row["username"] in ("unknown", ""):
        return None, None
    now = stamp(row[key])
    actor = [r for r in context if r["site_id"] == row["site_id"] and r["username"] == row["username"]]
    known = [(stamp(r[key]), r) for r in actor if r["timestamp_precision"] == precision and r.get(key, "unknown") != "unknown"]
    earlier = [time for time, _ in known if time < now]
    cadence = None
    if earlier:
        delta = (now - max(earlier)).total_seconds()
        if precision == "second":
            cadence = delta < 90
        elif local:
            cadence = True if delta + 59 < 90 else False if max(0, delta - 59) >= 90 else None
    if sum(time == now for time, _ in known) > 1 and cadence is not True:
        cadence = None
    horizon = 119 if local else 60
    window = [(time, r["page_name"]) for time, r in known if 0 <= (now - time).total_seconds() <= horizon]
    pages = {page for _, page in window if page not in ("unknown", "")}
    missing = sum(page in ("unknown", "") for _, page in window)
    guaranteed = {page for time, page in window if page not in ("unknown", "") and
                  (not local or (now - time).total_seconds() + 59 <= 60)}
    burst = True if len(guaranteed) >= 3 else False if len(pages) + missing < 3 else None
    if any(r.get("timestamp_utc", "unknown") == "unknown" and r.get("timestamp_local", "unknown") == "unknown" for r in actor):
        cadence = None if cadence is False else cadence
        burst = None if burst is False else burst
    return cadence, burst


def independent_rules(row, context):
    def missing(value):
        return value in (None, "unknown", "")
    text, name, page = row["text"], row["username"], row["page_name"]
    s3, _ = temporal(row, context)
    return {"S1": None if text == "unknown" else text.startswith("Beschreibe hier die neue Seite."),
            "S2": None if missing(name) else name.startswith(("OpenAI", "OAI")) or name.endswith(("Agent", "Scout", "Helper")),
            "S3": s3, "S6": None if missing(page) else page.startswith("ZZZ"),
            "S7": None if text == "unknown" else bool(re.search(r"\bR[1-5] (due|CONFIRMED)\b|ETA \d", text))}


def main() -> None:
    data = rows("sites.csv")
    events = rows("notice_events.csv")
    results = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "raw/manifest.json").read_text(encoding="utf-8"))
    sources = {r["name"]: r for r in manifest}
    parser = InventoryParser()
    parser.feed((ROOT / sources["explorer_sites"]["path"]).read_text(encoding="utf-8"))
    by_id = {r["site_id"]: r for r in data}
    inventory_mismatches = []
    for source in parser.rows:
        date = re.search(r"\d{4}-\d{2}-\d{2}", source.get("row-date", ""))
        row = by_id.get(source["site_id"], {})
        if row.get("first_footprint_utc") != (date[0] if date else "unknown") or str(row.get("n_edits")) != source.get("row-n", "").replace(",", "").strip():
            inventory_mismatches.append(source["site_id"])
    hash_failures = [r["path"] for r in manifest if hashlib.sha256((ROOT / r["path"]).read_bytes()).hexdigest() != r["sha256"]]
    pairs = [r for r in data if "unknown" not in (r["first_footprint_utc"], r["first_notice_utc"])]
    intervals = {r["site_id"]: (stamp(r["first_notice_utc"]) - stamp(r["first_footprint_utc"])).total_seconds() / 86400 for r in pairs}
    summary = describe(list(intervals.values()))
    statistic_mismatches = [key for key, number in summary.items() if results[key] != number]
    for field in ("platform_type", "noticer"):
        for value in {r[field] for r in data}:
            computed = describe([intervals[r["site_id"]] for r in pairs if r[field] == value])
            published = results["by_" + field][value]
            statistic_mismatches += [field + ":" + value + ":" + key for key in computed if computed[key] != published[key]]
    nominal, first = cluster(events, len(data))
    direct, _ = cluster([r for r in events if r["precision"] != "approximate_anchor"], len(data))
    burst_mismatches = [key for key in nominal if nominal[key] != results["notice_burst"]["first_notices"][key]]
    lows, highs, exact_notice = [], [], []
    for row in pairs:
        notice = first[row["site_id"]]
        start, end = stamp(row["first_footprint_utc"]), stamp(notice["notice_date"])
        day_only = notice["precision"] != "second"
        value = (end - start).total_seconds() / 86400
        exact_notice.append(value)
        lows.append(value - 1)
        highs.append(value + int(day_only))
    baseline = json.loads(subprocess.check_output(["git", "show", BASELINE + ":results.json"], cwd=ROOT, text=True))
    context = rows("edit_context.csv")
    archive = [{**r, "timestamp_precision": "second", "timestamp_local": "unknown"} for r in rows("fp_archive_metadata.csv")]
    sample = {(r["edit_id"], name): r for name, sample_rows in (("positive", [r for r in rows("edits.csv") if r["label"] == "agent"]),
              ("A", rows("fp_set_a.csv")), ("B1", rows("fp_set_b1.csv")), ("B2", rows("fp_set_b2.csv"))) for r in sample_rows}
    scores = json.loads((ROOT / "data/signature_scores.json").read_text(encoding="utf-8"))
    rule_mismatches = []
    for scored in scores:
        row = sample[(scored["edit_id"], scored["set"])]
        computed = independent_rules(row, context if scored["set"] == "positive" else archive)
        if scored["set"] != "positive":
            computed["S3"] = True if computed["S3"] is True else None
        low = sum(v is True for v in computed.values())
        high = low + sum(v is None for v in computed.values())
        predicted = "agent" if low >= 3 else "human" if high < 3 else "unknown"
        if computed != scored["rules"] or (low, high, predicted) != (scored["score_min"], scored["score_max"], scored["prediction"]):
            rule_mismatches.append(scored["edit_id"])
    clock_source = (ROOT / sources["audit_snowflake"]["path"]).read_text(encoding="utf-8")
    epoch_match = re.search(r"\btwepoch\s*=\s*(\d+)", clock_source)
    assert epoch_match is not None
    epoch = int(epoch_match[1])
    shift = 0
    for key in ("workerIdBits", "datacenterIdBits", "sequenceBits"):
        bits = re.search(r"\b" + key + r"\s*=\s*(\d+)", clock_source)
        assert bits is not None
        shift += int(bits[1])
    clock_checks = []
    for source in manifest:
        if not source["name"].startswith("notice_") or not source["success"]:
            continue
        body = (ROOT / source["path"]).read_text(encoding="utf-8")
        match = re.search(r'<meta[^>]*property="article:published_time"[^>]*content="([^"]+)"', body)
        if match is None:
            match = re.search(r'<meta[^>]*content="([^"]+)"[^>]*property="article:published_time"', body)
        assert match is not None
        encoded = datetime.fromtimestamp(((int(source["url"].rsplit("/", 1)[1]) >> shift) + epoch) / 1000, timezone.utc)
        delta = (encoded - stamp(match[1])).total_seconds()
        clock_checks.append({"source_url": source["url"], "metadata_utc": match[1], "id_clock_utc": encoded.isoformat(),
                             "difference_seconds": delta, "within_metadata_second": 0 <= delta < 1,
                             "method_source_url": sources["audit_snowflake"]["url"]})
    expanded = gzip.decompress((ROOT / sources["revisions_export"]["path"]).read_bytes())
    download = (ROOT / sources["explorer_download"]["path"]).read_text(encoding="utf-8")
    checksum = re.search(r"([a-f0-9]{64})\s+revisions\.jsonl", download)
    assert checksum is not None
    declared = checksum[1]
    checks = {"full_inventory": len(parser.rows) == len(data) and {r["site_id"] for r in parser.rows} == set(by_id) and not inventory_mismatches,
              "raw_hashes": not hash_failures, "published_expanded_export_hash": hashlib.sha256(expanded).hexdigest() == declared,
              "statistics": not statistic_mismatches, "notice_windows": not burst_mismatches,
              "coverage": results["coverage_pct"] == len(pairs) / len(data) * 100,
              "all_scored_rules": not rule_mismatches, "x_id_clocks": all(r["within_metadata_second"] for r in clock_checks)}
    checks["missing_counts"] = results["right_censored"] == sum(r["first_footprint_utc"] == "unknown" for r in data) and results["missing_notice"] == sum(r["first_notice_utc"] == "unknown" for r in data)
    checks["noticer_counts"] = all(results["noticer_counts"][name] == sum(r["noticer"] == name for r in data) and
                                  results["noticer_counts_paired"][name] == sum(r["noticer"] == name for r in pairs)
                                  for name in results["noticer_counts"])
    hf = rows("hf_incident.csv")[0]
    hf_checks = {"first_to_public_days": "first_footprint_utc", "lab_known_to_public_days": "lab_detection_utc",
                 "requested_exploit_milestone_to_public_days": "requested_exploit_milestone_utc"}
    checks["hf_signed_intervals"] = all(results["hf_incident"][key] == (stamp(hf["first_notice_utc"]) - stamp(hf[field])).total_seconds() / 86400 for key, field in hf_checks.items())
    inference = results["wiki_lab_ip_inference"]
    checks["ip_inference_interval_only"] = inference["days"] == (stamp(inference["report_publication_date"]) - stamp(inference["inferred_visit_date"])).total_seconds() / 86400
    checks["operator_awareness_intervals"] = all(observation["days"] == (stamp(observation["notice_date"]) - stamp(observation["awareness_start"])).total_seconds() / 86400 and
                     observation["elapsed_days_sensitivity"] == (stamp(observation["notice_date"]) - stamp(observation["exact_start_utc"])).total_seconds() / 86400
                     for observation in results["awareness_to_disclosure_days"]["observations"])
    cutoff = stamp("2026-09-04")
    operators = {r["site_id"] for r in events if r["noticer"] == "operator" and stamp(r["notice_date"]) < cutoff}
    checks["operator_attribution_events"] = results["operator_attribution"]["count"] == len(operators & set(intervals))
    checks["operator_attribution_inventory_denominator"] = results["operator_attribution"]["count"] == len(operators & set(by_id)) and results["operator_attribution"]["denominator"] == len(data)
    requested = {"dse", "fractal", "probier", "ludism.org", "paste.linuxiarz.pl", "rmn.re", "wikiservice.at_user_milk", "anna.fyi"}
    primary, _ = cluster([r for r in events if r["site_id"] in requested and r["precision"] != "approximate_anchor"], len(requested))
    checks["primary_direct_burst"] = all(results["notice_burst"]["primary_eight_site_direct_notices"][key] == number for key, number in primary.items())
    checks["five_rules_s4_descriptive"] = all(set(r["rules"]) == {"S1", "S2", "S3", "S6", "S7"} for r in scores) and results["signatures"]["s4_status"] == "unmeasured_in_fp_corpus"
    fp_checks = []
    for name in ("A", "B1", "B2"):
        for rule, info in results["signatures"]["negative_sets"][name]["per_signature_fp"].items():
            observed = [r for r in scores if r["set"] == name and r["rules"][rule] is not None]
            hits = sum(r["rules"][rule] is True for r in observed)
            fp_checks.append(info["observable_human_n"] == len(observed) and info["false_positives"] == hits and
                             info["fp_rate"] == (hits / len(observed) if observed else None))
    checks["separate_fp_denominators"] = all(fp_checks)
    checks["first_save_body_hashes"] = all(hashlib.sha256(row["text"].encode("utf-8")).hexdigest() == row["rev1_text_hash"] for name in ("A", "B1", "B2") for row in rows(f"fp_set_{name.lower()}.csv"))
    complete = [r for r in scores if r["set"] == "positive" and all(v is not None for v in r["rules"].values())]
    positive = [r for r in scores if r["set"] == "positive"]
    recall_checks = []
    for key, population in (("per_signature_recall", positive), ("per_signature_recall_complete_evidence", complete)):
        for rule, info in results["signatures"][key].items():
            observed = [r for r in population if r["rules"][rule] is not None]
            count = sum(r["rules"][rule] is True for r in observed)
            missing = len(population) - len(observed)
            recall_checks.append(info["total_agent_n"] == len(population) and info["observable_agent_n"] == len(observed)
                                 and info["unavailable_agent_n"] == missing and info["true_positives"] == count
                                 and info["recall"] == (count / len(observed) if observed else None)
                                 and info["population_recall"] == (count / len(population) if population and not missing else None)
                                 and info["recall_lower_bound"] == (count / len(population) if population else None)
                                 and info["recall_upper_bound"] == ((count + missing) / len(population) if population else None))
    checks["per_rule_recall_denominators_and_bounds"] = bool(recall_checks) and all(recall_checks)
    hits = sum(r["prediction"] == "agent" for r in complete)
    tied = Counter((r["site_id"], r["username"], r["timestamp_utc"]) for r in context
                   if r["timestamp_utc"] != "unknown" and r["username"] not in ("unknown", ""))
    uncertainty = Counter(str(json.loads(line)["uncertainty_seconds"]) for line in expanded.splitlines())
    attempts = defaultdict(set)
    for source in manifest:
        for entry in source["attempts"]:
            attempts[source["url"]].add((entry["fetch_utc"], entry["success"]))
    repeated_failures = []
    for source_url, recorded in attempts.items():
        current = longest = 0
        for _, success in sorted(recorded):
            current = 0 if success else current + 1
            longest = max(longest, current)
        if longest > 2:
            repeated_failures.append({"source_url": source_url, "longest_recorded_failure_streak": longest,
                                      "scope": "Legacy acquisition/probe phases. Failed responses are excluded; the audit did not retry this endpoint."})
    attempt = json.loads((ROOT / "honeypot/attempt.json").read_text(encoding="utf-8"))
    metrics = json.loads((ROOT / "honeypot/metrics.json").read_text(encoding="utf-8"))
    traffic = [json.loads(line) for line in (ROOT / "honeypot/log.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    traffic = [r for r in traffic if r.get("attempt_id") == attempt["attempt_id"] and not r.get("controlled_probe") and
               stamp(attempt["observation_start_utc"]) <= stamp(r["timestamp_utc"]) <= stamp(attempt["observation_end_utc"])]
    sessions = defaultdict(list)
    for row in traffic:
        sessions[(row["ip"], row["user_agent"])].append(stamp(row["timestamp_utc"]))
    fast = sum(any((b - a).total_seconds() < 2 for a, b in zip(sorted(times), sorted(times)[1:])) for times in sessions.values())
    honey = {"unsolicited_requests": len(traffic), "unique_ips": len({r["ip"] for r in traffic}),
             "user_agent_diversity": len({r["user_agent"] for r in traffic}), "sessions_with_cadence_under_2s": fast}
    checks["honeypot_counts"] = all(metrics[key] == number for key, number in honey.items())
    audit = {"computed_by": "analysis/deep_audit.py", "computed_utc": datetime.now(timezone.utc).isoformat(),
             "baseline_source_url": REPO + "/tree/" + BASELINE, "consistency_checks": checks,
             "mismatches": {"inventory": inventory_mismatches, "statistics": statistic_mismatches, "burst": burst_mismatches,
                            "rules": rule_mismatches, "raw_hashes": hash_failures},
             "inventory": {"sites": len(data), "source_url": EXPLORER, "raw_files_checked": len(manifest),
                           "domain_groups": dict(Counter(r["domain"].removeprefix("www.") for r in data))},
             "independent_statistics": summary, "full_inventory_median": "unknown: more than half the sites lack starts",
             "export_population": {"explorer_reported_agent_edits": sum(int(r["n_edits"]) for r in data),
                    "held_revision_rows": len(expanded.splitlines()), "source_url": EXPORT,
                    "scope": "Distinct published populations. Do not substitute or sum their denominators."},
             "temporal_resolution": {"tied_actor_clock_groups": sum(n > 1 for n in tied.values()),
                    "rows_in_tied_groups": sum(n for n in tied.values() if n > 1),
                    "declared_uncertainty_seconds": dict(uncertainty), "source_url": EXPORT,
                    "scope": "Scores use nominal clocks. Timestamp uncertainty can matter near rule boundaries."},
             "legacy_repeated_failed_requests": repeated_failures,
             "date_precision_sensitivity": {"nominal_precise_notice_median": statistics.median(exact_notice),
                     "conditional_median_lower": statistics.median(lows), "conditional_median_upper": statistics.median(highs),
                     "scope": "Within-day timing only, conditional on located notices and anchors. Not bounds on true first disclosure."},
             "notice_burst": {"primary_eight_direct_sites": primary, "with_anchors": nominal, "direct_sources": direct,
                              "without_explicitly_unverified_pointer": cluster([r for r in events if r["site_id"] != "bitily.in_MYLABI"], len(data))[0]},
             "burst_change": {"before": baseline["notice_burst"]["first_notices"], "after": nominal},
             "excluded_notice_candidates": [{"site_id": r["site_id"], "source_url": r["notice_candidate_source_url"],
                     "post_timestamp": r["notice_candidate_date"], "quote": r["notice_candidate_quote"]}
                     for r in json.loads((ROOT / "data/site_evidence.json").read_text(encoding="utf-8")) if r["notice_candidate_source_url"] != "unknown"],
             "noticer_change": {"before": baseline["noticer_counts_paired"], "after": results["noticer_counts_paired"],
                                "corrected_sites": ["ludism.org", "texteditors.org"]},
             "x_clock_checks": clock_checks,
             "fp_corpus_sizes": {name: len(rows(f"fp_set_{name.lower()}.csv")) for name in ("A", "B1", "B2")},
             "positive_label_recovery": {"agent_predictions": hits, "complete_source_labelled_revisions": len(complete),
                    "fraction": hits / len(complete) if complete else None, "source_url": EXPORT,
                    "scope": "DSE-only weak-label recovery. Not validated recall or precision; no adequate human baseline."},
             "honeypot": {**honey, "source_url": attempt["public_url"], "monotonic_seconds": attempt["observation_seconds"],
                    "utc_clock_seconds": (stamp(attempt["observation_end_utc"]) - stamp(attempt["observation_start_utc"])).total_seconds(),
                    "scope": "Initial external check plus listening window. Continuous external availability and agent identity are unmeasured."},
             "epistemic_status": "Arithmetic consistency is not four-source confirmation. Ownership causation, true first dates and classifier validity remain unmeasured."}
    (ROOT / "data/deep_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    write_report(audit)
    print(json.dumps({"consistency_checks": checks, "mismatches": audit["mismatches"],
                      "noticer_change": audit["noticer_change"], "date_precision_sensitivity": audit["date_precision_sensitivity"],
                      "positive_label_recovery": audit["positive_label_recovery"]}))
    if not all(checks.values()):
        raise SystemExit(1)


def write_report(audit):
    stats = audit["independent_statistics"]
    primary = audit["notice_burst"]["primary_eight_direct_sites"]
    sizes = audit["fp_corpus_sizes"]
    lines = ["# Independent v3 audit", "",
             "Arithmetic consistency is not detector validation or ownership causation. All numbers below are computed by [analysis/deep_audit.py](analysis/deep_audit.py). [Inputs](data/deep_audit.json).", "",
             "## Results", "",
             f"Footprint-to-disclosure interval (exposure_days) median/Q1/Q3: {stats['median']:g}/{stats['q1']:g}/{stats['q3']:g} days (single-source). The full-inventory median remains unidentified. Missing starts outnumber paired sites.",
             f"Direct eight-site burst: {primary['span_days']} calendar day, {primary['elapsed_span_days']:.3f} elapsed days; modal 24 hours {primary['modal_24h_sites']}/{primary['known_sites']} (single-source). No dossier anchors enter this subset.",
             f"First-save control sizes A/B1/B2: {sizes['A']}/{sizes['B1']}/{sizes['B2']} (single-source). They are never pooled for FP statistics.", "",
             "## Independent checks", "", "| Check | Result |", "| --- | --- |"]
    lines += [f"| {key.replace('_', ' ')} | {'consistent' if passed else 'DISCREPANCY'} |" for key, passed in audit["consistency_checks"].items()]
    lines += ["", "The audit uses a standard-library inventory parser, statistics.quantiles and brute-force temporal windows. It does not call measurement helpers. It checks working raw hashes and the publisher's expanded export checksum.", "",
              "## Source corrections", "",
              "HN 49563657's epoch is 4 September 2026 12:30:32 UTC, not 3 September. It names DSE, fractal and probier, not Ludism. HN 49564286 names Ludism and paste.linuxiarz at 4 September 13:24:13 UTC. [First item](https://hacker-news.firebaseio.com/v0/item/49563657.json); [second item](https://hacker-news.firebaseio.com/v0/item/49564286.json).",
              "Existing X notices remain focal-post-specific. Encoded ID clocks agree with metadata seconds; that does not independently reconstruct post edit history or incident knowledge. Bitily's unverified pointer stays excluded. [Source ledger](data/site_evidence.json).",
              "Operator attribution counts all inventory sites. Missing footprint dates do not remove a site from the denominator. A before-dossier claim still needs dated attribution. The DSE interval is changelog-repair awareness to disclosure, not continuous deletion. [Operator computation](analysis/operator_metrics.py).", "",
              "## Corpus and temporal evidence", "",
              "Direct revision=1 and oldid=1 probes returned current content. The documented RCS fallback can recover listed version 1.1. A missing version may yield an empty textarea with a fabricated-looking caption; such responses are excluded. [Acquisition](data/fp_corpus_acquisition.json).",
              "A selects first saves from a documented human account. B1 contains dictionary revisions, not DSE revisions, but shares A's author and DSE identity biography. It is not an independent human baseline. B2 uses weaker registered non-bot proxies. Historical dates and present account groups cannot prove manual authorship of each save. [Bounded recheck](data/dictionary_retry.json).",
              "Five rules are scored. S4 is descriptive and unmeasured in the FP corpus. S5 is not scored. Sparse first-save history cannot prove S3 absence. Located short intervals are measurable positives; other missing chronology stays unknown. Population rates and observable rates have different denominators. [Scores](data/signature_scores.json).", "",
              "These are candidate coordination signatures, not a general agent detector. The audit checks per-rule positive recovery on the full sample and complete-evidence subset separately. No independently labelled relay/non-relay split exists, so relay specificity remains unmeasured. [Per-rule recall](data/signature_recall.csv).", "",
              "## Source strength and competing explanations", "",
              "The dossier inventory, site cards and export belong to one source family. METR used OpenAI-supplied records. HF and OpenAI corroborate the HF disclosure day, but the earliest site action and lab detection have weaker corroboration. Anthropic's original publication time is recorded; onset remains unknown. [Strength table](SOURCE_STRENGTH.md).",
              "The three postures are consistent with an ownership hypothesis. Victim response capacity, journalist interest and incident severity remain rival explanations. Matching those factors prospectively is necessary to distinguish them. Source selection and shared publication dates can affect exposure.",
              "A nominal precise-notice sensitivity does not bound true first disclosure. Unseen artifacts may make exposure too short; missed earlier notices may make it too long. The full inventory has selected missingness.", "",
              "## Provenance and prospective logs", "",
              "Prior commits, failed runs and the failed multi-page MediaWiki query remain archived. Legacy extra failed requests are retained and excluded. The v3 corpus does not use recent-changes lookback as historical text evidence.",
              "Honeypot counts reproduce from the saved logs. Controlled probes are excluded. A listening window with initial route verification does not establish continuous availability or agent identity. [Log metrics](honeypot/metrics.json).", "",
              "## Verdict", "",
              "The registered v3 corpus gate is reported separately from detector validity. Passing a sample-size/reporting gate cannot certify labels, complete chronology or causal ownership. [Acceptance](acceptance.json).", ""]
    (ROOT / "DEEP_AUDIT.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
