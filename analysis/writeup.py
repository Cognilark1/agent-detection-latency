"""Render the registered measurements, including unknown and weaker results."""

import json
from analysis.fetch import ROOT


def value(number, suffix="") -> str:
    return "unknown" if number is None or number == "unknown" else f"{number:g}{suffix}"


def main() -> None:
    results = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    signatures = results["signatures"]
    awareness = results["operator_awareness_days"]["observations"]
    operator = results["operator_attribution"]
    burst = results["notice_burst"]["first_notices"]
    direct = results["notice_burst"]["direct_source_sensitivity"]
    hf = results["hf_incident"]
    wiki = results["wiki_lab_ip_inference"]
    lines = ["# Detection latency and disclosure", "", "## what is unmeasured", "",
             "| Disclosure posture | Public notice | Latency | Source |", "| --- | --- | --- | --- |"]
    for row in results["disclosure_postures"]["rows"]:
        lines.append(f"| {row['posture'].replace('_', ' ')} | {row['first_notice_utc']} | {value(row['latency_days'], ' days')} ({row['metric']}) | [Source]({row['source_url']}) |")
    lines += ["", f"The moderator was already responding to the content: the dossier dates a changelog repair to 2 June. The gap to the notice anchor is {value(awareness[0]['days'])} calendar days. "
              f"Using the repair's UTC timestamp and a midnight notice anchor gives {value(awareness[0]['elapsed_days_sensitivity'])} days. "
              "The first deletion date and the date of agent recognition are unknown. "
              "[Dossier](https://collusion.wiki/); [computation](analysis/operator_metrics.py).", "",
              f"The first notices cluster around 4-5 September. Their span is {burst['span_days']} calendar day and {burst['elapsed_span_days']:.3f} elapsed days. "
              f"The midnight-normalized modal 24-hour proxy contains {burst['modal_24h_sites']}/{results['total_sites']} sites "
              f"({burst['modal_24h_share_all']:.0%}); among known notices, {burst['modal_24h_share_known']:.1%}. "
              f"Without approximate anchors, {direct['modal_24h_sites']}/{direct['known_sites']} directly dated sites fit within 24 hours. "
              "Many rows share the 4 September publication anchor. That makes the latency distribution mechanically tight. The records contain several publications in a short window. "
              "[Events](data/notice_events.csv); [computation](analysis/notice_burst.py).", "",
              "The comparison motivates a prospective test of asset ownership and disclosure. It does not establish a causal effect. "
              "Private detection and unlocated public disclosures remain unmeasured. [Plan](ANALYSIS_PLAN.md). "
              "The inventory shares hosts and one disclosure episode. It does not supply independent ownership experiments. [Adversarial audit](DEEP_AUDIT.md).", "",
              "## method", "",
              "The beginning of each explorer date range is the first documented artifact. Missing starts remain unknown; signed latency is kept. "
              "Notice dates come from focal X posts and HN timestamps or marked dossier anchors. Replies cannot borrow the focal post's date. The Reuters fetch failed after its retry. "
              "Bitily's explicitly unverified pointer is excluded; its notice stays unknown. "
              "Fortune's generic venue references do not establish a dated, named cohort site. "
              "[Inventory](data/sites.csv); [fetch evidence](SOURCES.md); [source exclusions](results.json).", "",
              "The original plan was committed before fetching and repository results. Candidate numbers had already been supplied. The amendment was committed before the additional measurements. "
              "The registration was not blinded. [Plan and amendment](ANALYSIS_PLAN.md); [history](history/acceptance.jsonl).", "",
              "Revision lists were read before selected bodies. ProWiki's versioned archive supplies the saved text; its TS field supplies the original save time. "
              "Account identity has a separate citation. The archive cannot establish every unsaved change or who manually wrote each save. "
              "A uses the registered DSE date window. B uses the dictionary wikis on the same engine. Their FP tables are separate. Only A enters classifier evaluation with the positives. "
              "[Acquisition](analysis/fp_acquire.py); [audit](data/fp_acquisition.json).", "",
              "The score uses S1, S2, S3, S4, S6 and S7, with the registered threshold of 3. Missing features remain unavailable. "
              "S5 is outside the score: there is no verified per-edit ASN attribution. A full historical IP alone does not resolve it. "
              "[Classifier](analysis/signatures.py); [score bounds](data/signature_scores.json).", "",
              "## results", "",
              "| Measure | Value |", "| --- | --- |",
              f"| Paired sites / inventory | {results['n']} / {results['total_sites']} |",
              f"| Coverage | {results['coverage_pct']:.2f}% |",
              f"| Missing starts, requested right-censored count | {results['right_censored']} |",
              f"| Missing notice | {results['missing_notice']} |",
              f"| Median / Q1 / Q3 | {results['median']:g} / {results['q1']:g} / {results['q3']:g} days |",
              f"| Min / max | {results['min']:g} / {results['max']:g} days |",
              f"| Located operator attribution, paired | {operator['count']} / {operator['paired_denominator']} |",
              f"| Community / report authors, paired | {results['noticer_counts_paired']['community']} / {results['noticer_counts_paired']['report_authors']} |",
              f"| HF exploit milestone to notice | {hf['requested_exploit_milestone_to_public_days']:g} days |",
              f"| HF notice minus lab detection | {hf['lab_known_to_public_days']:g} days |", "",
              "Values: [results.json](results.json). Scripts: [latency](analysis/latency.py), [operator metrics](analysis/operator_metrics.py).", "",
              f"The {results['median']:g}-day median rests on {results['n']} sites clustered in May-June. "
              f"The tight IQR ({results['q1']:g}-{results['q3']:g}) reflects the date window and shared anchors, not edit density. "
              "The inventory retains the missing starts. The requested right-censored label is not conventional survival censoring. "
              "[Coverage](coverage.md); [data](data/sites.csv).", "",
              f"The {wiki['inferred_visit_date']} lab-knowledge date is IP attribution, not official confirmation. "
              f"Its interval to the dossier is {wiki['days']:g} days. This does not prove continuous lab knowledge or absence of all earlier disclosure. "
              "[Source](https://collusion.wiki/); [computation](analysis/latency.py).", "",
              "B is shown first because it tests the template rule. "
              "The dictionary default observed here is English; the fixed S1 rule is German. "
              "Its S1 rate is based on one revision, so it cannot establish how often the German default appears in human-created pages. "
              "[Dictionary response](raw/fp_b_de_rc520.html); [FP tables](data/fp_rates_b.csv).", "",
              "| Set | Signature | Human n observable | FP hits | FP rate |", "| --- | --- | --- | --- | --- |"]
    for name in ("B", "A"):
        for rule, row in signatures["negative_sets"][name]["per_signature_fp"].items():
            rate = "unknown" if row["fp_rate"] is None else f"{row['fp_rate']:.1%}"
            lines.append(f"| {name} | {rule} | {row['observable_human_n']} | {row['false_positives'] if row['observable_human_n'] else 'unknown'} | {rate} |")
    primary = signatures["primary_complete_evidence"]
    lines += ["", f"A has {signatures['negative_sets']['A']['n']} sourced saved human revisions; B has {signatures['negative_sets']['B']['n']}. "
              f"Positive sample: {signatures['sampled_agent_n']} dataset-attributed revisions. "
              f"Precision / recall / F1 on positive+A: {value(primary['precision'])} / {value(primary['recall'])} / {value(primary['f1'])}. "
              "The baseline is too small to evaluate the detector or rank the rules. The acceptance gate therefore fails. "
              "[Measurements](results.json); [acquisition audit](data/fp_acquisition.json). "
              "The positive sample is DSE-only and weakly labelled. Its low source-label recovery is reported separately; it is not validated recall. [Independent audit](data/deep_audit.json).", "",
              "Figures: [latency strip](figures/fig1_latency_strip.png), [noticer split](figures/fig2_noticer_split.png), "
              "[separate A/B FP](figures/fig3_fp_by_signature.png).", "",
              "## limitations", "",
              "| Limitation | Consequence |", "| --- | --- |",
              "| Partial footprint coverage | Earlier unseen artifacts can change latency. |",
              "| Shared approximate notice anchors | Tight IQR and modal-24h proxy depend on date precision. |",
              "| Missing and selected human revisions | A/B cannot validate classifier performance; English B is mismatched for German S1. |",
              "| IP-based lab inference | Private knowledge and non-disclosure are unconfirmed. |",
              "| Selected incident postures | Asset ownership is not a causal estimate. |", "",
              "## what would falsify this", "",
              "The registered claim would fail if operators supplied at least half of independently verified first public notices. "
              "Anchored notices cannot settle that test. A matched prospective study can weaken the ownership hypothesis even if this split persists. "
              "[Criterion](ANALYSIS_PLAN.md).", "",
              "## what a real instrument needs", "",
              "Record UTC request and revision clocks, original bodies, operator alerts, identity evidence and public disclosure. "
              "Collect matched human saved edits and independent labels. Keep private awareness, agent attribution and public notice separate. "
              "Evaluate frozen rules on held-out data. [Requirements](ANALYSIS_PLAN.md); [M3 proposal](M3_BRIEF.md).", "",
              "The honeypot is a separate prospective attempt. Controlled probes are excluded. "
              "Deployment and completed observation are distinct fields. [Evidence](honeypot/README.md); [metrics](honeypot/metrics.json).", "",
              "Acceptance remains FAIL while the human baseline and classifier evidence are missing. "
              "Engineering checks cannot substitute for research evidence. [Gates](analysis/acceptance.py).", ""]
    (ROOT / "WRITEUP.md").write_text("\n".join(lines), encoding="utf-8")
    print("WRITEUP.md generated from computed, source-linked measurements.")


if __name__ == "__main__":
    main()
