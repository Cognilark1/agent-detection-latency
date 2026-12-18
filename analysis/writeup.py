"""Generate the short v3 report; source labels follow the source-strength ledger."""

import csv
import json

from analysis.fetch import ROOT
from experiments.e1_local.summary import section as e1_section


def value(number):
    return "unknown" if number is None else f"{number:.4g}" if isinstance(number, (int, float)) else str(number)


def main():
    r = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    p = r["notice_burst"]["primary_eight_site_direct_notices"]
    direct = r["notice_burst"]["direct_source_sensitivity"]
    awareness = r["awareness_to_disclosure_days"]["observations"][0]
    s = r["signatures"]
    acquisition = json.loads((ROOT / "data/fp_corpus_acquisition.json").read_text(encoding="utf-8"))
    with (ROOT / "data/hf_incident.csv").open(encoding="utf-8", newline="") as handle:
        hf = next(csv.DictReader(handle))
    lines = ["# Exposure before public disclosure", "", "## what is unmeasured", "",
             f"In the Hugging Face incident, public notice preceded OpenAI's reported security alert by {abs(r['hf_incident']['lab_known_to_public_days']):g} days (single-source). Hugging Face disclosed on {hf['first_notice_utc']}; OpenAI monitoring alerted on {hf['lab_detection_utc']}. That alert concerned internal Artifactory credentials; OpenAI says it linked the activity to Hugging Face on 20 July. The victim disclosed before the lab's documented alert. [HF disclosure]({hf['notice_source_url']}); [OpenAI account]({hf['lab_detection_source_url']}); [calculation](analysis/exposure.py).", "",
             "| Disclosure posture | Public notice | Exposure | Source |", "| --- | --- | --- | --- |"]
    for row in r["disclosure_postures"]["rows"]:
        exposure = "unknown" if row["exposure_days"] in (None, "unknown") else f"{value(row['exposure_days'])} days (single-source)"
        lines.append(f"| {row['posture'].replace('_', ' ')} | {row['first_notice_utc']} (single-source) | {exposure} | [Source]({row['source_url']}) |")
    lines += ["", f"DSE awareness_to_disclosure_days is {awareness['days']:g} calendar days (single-source). The dossier dates a changelog repair to 2 June, not first deletion or agent attribution. Exact repair-to-midnight-anchor sensitivity is {awareness['elapsed_days_sensitivity']:g} days. [Source](https://collusion.wiki/); [script](analysis/operator_metrics.py).", "",
              f"The requested eight-site directly dated subset covers {p['known_sites']}/{p['subset_denominator']} sites. Span: {p['span_days']} calendar day, {p['elapsed_span_days']:.3f} elapsed days, {p['calendar_dates_touched']} calendar dates touched (single-source). Modal 24 hours: {p['modal_24h_sites']}/{p['known_sites']} ({p['modal_24h_share_known']:.1%}; single-source). No common dossier anchors enter this calculation. [Events](data/notice_events.csv); [script](analysis/notice_burst.py).", "",
              "The contrast is consistent with the ownership hypothesis. Ownership causation remains unidentified. True detection requires a per-site detection clock; public notice alone does not measure private detection. [Plan](ANALYSIS_PLAN.md).", "",
              "## method", "",
              "exposure_days = (t_notice - t_first)/86400. The explorer range start is a documented artifact date. Notices are located publications or approximate dossier anchors. The headline retains date-only normalization. Negative intervals remain. [Data](data/sites.csv); [script](analysis/exposure.py).", "",
              f"The full record contains {direct['known_sites']} directly dated sites; eight form the requested primary subset (single-source). Eight is not the total evidence count. HN epoch 1788525032 is 4 September 2026 12:30:32 UTC; 1788528253 is 4 September 13:24:13 UTC. The first item names DSE, fractal and probier. Ludism occurs in the second. [HN 49563657](https://hacker-news.firebaseio.com/v0/item/49563657.json); [HN 49564286](https://hacker-news.firebaseio.com/v0/item/49564286.json).", "",
              "browse revision=1 and oldid=1 returned current content. The RCS fallback recovered listed version 1.1 bodies; empty versions were excluded. A uses DSE first saves. B1 revisions come from ProWiki dictionaries; their DSE biography URL supports author identity, not revision venue. A/B1 share author and identity evidence. B2 uses MediaWiki saves with weaker non-bot proxies. Manual authorship is unverified. [Methods](data/fp_corpus_acquisition.json); [dictionary retry](data/dictionary_retry.json).", "",
              "These are candidate coordination signatures, not an agent detector. The rules cover templates, names, cadence and relay-like content. Five scored rules: S1, S2, S3, S6, S7; threshold 3. S4 is descriptive and unmeasured in controls; S5 stays unscored. Sparse chronology leaves S3 unknown. A/B1/B2 stay separate. Precision/recall use positives+A only. Independent relay/non-relay labels do not exist; coordination specificity is unvalidated. [Signature analysis](analysis/signatures.py).", "",
              "The original plan preceded repository results; candidate numbers were known. Plan v3 preceded the new method. Earlier FAIL snapshots remain. [Registration](ANALYSIS_PLAN.md); [history](history/acceptance.jsonl).", "",
              "## results", "", "| Measure | Value |", "| --- | --- |",
              f"| Paired sites / inventory | {r['n']}/{r['total_sites']} (single-source) |",
              f"| Coverage | {r['coverage_pct']:.2f}% (single-source) |",
              f"| Missing starts / notices | {r['right_censored']}/{r['missing_notice']} (single-source) |",
              f"| Median exposure / Q1 / Q3 | {r['median']:g}/{r['q1']:g}/{r['q3']:g} days (single-source) |",
              f"| Exposure min / max | {r['min']:g}/{r['max']:g} days (single-source) |",
              f"| Located operator attribution | {r['operator_attribution']['count']}/{r['operator_attribution']['denominator']} (single-source) |",
              f"| Paired community / report authors | {r['noticer_counts_paired']['community']}/{r['noticer_counts_paired']['report_authors']} (single-source) |",
              f"| HF notice minus lab detection | {r['hf_incident']['lab_known_to_public_days']:g} days (single-source) |", "",
              "Values: [results.json](results.json). Independent corroboration of necessary components: [source-strength ledger](SOURCE_STRENGTH.md). Multiple URLs from one account are one family. Different sites' posts do not replicate the whole burst.", "",
              f"The {r['median']:g}-day exposure median rests on {r['n']} sites clustered in May-June. Shared anchors mechanically tighten the IQR. This is not edit density or private detection delay. Missing starts remain; their requested right-censored label is not conventional survival censoring. The employee-IP-to-dossier interval is {r['wiki_lab_ip_inference']['days']:g} days (single-source). It is IP attribution, not official lab knowledge. [Source](https://collusion.wiki/); [audit](DEEP_AUDIT.md).", "",
              "| Set / engine | n | Why this n |", "| --- | --- | --- |"]
    for name in ("A", "B1", "B2"):
        info = acquisition["sets"][name]
        reason = "Dictionary revisions; same wiki family and author/identity evidence as A, not independent. Indexes exhausted; see retry log." if name == "B1" else info.get("why_small", "See target logs.")
        lines.append(f"| {name} / {'MediaWiki' if name == 'B2' else 'ProWiki'} | {info['n']} (single-source) | {reason} |")
    lines += ["", "B1 revision venues and shared identity evidence are separated in [results.json](results.json). The bounded German/English recheck and exclusions are in [dictionary_retry.json](data/dictionary_retry.json).", "",
              "| Rule | Complete-positive hits / n | Recall, complete | Full-sample hits / observable n | Recall, full population |",
              "| --- | --- | --- | --- | --- |"]
    for rule, info in s["per_signature_recall"].items():
        full = s["per_signature_recall_complete_evidence"][rule]
        complete_rate = "unknown" if full["population_recall"] is None else format(full["population_recall"], ".2%")
        population_rate = "unknown" if info["population_recall"] is None else format(info["population_recall"], ".2%")
        lines.append(f"| {rule} | {full['true_positives']}/{full['total_agent_n']} | {complete_rate} | {info['true_positives']}/{info['observable_agent_n']} | {population_rate} |")
    lines += ["", f"Full positive sample n={s['sampled_agent_n']} (single-source). Each rule keeps its own observable denominator. Missing evidence makes population recall unknown; bounds are in [signature_recall.csv](data/signature_recall.csv). These are source-label recovery rates, not a general agent or coordination validation."]
    lines += ["", "| Set | Rule | FP hits / total n | Observable n | Population FP |", "| --- | --- | --- | --- | --- |"]
    for name in ("B1", "B2", "A"):
        for rule, info in s["negative_sets"][name]["per_signature_fp"].items():
            rate = info["population_fp_rate"]
            lines.append(f"| {name} | {rule} | {info['false_positives']}/{info['total_human_n']} | {info['observable_human_n']} | {'unknown' if rate is None else format(rate, '.1%')} (single-source) |")
    primary, bounded = s["primary_complete_evidence"], s["determinate_score_bounds"]
    lines += ["", f"The composite recovers {primary['tp']}/{primary['agent_n']} complete-evidence positives and misses {primary['fn']} (single-source). Positive+A: precision {value(primary['precision'])}, recall {value(primary['recall'])}, F1 {value(primary['f1'])}; only {primary['human_n']} human controls are complete. Determinate score bounds: precision {value(bounded['precision'])}, recall {value(bounded['recall'])}, F1 {value(bounded['f1'])} (single-source). High precision does not offset missed positives. Missing cadence selects the complete subset. [Scores](data/signature_scores.json); [rates](results.json).", "",
              "Figures: [exposure](figures/fig1_exposure_strip.png), [noticers](figures/fig2_noticer_split.png), [separate FP sets](figures/fig3_fp_by_signature.png).", "",
              "## alternative explanations", "",
              "Victim investigation capacity: compare owners matched on logging and response staff; an ownership difference persisting after matching would distinguish the ownership thesis.", "",
              "Journalist interest: compare otherwise similar incidents with equal publicity opportunities; notice following coverage rather than owner response would support this rival.", "",
              "Incident severity: match incidents on affected assets, duration and operational impact; differences explained by severity would weaken the ownership thesis.", "",
              "These are prospective distinguishing observations, not effects estimated by the three-arm table. [Plan](ANALYSIS_PLAN.md).", "",
              "## limitations", "", "| Limitation | Consequence |", "| --- | --- |",
              "| Partial source-selected footprints | Full-inventory exposure is unidentified. |",
              "| Shared disclosure anchors | Headline exposure is not private detection latency. |",
              "| Shared A/B1 author evidence and weak B2 labels | FP estimates do not establish an independent human baseline. |",
              "| Sparse actor chronology | S3 population FP remains unknown; S4 is unmeasured in controls. |",
              "| Single-source dates and unmatched incidents | Official lab knowledge and ownership causation remain unconfirmed. |", "",
              "## what would falsify this", "",
              "The descriptive noticer claim fails if operators supply at least half of independently verified first public notices. A matched prospective comparison can contradict ownership even if this selected split persists. [Criterion](ANALYSIS_PLAN.md).", "",
              "Prospective relay-specific failure prediction: \"Recall falls to near zero once agents stop relaying; the signatures detect the relay, not the agent.\" This has not been measured here. Independent relay/non-relay labels are required to test it. [Review plan](ANALYSIS_PLAN.md).", "",
              "## what a real instrument needs", "",
              "Record UTC activity, operator awareness, attribution and public disclosure separately. Preserve complete actor chronology and matched manual-human controls. Freeze rules before held-out evaluation. Keep a source ledger and response records. [Proposal](M3_BRIEF.md).", "",
              "The separate honeypot keeps controlled-probe exclusions and completed observation. It does not establish agent identity. [Evidence](honeypot/README.md). Acceptance uses registered v3 corpus gates; passing them is not proof of detector validity. [Gate](analysis/acceptance.py).", ""]
    (ROOT / "WRITEUP.md").write_text("\n".join(lines) + e1_section(ROOT), encoding="utf-8")
    print("WRITEUP.md generated from v3 measurements.")


if __name__ == "__main__":
    main()
