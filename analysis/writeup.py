"""Generate the short v3 report; source labels follow the source-strength ledger."""

import csv
import json

from analysis.fetch import ROOT
from analysis.identifiability import report_section as identification_section
from analysis.uncertainty import report_section as uncertainty_section
from analysis.recall_v5 import report_section as revision_section
from analysis.v5_report import augment
from analysis.selection_v6 import section as selection_section
from experiments.e1_local.summary import section as e1_section


def value(number):
    return "unknown" if number is None else f"{number:.4g}" if isinstance(number, (int, float)) else str(number)


def compact_tables(text: str) -> str:
    """Preserve Markdown cells while avoiding whitespace-only table tokens."""
    return "\n".join(
        "|".join(cell.strip() for cell in line.split("|"))
        if line.startswith("|") and line.endswith("|") else line
        for line in text.splitlines()
    ) + "\n"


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
             f"In the Hugging Face incident, public notice preceded OpenAI's reported security alert by {abs(r['hf_incident']['lab_known_to_public_days']):g} days (single-source). Hugging Face disclosed on {hf['first_notice_utc']}; OpenAI monitoring alerted on {hf['lab_detection_utc']}. The alert concerned Artifactory credentials; Hugging Face linkage followed on 20 July. [HF disclosure]({hf['notice_source_url']}); [OpenAI account]({hf['lab_detection_source_url']}); [calculation](analysis/exposure.py).", "",
             "| Disclosure posture | Public notice | Exposure | Source |", "| --- | --- | --- | --- |"]
    for row in r["disclosure_postures"]["rows"]:
        exposure = "unknown" if row["exposure_days"] in (None, "unknown") else f"{value(row['exposure_days'])} days (single-source)"
        lines.append(f"| {row['posture'].replace('_', ' ')} | {row['first_notice_utc']} (single-source) | {exposure} | [Source]({row['source_url']}) |")
    lines += ["", f"DSE awareness_to_disclosure_days is {awareness['days']:g} calendar days (single-source). The dossier dates a changelog repair to 2 June, not first deletion or agent attribution. Exact repair-to-midnight-anchor sensitivity is {awareness['elapsed_days_sensitivity']:g} days. [Source](https://collusion.wiki/); [script](analysis/operator_metrics.py).", "",
              f"The directly dated subset covers {p['known_sites']}/{p['subset_denominator']} sites. Span: {p['span_days']} calendar day, {p['elapsed_span_days']:.3f} elapsed days, {p['calendar_dates_touched']} calendar dates touched (single-source). Modal 24 hours: {p['modal_24h_sites']}/{p['known_sites']} ({p['modal_24h_share_known']:.1%}; single-source). No common dossier anchors enter this calculation. [Events](data/notice_events.csv); [script](analysis/notice_burst.py).", "",
              "Postures are consistent with the ownership hypothesis; causation and private detection remain unidentified. [Plan](ANALYSIS_PLAN.md).", "",
              "## method", "",
              "exposure_days = (t_notice - t_first)/86400. Starts are documented artifacts; notices include approximate anchors. Dates normalize to UTC days; signed intervals remain. [Data](data/sites.csv); [script](analysis/exposure.py).", "",
              f"The inventory has {direct['known_sites']} directly dated sites; eight form the requested primary subset (single-source). Eight is the primary subset. HN epoch 1788525032 is 4 September 2026 12:30:32 UTC; 1788528253 is 4 September 13:24:13 UTC. The first item names DSE, fractal and probier. Ludism occurs in the second. [HN 49563657](https://hacker-news.firebaseio.com/v0/item/49563657.json); [HN 49564286](https://hacker-news.firebaseio.com/v0/item/49564286.json).", "",
              "browse revision=1 and oldid=1 returned current content. The RCS fallback recovered listed version 1.1 bodies; empty versions were excluded. A uses DSE first saves. B1 revisions come from ProWiki dictionaries; their DSE biography identifies the author. A/B1 share author and identity evidence. B2 uses MediaWiki saves with weaker non-bot proxies. Manual authorship remains unverified. [Methods](data/fp_corpus_acquisition.json); [dictionary retry](data/dictionary_retry.json).", "",
              "Candidate signatures recover source labels; agent identity remains unvalidated. Five scored rules: S1, S2, S3, S6, S7; threshold 3. S4 is descriptive and unmeasured in controls; S5 stays unscored. Sparse chronology leaves S3 unknown. A/B1/B2 stay separate. Precision/recall use positives+A only. Relay specificity is unvalidated. [Signature analysis](analysis/signatures.py).", "",
              "Registration preceded repository results, with candidate numbers known. Prior FAILs remain. [Registration](ANALYSIS_PLAN.md); [history](docs/history/acceptance.jsonl).", "",
              "## results", "", "| Measure | Value |", "| --- | --- |",
              f"| Paired sites / inventory | {r['n']}/{r['total_sites']} (single-source) |",
              f"| Coverage | {r['coverage_pct']:.2f}% (single-source) |",
              f"| Missing starts / notices | {r['right_censored']}/{r['missing_notice']} (single-source) |",
              f"| Median exposure / Q1 / Q3 | {r['median']:g}/{r['q1']:g}/{r['q3']:g} days (single-source) |",
              f"| Exposure min / max | {r['min']:g}/{r['max']:g} days (single-source) |",
              f"| Located operator attribution | {r['operator_attribution']['count']}/{r['operator_attribution']['denominator']} (single-source) |",
              f"| Paired community / report authors | {r['noticer_counts_paired']['community']}/{r['noticer_counts_paired']['report_authors']} (single-source) |",
              f"| HF notice minus lab detection | {r['hf_incident']['lab_known_to_public_days']:g} days (single-source) |", "",
              "[Results](results.json); [source dependencies](SOURCE_STRENGTH.md). One account's URLs form one source family.", "",
              f"The {r['median']:g}-day exposure median rests on {r['n']} sites clustered in May-June. Shared anchors constrain interpretation; missing origins are not conventional censoring. The employee-IP-to-dossier interval is {r['wiki_lab_ip_inference']['days']:g} days (single-source). It is IP attribution, not official lab knowledge. [Source](https://collusion.wiki/); [audit](DEEP_AUDIT.md).", "",
              "| Set / engine | n | Why this n |", "| --- | --- | --- |"]
    for name in ("A", "B1", "B2"):
        info = acquisition["sets"][name]
        reason = "Dictionary revisions; shared author/identity evidence with A, not independent; indexes exhausted." if name == "B1" else info.get("why_small", "See target logs.")
        lines.append(f"| {name} / {'MediaWiki' if name == 'B2' else 'ProWiki'} | {info['n']} (single-source) | {reason} |")
    lines += ["", "[B1 provenance](results.json); [exclusions](data/dictionary_retry.json).", "",
              "| Rule | Complete-positive hits / n | Recall, complete | Full-sample hits / observable n | Recall, full population |",
              "| --- | --- | --- | --- | --- |"]
    for rule, info in s["per_signature_recall"].items():
        full = s["per_signature_recall_complete_evidence"][rule]
        complete_rate = "unknown" if full["population_recall"] is None else format(full["population_recall"], ".2%")
        population_rate = "unknown" if info["population_recall"] is None else format(info["population_recall"], ".2%")
        lines.append(f"| {rule} | {full['true_positives']}/{full['total_agent_n']} | {complete_rate} | {info['true_positives']}/{info['observable_agent_n']} | {population_rate} |")
    lines += ["", f"Full positive sample n={s['sampled_agent_n']} (single-source). Denominators are rule-specific; missingness leaves population recall unknown. [Bounds](data/signature_recall.csv). These measure source-label recovery."]
    lines += ["", "| Rule | A: FP/total; observable; rate | B1: FP/total; observable; rate | B2: FP/total; observable; rate |", "| --- | --- | --- | --- |"]
    for rule in s["scored_rules"]:
        cells = [rule]
        for name in ("A", "B1", "B2"):
            info = s["negative_sets"][name]["per_signature_fp"][rule]
            rate = info["population_fp_rate"]
            cells.append(f"{info['false_positives']}/{info['total_human_n']}; {info['observable_human_n']}; {'unknown' if rate is None else format(rate, '.1%')} (single-source)")
        lines.append("| " + " | ".join(cells) + " |")
    primary, bounded = s["primary_complete_evidence"], s["determinate_score_bounds"]
    lines += ["", f"The composite recovers {primary['tp']}/{primary['agent_n']} complete-evidence positives and misses {primary['fn']} (single-source). Positive+A: precision {value(primary['precision'])}, recall {value(primary['recall'])}, F1 {value(primary['f1'])}; only {primary['human_n']} human controls are complete. Determinate score bounds: precision {value(bounded['precision'])}, recall {value(bounded['recall'])}, F1 {value(bounded['f1'])} (single-source). S3 is low-observability: unavailable in A 94/100 and B2 100/100; completeness selects the cohort. [Scores](data/signature_scores.json); [rates](results.json).", "",
              "Figures: [exposure](figures/fig1_exposure_strip.png), [noticers](figures/fig2_noticer_split.png), [separate FP sets](figures/fig3_fp_by_signature.png).", "",
              "## alternative explanations", "",
              "Victim investigation capacity: match logging and response staff.", "",
              "Journalist interest: match publicity opportunities.", "",
              "Incident severity: match assets, duration and impact.", "",
              "These are prospective comparisons. [Plan](ANALYSIS_PLAN.md).", "",
              "## limitations", "", "| Limitation | Consequence |", "| --- | --- |",
              "| Partial source-selected footprints | Full-inventory interval is unidentified. |",
              "| Shared disclosure anchors | Shared publication clocks measure disclosure, not private detection. |",
              "| Shared A/B1 author evidence and weak B2 labels | FP estimates do not establish an independent human baseline. |",
              "| Sparse actor chronology | S3 population FP remains unknown; S4 is unmeasured in controls. |",
              "| Single-source dates and unmatched incidents | Official lab knowledge and ownership causation remain unconfirmed. |", "",
              "## Prospective test", "",
              "Operator-majority independently verified notices would falsify the noticer claim; matched comparisons test ownership. Relay prediction: \"Recall falls to near zero once agents stop relaying; the signatures detect the relay, not the agent.\" This has not been measured here; independent relay/non-relay labels are required. [Criterion](ANALYSIS_PLAN.md).", "",
              "Record distinct UTC clocks, complete chronology and matched manual controls; freeze rules before held-out evaluation. [Proposal](M3_BRIEF.md). The [honeypot](honeypot/README.md) retains completed observation and probe exclusions. Registered v3 [corpus gates](analysis/acceptance.py) validate evidence integrity; agent identity requires a separate evaluation.", ""]
    text = "\n".join(lines) + identification_section(ROOT) + uncertainty_section(ROOT) + e1_section(ROOT) + revision_section(ROOT)
    text = text.replace("# Exposure before public disclosure", "# Footprint-to-disclosure intervals")
    text = text.replace("| Exposure |", "| Footprint-to-disclosure interval |")
    text = text.replace("Median exposure", "Median footprint-to-disclosure interval").replace("Exposure min", "Interval min")
    text = text.replace("-day exposure median", "-day footprint-to-disclosure median")
    if (ROOT / "data/selection_v6.json").exists():
        text = text.replace("\n## results\n", "\n" + selection_section(ROOT) + "\n## results\n")
    if (ROOT / "data/source_tiers_v6.json").exists():
        counts = json.loads((ROOT / "data/source_tiers_v6.json").read_text(encoding="utf-8"))["counts"]
        text = text.replace("\n## limitations\n", f"\nSource tiers: single-source {counts['single-source']}; corroborated {counts['corroborated']}; replicated {counts['replicated']}. [Dependencies](data/source_tiers_v6.json).\n\n## limitations\n")
    (ROOT / "WRITEUP.md").write_text(compact_tables(augment(text, ROOT)), encoding="utf-8")
    print("WRITEUP.md generated from v3 measurements.")


if __name__ == "__main__":
    main()
