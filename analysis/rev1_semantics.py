"""Acquire a bounded archive check without modifying the frozen source corpus."""

import argparse
import csv
import hashlib
import http.cookiejar
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

from analysis.fetch import ROOT


class ArchiveText(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.visible: list[str] = []
        self.body: list[str] = []
        self.in_body = False
        self.has_body = False

    def handle_starttag(self, tag, attrs):
        if tag == "textarea" and dict(attrs).get("name") == "text":
            self.in_body = self.has_body = True

    def handle_endtag(self, tag):
        if tag == "textarea":
            self.in_body = False

    def handle_data(self, data):
        self.visible.append(data)
        if self.in_body:
            self.body.append(data)


def parsed(body: bytes, encoding: str = "latin1") -> dict:
    parser = ArchiveText()
    parser.feed(body.decode(encoding, errors="strict"))
    visible = "".join(parser.visible)
    text = "".join(parser.body).replace("\r\n", "\n") if parser.has_body else None
    if text is not None and text.startswith(" \n"):
        text = text[2:]
    return {"text": text, "version_1_1_caption": bool(re.search(r"(?:Version|Revision)\s*1\.1\b", visible)),
            "rcs_creation_metadata": bool(re.search(r"description:\s*IP\|[^\n]*\|REV\|1\b", visible)),
            "rcs_history": "revision 1.1" in visible and "description:" in visible,
            "versions": sorted(set(re.findall(r"revision (\d+\.\d+)\b", visible))),
            "challenge": bool(re.search(r"Just a moment|Access Denied|cf-chl-|your access rate is too high|You don't have access", visible, re.I))}


def digest(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def fetch(opener, url: str, destination: Path) -> dict:
    attempts = []
    body = b""
    for _ in range(2):
        stamp = datetime.now(timezone.utc).isoformat()
        try:
            with opener.open(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as response:
                body = response.read()
                code = response.status
                encoding = response.headers.get_content_charset() or "latin1"
            attempts.append({"utc": stamp, "http_status": code, "error": None})
            if 200 <= code < 300 and body:
                break
        except urllib.error.HTTPError as error:
            body = error.read()
            encoding = error.headers.get_content_charset() or "latin1"
            attempts.append({"utc": stamp, "http_status": error.code, "error": str(error)})
        except (OSError, urllib.error.URLError) as error:
            encoding = "latin1"
            attempts.append({"utc": stamp, "http_status": None, "error": str(error)})
    destination.write_bytes(body)
    return {"url": url, "path": destination.relative_to(ROOT).as_posix(), "response_sha256": digest(body),
            "encoding": encoding, "attempts": attempts, "success": bool(attempts[-1]["http_status"] == 200 and body)}


def acquire(root: Path = ROOT) -> dict:
    with (root / "data/fp_set_a.csv").open(encoding="utf-8", newline="") as handle:
        row = next(csv.DictReader(handle))
    directory = root / "evidence/v6/rev1"
    directory.mkdir(parents=True, exist_ok=True)
    jar = http.cookiejar.MozillaCookieJar(str(root / "raw/study_cookie_v3_dse.txt"))
    jar.load(ignore_discard=True, ignore_expires=True)
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    base = row["source_url"].split("?", 1)[0]
    common = {"action": "archive", "id": row["page_name"]}
    urls = {"page": base + "?" + urllib.parse.urlencode({**common, "cmd": "page", "version": "1.1", "edit": "1", "html": "0"}),
            "full": base + "?" + urllib.parse.urlencode({**common, "cmd": "full"})}
    records = {name: fetch(opener, url, directory / (name + ".html")) for name, url in urls.items()}
    seed = {"edit_id": row["edit_id"], "page_name": row["page_name"], "frozen_rev1_text_sha256": row["rev1_text_hash"],
            "requests": records, "frozen_sources": [row["source_url"], row["history_source_url"]]}
    add_version_control(seed, root, opener)
    (directory / "acquisition.json").write_text(json.dumps(seed, indent=2) + "\n", encoding="utf-8", newline="\n")
    return replay(root)


def add_version_control(seed: dict, root: Path, opener) -> None:
    record = seed["requests"]["full"]
    value = parsed((root / record["path"]).read_bytes(), record["encoding"])
    if not record["success"] or value["challenge"] or not value["versions"]:
        return
    latest = max(value["versions"], key=lambda v: tuple(map(int, v.split("."))))
    if latest == "1.1":
        return
    parts = urllib.parse.urlsplit(seed["requests"]["page"]["url"])
    query = dict(urllib.parse.parse_qsl(parts.query))
    query["version"] = latest
    url = urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(query)))
    seed["latest_version"] = latest
    seed["requests"]["latest"] = fetch(opener, url, root / "evidence/v6/rev1/latest.html")


def replay(root: Path = ROOT) -> dict:
    seed = json.loads((root / "evidence/v6/rev1/acquisition.json").read_text(encoding="utf-8"))
    evidence = {}
    for name, record in seed["requests"].items():
        body = (root / record["path"]).read_bytes()
        if digest(body) != record["response_sha256"]:
            raise ValueError("Changed rev-1 HTTP evidence: " + name)
        value = parsed(body, record["encoding"])
        evidence[name] = {**record, **{k: v for k, v in value.items() if k != "text"},
                          "text_sha256": digest(value["text"].encode("utf-8")) if value["text"] is not None else None}
    page, full = evidence["page"], evidence["full"]
    comparable = (page["success"] and full["success"] and not page["challenge"] and not full["challenge"]
                  and page["text_sha256"] is not None and full["text_sha256"] is not None)
    same = page["text_sha256"] == full["text_sha256"] if comparable else None
    return {"status": "MATCH" if same is True else "DIFFER" if same is False else "UNMEASURED",
            "page_name": seed["page_name"], "edit_id": seed["edit_id"], "requests": evidence,
            "creation_body_comparable": comparable, "text_equal": same,
            "page_matches_frozen_rev1": page["text_sha256"] == seed["frozen_rev1_text_sha256"],
            "latest_version": seed.get("latest_version"),
            "requested_versions_have_different_text": page["text_sha256"] != evidence["latest"]["text_sha256"]
                if "latest" in evidence and evidence["latest"]["success"] and not evidence["latest"]["challenge"]
                and evidence["latest"]["text_sha256"] is not None and page["text_sha256"] is not None else None,
            "S1_fp_status": "retained" if same is True else "unmeasured: rev-1 does not return creation text" if same is False
                else "unmeasured: cmd=full does not supply a comparable creation body",
            "scope": "HTTP response hashes are not text hashes. cmd=full may be an RCS history, not creation text. A discrepancy or missing reference does not overwrite published FP counts; the post-hoc audit is recorded alongside."}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--acquire", action="store_true")
    args = parser.parse_args()
    report = acquire() if args.acquire else replay()
    (ROOT / "data/rev1_semantics.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "requests"}))


if __name__ == "__main__":
    main()
