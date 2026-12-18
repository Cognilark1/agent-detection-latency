"""Count independent corroboration of necessary components, not URLs."""

import json
import argparse

from analysis.fetch import ROOT
from analysis.v5_report import B1_NOTE


def display_value(value):
    return f"{value:.4g}" if isinstance(value, float) else str(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tiers-only", action="store_true")
    args = parser.parse_args()
    if args.tiers_only:
        from analysis.source_tiers_v6 import write
        write(ROOT)
        return
    results = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    dossier = "https://collusion.wiki/"
    explorer = "https://collusion.wiki/explorer/sites/"
    hf = results["hf_incident"]["sources"]
    rows = [
        ("exposure_median", results["median"], [explorer], "Artifact starts have only the dossier family; other notices do not corroborate those starts."),
        ("coverage_pct", results["coverage_pct"], [explorer], "Coverage of this source-selected inventory, not the incident universe."),
        ("operator_attribution", f"{results['operator_attribution']['count']}/{results['total_sites']}", [dossier, explorer], "One collected evidence ledger. Absence of a located event is not independently confirmed absence."),
        ("awareness_to_disclosure_days", results["awareness_to_disclosure_days"]["observations"][0]["days"], [dossier], "Repair time and dossier date share one account."),
        ("wiki_employee_ip_to_dossier_days", results["wiki_lab_ip_inference"]["days"], [dossier], "IP inference only; no official knowledge confirmation."),
        ("hf_exposure_days", results["hf_incident"]["first_to_public_days"], hf, "HF/OpenAI corroborate notice; onset depends on supplied OpenAI records used by METR."),
        ("hf_notice_minus_lab_days", results["hf_incident"]["lab_known_to_public_days"], hf, "Lab detection date comes from OpenAI alone."),
        ("anthropic_notice_date", results["disclosure_postures"]["rows"][1]["first_notice_utc"], [results["disclosure_postures"]["rows"][1]["source_url"]], "Original company publication; onset unknown."),
    ]
    primary = results["notice_burst"]["primary_eight_site_direct_notices"]
    from analysis.fp_corpus import csv_read
    events = csv_read("notice_events.csv")
    from analysis.notice_burst import PRIMARY_SITES
    notice_sources = sorted({r["source_url"] for r in events if r["site_id"] in PRIMARY_SITES and r["precision"] == "second"})
    rows.extend([(key, primary[field], notice_sources, "Each site's focal disclosure has one dated publication. Different sites' publications are components, not independent replications of the burst.")
                 for key, field in (("direct_burst_span_days", "span_days"), ("direct_modal_24h_share", "modal_24h_share_known"))])
    for name, info in results["signatures"]["negative_sets"].items():
        data = csv_read(f"fp_set_{name.lower()}.csv")
        sources = sorted({r[key] for r in data for key in ("source_url", "history_source_url", "label_source_url")}) or ["https://prowiki.org/dse/wiki.cgi?action=index" if name == "A" else "https://en.uncyclopedia.co/w/api.php" if name == "B2" else "https://wikiservice.at/dict/de/wiki.cgi?action=index"]
        scope = "Dictionary revision bodies; author identity is sourced to a DSE biography shared with A. B1 is not an independent human population." if name == "B1" else "Single source-labelled corpus. Human account evidence does not independently prove manual authorship of each save."
        rows.append(("fp_corpus_" + name, info["n"], sources, scope))
    output = [{"claim": key, "value": value, "independent_confirmation_count": 1,
               "label": "single-source", "source_urls": urls, "scope": scope, "computed_by": "analysis/source_strength.py"}
              for key, value, urls, scope in rows]
    for item in output:
        if item["claim"].startswith("fp_corpus_"):
            name = item["claim"].removeprefix("fp_corpus_")
            data = csv_read(f"fp_set_{name.lower()}.csv")
            item["revision_source_urls"] = sorted({r["source_url"] for r in data})
            item["identity_source_urls"] = sorted({r["label_source_url"] for r in data})
    results["source_strength"] = output
    (ROOT / "data/source_strength.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    lines = ["# Source strength", "", "This is an inventory of source dependencies: each headline relies on one supporting source family for at least one necessary component.", "",
             "Count is independent corroboration of every necessary component. It is not a count of URLs. Different site observations are not replications of the same estimate. Computations do not add sources.", "",
             "| Headline | Value | Independent confirmations | Label | Scope |", "| --- | --- | --- | --- | --- |"]
    lines.extend(f"| {r['claim']} | {display_value(r['value'])} | {r['independent_confirmation_count']} | {r['label']} | {r['scope']} |" for r in output)
    lines.extend(["", "URLs and script provenance: [data/source_strength.json](data/source_strength.json). Single-source does not mean invented; it means independent corroboration is missing.", ""])
    if (ROOT / "data/b1_control_v5.json").exists():
        lines += ["", B1_NOTE, ""]
    (ROOT / "SOURCE_STRENGTH.md").write_text("\n".join(lines), encoding="utf-8")
    if (ROOT / "plan_v6.json").exists():
        from analysis.source_tiers_v6 import write
        write(ROOT)
    print(json.dumps(output))


if __name__ == "__main__":
    main()
