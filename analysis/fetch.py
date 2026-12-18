"""Fetch citable raw sources with exactly one retry and an audit manifest."""

import argparse
import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "explorer_sites": "https://collusion.wiki/explorer/sites/",
    "collusion": "https://collusion.wiki/",
    "metr": "https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/",
    "openai": "https://openai.com/index/hugging-face-incident-and-the-road-ahead/",
    "huggingface": "https://huggingface.co/blog/agent-intrusion-technical-timeline",
    "reuters": "https://www.investing.com/news/economy-news/exclusiveopenais-rogue-agents-used-at-least-10-more-sites-for-unauthorized-comms-researchers-say-4894152",
    "fortune": "https://fortune.com/2026/09/09/openai-rogue-ai-agents-reached-12-more-websites/",
    "attribution": "https://majormatters.co/p/rogue-agent-hunt-attribution-infrastructure",
}
SUPPORTS = {
    "explorer_sites": "Site inventory, edit counts, site date ranges; only if fetched successfully.",
    "collusion": "Dataset description and attribution; only if fetched successfully.",
    "metr": "Investigation dates and lab knowledge; verify article text.",
    "openai": "Lab detection dates; verify article text.",
    "huggingface": "HF first artifact and public disclosure; verify article text.",
    "reuters": "Site-specific public notice and publication date; anchor requires verification.",
    "fortune": "Additional public disclosures; verify article text.",
    "attribution": "Independent IP attribution and chronology; verify article text.",
    "explorer_download": "Export schema, raw download links, checksums and redaction limits.",
    "hf_disclosure": "Original HF public disclosure date and scope.",
    "additional_findings": "Dated community discoveries and artifact links.",
    "revisions_export": "Published agent revision bodies, labels, timestamps and truncated IPs.",
    "export_manifest": "Export date cut, provenance, populations and timing grades.",
    "site_coverage": "Canonical site domains; selected coverage is not a full census.",
    "dse_recentchanges": "Human-window candidate revision metadata; grouped entries and minute precision.",
    "dse_all_edits": "Human-window metadata including correction entries; not recovered historical bodies.",
    "dse_history_mike": "Endpoint probe only; invalid action response supports no historical evidence.",
    "dse_revisions_mike": "Selected historical revision lookup; response is a current new-page template, not historical text.",
    "dse_revisions_mike_umlaut": "Selected historical revision lookup; response is a current new-page template, not historical text.",
    "human_helmut": "Participant biography supports human identity; not proof of manual authorship of each edit.",
    "human_peter": "Participant lookup only; current new-page template does not establish human identity.",
    "v3_b2_hymie_user": "Confirms a candidate account is a bot. This account is excluded from the selected B2 corpus; no selected control was relabelled.",
}


def write_sources(manifest: list[dict]) -> None:
    lines = ["# Sources", "", "Failed responses are saved for audit, not used as evidence.", ""]
    for row in manifest:
        support = SUPPORTS.get(row["name"])
        if support is None:
            support = ("Dictionary page index for the bounded post-review first-save attempt."
                       if row["name"].startswith("review_v3_dict_") else
                       "RCS page history: listed revisions, original save timestamps and account names."
                       if row["name"].startswith("review_history_") else
                       "Selected documented version 1.1 body; compare against its saved RCS history."
                       if row["name"].startswith("review_body_") else
                       "Site-specific inventory, artifact ranges and discovery attribution; not the publication date."
                       if row["name"].startswith("site_") else
                       "Dated site-specific public disclosure; verify body and UTC publication metadata."
                       if row["name"].startswith(("notice_", "hn_")) else "Raw source; verify its scope before use.")
        lines.extend([f"- URL: {row['url']}", f"  Supports: {support}",
                      f"  UTC fetch: {row['attempts'][-1]['fetch_utc']}",
                      f"  Status: {'fetched; content requires verification' if row['success'] else 'unknown after retry'}; HTTP {row['attempts'][-1]['http_status']}; attempts {len(row['attempts'])}.",
                      f"  Raw: `{row['path']}`; SHA256: `{row['sha256']}`."])
    (ROOT / "SOURCES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def fetch(name: str, url: str) -> dict:
    raw = ROOT / "raw"
    raw.mkdir(exist_ok=True)
    target = raw / f"{name}.html"
    attempts = []
    for _ in range(2):
        stamp = datetime.now(timezone.utc).isoformat()
        result = subprocess.run(
            ["curl.exe" if os.name == "nt" else "curl", "-sSL", "--fail-with-body", "--connect-timeout", "10",
             "--max-time", "35", "-A", "detection-latency-study/1.0",
             "-o", str(target), "-w", "%{http_code}", url],
            capture_output=True, text=True, check=False,
        )
        body = target.read_bytes() if target.exists() else b""
        challenge = bool(re.search(
            rb"<title>\s*(Just a moment|Access Denied|Attention Required)|cf-chl-|verify you are human|your access rate is too high|You don't have access to this WikiWeb",
            body, re.I,
        ))
        ok = result.returncode == 0 and result.stdout.startswith("2") and bool(body) and not challenge
        attempts.append({"fetch_utc": stamp, "http_status": result.stdout,
                         "exit_code": result.returncode, "challenge": challenge,
                         "error": result.stderr.strip(), "success": ok})
        if ok:
            break
    record = {"name": name, "url": url, "path": target.relative_to(ROOT).as_posix(),
              "success": ok, "attempts": attempts,
              "sha256": hashlib.sha256(body).hexdigest() if body else None}
    manifest_path = raw / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else []
    manifest = [row for row in manifest if row["name"] != name] + [record]
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    write_sources(manifest)
    print(json.dumps({"name": name, "success": ok, "http": attempts[-1]["http_status"],
                      "bytes": len(body), "attempts": len(attempts)}), flush=True)
    return record


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--name")
    parser.add_argument("--url")
    args = parser.parse_args()
    if args.name and args.url:
        fetch(args.name, args.url)
    else:
        for name, url in SOURCES.items():
            fetch(name, url)


if __name__ == "__main__":
    main()
