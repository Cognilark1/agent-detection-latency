"""Separate first-disclosure clustering from later publications and date anchors."""

import csv
import json
from datetime import datetime, timedelta, timezone

from analysis.dataset import HN_MAP, NOTICE_MAP, soup_for, write_csv, x_notice
from analysis.fetch import ROOT

FIELDS = ["notice_date", "site_id", "noticer", "source_url", "precision"]
PRIMARY_SITES = {"dse", "fractal", "probier", "ludism.org", "paste.linuxiarz.pl", "rmn.re", "wikiservice.at_user_milk", "anna.fyi"}


def burst(events: list[dict], total_sites: int) -> dict:
    first: dict[str, datetime] = {}
    for row in events:
        stamp = datetime.fromisoformat(row["notice_date"].replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
        site = row["site_id"]
        first[site] = min(first.get(site, stamp), stamp)
    if not first:
        return {"known_sites": 0, "min_notice": "unknown", "max_notice": "unknown", "span_days": None,
                "elapsed_span_days": None, "modal_24h_sites": 0, "modal_24h_share_all": 0.0,
                "modal_24h_share_known": None, "modal_start_utc": "unknown"}
    stamps = sorted(first.values())
    count, start = max(((sum(t <= stamp < t + timedelta(hours=24) for stamp in stamps), t)
                        for t in stamps), key=lambda pair: (pair[0], -pair[1].timestamp()))
    return {"known_sites": len(first), "min_notice": stamps[0].isoformat(), "max_notice": stamps[-1].isoformat(),
            "span_days": (stamps[-1].date() - stamps[0].date()).days,
            "elapsed_span_days": (stamps[-1] - stamps[0]).total_seconds() / 86400,
            "modal_24h_sites": count, "modal_24h_share_all": count / total_sites,
            "modal_24h_share_known": count / len(first), "modal_start_utc": start.isoformat()}


def events_from_archive() -> tuple[list[dict], list[dict]]:
    sites = list(csv.DictReader((ROOT / "data/sites.csv").open(encoding="utf-8")))
    manifest = {r["name"]: r for r in json.loads((ROOT / "raw/manifest.json").read_text(encoding="utf-8"))}
    events = []
    for row in sites:
        site = row["site_id"]
        if row["first_notice_utc"] == "unknown":
            continue
        stamp, precision = row["first_notice_utc"], "approximate_anchor"
        if site in HN_MAP:
            name, marker = HN_MAP[site]
            item = json.loads((ROOT / f"raw/{name}.html").read_text(encoding="utf-8"))
            assert manifest[name]["success"] and marker in item["text"]
            stamp = datetime.fromtimestamp(item["time"], timezone.utc).isoformat()
            precision = "second"
        elif site in NOTICE_MAP:
            name, marker, _ = NOTICE_MAP[site]
            post = x_notice(soup_for(name), manifest[name]["url"], marker)
            assert manifest[name]["success"] and post is not None
            stamp, precision = post[0], "second"
        events.append({"notice_date": stamp, "site_id": site, "noticer": row["noticer"],
                       "source_url": row["notice_source_url"], "precision": precision})
    # Later dated dossier sections supply follow-up events only for explicitly linked venues.
    source = soup_for("additional_findings")
    for heading in source.select("h3[id]"):
        section = heading.find_next_sibling()
        if section is None:
            continue
        day = str(heading["id"]).split("-", 1)[0]
        if not day.isdigit() or "september" not in str(heading["id"]):
            continue
        stamp = f"2026-09-{int(day):02d}"
        hrefs = [str(a["href"]).lower() for a in section.select("a[href]")]
        for site in sites:
            token = site["site_id"].replace("_", "/").lower()
            if any(token in href for href in hrefs) and "." in token:
                events.append({"notice_date": stamp, "site_id": site["site_id"], "noticer": "report_authors",
                               "source_url": manifest["additional_findings"]["url"] + "#" + str(heading["id"]), "precision": "day"})
    audit = [{"source_url": manifest[name]["url"], "fetch_success": manifest[name]["success"],
              "status": "excluded: failed after one retry" if not manifest[name]["success"] else
                        "excluded: article does not explicitly identify a cohort venue by domain; generic wiki/teacher references are insufficient"}
             for name in ("reuters", "fortune")]
    return events, audit


def main() -> None:
    events, audit = events_from_archive()
    write_csv(ROOT / "data/notice_events.csv", FIELDS, events)
    results = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    all_result = burst(events, results["total_sites"])
    all_times = [datetime.fromisoformat(r["notice_date"].replace("Z", "+00:00")).replace(tzinfo=timezone.utc)
                 for r in events]
    direct_events = [r for r in events if r["precision"] != "approximate_anchor"]
    primary = burst([r for r in direct_events if r["site_id"] in PRIMARY_SITES], len(PRIMARY_SITES))
    primary["subset_denominator"] = len(PRIMARY_SITES)
    primary["calendar_dates_touched"] = primary["span_days"] + 1 if primary["span_days"] is not None else None
    result = {"script": "analysis/notice_burst.py", "input": "data/notice_events.csv",
              "primary_eight_site_direct_notices": primary,
              "first_notices": all_result,
              "direct_source_sensitivity": burst(direct_events, results["total_sites"]),
              "all_publication_events": {"n": len(events), "distinct_source_urls": len({r["source_url"] for r in events}),
                                         "min": min(all_times).isoformat(), "max": max(all_times).isoformat(),
                                         "span_days": (max(all_times).date() - min(all_times).date()).days},
              "approximate_anchor_events": sum(r["precision"] == "approximate_anchor" for r in events),
              "excluded_sources": audit,
              "caveat": "Primary burst uses only directly dated notices in the requested eight-site subset. Full anchored cohort is a sensitivity, not an independent burst. Public notice does not identify private detection. Calendar-day span is max date minus min date; dates touched is reported separately."}
    results["notice_burst"] = result
    (ROOT / "results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
