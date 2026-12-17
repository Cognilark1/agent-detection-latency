"""Fetch citable raw sources with exactly one retry and an audit manifest."""

import argparse
import hashlib
import json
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
}


def fetch(name: str, url: str) -> dict:
    raw = ROOT / "raw"
    raw.mkdir(exist_ok=True)
    target = raw / f"{name}.html"
    attempts = []
    for _ in range(2):
        stamp = datetime.now(timezone.utc).isoformat()
        result = subprocess.run(
            ["curl.exe", "-sSL", "--fail-with-body", "--connect-timeout", "10",
             "--max-time", "35", "-A", "detection-latency-study/1.0",
             "-o", str(target), "-w", "%{http_code}", url],
            capture_output=True, text=True, check=False,
        )
        body = target.read_bytes() if target.exists() else b""
        challenge = bool(re.search(
            rb"<title>\s*(Just a moment|Access Denied|Attention Required)|cf-chl-|verify you are human",
            body, re.I,
        ))
        ok = result.returncode == 0 and result.stdout.startswith("2") and bool(body) and not challenge
        attempts.append({"fetch_utc": stamp, "http_status": result.stdout,
                         "exit_code": result.returncode, "challenge": challenge,
                         "error": result.stderr.strip(), "success": ok})
        if ok:
            break
    record = {"name": name, "url": url, "path": str(target.relative_to(ROOT)),
              "success": ok, "attempts": attempts,
              "sha256": hashlib.sha256(body).hexdigest() if body else None}
    manifest_path = raw / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else []
    manifest = [row for row in manifest if row["name"] != name] + [record]
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    lines = ["# Sources", "", "Failed responses are saved for audit, not used as evidence.", ""]
    for row in manifest:
        lines.extend([f"- URL: {row['url']}",
                      f"  Supports: {SUPPORTS.get(row['name'], 'Revision evidence; verify raw content.')}",
                      f"  UTC fetch: {row['attempts'][-1]['fetch_utc']}",
                      f"  Status: {'fetched; content requires verification' if row['success'] else 'unknown after retry'}; HTTP {row['attempts'][-1]['http_status']}; attempts {len(row['attempts'])}.",
                      f"  Raw: `{row['path']}`; SHA256: `{row['sha256']}`."])
    (ROOT / "SOURCES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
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
