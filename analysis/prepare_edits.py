"""Select from revision metadata before using selected revision text."""

import gzip
import json
import random
import re
from datetime import datetime, timezone
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from analysis.dataset import source_text, write_csv
from analysis.fetch import ROOT

EDIT_FIELDS = ["edit_id", "site_id", "label", "timestamp_utc", "timestamp_local", "timestamp_precision",
               "username", "page_name", "text", "source_ip", "asn", "asn_source_url",
               "source_url", "label_source_url", "context_source_url", "notes"]
CONTEXT_FIELDS = ["edit_id", "site_id", "timestamp_utc", "timestamp_local", "timestamp_precision", "username", "page_name", "source_url"]
MONTHS = {"Januar": 1, "Februar": 2, "M\u00e4rz": 3, "April": 4, "Mai": 5, "Juni": 6,
          "Juli": 7, "August": 8, "September": 9, "Oktober": 10, "November": 11, "Dezember": 12}


def human_candidates() -> list[dict]:
    raw = (ROOT / "raw/dse_all_edits.html").read_bytes().decode("latin-1")
    headings = list(re.finditer(r"<p><strong>(\d+)\. ([^<]+) (\d{4})</strong></p>", raw))
    records = []
    for i, heading in enumerate(headings):
        date = datetime(int(heading[3]), MONTHS[heading[2]], int(heading[1]), tzinfo=timezone.utc)
        if not datetime(2025, 1, 1, tzinfo=timezone.utc) <= date < datetime(2026, 5, 1, tzinfo=timezone.utc):
            continue
        # Parse only eligible day blocks, not the entire large HTML DOM.
        end = headings[i + 1].start() if i + 1 < len(headings) else len(raw)
        soup = BeautifulSoup(raw[heading.end():end], "html.parser")
        for j, entry in enumerate(soup.select("li")):
            links = entry.select("a[href]")
            if len(links) < 3:
                continue
            time = re.search(r"(?<!\d)(\d{1,2}):(\d{2})(?!\d)", entry.get_text(" ", strip=True))
            if not time:
                continue
            stamp = date.replace(hour=int(time[1]), minute=int(time[2]))
            records.append({"edit_id": f"human-rc-{date.date()}-{j}", "site_id": "dse",
                            "label": "human" if links[-1].get_text(strip=True) == "HelmutLeitner" else "unknown",
                            "timestamp_utc": "unknown", "timestamp_local": stamp.replace(tzinfo=None).isoformat(),
                            "timestamp_precision": "minute_local_unverified",
                            "username": links[-1].get_text(strip=True), "page_name": links[1].get_text(strip=True),
                            "text": "unknown", "source_ip": "unknown", "asn": "unknown", "asn_source_url": "unknown",
                            "source_url": "https://wikiservice.at/dse/wiki.cgi?action=rc&days=9999&edits=1",
                            "label_source_url": "https://wikiservice.at/dse/wiki.cgi?HelmutLeitner" if links[-1].get_text(strip=True) == "HelmutLeitner" else "unknown",
                            "context_source_url": "https://wikiservice.at/dse/wiki.cgi?action=rc&days=9999&edits=1",
                            "notes": "Recent-change entry; grouped changes are not expanded into fabricated revisions. Historical text unavailable after deletion; live default template is excluded. Local display timezone unverified; timing comparisons within this source only.",
                            "revision_view_url": urljoin("https://wikiservice.at/dse/", str(links[0]["href"])),
                            "raw_quote": entry.get_text(" ", strip=True)})
    return records


def main() -> None:
    assert "selbst\u00e4ndiger SoftwareEntwickler" in source_text("human_helmut")
    manifest = {r["name"]: r for r in json.loads((ROOT / "raw/manifest.json").read_text(encoding="utf-8"))}
    export_url = manifest["revisions_export"]["url"]
    # The compressed export was fetched once. Split metadata from bodies first.
    revisions = [json.loads(line) for line in gzip.decompress((ROOT / "raw/revisions_export.html").read_bytes()).decode().splitlines()]
    dse = [r for r in revisions if r["wiki"] == "dse"]
    index = [{"edit_id": r["rev_id"], "site_id": r["wiki"], "timestamp_utc": r["time"] or "unknown", "timestamp_local": "unknown",
              "timestamp_precision": "second" if r["time_grade"] in ("reqlog", "rclog") else "unknown",
              "username": r["label"] or "unknown", "page_name": r["name"], "source_url": export_url} for r in dse]
    # No body-based or signature-based selection.
    selected_ids = {r["edit_id"] for r in random.Random(17).sample(sorted(index, key=lambda r: r["edit_id"]), min(100, len(index)))}
    chosen = []
    for record in dse:
        if record["rev_id"] not in selected_ids:
            continue
        chosen.append({"edit_id": record["rev_id"], "site_id": "dse", "label": "agent",
                       "timestamp_utc": record["time"] or "unknown", "timestamp_local": "unknown", "timestamp_precision": "second",
                       "username": record["label"] or "unknown", "page_name": record["name"], "text": record["body"],
                       "source_ip": "unknown", "asn": "unknown", "asn_source_url": "unknown", "source_url": export_url,
                       "label_source_url": "https://collusion.wiki/explorer/download",
                       "context_source_url": export_url,
                       "notes": f"Dataset-attributed positive; weak label, not independently confirmed. Raw IP prefix {record['ip16']} is insufficient for per-edit ASN. Timing grade {record['time_grade']}; source timestamp uncertainty {record['uncertainty_seconds']} seconds. Nominal log times are scored."})
    candidates = human_candidates()
    write_csv(ROOT / "data/human_candidates.csv", EDIT_FIELDS + ["revision_view_url", "raw_quote"], candidates)
    human = [{key: r[key] for key in EDIT_FIELDS} for r in candidates if r["label"] == "human"][:100]
    context = index + [{key: r[key] for key in CONTEXT_FIELDS} for r in candidates]
    write_csv(ROOT / "data/edit_context.csv", CONTEXT_FIELDS, context)
    write_csv(ROOT / "data/edits.csv", EDIT_FIELDS, chosen + human)
    preparation = {"script": "analysis/prepare_edits.py", "source_url": export_url,
                   "dse_index_entries": len(index), "positive_sample": len(chosen),
                   "negative_window_candidates": len(candidates), "documented_human_entries": len(human),
                   "negative_saved_revision_texts": 0,
                   "negative_candidate_years": sorted({r["timestamp_local"][:4] for r in candidates}),
                   "status": "negative set is incomplete; metadata entries are not a saved-revision FP test",
                   "history_source_url": "https://wikiservice.at/dse/wiki.cgi?action=rc&days=9999&edits=1"}
    (ROOT / "data/edit_preparation.json").write_text(json.dumps(preparation, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(preparation))


if __name__ == "__main__":
    main()
