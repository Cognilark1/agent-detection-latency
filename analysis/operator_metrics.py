"""Keep located agent attribution separate from an observed content response."""

import csv
import json
from datetime import datetime, timezone

from analysis.fetch import ROOT
from analysis.exposure import interval


def attribution(rows: list[dict], events: list[dict]) -> dict:
    """Count located operator disclosures, including ones after a third party."""
    paired = {r["site_id"] for r in rows if r["first_footprint_utc"] != "unknown" and r["first_notice_utc"] != "unknown"}
    cutoff = datetime(2026, 9, 4, tzinfo=timezone.utc)
    before, same_day = set(), set()
    candidates = events + [{"site_id": r["site_id"], "noticer": r["noticer"], "notice_date": r["first_notice_utc"]}
                           for r in rows if r["first_notice_utc"] != "unknown"]
    for event in candidates:
        if event["noticer"] != "operator":
            continue
        stamp = datetime.fromisoformat(event["notice_date"].replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
        if stamp < cutoff:
            before.add(event["site_id"])
        elif stamp.astimezone(timezone.utc).date() == cutoff.date():
            same_day.add(event["site_id"])
    inventory = {r["site_id"] for r in rows}
    return {"count": len(before & inventory), "inventory_count": len(before & inventory),
            "denominator": len(rows), "paired_count": len(before & paired),
            "first_public_operator_count": sum(r["noticer"] == "operator" for r in rows if r["site_id"] in paired),
            "paired_denominator": len(paired), "inventory_denominator": len(rows),
            "same_day_uncertain_sites": sorted(same_day - before), "dossier_day_source_url": "https://collusion.wiki/",
            "script": "analysis/operator_metrics.py", "input": "data/sites.csv and data/notice_events.csv",
            "scope": "All inventory sites are counted; footprint dates are not required. A dated attribution is required to establish before-dossier order. Located public operator attribution only; private knowledge and unlocated disclosures remain unmeasured."}


def main() -> None:
    rows = list(csv.DictReader((ROOT / "data/sites.csv").open(encoding="utf-8")))
    results = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    paired = [r for r in rows if r["first_footprint_utc"] != "unknown" and r["first_notice_utc"] != "unknown"]
    events = list(csv.DictReader((ROOT / "data/notice_events.csv").open(encoding="utf-8")))
    results["operator_attribution"] = attribution(rows, events)
    awareness = []
    for row in rows:
        if row["operator_awareness_start"] == "unknown":
            continue
        awareness.append({"site_id": row["site_id"], "awareness_start": row["operator_awareness_start"],
                          "notice_date": "2026-09-04", "days": interval(row["operator_awareness_start"], "2026-09-04"),
                          "event_type": "changelog repair", "source_url": row["operator_awareness_source_url"],
                          "exact_start_utc": "2026-06-02T23:24:00Z", "elapsed_days_sensitivity": interval("2026-06-02T23:24:00Z", "2026-09-04"),
                          "deletion_start": row["operator_deletion_start"], "caveat": "Calendar-day interval. Not continuous deletion or proof of agent recognition."})
    results["awareness_to_disclosure_days"] = {"known_sites": len(awareness), "paired_denominator": len(paired),
                                          "observations": awareness, "script": "analysis/operator_metrics.py"}
    (ROOT / "results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"operator_attribution": results["operator_attribution"], "awareness_to_disclosure_days": results["awareness_to_disclosure_days"]}))


if __name__ == "__main__":
    main()
