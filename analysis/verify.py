"""Recompute coverage and validate the recorded manual source audit."""

import csv
import json
import math
import random

from analysis.dataset import soup_for
from analysis.fetch import ROOT


def main() -> None:
    rows = list(csv.DictReader((ROOT / "data/sites.csv").open(encoding="utf-8")))
    audit = json.loads((ROOT / "data/manual_audit.json").read_text(encoding="utf-8"))
    sample = sorted(random.Random(17).sample(range(len(rows)), math.ceil(len(rows) * 0.2)))
    assert {rows[i]["site_id"] for i in sample} == {r["site_id"] for r in audit}
    raw_tags = soup_for("explorer_sites").select('[data-testid="site-row"]')
    by_id = {r["site_id"]: r for r in rows}
    for checked in audit:
        row = by_id[checked["site_id"]]
        assert row["first_footprint_utc"] == checked["observed_first"]
        assert int(row["n_edits"]) == checked["observed_count"]
        assert row["platform_type"] == checked["observed_platform"]
        tag = next(t for t in raw_tags if t["href"] == checked["site_id"])
        assert tag.get_text(" ", strip=True) == checked["raw_quote"]
    datable = sum(r["first_footprint_utc"] != "unknown" for r in rows)
    paired = sum(r["first_footprint_utc"] != "unknown" and r["first_notice_utc"] != "unknown" for r in rows)
    coverage = {"total_sites": len(rows), "datable_sites": datable, "paired_sites": paired,
                "coverage_pct": paired / len(rows) * 100, "footprint_coverage_pct": datable / len(rows) * 100,
                "right_censored": len(rows) - datable,
                "missing_notice": sum(r["first_notice_utc"] == "unknown" for r in rows),
                "manual_checked": len(audit), "conflicts": sum(r["conflict"] for r in audit),
                "script": "analysis/verify.py", "audit_source": "data/manual_audit.json",
                "source_url": "https://collusion.wiki/explorer/sites/"}
    (ROOT / "data/coverage.json").write_text(json.dumps(coverage, indent=2) + "\n", encoding="utf-8")
    text = ["# Coverage", "", "Computed by `python -m analysis.verify` from `data/sites.csv`.", "",
            f"Total sites: {len(rows)}. Datable sites: {datable}. Paired dates: {paired}.",
            f"Coverage: {coverage['coverage_pct']:.2f}%. Footprint coverage: {coverage['footprint_coverage_pct']:.2f}%.",
            f"Requested right-censored count: {coverage['right_censored']}. Missing notice: {coverage['missing_notice']}.",
            "Missing start dates are not conventional right censoring. No survival estimate is made.", "",
            f"Manual raw-HTML audit: {len(audit)} rows; seeded random sample. Conflicts: {coverage['conflicts']}.", ""]
    for row in audit:
        text.append(f"- {row['site_id']}: {row['finding']} Resolution: {row['resolution']} Source: {row['source_url']}")
    text.extend(["", "Notice anchors are approximations. Contributor attribution does not establish who noticed first.",
                 "The supplied CSV misclassified several wikis and omitted sources. It was not imported.",
                 "HF first activity is earlier than the supplied exploit milestone. See data/hf_incident.csv."])
    (ROOT / "coverage.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    print(json.dumps(coverage, indent=2))


if __name__ == "__main__":
    main()
