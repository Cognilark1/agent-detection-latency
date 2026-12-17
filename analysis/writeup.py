"""Generate a short measurement report from computed results."""

import json

from analysis.fetch import ROOT


def main() -> None:
    results = json.loads((ROOT / "results.json").read_text())
    signatures = results["signatures"]
    preparation = json.loads((ROOT / "data/edit_preparation.json").read_text())
    hf = results["hf_incident"]
    wiki = results["wiki_lab_ip_inference"]
    lines = [
        "# Detection latency: a measurement pilot", "",
        "## what is unmeasured", "",
        f"The requested HF exploit milestone took {hf['requested_exploit_milestone_to_public_days']:g} days to public notice. "
        f"The earliest documented HF activity took {hf['first_to_public_days']:g} days. "
        f"The wiki cohort has a {results['median']:g}-day median using marked publication anchors. "
        f"The wiki IP-visit-to-report interval is {wiki['days']:g} days. It is an inference, not confirmed lab knowledge. "
        "[Computation](results.json); [HF site activity](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/); "
        "[HF disclosure](https://huggingface.co/blog/security-incident-july-2026); [wiki report](https://collusion.wiki/).", "",
        "The dataset does not establish each site's first private detection or first public disclosure. "
        "No operator appears among located disclosures. This does not establish that no operator noticed first. "
        "The noticer split combines dated public posts with report-author anchors. [Source](data/sites.csv).", "",
        "## method", "",
        "The inventory comes from archived explorer HTML. The start of each stated date range is the first documented artifact. "
        "Missing dates remain unknown. Date-only evidence is normalized to a UTC day. X publication metadata supplies UTC timestamps. "
        "[Inventory](https://collusion.wiki/explorer/sites/); [sources](SOURCES.md); [schema](ANALYSIS_PLAN.md).", "",
        "Notice uses a dated site-specific public post when available. Other author-attributed rows use a marked report-date anchor. "
        "The requested Reuters URL failed after a retry. The accessible report supports the publication day, not every site's earliest disclosure. "
        "[Data and notes](data/sites.csv); [fetch audit](raw/manifest.json).", "",
        "Registration was committed before fetching and repository results. The requester had already supplied proposed numbers. "
        "This was not blinded. Definitions and thresholds stayed fixed. [Plan](ANALYSIS_PLAN.md); [history](README.md).", "",
        "Negative latency is retained. Missing starts use the requested right-censored label; they are not conventional survival censoring. "
        "The analysis is descriptive. [Script](analysis/latency.py).", "",
        "Revision metadata was read before selected text. Positive labels come from the published agent export. "
        "They are dataset attributions. Human candidates come from the stated pre-incident DSE window. "
        "Current new-page templates were excluded from historical text. [Selection](analysis/prepare_edits.py); [negative audit](data/human_candidates.csv).", "",
        "## results", "",
        "All numbers below are computed in [results.json](results.json) and [coverage.json](data/coverage.json).", "",
        "| Measure | Value |", "| --- | --- |",
        f"| Sites | {results['total_sites']} |",
        f"| Paired timestamps | {results['n']} |",
        f"| Coverage | {results['coverage_pct']:.2f}% |",
        f"| Missing starts, requested right-censored count | {results['right_censored']} |",
        f"| Missing notices | {results['missing_notice']} |",
        f"| Median latency | {results['median']:g} days |",
        f"| Q1 / Q3 | {results['q1']:g} / {results['q3']:g} days |",
        f"| Min / max | {results['min']:g} / {results['max']:g} days |",
        f"| Located operator notices in paired cohort | {results['noticer_counts_paired']['operator']} / {results['n']} |",
        f"| Community / author anchors, paired | {results['noticer_counts_paired']['community']} / {results['noticer_counts_paired']['report_authors']} |",
        f"| Direct-notice subset median / n | {results['without_notice_anchors']['median']:g} days / {results['without_notice_anchors']['n']} |",
        f"| HF public notice minus lab detection | {hf['lab_known_to_public_days']:g} days |", "",
        f"The {results['median']:g}-day median rests on {results['n']} sites clustered in May-June. "
        f"The {results['q1']:g}-{results['q3']:g} IQR reflects the documentation window and common notice anchors, not activity density. "
        "[Site dates](data/sites.csv); [computation](analysis/latency.py).", "",
        f"The {wiki['inferred_visit_date']} date is IP attribution. It is not official confirmation of lab knowledge. "
        "A later report discusses related activity; this is distinct from a site-specific public disclosure. "
        "No claim of continuous lab knowledge or proven non-disclosure is made. [Evidence](https://collusion.wiki/).", "",
        "![Site latency](figures/fig1_latency_strip.png)", "",
        "![Noticer split](figures/fig2_noticer_split.png)", "",
        f"The positive sample has {preparation['positive_sample']} dataset-attributed revisions. "
        f"The negative window has {preparation['negative_window_candidates']} candidate recent-change entries, "
        f"{preparation['documented_human_entries']} with documented human identity and "
        f"{preparation['negative_saved_revision_texts']} recovered historical bodies. "
        "These are not a balanced saved-revision test. [Preparation](data/edit_preparation.json); [source](https://wikiservice.at/dse/wiki.cgi?action=rc&days=9999&edits=1).", "",
        "| Signature | Observable human entries | FP hits | FP rate |", "| --- | --- | --- | --- |",
    ]
    for rule, info in signatures["per_signature_fp"].items():
        rate = "unknown" if info["fp_rate"] is None else f"{info['fp_rate']:.0%}"
        lines.append(f"| {rule} | {info['observable_human_n']} | {info['false_positives'] if info['observable_human_n'] else 'unknown'} | {rate} |")
    lines.extend([
        "", "Rates apply only to available metadata. They do not validate FP on saved human revisions. "
        "Primary precision, recall and F1 are unknown. Missing per-edit ASN prevents complete evidence. "
        "S1 cannot be ranked as the weakest rule from this negative set. [Scores](data/signature_scores.json); [script](analysis/signatures.py).", "",
        "![Per-signature FP](figures/fig3_fp_by_signature.png)", "",
        "## limitations", "",
        "Coverage is partial; undocumented artifacts can precede the observed start.",
        "Publication anchors and day precision cannot establish the earliest public noticer.",
        "Missing starts are not standard right censoring; no survival model was fitted.",
        "Deleted human bodies and truncated IPs prevent a complete signature FP test.",
        "Lab knowledge is IP inference; the asset-ownership claim is not identified causally.", "",
        "## what would falsify this", "",
        "The registered descriptive thesis fails if operators account for at least half of independently verified first public notices. "
        "The current anchored split cannot settle that test. [Registered criterion](ANALYSIS_PLAN.md).", "",
        "## what a real instrument needs", "",
        "Collect server timestamps, original revision bodies, identity and ASN evidence, operator alerts and public disclosures. "
        "Use a matched human baseline and independent labels. Keep private detection separate from public notice. "
        "Test these requirements before claiming classifier performance. [Measurement requirements](ANALYSIS_PLAN.md).", "",
        "Honeypot status and traffic remain separate from the retrospective dataset. [Attempt](honeypot/STATUS.md).", "",
        "The acceptance run fails while a full per-signature human FP test is unavailable. [Gate implementation](analysis/acceptance.py).", "",
    ])
    (ROOT / "WRITEUP.md").write_text("\n".join(lines), encoding="utf-8")
    print("WRITEUP.md generated from computed evidence.")


if __name__ == "__main__":
    main()
