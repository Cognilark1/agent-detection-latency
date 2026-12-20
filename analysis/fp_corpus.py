"""Acquire verified first saves; replay never sends network requests."""

import argparse
import csv
import hashlib
import json
import re
import shutil
from collections import Counter
from datetime import datetime, timezone
from urllib.parse import quote, urlencode

from bs4 import BeautifulSoup

from analysis.dataset import write_csv
from analysis.fetch import ROOT, fetch
from analysis.fp_acquire import BASES, commit_manifest, parse_archive, request_raw, session
from analysis.prepare_edits import EDIT_FIELDS

FIELDS = EDIT_FIELDS + ["set", "engine", "version", "rev1_text_hash", "history_source_url", "label_basis"]
TARGETS = {"v3_dse": "https://prowiki.org/dse/", "v3_dict_de": "https://wikiservice.at/dict/de/",
           "v3_dict_en": "https://wikiservice.at/dict/en/", "v3_dict_es": "https://wikiservice.at/dict/es/"}
BASES.update(TARGETS)
HUMAN = "https://wikiservice.at/dse/wiki.cgi?HelmutLeitner"
API = "https://en.uncyclopedia.co/w/api.php"


def csv_read(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def manifest():
    return json.loads((ROOT / "raw/manifest.json").read_text(encoding="utf-8"))


def cached_fetch(name, url):
    prior = next((r for r in manifest() if r["name"] == name), None)
    if prior and prior["url"] != url:
        return cached_fetch(name + "_" + hashlib.sha256(url.encode()).hexdigest()[:12], url)
    return prior if prior else fetch(name, url)


def archive_request(name, url, cookie):
    prior = next((r for r in manifest() if r["url"] == url and
                  (r["success"] or len(r["attempts"]) >= 2)), None)
    if prior:
        return prior
    record = request_raw(name, url, cookie)
    commit_manifest([record])
    return record


def first_body(record, version="1.1"):
    if not record["success"]:
        return None
    soup = BeautifulSoup((ROOT / record["path"]).read_bytes(), "html.parser")
    # Both language variants occur in the saved responses.
    if not re.search(r"(?:Version|Revision)\s*" + re.escape(version) + r"\b", soup.get_text(" ", strip=True)):
        return None
    textarea = soup.select_one("textarea[name=text]")
    if textarea is None:
        return None
    body = textarea.get_text().replace("\r\n", "\n")
    if body.startswith(" \n"):
        body = body[2:]
    # A nonexistent requested version can produce a version caption and empty textarea.
    return body if body else None


def record_row(meta, body, body_record, name, site=None):
    return {"edit_id": meta["edit_id"], "site_id": site or meta["site_id"], "label": "human",
            "timestamp_utc": meta["timestamp_utc"], "timestamp_local": "unknown", "timestamp_precision": "second",
            "username": meta["username"], "page_name": meta["page_name"], "text": body,
            "source_ip": "unknown", "asn": "unknown", "asn_source_url": "unknown",
            "source_url": body_record["url"], "label_source_url": meta["human_label_source_url"],
            "context_source_url": meta["source_url"],
            "notes": "Pre-cohort saved first revision. Human account evidence is independent of signatures; manual authorship remains unverified.",
            "set": name, "engine": "ProWiki", "version": "1.1",
            "rev1_text_hash": hashlib.sha256(body.encode("utf-8")).hexdigest(),
            "history_source_url": meta["source_url"],
            "label_basis": "pre-incident first save + independently documented human account; single-author selected control"}


def prior_candidates(site):
    cutoff = "2026-05-11" if site == "dse" else "2026-05-01"
    return [r for r in csv_read("fp_archive_metadata.csv") if r["site_id"] == site and
            r["version"] == "1.1" and r["timestamp_utc"] != "unknown" and r["timestamp_utc"] < cutoff and
            r["human_label_source_url"] != "unknown"]


def acquire_prowiki(site, name, candidates, limit=100):
    cookie = session(site)
    output, rejected = [], Counter[str]()
    for meta in sorted(candidates, key=lambda r: r["page_name"]):
        url = TARGETS[site] + "wiki.cgi?" + urlencode(
            {"action": "archive", "id": meta["page_name"], "cmd": "page", "version": "1.1", "edit": "1", "html": "0"}, encoding="latin1")
        token = hashlib.sha256(url.encode()).hexdigest()[:16]
        record = archive_request("v3_body_" + token, url, cookie)
        body = first_body(record)
        if body is None:
            rejected["failed_or_unavailable_saved_body"] += 1
            if not record["success"] and record["attempts"][-1].get("challenge"):
                rejected["target_stopped_on_access_limit"] += 1
                break
            continue
        output.append(record_row(meta, body, record, name, "dse" if name == "A" else site))
        if len(output) % 20 == 0:
            print(json.dumps({"set": name, "target": site, "verified": len(output)}), flush=True)
        if len(output) >= limit:
            break
    return output, {"set": name, "target": site, "source_url": TARGETS[site] + "wiki.cgi?action=index",
                    "candidate_n": len(candidates), "n": len(output), "rejections": dict(rejected),
                    "why_small": "target reached" if len(output) >= limit else
                                 "access limit prevents exhaustion" if rejected["target_stopped_on_access_limit"] else
                                 "exhausted independently attributed first-save candidates; unknown authors excluded"}


def spanish_candidates():
    record = cached_fetch("v3_dict_es_index", TARGETS["v3_dict_es"] + "wiki.cgi?action=index")
    if not record["success"]:
        return [], "index unavailable"
    soup = BeautifulSoup((ROOT / record["path"]).read_bytes(), "html.parser")
    pages = sorted({str(a["href"]).split("?", 1)[1] for a in soup.select('td.content a[href]')
                    if str(a["href"]).startswith("wiki.cgi?") and "=" not in str(a["href"])})
    cookie = session("v3_dict_es")
    found: list[dict] = []
    for page in pages:
        url = TARGETS["v3_dict_es"] + "wiki.cgi?action=archive&cmd=full&id=" + page
        token = hashlib.sha256(url.encode()).hexdigest()[:16]
        record = archive_request("v3_es_history_" + token, url, cookie)
        if not record["success"]:
            return found, "archive access failed; remaining index not examined"
        meta = parse_archive((ROOT / record["path"]).read_bytes(), "v3_dict_es", page, url, record["path"])
        found.extend(r for r in meta if r["version"] == "1.1" and r["timestamp_utc"] != "unknown" and
                     r["timestamp_utc"] < "2026-05-01" and r["human_label_source_url"] != "unknown")
        if len(found) >= 100:
            return found, "100 independently attributed candidates located"
    return found, "index exhausted; independently attributed first revisions absent or insufficient"


def api_record(name, params):
    url = API + "?" + urlencode({"action": "query", "format": "json", **params})
    record = cached_fetch(name, url)
    if not record["success"]:
        return record, {}
    value = json.loads((ROOT / record["path"]).read_text(encoding="utf-8"))
    return record, value


def acquire_mediawiki():
    output: list[dict] = []
    rejected = Counter[str]()
    index = cached_fetch("v3_b2_api", API + "?action=query&format=json&list=allpages&aplimit=100")
    if not index["success"]:
        return [], {"set": "B2", "source_url": index["url"], "n": 0, "why_small": "index unavailable"}
    index_data = json.loads((ROOT / index["path"]).read_text(encoding="utf-8"))
    pages = index_data["query"]["allpages"]
    candidate_n = len(pages)
    offset = 0
    while offset < len(pages) and len(output) < 100:
        available = []
        # This older MediaWiki API permits rvdir/rvlimit on one page only.
        for page in pages[offset:offset + 25]:
            record, value = api_record(f"v3_b2_single_revision_{page['pageid']}", {
            "pageids": str(page["pageid"]), "prop": "revisions",
            "rvprop": "ids|timestamp|user|content", "rvslots": "main", "rvdir": "newer", "rvlimit": "1",
            "rvstart": "1970-01-01T00:00:00Z", "rvend": "2026-04-30T23:59:59Z"})
            if value.get("error"):
                rejected["api_error_" + value["error"]["code"]] += 1
                continue
            for found in value.get("query", {}).get("pages", {}).values():
                found["_body_source_url"] = record["url"]
                available.append(found)
        names = sorted({r["user"] for p in available for r in p.get("revisions", []) if "anon" not in r and "user" in r})
        users_record, users = api_record(f"v3_b2_users_{offset}", {"list": "users", "ususers": "|".join(names), "usprop": "groups"}) if names else (record, {})
        by_user = {u["name"]: u for u in users.get("query", {}).get("users", [])}
        for page in available:
            for rev in page.get("revisions", []):
                user = by_user.get(rev.get("user"), {})
                if not user or not user.get("userid") or "anon" in rev or "missing" in user or "invalid" in user or "bot" in user.get("groups", []):
                    rejected["anonymous_missing_or_bot_account"] += 1
                    continue
                body = rev.get("slots", {}).get("main", {}).get("*")
                if body is None:
                    rejected["hidden_or_missing_text"] += 1
                    continue
                url = "https://en.uncyclopedia.co/wiki/" + quote(page["title"].replace(" ", "_"), safe="") + "?oldid=" + str(rev["revid"])
                output.append({"edit_id": "uncyclopedia:" + str(rev["revid"]), "site_id": "uncyclopedia", "label": "human",
                               "timestamp_utc": rev["timestamp"], "timestamp_local": "unknown", "timestamp_precision": "second",
                               "username": rev["user"], "page_name": page["title"], "text": body, "source_ip": "unknown",
                               "asn": "unknown", "asn_source_url": "unknown", "source_url": url,
                               "label_source_url": users_record["url"], "context_source_url": page["_body_source_url"],
                               "notes": "Pre-cohort oldest available revision. Registered account currently lacks bot group; manual authorship and historical bot status unverified.",
                               "set": "B2", "engine": "MediaWiki", "version": str(rev["revid"]),
                               "rev1_text_hash": hashlib.sha256(body.encode("utf-8")).hexdigest(), "history_source_url": page["_body_source_url"],
                               "label_basis": "pre-incident registered non-bot account proxy; not independently verified manual human edit"})
        if not record["success"]:
            rejected["api_access_failed"] += 1
            break
        offset += 25
        if offset >= len(pages) and len(output) < 100 and index_data.get("continue", {}).get("apcontinue"):
            params = {"list": "allpages", "aplimit": "100", "apcontinue": index_data["continue"]["apcontinue"]}
            more, index_data = api_record(f"v3_b2_index_page_{offset}", params)
            if not more["success"] or index_data.get("error"):
                rejected["index_continuation_failed"] += 1
                break
            pages.extend(index_data.get("query", {}).get("allpages", []))
            candidate_n = len(pages)
    return output[:100], {"set": "B2", "source_url": index["url"], "candidate_pages": candidate_n, "n": min(100, len(output)),
                          "rejections": dict(rejected), "why_small": "target reached" if len(output) >= 100 else "index exhausted or access failed; anonymous/bot/unavailable/new pages excluded",
                          "failed_method": "Multi-page revision query returned invalidparammix and zero rows; switched to single-page revision requests. Raw error responses retained.",
                          "sampling": "Original unrestricted alphabetical index and continuation. Stop at 100 eligible source-labelled controls. The later prefix-A alternative is archived and unused; the original run had completed before any interruption. No sample was selected on FP rates.",
                          "label_caveat": "Non-bot membership is a proxy, not proof of human authorship. First available revision need not be page creation."}


def acquire():
    prior = ROOT / "docs/history/v2_before_v3"
    prior.mkdir(exist_ok=True)
    for name in ("fp_set_a.csv", "fp_set_b.csv", "fp_rates_a.csv", "fp_rates_b.csv", "notice_events.csv", "sites.csv"):
        if not (prior / name).exists():
            shutil.copyfile(ROOT / "data" / name, prior / name)
    for name in ("results.json", "acceptance.json", "WRITEUP.md"):
        if not (prior / name).exists():
            shutil.copyfile(ROOT / name, prior / name)
    probes = [{"method": "browse revision=1", "set": "A", "source_url": "https://prowiki.org/dse/wiki.cgi?action=browse&id=HelmutLeitner&revision=1",
               "n": 0, "why": "identical bytes to current body, including post-incident additions; parameter ignored"},
              {"method": "browse oldid=1", "set": "A", "source_url": "https://prowiki.org/dse/wiki.cgi?action=browse&id=HelmutLeitner&oldid=1",
               "n": 0, "why": "returns current content; no historical revision evidence"},
              {"method": "RCS documented archive fallback", "set": "A", "source_url": "https://www.prowiki.org/prowiki/wiki.cgi?Command/ActionArchive",
               "why": "retrieve version 1.1 only if history lists it and nonempty saved body is recovered; HelmutLeitner page's missing 1.1 excluded"}]
    a, audit_a = acquire_prowiki("v3_dse", "A", prior_candidates("dse"))
    b1: list[dict] = []
    targets: list[dict] = []
    for site, original in (("v3_dict_de", "dict_de"), ("v3_dict_en", "dict_en"), ("v3_dict_es", None)):
        candidates, reason = (prior_candidates(original), "frozen independently attributed archive metadata") if original else spanish_candidates()
        found, audit = acquire_prowiki(site, "B1", candidates, 100 - len(b1))
        audit["metadata_method"] = reason
        b1.extend(found)
        targets.append(audit)
        if len(b1) >= 100:
            break
    b2, audit_b2 = acquire_mediawiki()
    acquisition = {"version": 3, "script": "analysis/fp_corpus.py", "recorded_utc": datetime.now(timezone.utc).isoformat(),
                   "methods": probes, "sets": {"A": audit_a, "B1": {"n": len(b1), "targets": targets,
                   "why_small": "see ordered target logs; no pooling with MediaWiki"}, "B2": audit_b2},
                   "label_caveat": "A/B1 use independently documented human accounts. B2 uses weaker registered non-bot proxies. No date alone proves manual human authorship.",
                   "s3_caveat": "Isolated first saves lack complete site chronology; do not infer a zero cadence FP rate."}
    for name, data in (("a", a), ("b1", b1), ("b2", b2)):
        write_csv(ROOT / f"data/fp_set_{name}.csv", FIELDS, data)
    (ROOT / "data/fp_corpus_acquisition.json").write_text(json.dumps(acquisition, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(acquisition, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--fetch-b2", action="store_true")
    args = parser.parse_args()
    if args.fetch_b2:
        b2, audit = acquire_mediawiki()
        write_csv(ROOT / "data/fp_set_b2.csv", FIELDS, b2)
        path = ROOT / "data/fp_corpus_acquisition.json"
        acquisition = json.loads(path.read_text(encoding="utf-8"))
        acquisition["sets"]["B2"] = audit
        acquisition["recorded_utc"] = datetime.now(timezone.utc).isoformat()
        path.write_text(json.dumps(acquisition, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(audit, indent=2))
    elif args.fetch:
        acquire()
    else:
        acquisition = json.loads((ROOT / "data/fp_corpus_acquisition.json").read_text(encoding="utf-8"))
        for name in ("A", "B1", "B2"):
            data = csv_read(f"fp_set_{name.lower()}.csv")
            assert len(data) == acquisition["sets"][name]["n"]
            assert all(r["rev1_text_hash"] == hashlib.sha256(r["text"].encode("utf-8")).hexdigest() for r in data)
        print(json.dumps({"version": 3, "verified_frozen_sets": {n: acquisition["sets"][n]["n"] for n in ("A", "B1", "B2")}}))


if __name__ == "__main__":
    main()
