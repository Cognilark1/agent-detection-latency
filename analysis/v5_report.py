"""Add evidence-backed v5 interpretation without rewriting published values."""

import csv
import json
from pathlib import Path

B1_NOTE = ("B1 is a **single-author control**: n=7, one identified author (HelmutLeitner), not a population. "
           "A/B1 share author and identity evidence. Identity attribution does not prove manual authorship of every revision. "
           "[Identity and revision sources](data/b1_control_v5.json).")


def b1_evidence(root: Path) -> dict:
    with (root / "data/fp_set_b1.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    authors = sorted({r["username"] for r in rows})
    return {"control_id": "B1", "label": "single-author control", "n": len(rows), "identified_author_n": len(authors),
            "identified_authors": authors, "population": False,
            "identity_source_urls": sorted({r["label_source_url"] for r in rows}),
            "revision_source_urls": sorted({r["source_url"] for r in rows}),
            "scope": "One source-identified author; shared identity evidence with A; manual authorship and population representativeness unverified"}


def augment(text: str, root: Path) -> str:
    if (root / "data/b1_control_v5.json").exists() and B1_NOTE not in text:
        anchor = "[B1 provenance](results.json); [exclusions](data/dictionary_retry.json)."
        if anchor in text:
            text = text.replace(anchor, anchor + "\n\n" + B1_NOTE)
        else:
            text += "\n\n" + B1_NOTE + "\n"
    return text


def save_b1(root: Path) -> None:
    (root / "data/b1_control_v5.json").write_text(json.dumps(b1_evidence(root), indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    from analysis.fetch import ROOT
    save_b1(ROOT)
