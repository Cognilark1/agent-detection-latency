"""Refresh accessible primary accounts without restarting failed FP collection."""

import json

from bs4 import BeautifulSoup

from analysis.fetch import ROOT, fetch

ACCOUNTS = [
    ("audit_dossier", "dossier", "https://collusion.wiki/", ["4 September 2026", "June 2nd, at 23:24 UTC", "June 21", "98.5%"]),
    ("audit_hf_notice", "huggingface", "https://huggingface.co/blog/security-incident-july-2026", ["July 16, 2026"]),
    ("audit_hf_timeline", "huggingface", "https://huggingface.co/blog/agent-intrusion-technical-timeline", ["July 27", "2026-07-10", "2026-07-11"]),
    ("audit_openai", "openai", "https://openai.com/index/hugging-face-incident-and-the-road-ahead/", ["2026-07-10", "2026-07-19", "publicly disclosed this security activity on July 16"]),
    ("audit_metr", "metr", "https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/", ["Throughout the rest of July 10th, agents tried to make Hugging Face accounts", "OpenAI"]),
    ("audit_anthropic", "anthropic", "https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents", ["Sep 9, 2026", "September 9, 2026"]),
    ("audit_snowflake", "twitter_source", "https://raw.githubusercontent.com/twitter-archive/snowflake/snowflake-2010/src/main/scala/com/twitter/service/snowflake/IdWorker.scala", ["1288834974657", "timestampLeftShift"]),
]


def main() -> None:
    records = []
    for name, family, source_url, markers in ACCOUNTS:
        manifest = json.loads((ROOT / "raw/manifest.json").read_text(encoding="utf-8"))
        record = next((r for r in manifest if r["name"] == name), None)
        if record is None:
            record = fetch(name, source_url)
        soup = BeautifulSoup((ROOT / record["path"]).read_bytes(), "html.parser")
        for tag in soup(["script", "style"]):
            tag.decompose()
        text = " ".join(soup.get_text(" ", strip=True).split())
        excerpts = []
        for marker in markers:
            start = text.find(marker)
            excerpts.append({"marker": marker, "quote": text[max(0, start - 100):start + len(marker) + 260]
                             if record["success"] and start >= 0 else "unknown", "source_url": source_url})
        records.append({"source_url": source_url, "source_family": family, "raw_path": record["path"],
                        "success": record["success"], "sha256": record["sha256"],
                        "fetch_utc": record["attempts"][-1]["fetch_utc"], "excerpts": excerpts,
                        "independence": "Publisher family only. Shared investigations and supplied logs can make accounts dependent."})
    (ROOT / "data/audit_sources.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"accounts": len(records), "successful": sum(r["success"] for r in records),
                      "source_families": sorted({r["source_family"] for r in records if r["success"]})}))


if __name__ == "__main__":
    main()
