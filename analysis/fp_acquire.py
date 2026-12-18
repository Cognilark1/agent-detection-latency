"""Read archive metadata before fetching sampled, explicitly versioned bodies."""

import argparse
import hashlib
import http.cookiejar
import json
import random
import re
import subprocess
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Any

from bs4 import BeautifulSoup

from analysis.dataset import write_csv
from analysis.fetch import ROOT, write_sources
from analysis.prepare_edits import EDIT_FIELDS

BASES = {"dse": "https://wikiservice.at/dse/", "dict_de": "https://wikiservice.at/dict/de/",
         "dict_en": "https://wikiservice.at/dict/en/"}
INDEXES = {"dse": "fp_a_index", "dict_de": "fp_b_de_index", "dict_en": "fp_b_en_index"}
HUMAN_SOURCE = "https://wikiservice.at/dse/wiki.cgi?HelmutLeitner"
META_FIELDS = ["edit_id", "site_id", "version", "page_name", "timestamp_utc", "username",
               "source_url", "revision_source_url", "archive_raw", "human_label_source_url"]


def session(site: str) -> str:
    """Set this study's display preferences. Never edit a wiki page."""
    path = ROOT / f"raw/study_cookie_{site}.txt"
    if path.exists():
        return str(path)
    jar = http.cookiejar.MozillaCookieJar(str(path))
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    opener.addheaders = [("User-Agent", "detection-latency-study/1.0")]
    for attempt in range(2):
        try:
            with opener.open(BASES[site] + "wiki.cgi?action=archive&id=Context", timeout=25) as response:
                soup = BeautifulSoup(response.read(), "html.parser")
            form = soup.find("form")
            if form is None:
                raise ValueError("No display-preference form")
            fields = {str(i["name"]): str(i.get("value", "")) for i in form.select("input[name]")
                      if i.get("type") not in ("checkbox", "submit")}
            fields.update(p_username="DetectionLatencyStudy", p_tzoffset="0", save="save preferences")
            if fields.get("action") != "form_editprefs":
                raise ValueError("Unexpected form action; no mutation sent")
            request = urllib.request.Request(BASES[site] + "wiki.cgi", data=urllib.parse.urlencode(fields).encode())
            with opener.open(request, timeout=25) as response:
                body = response.read()
            if b"DetectionLatencyStudy" not in body:
                raise ValueError("Study preference was not stored")
            jar.save(ignore_discard=True, ignore_expires=True)
            return str(path)
        except (OSError, ValueError):
            if attempt:
                return "unknown"
    return "unknown"


def request_raw(name: str, url: str, cookie: str) -> dict:
    target = ROOT / "raw" / f"{name}.html"
    manifest_path = ROOT / "raw/manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    prior = next((r for r in manifest if r["name"] == name and r["url"] == url), None)
    if prior is not None and (prior["success"] or len(prior["attempts"]) >= 2):
        return prior
    attempts = list(prior["attempts"]) if prior else []
    body = target.read_bytes() if target.exists() else b""
    ok = False
    for _ in range(2 - len(attempts)):
        stamp = datetime.now(timezone.utc).isoformat()
        command = ["curl.exe", "-sSL", "--fail-with-body", "--connect-timeout", "8", "--max-time", "25",
                   "-A", "detection-latency-study/1.0", "-o", str(target), "-w", "%{http_code}"]
        if cookie != "unknown":
            command += ["--cookie", cookie]
        result = subprocess.run(command + [url], capture_output=True, text=True, check=False)
        body = target.read_bytes() if target.exists() else b""
        challenge = bool(re.search(rb"<title>\s*(Just a moment|Access Denied)|cf-chl-|your access rate is too high|You don't have access to this WikiWeb", body, re.I))
        ok = result.returncode == 0 and result.stdout.startswith("2") and bool(body) and not challenge
        attempts.append({"fetch_utc": stamp, "http_status": result.stdout, "exit_code": result.returncode,
                         "success": ok, "challenge": challenge, "error": "Rate-limit/permission page" if challenge else result.stderr.strip()})
        if ok:
            break
        if challenge and len(attempts) < 2:
            time.sleep(30)
    return {"name": name, "url": url, "path": target.relative_to(ROOT).as_posix(), "success": ok,
            "attempts": attempts, "sha256": hashlib.sha256(body).hexdigest() if body else None}


def pages(site: str) -> list[str]:
    soup = BeautifulSoup((ROOT / f"raw/{INDEXES[site]}.html").read_bytes(), "html.parser")
    # The index's page links have no action assignment. Navigation is excluded.
    return sorted({str(a["href"]).split("?", 1)[1] for a in soup.select("a[href]")
                   if str(a["href"]).startswith("wiki.cgi?") and "=" not in str(a["href"])
                   and (site == "dse" or a.find_parent("td", class_="content") is not None)})


def parse_archive(body: bytes, site: str, page: str, url: str, raw_path: str) -> list[dict]:
    soup = BeautifulSoup(body, "html.parser")
    text = soup.get_text()
    records = []
    for match in re.finditer(r"(?m)^revision (\d+\.\d+)\b(.*?)(?=^-{20,}|^={20,}|\Z)", text, re.S):
        block, version = match[2], match[1]
        meta = re.search(r"(?m)^IP\|([^\n]*)", block)
        if meta is None and version == "1.1":
            # RCS stores first-version save metadata in the file description.
            meta = re.search(r"description:\s*IP\|([^\n]*)", text)
        if meta is None:
            continue
        bits = ("IP|" + meta[1]).strip().split("|")
        fields = dict(zip(bits[::2], bits[1::2]))
        stamp = fields.get("TS", "unknown")
        try:
            date = datetime.fromtimestamp(int(stamp), timezone.utc).isoformat()
        except (ValueError, OverflowError):
            date = "unknown"
        # RCS checkout time is archival time, not original edit time. TS is the saved page clock.
        username = fields.get("NAME") or fields.get("PREF") or "unknown"
        ident = f"{site}:{page}:{version}"
        revision = BASES[site] + "wiki.cgi?" + urllib.parse.urlencode(
            {"action": "archive", "id": urllib.parse.unquote(page, encoding="latin1"),
             "cmd": "page", "version": version, "edit": "1", "html": "0"}, encoding="latin1")
        records.append({"edit_id": ident, "site_id": site, "version": version,
                        "page_name": urllib.parse.unquote(page, encoding="latin1").replace("_", " "),
                        "timestamp_utc": date, "username": username, "source_url": url,
                        "revision_source_url": revision, "archive_raw": raw_path,
                        "human_label_source_url": HUMAN_SOURCE if username == "HelmutLeitner" else "unknown"})
    return records


def commit_manifest(records: list[dict]) -> None:
    path = ROOT / "raw/manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    names = {r["name"] for r in records}
    manifest = [r for r in manifest if r["name"] not in names] + records
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    write_sources(manifest)


def acquire() -> None:
    records, metadata, scan = [], [], []
    for site in BASES:
        cookie = session(site)
        candidates = pages(site)
        if site == "dse":
            # Deleted pages are absent from index but present in the dated RC metadata.
            candidates = sorted(set(candidates) | {"MikeBoehnisch", "MikeB%f6hnisch"})
        def one(page: str, *, current_site=site, current_cookie=cookie) -> tuple[dict, list[dict]]:
            token = hashlib.sha256(page.encode()).hexdigest()[:16]
            name = f"fp_archive_{current_site}_{token}"
            url = BASES[current_site] + "wiki.cgi?action=archive&cmd=full&id=" + page.replace(" ", "%20")
            record = request_raw(name, url, current_cookie)
            rows = parse_archive((ROOT / record["path"]).read_bytes(), current_site, page, url, record["path"]) if record["success"] else []
            return record, rows
        with ThreadPoolExecutor(max_workers=1) as pool:
            for index, (record, found) in enumerate(pool.map(one, candidates), 1):
                records.append(record)
                metadata.extend(found)
                if index % 200 == 0:
                    print(json.dumps({"site": site, "archives_checked": index, "metadata_records": len(metadata)}), flush=True)
        scan.append({"site_id": site, "indexed_pages": len(pages(site)), "archives_requested": len(candidates),
                     "successful_fetches": sum(r["success"] for r in records if r["name"].startswith(f"fp_archive_{site}_")),
                     "source_url": BASES[site] + "wiki.cgi?action=index"})
    commit_manifest(records)
    write_csv(ROOT / "data/fp_archive_metadata.csv", META_FIELDS, metadata)
    (ROOT / "data/fp_archive_scan.json").write_text(json.dumps(scan, indent=2) + "\n", encoding="utf-8")
    sample(metadata)


def sample(metadata: list[dict], *, fetch_bodies: bool = True) -> None:
    records: list[dict] = []
    audit: dict[str, Any] = {"script": "analysis/fp_acquire.py", "scan": "data/fp_archive_scan.json", "sets": {}}
    manifest = json.loads((ROOT / "raw/manifest.json").read_text(encoding="utf-8"))
    for name, sites in (("a", {"dse"}), ("b", {"dict_de", "dict_en"})):
        known = [r for r in metadata if r["site_id"] in sites and r["human_label_source_url"] != "unknown"
                 and r["timestamp_utc"] != "unknown"]
        eligible = [r for r in known if "2025-01-01" <= r["timestamp_utc"] < "2026-05-01"] if name == "a" else [r for r in known if r["timestamp_utc"] < "2026-05-01"]
        chosen = random.Random(17).sample(sorted(eligible, key=lambda r: r["edit_id"]), min(100, len(eligible)))
        output = []
        for row in chosen:
            token = hashlib.sha256(row["edit_id"].encode()).hexdigest()[:16]
            record = next((r for r in manifest if r["success"] and r["url"] == row["revision_source_url"]), None)
            if record is None and fetch_bodies:
                time.sleep(1)
                record = request_raw(f"fp_body_{name}_{token}", row["revision_source_url"], session(row["site_id"]))
                records.append(record)
            if record is None or not record["success"]:
                continue
            soup = BeautifulSoup((ROOT / record["path"]).read_bytes(), "html.parser") if record["success"] else None
            body = soup.select_one("textarea") if soup else None
            if soup is None or body is None or f"Revision {row['version']}" not in soup.get_text(" ", strip=True):
                continue
            original = body.get_text().replace("\r\n", "\n")
            # ProWiki's textarea wrapper inserts a space and newline before its body.
            if original.startswith(" \n"):
                original = original[2:]
            output.append({"edit_id": row["edit_id"], "site_id": row["site_id"], "label": "human",
                           "timestamp_utc": row["timestamp_utc"], "timestamp_local": "unknown", "timestamp_precision": "second",
                           "username": row["username"], "page_name": row["page_name"], "text": original,
                           "source_ip": "unknown", "asn": "unknown", "asn_source_url": "unknown",
                           "source_url": row["revision_source_url"], "label_source_url": row["human_label_source_url"],
                           "context_source_url": row["source_url"],
                           "notes": "Versioned archive body; original save clock from archive TS. Textarea wrapper space/newline removed once; no other stripping. Human account documented independently; manual authorship of every save is unverified. Full IP in archive is not ASN evidence."})
        write_csv(ROOT / f"data/fp_set_{name}.csv", EDIT_FIELDS, output)
        dates = [r["timestamp_utc"] for r in output]
        audit["sets"][name.upper()] = {"eligible_known_human_revisions": len(eligible), "sampled": len(chosen),
                                      "saved_human_revisions": len(output), "target": 100,
                                      "unique_authors": len({r["username"] for r in output}),
                                      "distinct_pages": len({(r["site_id"], r["page_name"]) for r in output}),
                                      "unavailable_sampled_bodies": len(chosen) - len(output),
                                      "first_date": min(dates) if dates else "unknown", "last_date": max(dates) if dates else "unknown",
                                      "source_urls": [BASES[s] + "wiki.cgi?action=index" for s in sorted(sites)],
                                      "status": "undersized" if len(output) < 50 else "sample acquired"}
    commit_manifest(records)
    (ROOT / "data/fp_acquisition.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(audit), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    if args.fetch:
        acquire()
    else:
        import csv
        metadata = list(csv.DictReader((ROOT / "data/fp_archive_metadata.csv").open(encoding="utf-8")))
        manifest = json.loads((ROOT / "raw/manifest.json").read_text(encoding="utf-8"))
        scan = []
        for site in BASES:
            records = [r for r in manifest if r["name"].startswith(f"fp_archive_{site}_")]
            scan.append({"site_id": site, "indexed_pages": len(pages(site)), "archives_requested": len(records),
                         "successful_fetches": sum(r["success"] for r in records),
                         "failed_fetches": sum(not r["success"] for r in records),
                         "parsed_saved_revisions": sum(r["site_id"] == site for r in metadata),
                         "source_url": BASES[site] + "wiki.cgi?action=index",
                         "script": "analysis/fp_acquire.py", "caveat": "Counts include original archive requests and all verified metadata sources. Failed responses are excluded."})
        (ROOT / "data/fp_archive_scan.json").write_text(json.dumps(scan, indent=2) + "\n", encoding="utf-8")
        sample(metadata, fetch_bodies=False)


if __name__ == "__main__":
    main()
