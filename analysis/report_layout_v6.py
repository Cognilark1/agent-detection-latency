"""Render an offline report and count actual PDF pages using a native browser."""

import argparse
import hashlib
import html
import json
import re
import time
from pathlib import Path

from analysis.fetch import ROOT


def inline(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", text)


def document(text: str) -> str:
    body: list[str] = []
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            index += 1
            continue
        if line.startswith("|"):
            rows: list[str] = []
            while index < len(lines) and lines[index].startswith("|"):
                cells = lines[index].strip("|").split("|")
                if not all(re.fullmatch(r"\s*:?-+:?\s*", c) for c in cells):
                    tag = "th" if not rows else "td"
                    rows.append("<tr>" + "".join(f"<{tag}>{inline(c.strip())}</{tag}>" for c in cells) + "</tr>")
                index += 1
            body.append("<table>" + "".join(rows) + "</table>")
            continue
        heading = re.match(r"^(#{1,3}) (.+)", line)
        if heading:
            level = len(heading[1])
            body.append(f"<h{level}>{inline(heading[2])}</h{level}>")
        else:
            body.append("<p>" + inline(line) + "</p>")
        index += 1
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><title>Footprint-to-disclosure study</title>'
            '<style>@page{size:A4;margin:12mm 14mm}body{font:10pt/1.2 Arial,sans-serif;color:#17212b}'
            'h1{font-size:15pt;margin:0 0 9pt}h2{font-size:11.5pt;margin:10pt 0 4pt;break-after:avoid}'
            'h3{font-size:10pt;margin:8pt 0 3pt;break-after:avoid}p{margin:0 0 3pt;orphans:3;widows:3}'
            'table{border-collapse:collapse;width:100%;margin:5pt 0 7pt;font-size:9pt;line-height:1.15}'
            'th,td{border-bottom:0.4pt solid #bbc5ce;padding:2pt;text-align:left;vertical-align:top}'
            'tr{break-inside:avoid}a{color:#174a73;text-decoration:none}code{font:8.5pt Consolas,monospace;overflow-wrap:anywhere}'
            '</style><body>' + "\n".join(body) + '</body></html>')


def page_count(payload: bytes) -> int:
    if not payload.startswith(b"%PDF-"):
        raise ValueError("Expected an actual PDF")
    count = len(re.findall(rb"/Type\s*/Page\b", payload))
    if not count:
        raise ValueError("Cannot determine PDF page count")
    return count


def prepare(root: Path = ROOT) -> dict:
    folder = root / "reports/v6"
    folder.mkdir(parents=True, exist_ok=True)
    source = (root / "WRITEUP.md").read_text(encoding="utf-8")
    target = folder / "WRITEUP.html"
    target.write_text(document(source), encoding="utf-8", newline="\n")
    return {"html_path": str(target), "html_url": target.as_uri(), "pdf_path": str(folder / "WRITEUP.pdf")}


def record(root: Path = ROOT, renderer: str = "native-browser") -> dict:
    source = (root / "WRITEUP.md").read_text(encoding="utf-8")
    target = root / "reports/v6/WRITEUP.html"
    if target.read_text(encoding="utf-8") != document(source):
        raise ValueError("Prepared HTML does not match the current report")
    pdf = root / "reports/v6/WRITEUP.pdf"
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        if pdf.exists() and pdf.read_bytes().rstrip().endswith(b"%%EOF"):
            break
        time.sleep(.1)
    payload = pdf.read_bytes()
    report = {"pages": page_count(payload), "words": len(source.split()), "page_size": "A4", "body_font_pt": 10,
              "pdf_path": "reports/v6/WRITEUP.pdf", "pdf_sha256": hashlib.sha256(payload).hexdigest(),
              "source_canonical_sha256": hashlib.sha256(source.encode("utf-8")).hexdigest(),
              "html_sha256": hashlib.sha256(target.read_bytes()).hexdigest(), "renderer": renderer,
              "scope": "Actual page objects in a native-browser PDF. Word count is not used to infer page count; no external assets or sources are loaded."}
    (root / "data/report_layout_v6.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    return report


def validate(root: Path = ROOT) -> dict:
    report = json.loads((root / "data/report_layout_v6.json").read_text(encoding="utf-8"))
    payload = (root / report["pdf_path"]).read_bytes()
    source = (root / "WRITEUP.md").read_text(encoding="utf-8")
    if (page_count(payload) != report["pages"] or hashlib.sha256(payload).hexdigest() != report["pdf_sha256"]
            or hashlib.sha256(source.encode("utf-8")).hexdigest() != report["source_canonical_sha256"]
            or report["html_sha256"] != hashlib.sha256((root / "reports/v6/WRITEUP.html").read_bytes()).hexdigest()):
        raise ValueError("Report source or rendered artifact changed")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--renderer", default="native-browser")
    args = parser.parse_args()
    print(json.dumps(prepare() if args.prepare else record(renderer=args.renderer) if args.record else validate()))
