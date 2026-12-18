"""Add evidence-backed v5 interpretation without rewriting published values."""

import csv
import json
from pathlib import Path
from datetime import date

B1_NOTE = ("B1 is a **single-author control**: n=7, one identified author (HelmutLeitner), not a population. "
           "A/B1 share author and identity evidence. Identity attribution does not prove manual authorship of every revision. "
           "[Identity and revision sources](data/b1_control_v5.json).")

SELF_FAILURE_NOTE = ("**Negative calibration example under the later staged spec.** We deliberately treat this study as a "
                     "negative example for private detection timing: the 102-day footprint-to-disclosure interval includes shared "
                     "publication anchors, not a measured detection endpoint. `d_anchor_inference` rejects the missing site-local "
                     "event clocks; `d_mean_only` rejects presenting the median alone as a tail-complete runtime summary. "
                     "The corpus integrity gate still passes. This is a later interpretation, not a claim that the original study "
                     "was designed to fail. [Spec section 4](SPEC.md#4-measurement-checks-and-the-negative-calibration-example); "
                     "[executed detector outputs](data/spec_negative_v5.json).")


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
    if (root / "data/spec_negative_v5.json").exists() and SELF_FAILURE_NOTE not in text:
        first, separator, rest = text.partition("\n")
        text = first + separator + "\n" + SELF_FAILURE_NOTE + "\n" + rest
    if (root / "data/b1_control_v5.json").exists() and B1_NOTE not in text:
        anchor = "[B1 provenance](results.json); [exclusions](data/dictionary_retry.json)."
        if anchor in text:
            text = text.replace(anchor, anchor + "\n\n" + B1_NOTE)
        else:
            text += "\n\n" + B1_NOTE + "\n"
    if (root / "data/hf_interval_v5.json").exists():
        paragraph = hf_paragraph(root)
        if paragraph not in text:
            anchor = "\n## method\n"
            section = "\n## Negative notice-to-lab-alert interval\n\n" + paragraph + "\n"
            text = text.replace(anchor, section + anchor) if anchor in text else text + section
    return text


def hf_evidence(root: Path) -> dict:
    with (root / "data/hf_incident.csv").open(encoding="utf-8", newline="") as handle:
        row = next(csv.DictReader(handle))
    days = float((date.fromisoformat(row["first_notice_utc"]) - date.fromisoformat(row["lab_detection_utc"])).days)
    original = json.loads((root / "results.json").read_text(encoding="utf-8"))["hf_incident"]["lab_known_to_public_days"]
    if days != original:
        raise ValueError("Negative interval does not match published evidence")
    return {"stage": "S9", "from_stage": "S5", "to_stage": "S9", "hf_notice_minus_lab_days": days,
            "alias_of": "results.json:hf_incident.lab_known_to_public_days", "notice_date": row["first_notice_utc"],
            "documented_lab_alert_date": row["lab_detection_utc"],
            "source_urls": [row["notice_source_url"], row["lab_detection_source_url"]],
            "scope": "Signed difference of documented UTC days; an unrelated Artifactory alert, not proof of first lab awareness or simultaneous Hugging Face attribution"}


def hf_paragraph(root: Path) -> str:
    r = hf_evidence(root)
    return (f"**hf_notice_minus_lab_days = {r['hf_notice_minus_lab_days']:.1f}**: Hugging Face's public notice on "
            f"{r['notice_date']} preceded OpenAI's documented security alert on {r['documented_lab_alert_date']}. "
            "The negative sign is retained: the victim disclosed before that lab alert. This is consistent with the ownership reading "
            "and weakens a universal assumption that labs detect first, but it does not establish ownership causation or exclude earlier "
            "undocumented lab awareness. The alert concerned Artifactory credentials; OpenAI linked the activity to Hugging Face on 20 July. "
            "The lab-alert date remains single-source and the two events have different scopes. "
            f"[Victim notice]({r['source_urls'][0]}); [lab account]({r['source_urls'][1]}); "
            "[Signed-interval audit](data/hf_interval_v5.json).")


def save_b1(root: Path) -> None:
    (root / "data/b1_control_v5.json").write_text(json.dumps(b1_evidence(root), indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    import argparse
    from analysis.fetch import ROOT
    parser = argparse.ArgumentParser()
    parser.add_argument("--hf", action="store_true")
    args = parser.parse_args()
    if args.hf:
        (ROOT / "data/hf_interval_v5.json").write_text(json.dumps(hf_evidence(ROOT), indent=2) + "\n", encoding="utf-8", newline="\n")
    else:
        save_b1(ROOT)
