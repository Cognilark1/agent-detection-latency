"""Keep located agent attribution separate from an observed content response."""

import csv
import json

from analysis.fetch import ROOT
from analysis.latency import interval


def main() -> None:
    rows = list(csv.DictReader((ROOT / "data/sites.csv").open(encoding="utf-8")))
    results = json.loads((ROOT / "results.json").read_text())
    paired = [r for r in rows if r["first_footprint_utc"] != "unknown" and r["first_notice_utc"] != "unknown"]
    results["operator_attribution"] = {"count": sum(r["noticer"] == "operator" for r in paired),
                                      "paired_denominator": len(paired), "inventory_denominator": len(rows),
                                      "script": "analysis/operator_metrics.py", "input": "data/sites.csv",
                                      "scope": "located public operator attribution before dossier; not proof that private attribution was absent"}
    awareness = []
    for row in rows:
        if row["operator_awareness_start"] == "unknown":
            continue
        awareness.append({"site_id": row["site_id"], "awareness_start": row["operator_awareness_start"],
                          "notice_date": row["first_notice_utc"], "days": interval(row["operator_awareness_start"], row["first_notice_utc"]),
                          "event_type": "changelog repair", "source_url": row["operator_awareness_source_url"],
                          "exact_start_utc": "2026-06-02T23:24:00Z", "elapsed_days_sensitivity": interval("2026-06-02T23:24:00Z", row["first_notice_utc"]),
                          "deletion_start": row["operator_deletion_start"], "caveat": "Calendar-day interval. Not continuous deletion or proof of agent recognition."})
    results["operator_awareness_days"] = {"known_sites": len(awareness), "paired_denominator": len(paired),
                                          "observations": awareness, "script": "analysis/operator_metrics.py"}
    (ROOT / "results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"operator_attribution": results["operator_attribution"], "operator_awareness_days": results["operator_awareness_days"]}))


if __name__ == "__main__":
    main()
