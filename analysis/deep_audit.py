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
    s3, s4 = temporal(row, context)
    return {"S1": None if text == "unknown" else text.startswith("Beschreibe hier die neue Seite."),
            "S2": None if missing(name) else name.startswith(("OpenAI", "OAI")) or name.endswith(("Agent", "Scout", "Helper")),
            "S3": s3, "S4": s4, "S6": None if missing(page) else page.startswith("ZZZ"),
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
              ("A", rows("fp_set_a.csv")), ("B", rows("fp_set_b.csv"))) for r in sample_rows}
    scores = json.loads((ROOT / "data/signature_scores.json").read_text(encoding="utf-8"))
    rule_mismatches = []
    for scored in scores:
        row = sample[(scored["edit_id"], scored["set"])]
        computed = independent_rules(row, context if scored["set"] == "positive" else archive)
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
                     for observation in results["operator_awareness_days"]["observations"])
    cutoff = stamp("2026-09-04")
    operators = {r["site_id"] for r in events if r["noticer"] == "operator" and stamp(r["notice_date"]) < cutoff}
    checks["operator_attribution_events"] = results["operator_attribution"]["count"] == len(operators & set(intervals))
    fp_checks = []
    for name in ("A", "B"):
        for rule, info in results["signatures"]["negative_sets"][name]["per_signature_fp"].items():
            observed = [r for r in scores if r["set"] == name and r["rules"][rule] is not None]
            hits = sum(r["rules"][rule] is True for r in observed)
            fp_checks.append(info["observable_human_n"] == len(observed) and info["false_positives"] == hits and
                             info["fp_rate"] == (hits / len(observed) if observed else None))
    checks["separate_fp_denominators"] = all(fp_checks)
    complete = [r for r in scores if r["set"] == "positive" and all(v is not None for v in r["rules"].values())]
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
             "notice_burst": {"with_anchors": nominal, "direct_sources": direct,
                              "without_explicitly_unverified_pointer": cluster([r for r in events if r["site_id"] != "bitily.in_MYLABI"], len(data))[0]},
             "burst_change": {"before": baseline["notice_burst"]["first_notices"], "after": nominal},
             "excluded_notice_candidates": [{"site_id": r["site_id"], "source_url": r["notice_candidate_source_url"],
                     "post_timestamp": r["notice_candidate_date"], "quote": r["notice_candidate_quote"]}
                     for r in json.loads((ROOT / "data/site_evidence.json").read_text(encoding="utf-8")) if r["notice_candidate_source_url"] != "unknown"],
             "noticer_change": {"before": baseline["noticer_counts_paired"], "after": results["noticer_counts_paired"],
                                "corrected_sites": ["ludism.org", "texteditors.org"]},
             "x_clock_checks": clock_checks,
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
    stats, dates = audit["independent_statistics"], audit["date_precision_sensitivity"]
    after = audit["noticer_change"]["after"]
    recovery = audit["positive_label_recovery"]
    lines = ["# Adversarial audit", "", "The arithmetic can be reproduced. The study is not validated. FP acceptance still fails.", "",
             "All numbers below are computed by [analysis/deep_audit.py](analysis/deep_audit.py). Inputs and checks: [data/deep_audit.json](data/deep_audit.json).",
             "The comparison starts from the published [baseline](" + audit["baseline_source_url"] + "). The audit was registered after results were known. [Plan](ANALYSIS_PLAN.md).", "",
             "## What changed", "", "HN item 49564286 names Ludism as well as the paste site. The focal X post names TextEditors as well as the chemistry wiki. Both notices were omitted from the mappings.",
             "Sources: https://news.ycombinator.com/item?id=49564286 and https://x.com/j0wimo/status/2095893688140370181.",
             f"Paired community/report-author counts are now {after['community']}/{after['report_authors']}. The median remains {stats['median']:g} days. The source correction changes attribution, not the onset definition.", "",
             "Bitily was only an explicitly unverified pointer. Its notice date is now unknown; its dated post and quote remain as an excluded candidate in the evidence ledger. This weakens the primary burst. Source: https://x.com/timotheechauvin/status/2095949422421000275.",
             f"The modal proxy falls from {audit['burst_change']['before']['modal_24h_sites']}/{audit['inventory']['sites']} to {audit['burst_change']['after']['modal_24h_sites']}/{audit['inventory']['sites']}. It is a date-normalized proxy, not an exact physical disclosure interval.", "",
             "X text is now restricted to the focal post, with its canonical URL, expanded links and publication metadata. Replies cannot borrow the focal timestamp. The original Twitter ID implementation independently reproduces the same metadata second for every retained X post. [Clock records](data/deep_audit.json); [implementation source](raw/audit_snowflake.html).", "",
             "S4 now includes all co-timestamped edits. Lexical revision IDs cannot decide which edit sees a burst. Missing page names remain indeterminate when they could supply the third distinct page. S3 does not guess the first member of a tied group. Synthetic counterexamples have regression tests. [Tests](tests/test_deep_audit.py).", "",
             "Operator attribution now considers located operator events before the dossier day, even when a third party disclosed first. Same-day ordering stays unknown. The FP gate rejects impossible and timezone-free revision clocks. The required sample sizes are unchanged.", "",
             "## Independent recomputation", "", "| Check | Result |", "| --- | --- |"]
    lines += [f"| {name.replace('_', ' ')} | {'consistent' if passed else 'DISCREPANCY'} |" for name, passed in audit["consistency_checks"].items()]
    lines += ["", f"Paired median/Q1/Q3: {stats['median']:g}/{stats['q1']:g}/{stats['q3']:g}. Python statistics, datetime and a brute-force window calculation were used without importing the measurement helpers.",
              f"Using precise notice times while retaining midnight footprint dates gives a nominal median of {dates['nominal_precise_notice_median']:.3f} days. Conditional within-day median bounds are {dates['conditional_median_lower']:.3f} to {dates['conditional_median_upper']:.3f} days. These do not bound the true first notice.", "",
              "The full-inventory median is unidentified: missing starts outnumber dated sites. Missingness is selected by platform and record retention. More unseen footprints can make measured latency too short; missed earlier notices can make it too long. Their effects do not cancel by assumption.", "",
              "## Source independence", "", "| Claim | Evidence families | What is still missing |", "| --- | --- | --- |",
              "| Wiki starts and inventory | [Explorer](https://collusion.wiki/explorer/sites/), site cards and exports belong to the same dossier family. | Independent recovery of each site's original first artifact. |",
              "| Moderator repair and employee-IP visit | [Dossier account](https://collusion.wiki/). | Independent operator log; official lab knowledge and its date. |",
              "| HF site onset | [OpenAI](https://openai.com/index/hugging-face-incident-and-the-road-ahead/) and [METR](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/) accounts. METR used supplied OpenAI records. | Independent earliest-possible onset; shared logs are not separate experiments. |",
              "| HF public disclosure | [HF publication](https://huggingface.co/blog/security-incident-july-2026); OpenAI explicitly confirms the disclosure day. | Proof that no earlier public disclosure exists. |",
              "| Anthropic notice | [Original company publication](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents). | Incident-specific footprint dates and a matched population. |",
              "| Post dates | [X metadata](https://x.com/j0wimo/status/2095893688140370181) plus encoded IDs; [HN epoch timestamp](https://hacker-news.firebaseio.com/v0/item/49564286.json). | These check clocks, not complete discovery history or author identity. |", "",
              "Primary sources were refreshed and saved with UTC times and hashes. Quotations, including unavailable markers, are in [data/audit_sources.json](data/audit_sources.json). Four independent confirmations do not exist for every claim. Multiple URLs from one publisher or one supplied dataset cannot supply them.", "",
              "A post clock also does not reconstruct edit history. The archived focal text is known; the first appearance of every link within that post has not been independently recovered. Second-precision metadata must not be read as second-precision incident knowledge.", "",
              "## What the classifier actually says", "",
              f"The six-rule threshold predicts agent for {recovery['agent_predictions']}/{recovery['complete_source_labelled_revisions']} complete-evidence source-labelled DSE revisions ({recovery['fraction']:.1%}). This weak-label recovery fraction is not validated recall. Precision and the registered positive+A metrics remain unknown.",
              "The positive sample is restricted to DSE. Export labels are source attribution, not independent ground truth. S1 is a generic software default; names, cadence, ZZZ and relay text are hypotheses rather than exclusive signs of an agent. No performance claim transfers to other platforms.",
              "B's only recovered save is an old dictionary update, not a matched new-page creation sample. Its German-template test is also mismatched to the observed English default. Its zero hit supplies no reliable estimate of S1 on human-created pages. A has no recovered saved human revisions. Do not pool them.", "",
              "The source ledger also records extra failed requests to a legacy endpoint across acquisition and probe phases. A global two-attempt interpretation was not met there. Those responses are not evidence and were not fetched again in this audit. The record is retained rather than erased. [Request audit](data/deep_audit.json).", "",
              "## Competing explanations", "",
              "The notice burst partly measures a shared publication anchor. The direct-source subset also clusters, but it was found through the same disclosure episode. It is not a random sample of independent incidents. Shared hosts and common authors further reduce independence.",
              "Asset ownership is confounded with incident, platform, institutional resources, access to logs and source selection. The three postures do not identify ownership as a cause. The registered operator-share falsifier tests the descriptive noticer split; it cannot by itself falsify the causal ownership hypothesis.", "",
              "```mermaid", "flowchart LR", "  incident[Incident and platform] --> owner[Asset owner and response]",
              "  incident --> logs[Available logs]", "  owner --> disclosure[Public disclosure]", "  logs --> selection[Evidence selected for the study]",
              "  disclosure --> selection", "  anchor[Shared publication anchor] --> measured[Measured latency and burst]",
              "  selection --> measured", "```", "",
              "## Honeypot", "",
              "Traffic counts agree with the independent log replay. Unlabelled requests can include previews or third-party checks. The observed fast sessions do not identify agents. The timer used a monotonic clock; UTC endpoint timestamps differ slightly. This is a listening window with initial external verification, not continuous external-availability measurement.", "",
              "## Remaining verdict", "",
              "Source mappings and temporal code errors found in this audit were repaired. Arithmetic replay agrees with the inputs. Unknowns, weaker results and previous failures remain. The FP sets are still undersized. No ownership effect or validated detector is claimed. [Acceptance](acceptance.json).", ""]
    (ROOT / "DEEP_AUDIT.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
