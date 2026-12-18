"""Render the registered measurements, including unknown and weaker results."""

import json
from analysis.fetch import ROOT


def value(number, suffix="") -> str:
    return "unknown" if number is None or number == "unknown" else f"{number:g}{suffix}"


def main() -> None:
    results = json.loads((ROOT / "results.json").read_text())
    signatures = results["signatures"]
    awareness = results["operator_awareness_days"]["observations"]
    operator = results["operator_attribution"]
    burst = results["notice_burst"]["first_notices"]
    direct = results["notice_burst"]["direct_source_sensitivity"]
    hf = results["hf_incident"]
    wiki = results["wiki_lab_ip_inference"]
    lines = ["# Detection latency: a measurement pilot", "", "## what is unmeasured", "",
             "| Disclosure posture | Public notice | Latency | Source |", "| --- | --- | --- | --- |"]
    for row in results["disclosure_postures"]["rows"]:
        lines.append(f"| {row['posture']} | {row['first_notice_utc']} | {value(row['latency_days'], ' days')} ({row['metric']}) | [Source]({row['source_url']}) |")
    lines += ["", f"The moderator's documented changelog repair precedes the notice anchor by {value(awareness[0]['days'])} calendar days. "
              f"The exact repair-time calculation gives {value(awareness[0]['elapsed_days_sensitivity'])} days. "
              "First deletion date is unknown. The response did not establish agent recognition. "
              "[Dossier](https://collusion.wiki/); [computation](analysis/operator_metrics.py).", "",
              f"First located notices span {burst['span_days']} calendar day and {burst['elapsed_span_days']:.3f} elapsed days. "
              f"The midnight-normalized modal 24-hour proxy contains {burst['modal_24h_sites']}/{results['total_sites']} sites "
              f"({burst['modal_24h_share_all']:.0%}); among known notices, {burst['modal_24h_share_known']:.1%}. "
              f"Without approximate anchors, {direct['modal_24h_sites']}/{direct['known_sites']} directly dated sites fit within 24 hours. "
              "Common 4 September anchors mechanically tighten latency. These are clustered disclosures, not one demonstrated publication event. "
              "[Events](data/notice_events.csv); [computation](analysis/notice_burst.py).", "",
              "The hypothesis is that disclosure tracks asset ownership. These selected incidents cannot identify that causal effect. "
              "Private detection and unlocated public disclosures remain unmeasured. [Plan](ANALYSIS_PLAN.md).", "",
              "## method", "",
              "Use the beginning of each explorer date range as the first documented artifact. Preserve unknown starts and negative latency. "
              "Use dated X/HN notices, or explicitly approximate dossier anchors. Reuters failed after a retry. "
              "Fortune's generic venue references do not establish a dated, named cohort site. "
              "[Inventory](data/sites.csv); [fetch evidence](SOURCES.md); [source exclusions](results.json).", "",
              "The original plan preceded fetching and repository results. Proposed numbers were already supplied. The amendment preceded new measurements. "
              "This is pre-execution registration, not blinded registration. [Plan and amendment](ANALYSIS_PLAN.md); [history](history/acceptance.jsonl).", "",
              "Archive metadata precedes sampled bodies. The versioned ProWiki archive supplies saved text and original TS clocks. "
              "Human account identity is documented separately. Unsaved changes and manual authorship are not established. "
              "A is the fixed pre-incident DSE window. B is a separate same-engine dictionary comparator. Never pool A and B. "
              "[Acquisition](analysis/fp_acquire.py); [audit](data/fp_acquisition.json).", "",
              "Score S1, S2, S3, S4, S6 and S7. Threshold is at least 3. Unknown features remain unavailable. "
              "S5 is unmeasured per edit and outside scoring. Full historical IPs do not supply independent ASN evidence. "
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
              "B first: S1 is a same-engine comparator test, not an assumed weak-link finding. "
              "The dictionary default observed here is English; the fixed S1 rule is German. "
              "A zero rate would not validate S1 for German human page creation. "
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
              "The minimum negative-set gate is unmet. S1 cannot be declared the weakest rule. "
              "[Measurements](results.json); [acquisition audit](data/fp_acquisition.json).", "",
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
              "The registered descriptive criterion fails if operators account for at least half of independently verified first public notices. "
              "Anchored notices cannot settle that test. A matched prospective study can weaken the ownership hypothesis even if this split persists. "
              "[Criterion](ANALYSIS_PLAN.md).", "",
              "## what a real instrument needs", "",
              "Record UTC request and revision clocks, original bodies, operator alerts, identity evidence and public disclosure. "
              "Collect matched human saved edits and independent labels. Keep private awareness, agent attribution and public notice separate. "
              "Evaluate frozen rules on held-out data. [Requirements](ANALYSIS_PLAN.md); [M3 proposal](M3_BRIEF.md).", "",
              "The honeypot is a separate prospective attempt. Controlled probes are excluded. "
              "Deployment and completed observation are distinct fields. [Evidence](honeypot/README.md); [metrics](honeypot/metrics.json).", "",
              "The study gate remains FAIL while the A/B minimum or measured classifier evidence is missing. "
              "Engineering checks cannot substitute for research evidence. [Gates](analysis/acceptance.py).", ""]
    (ROOT / "WRITEUP.md").write_text("\n".join(lines), encoding="utf-8")
    print("WRITEUP.md generated from computed, source-linked measurements.")


if __name__ == "__main__":
    main()
