"""Build the inventory from archived HTML; keep missing values explicit."""

import csv
import io
import json
import re
from datetime import datetime, timezone
from urllib.parse import urlparse
from typing import Any

from bs4 import BeautifulSoup

from analysis.fetch import ROOT, SOURCES

FIELDS = ["site_id", "domain", "platform_type", "first_footprint_utc",
          "footprint_source_url", "first_notice_utc", "notice_source_url",
          "noticer", "n_edits", "confidence", "notes", "operator_deletion_start", "operator_deletion_source_url",
          "operator_awareness_start", "operator_awareness_source_url", "awareness_to_disclosure_days"]
PLATFORMS = {"wiki": "wiki", "pastebin": "pastebin", "URL shortener": "shortener",
             "package registry": "registry"}
DOMAIN_ALIASES = {
    "dse": "DSEWiki", "probier": "Probier", "fractal": "Fractal", "dorfwiki": "DorfWiki",
    "usemod": "usemod.org", "prowiki.org_wiki4d": "Wiki4D",
    "wikiservice.at_user_milk": "Milk\u2019s Wiki", "wikiservice.at_dict_sm": "Dictionary Samoan",
    "wikiservice.at_demo": "DemoWiki", "wikiservice.at_gruender": "Gr\u00fcnderWiki",
    "ludism.org": "Ludism", "tmcleod.org_apchem": "tmcleod.org/AP Chemistry",
    "texteditors.org": "texteditors.org", "publictestwiki": "publictestwiki.com",
    "uncyclopedia": "Uncyclopedia",
}
# These are manually inspected source mappings, not the requester's CSV.
NOTICE_MAP = {
    "tmcleod.org_apchem": ("notice_tmcleod", "tmcleod.org", "community"),
    "texteditors.org": ("notice_tmcleod", "texteditors.org", "community"),
    "rmn.re": ("notice_rmn", "rmn.re/admin", "community"),
    "vanderbi.lt": ("notice_rmn", "vanderbi.lt", "community"),
    "wikiservice.at_user_milk": ("notice_milk", "wikiservice.at/user/milk", "community"),
    "rubygems.org": ("notice_milk", "rubygems.org", "community"),
    "anna.fyi": ("notice_anna", "anna.fyi", "community"),
    "pastebin.k4be.pl": ("notice_anna", "pastebin.k4be.pl", "community"),
    "bitily.in_MYLABI": ("notice_bitily", "bitily.in/MYLABI", "community"),
    "wikiservice.at_demo": ("notice_bitily", "wikiservice.at/demo", "community"),
    "wikiservice.at_gruender": ("notice_bitily", "wikiservice.at/gruender", "community"),
    "uoft.me": ("notice_uoft", "uoft.me", "community"),
    "is.gd": ("notice_uoft", "is.gd", "community"),
}
HN_MAP = {"dse": ("v3_hn_49563657", "wikiservice.at&#x2F;dse"),
          "fractal": ("v3_hn_49563657", "wikiservice.at&#x2F;fractal"),
          "probier": ("v3_hn_49563657", "wikiservice.at&#x2F;probier"),
          "paste.linuxiarz.pl": ("hn_paste_notice", "paste.linuxiarz.pl"),
          "ludism.org": ("hn_paste_notice", "ludism.org"),
          "prowiki.org_wiki4d": ("hn_wiki4d_notice", "prowiki.org")}


def soup_for(name: str) -> BeautifulSoup:
    return BeautifulSoup((ROOT / "raw" / f"{name}.html").read_bytes(), "html.parser")


def source_text(name: str) -> str:
    soup = soup_for(name)
    for tag in soup(["script", "style"]):
        tag.decompose()
    return " ".join(soup.get_text(" ", strip=True).split())


def x_notice(soup: BeautifulSoup, expected_url: str, marker: str) -> tuple[str, str] | None:
    """Bind the focal post's text and expanded links to its own timestamp."""
    canonical = soup.select_one('meta[property="og:url"]')
    published = soup.select_one('meta[property="article:published_time"]')
    if canonical is None or published is None or canonical.get("content") != expected_url:
        return None
    try:
        stamp = datetime.fromisoformat(str(published["content"]).replace("Z", "+00:00"))
    except (ValueError, KeyError):
        return None
    if stamp.tzinfo is None:
        return None
    for tag in soup(["script", "style"]):
        tag.decompose()
    # This archived X layout uses text-lead only for the focal post. Replies
    # and quoted posts use smaller text. Duplicate SSR copies must agree.
    quotes = set()
    for block in soup.select('div.text-lead[dir="auto"][lang]'):
        text = " ".join(block.get_text(" ", strip=True).split())
        links = " ".join(str(a["title"]) for a in block.select("a[title]"))
        quotes.add(text + " | expanded links: " + links)
    if len(quotes) != 1:
        return None
    quote = quotes.pop()
    if marker not in quote:
        return None
    return stamp.astimezone(timezone.utc).isoformat(), quote


def unverified_pointer(site_id: str, quote: str) -> bool:
    # In the retained Timothee post, Bitily is explicitly in the unverified
    # pointer list. DemoWiki and GruenderWiki occur in the confirmed section.
    return site_id == "bitily.in_MYLABI" and "not verified by me" in quote


def write_csv(path, fields: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(exist_ok=True)
    handle = io.StringIO(newline="")
    writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    content = handle.getvalue()
    if path.name in ("sites.csv", "notice_events.csv") and path.parent.name == "data" and path.exists():
        if path.read_text(encoding="utf-8") != content:
            raise ValueError(f"Replay would alter frozen evidence: {path}")
        return
    path.write_text(content, encoding="utf-8", newline="\n")


def main() -> None:
    manifest = {r["name"]: r for r in json.loads((ROOT / "raw/manifest.json").read_text(encoding="utf-8"))}
    assert manifest["explorer_sites"]["success"]
    coverage_rows = list(csv.DictReader((ROOT / "raw/site_coverage.html").read_text(encoding="utf-8").splitlines()))
    domains = {r["site"]: urlparse(r["canonical_url"]).netloc for r in coverage_rows}
    report_text = source_text("collusion")
    assert "4 September 2026" in report_text
    rows = []
    evidence = []
    for tag in soup_for("explorer_sites").select('[data-testid="site-row"]'):
        site_id = str(tag["href"])
        date_tag = tag.select_one(".row-date")
        first = re.search(r"\d{4}-\d{2}-\d{2}", date_tag.get_text()) if date_tag else None
        first_date = first[0] if first else "unknown"
        credit_tag = tag.select_one(".row-credit")
        credit = credit_tag.get_text(" ", strip=True) if credit_tag else "unknown"
        platform_tag = tag.select_one(".row-wiki")
        count_tag = tag.select_one(".row-n")
        assert platform_tag is not None and count_tag is not None
        detail_name = "site_" + site_id.replace(".", "_")
        detail_url = manifest[detail_name]["url"]
        domain = domains.get(DOMAIN_ALIASES.get(site_id, ""), site_id.replace("_", "/").split("/")[0])
        notice = "unknown"
        notice_url = "unknown"
        noticer = "unknown"
        notice_quote = "unknown"
        candidate_date = candidate_url = candidate_quote = "unknown"
        notes = ["first footprint: beginning of explorer date range; day precision" if first else "first footprint unknown; requested right-censored convention",
                 f"explorer discovery credit: {credit}",
                 "noticer means earliest located public disclosure; search is incomplete"]
        if site_id in HN_MAP:
            name, marker = HN_MAP[site_id]
            item = json.loads((ROOT / "raw" / f"{name}.html").read_text(encoding="utf-8"))
            if manifest[name]["success"] and marker in item["text"]:
                notice = datetime.fromtimestamp(item["time"], timezone.utc).date().isoformat()
                notice_url = f"https://news.ycombinator.com/item?id={item['id']}"
                noticer = "community"
                notice_quote = item["text"]
                notes.append(f"official HN API timestamp {item['time']}; notice normalized to UTC day; raw {name}.html")
        elif site_id in NOTICE_MAP:
            name, marker, category = NOTICE_MAP[site_id]
            post = x_notice(soup_for(name), manifest[name]["url"], marker)
            if manifest[name]["success"] and post is not None:
                published, quote = post
                if unverified_pointer(site_id, quote):
                    candidate_date, candidate_url, candidate_quote = published, manifest[name]["url"], quote
                    notes.append(f"EXCLUDED unverified public pointer: {published}; source {candidate_url}; author explicitly says not verified by me. Not a located disclosure that the site was used.")
                else:
                    notice = datetime.fromisoformat(published).date().isoformat()
                    notice_url = manifest[name]["url"]
                    noticer, notice_quote = category, quote
                    notes.append(f"X focal post and article:published_time UTC {published}; normalized to UTC day")
        elif "report authors" in credit:
            # The current explorer attributes this site to the original authors.
            # Preserve the requested day anchor, explicitly as an approximation.
            notice = "2026-09-04"
            notice_url = SOURCES["collusion"]
            noticer = "report_authors"
            notice_quote = "4 September 2026"
            notes.append("ANCHOR: report publication date plus explorer author attribution; site-specific first disclosure not established; Reuters fetch failed twice")
        if notice == "unknown":
            notes.append("notice unknown: no validated dated site-specific disclosure; Reuters is unavailable")
        row: dict[str, Any] = {
            "site_id": site_id, "domain": domain,
            "platform_type": PLATFORMS.get(platform_tag.get_text(strip=True), "other"),
            "first_footprint_utc": first_date, "footprint_source_url": SOURCES["explorer_sites"],
            "first_notice_utc": notice, "notice_source_url": notice_url, "noticer": noticer,
            "n_edits": int(count_tag.get_text().replace(",", "")),
            "confidence": "low" if not first or notice == "unknown" else "medium",
            "notes": "; ".join(notes),
            "operator_deletion_start": "unknown", "operator_deletion_source_url": "unknown",
            "operator_awareness_start": "unknown", "operator_awareness_source_url": "unknown",
            "awareness_to_disclosure_days": "unknown",
        }
        if site_id == "dse":
            assert "A human moderator noticed the agent spam posts on June 2nd, at 23:24 UTC" in report_text
            assert "changelog of the entire website overwritten with link dumps and repair it" in report_text
            row["operator_awareness_start"] = "2026-06-02"
            row["operator_awareness_source_url"] = SOURCES["collusion"]
            row["awareness_to_disclosure_days"] = (datetime.fromisoformat("2026-09-04") - datetime.fromisoformat(row["operator_awareness_start"])).days
            row["notes"] += "; Operator repair observed 2026-06-02T23:24:00Z; first deletion date not established. Awareness is content response, not attribution to agents."
        rows.append(row)
        evidence.append({"site_id": site_id, "source_url": detail_url,
                         "inventory_source_url": SOURCES["explorer_sites"],
                         "domain_source_url": manifest["site_coverage"]["url"] if site_id in DOMAIN_ALIASES else detail_url,
                         "footprint_quote": date_tag.get_text(strip=True) if date_tag else "unknown",
                         "discovery_quote": credit, "notice_source_url": notice_url,
                         "notice_quote": notice_quote, "notice_candidate_date": candidate_date,
                         "notice_candidate_source_url": candidate_url, "notice_candidate_quote": candidate_quote})
    assert len(rows) == 30 and len({r["site_id"] for r in rows}) == 30
    write_csv(ROOT / "data/sites.csv", FIELDS, rows)
    (ROOT / "data/site_evidence.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    hf_text = source_text("huggingface")
    hf_site_text = source_text("metr")
    hf_notice = source_text("hf_disclosure")
    lab_text = source_text("openai")
    assert "2026-07-09 02:28 UTC" in hf_text
    assert "Throughout the rest of July 10th, agents tried to make Hugging Face accounts" in hf_site_text
    assert "July 16, 2026" in hf_notice
    assert "2026-07-19" in lab_text and "Suspicious agent activity detected" in lab_text
    hf = {"incident_id": "huggingface", "first_footprint_utc": "2026-07-10",
          "footprint_source_url": SOURCES["metr"], "first_notice_utc": "2026-07-16",
          "notice_source_url": manifest["hf_disclosure"]["url"], "lab_detection_utc": "2026-07-19",
          "lab_detection_source_url": SOURCES["openai"], "confidence": "medium",
          "requested_exploit_milestone_utc": "2026-07-11", "exploit_milestone_source_url": SOURCES["openai"],
          "notes": "Earliest explicitly dated HF-site actions are July 10 account creation and dataset access requests. July 9 is the wider sandbox-log start, not a dated HF-site artifact. Task's July 11 is the later worker exploit milestone. Day precision. Notice before lab detection is retained. Earlier unseen activity is possible. Original disclosure blog is dated July 16; separate technical reconstruction is published July 27. Republished disclosure is not established."}
    write_csv(ROOT / "data/hf_incident.csv", list(hf), [hf])
    hf_evidence = [{"source_url": SOURCES["metr"], "supports": "first HF-site actions",
                    "quote": "Throughout the rest of July 10th, agents tried to make Hugging Face accounts and requested access to private datasets where they could."},
                   {"source_url": SOURCES["huggingface"], "supports": "wider reconstruction start; not HF-site onset",
                    "quote": "2026-07-09 02:28 UTC"},
                   {"source_url": manifest["hf_disclosure"]["url"], "supports": "public notice", "quote": "July 16, 2026"},
                   {"source_url": SOURCES["openai"], "supports": "lab detection", "quote": "2026-07-19"}]
    (ROOT / "data/hf_evidence.json").write_text(json.dumps(hf_evidence, indent=2) + "\n", encoding="utf-8")
    print("Sourced inventory written; no latency computed in this phase.")


if __name__ == "__main__":
    main()
