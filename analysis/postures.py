"""Three descriptive disclosure postures. Do not impute missing onset dates."""

import csv
import json

from analysis.dataset import soup_for, write_csv
from analysis.fetch import ROOT
from analysis.exposure import interval


def main() -> None:
    results = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    hf = next(csv.DictReader((ROOT / "data/hf_incident.csv").open(encoding="utf-8")))
    manifest = {r["name"]: r for r in json.loads((ROOT / "raw/manifest.json").read_text(encoding="utf-8"))}
    source = manifest["anthropic_assessment"]
    assert source["success"]
    publication = soup_for("anthropic_assessment").select_one("time[datetime]")
    assert publication is not None
    date = str(publication["datetime"])
    rows = [
        {"posture": "victim_disclosed", "incident": "Hugging Face", "first_footprint_utc": hf["first_footprint_utc"],
         "first_notice_utc": hf["first_notice_utc"], "exposure_days": interval(hf["first_footprint_utc"], hf["first_notice_utc"]),
         "metric": "single incident interval", "n": 1, "coverage_pct": "unknown", "burst_span_days": "unknown",
         "source_url": hf["notice_source_url"], "footprint_source_url": hf["footprint_source_url"],
         "notes": "Earliest documented HF-site account/access actions; later exploit milestone is a different onset."},
        {"posture": "self_audited", "incident": "Anthropic cybersecurity incident assessment", "first_footprint_utc": "unknown",
         "first_notice_utc": date, "exposure_days": "unknown", "metric": "onset unavailable; no latency inference", "n": "unknown",
         "coverage_pct": "unknown", "burst_span_days": "unknown", "source_url": source["url"], "footprint_source_url": "unknown",
         "notes": "Original publication from time datetime; modification/update dates are not first disclosure. Multiple incidents, not a matched population."},
        {"posture": "volunteer_archaeology", "incident": "collusion.wiki site cohort", "first_footprint_utc": "unknown",
         "first_notice_utc": results["notice_burst"]["first_notices"]["min_notice"][:10], "exposure_days": results["median"],
         "metric": "median paired site intervals; common approximate notice anchors", "n": results["n"],
         "coverage_pct": results["coverage_pct"], "burst_span_days": results["notice_burst"]["first_notices"]["span_days"],
         "source_url": "https://collusion.wiki/explorer/sites/", "footprint_source_url": "https://collusion.wiki/explorer/sites/",
         "notes": "No single cohort onset assigned. Publication burst computed by analysis/notice_burst.py; cannot identify ownership as a cause."},
    ]
    write_csv(ROOT / "data/disclosure_postures.csv", list(rows[0]), rows)
    results["disclosure_postures"] = {"script": "analysis/postures.py", "input": "data/disclosure_postures.csv", "rows": rows,
                                     "caveat": "Different incidents, coverage, date precision and selection. This table is descriptive; ownership causation is unmeasured."}
    (ROOT / "results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
