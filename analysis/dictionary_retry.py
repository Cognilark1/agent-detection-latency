"""One bounded post-review dictionary attempt; no signature-based selection."""

import hashlib
import json
from collections import Counter
from datetime import datetime, timezone

from bs4 import BeautifulSoup

from analysis.dataset import write_csv
from analysis.fetch import ROOT
from analysis.fp_acquire import META_FIELDS, commit_manifest, parse_archive, request_raw, session
from analysis.fp_corpus import FIELDS, TARGETS, csv_read, first_body, record_row


def request(name, url, cookie):
    record = request_raw(name, url, cookie)
    commit_manifest([record])
    return record


def main():
    controls = csv_read("fp_set_b1.csv")
    metadata = csv_read("fp_archive_metadata.csv")
    ids = {r["edit_id"] for r in controls}
    meta_ids = {r["edit_id"] for r in metadata}
    before = len(controls)
    targets = []
    for site, original in (("v3_dict_de", "dict_de"), ("v3_dict_en", "dict_en")):
        base = TARGETS[site]
        cookie = session(site)
        index = request("review_" + site + "_index", base + "wiki.cgi?action=index", cookie)
        audit: dict = {"site": site, "source_url": index["url"], "indexed_pages": 0,
                 "histories_examined": 0, "added_n": 0, "rejections": {}, "why_stopped": "index unavailable"}
        targets.append(audit)
        if not index["success"]:
            print(json.dumps(audit), flush=True)
            continue
        soup = BeautifulSoup((ROOT / index["path"]).read_bytes(), "html.parser")
        pages = sorted({str(a["href"]).split("?", 1)[1] for a in soup.select("td.content a[href]")
                        if str(a["href"]).startswith("wiki.cgi?") and "=" not in str(a["href"])})
        audit["indexed_pages"] = len(pages)
        rejected = Counter[str]()
        audit["why_stopped"] = "index exhausted" if len(pages) <= 30 else "registered 30-history limit"
        for page in pages[:30]:
            url = base + "wiki.cgi?action=archive&cmd=full&id=" + page
            token = hashlib.sha256(url.encode()).hexdigest()[:16]
            history = request("review_history_" + token, url, cookie)
            audit["histories_examined"] += 1
            if not history["success"]:
                rejected["failed_history"] += 1
                if history["attempts"][-1].get("challenge"):
                    audit["why_stopped"] = "access limit; target stopped after one retry"
                    break
                continue
            found = parse_archive((ROOT / history["path"]).read_bytes(), original, page, url, history["path"])
            for meta in found:
                if meta["edit_id"] not in meta_ids:
                    metadata.append(meta)
                    meta_ids.add(meta["edit_id"])
            eligible = [r for r in found if r["version"] == "1.1" and r["timestamp_utc"] != "unknown"
                        and r["timestamp_utc"] < "2026-05-01" and r["human_label_source_url"] != "unknown"]
            if not eligible:
                rejected["no_eligible_documented_first_save"] += 1
            for meta in eligible:
                if meta["edit_id"] in ids:
                    rejected["already_in_b1"] += 1
                    continue
                body_record = request("review_body_" + token, meta["revision_source_url"], cookie)
                body = first_body(body_record)
                if body is None:
                    rejected["failed_or_unavailable_saved_body"] += 1
                    if not body_record["success"] and body_record["attempts"][-1].get("challenge"):
                        audit["why_stopped"] = "access limit; target stopped after one retry"
                    continue
                controls.append(record_row(meta, body, body_record, "B1", site))
                ids.add(meta["edit_id"])
                audit["added_n"] += 1
            if audit["why_stopped"].startswith("access limit") or len(controls) >= 30:
                if len(controls) >= 30:
                    audit["why_stopped"] = "registered 30-control target reached"
                break
        audit["rejections"] = dict(rejected)
        print(json.dumps(audit), flush=True)
        if len(controls) >= 30:
            break
    report = {"script": "analysis/dictionary_retry.py", "recorded_utc": datetime.now(timezone.utc).isoformat(),
              "before_n": before, "added_n": len(controls) - before, "achieved_n": len(controls),
              "target_n": 30, "max_histories_per_target": 30, "targets": targets,
              "identity_source_url": "https://wikiservice.at/dse/wiki.cgi?HelmutLeitner",
              "caveat": "Dictionary revision venue is distinct from DSE identity evidence. Shared author/identity provenance prevents an independent human baseline."}
    write_csv(ROOT / "data/fp_set_b1.csv", FIELDS, controls)
    write_csv(ROOT / "data/fp_archive_metadata.csv", META_FIELDS, metadata)
    (ROOT / "data/dictionary_retry.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    path = ROOT / "data/fp_corpus_acquisition.json"
    acquisition = json.loads(path.read_text(encoding="utf-8"))
    acquisition["sets"]["B1"]["n"] = len(controls)
    acquisition["sets"]["B1"]["review_retry"] = "data/dictionary_retry.json"
    acquisition["sets"]["B1"]["why_small"] = "bounded dictionary retry; see data/dictionary_retry.json; shared author/identity evidence with A"
    path.write_text(json.dumps(acquisition, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
