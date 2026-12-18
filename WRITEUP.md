# Detection latency: a measurement pilot

## what is unmeasured

| Disclosure posture | Public notice | Latency | Source |
| --- | --- | --- | --- |
| victim_disclosed | 2026-07-16 | 6 days (single incident interval) | [Source](https://huggingface.co/blog/security-incident-july-2026) |
| self_audited | 2026-09-09 | unknown (onset unavailable; no latency inference) | [Source](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents) |
| volunteer_archaeology | 2026-09-04 | 102 days (median paired site intervals; common approximate notice anchors) | [Source](https://collusion.wiki/explorer/sites/) |

The moderator's documented changelog repair precedes the notice anchor by 94 calendar days. The exact repair-time calculation gives 93.025 days. First deletion date is unknown. The response did not establish agent recognition. [Dossier](https://collusion.wiki/); [computation](analysis/operator_metrics.py).

First located notices span 1 calendar day and 1.033 elapsed days. The midnight-normalized modal 24-hour proxy contains 27/30 sites (90%); among known notices, 93.1%. Without approximate anchors, 14/14 directly dated sites fit within 24 hours. Common 4 September anchors mechanically tighten latency. These are clustered disclosures, not one demonstrated publication event. [Events](data/notice_events.csv); [computation](analysis/notice_burst.py).

The hypothesis is that disclosure tracks asset ownership. These selected incidents cannot identify that causal effect. Private detection and unlocated public disclosures remain unmeasured. [Plan](ANALYSIS_PLAN.md).

## method

Use the beginning of each explorer date range as the first documented artifact. Preserve unknown starts and negative latency. Use dated X/HN notices, or explicitly approximate dossier anchors. Reuters failed after a retry. Fortune's generic venue references do not establish a dated, named cohort site. [Inventory](data/sites.csv); [fetch evidence](SOURCES.md); [source exclusions](results.json).

The original plan preceded fetching and repository results. Proposed numbers were already supplied. The amendment preceded new measurements. This is pre-execution registration, not blinded registration. [Plan and amendment](ANALYSIS_PLAN.md); [history](history/acceptance.jsonl).

Archive metadata precedes sampled bodies. The versioned ProWiki archive supplies saved text and original TS clocks. Human account identity is documented separately. Unsaved changes and manual authorship are not established. A is the fixed pre-incident DSE window. B is a separate same-engine dictionary comparator. Never pool A and B. [Acquisition](analysis/fp_acquire.py); [audit](data/fp_acquisition.json).

Score S1, S2, S3, S4, S6 and S7. Threshold is at least 3. Unknown features remain unavailable. S5 is unmeasured per edit and outside scoring. Full historical IPs do not supply independent ASN evidence. [Classifier](analysis/signatures.py); [score bounds](data/signature_scores.json).

## results

| Measure | Value |
| --- | --- |
| Paired sites / inventory | 14 / 30 |
| Coverage | 46.67% |
| Missing starts, requested right-censored count | 16 |
| Missing notice | 1 |
| Median / Q1 / Q3 | 102 / 101 / 103 days |
| Min / max | 74 / 116 days |
| Located operator attribution, paired | 0 / 14 |
| Community / report authors, paired | 5 / 9 |
| HF exploit milestone to notice | 5 days |
| HF notice minus lab detection | -3 days |

Values: [results.json](results.json). Scripts: [latency](analysis/latency.py), [operator metrics](analysis/operator_metrics.py).

The 102-day median rests on 14 sites clustered in May-June. The tight IQR (101-103) reflects the date window and shared anchors, not edit density. The inventory retains the missing starts. The requested right-censored label is not conventional survival censoring. [Coverage](coverage.md); [data](data/sites.csv).

The 2026-06-21 lab-knowledge date is IP attribution, not official confirmation. Its interval to the dossier is 75 days. This does not prove continuous lab knowledge or absence of all earlier disclosure. [Source](https://collusion.wiki/); [computation](analysis/latency.py).

B first: S1 is a same-engine comparator test, not an assumed weak-link finding. The dictionary default observed here is English; the fixed S1 rule is German. A zero rate would not validate S1 for German human page creation. [Dictionary response](raw/fp_b_de_rc520.html); [FP tables](data/fp_rates_b.csv).

| Set | Signature | Human n observable | FP hits | FP rate |
| --- | --- | --- | --- | --- |
| B | S1 | 1 | 0 | 0.0% |
| B | S2 | 1 | 0 | 0.0% |
| B | S3 | 1 | 0 | 0.0% |
| B | S4 | 1 | 0 | 0.0% |
| B | S6 | 1 | 0 | 0.0% |
| B | S7 | 1 | 0 | 0.0% |
| A | S1 | 0 | unknown | unknown |
| A | S2 | 0 | unknown | unknown |
| A | S3 | 0 | unknown | unknown |
| A | S4 | 0 | unknown | unknown |
| A | S6 | 0 | unknown | unknown |
| A | S7 | 0 | unknown | unknown |

A has 0 sourced saved human revisions; B has 1. Positive sample: 100 dataset-attributed revisions. Precision / recall / F1 on positive+A: unknown / unknown / unknown. The minimum negative-set gate is unmet. S1 cannot be declared the weakest rule. [Measurements](results.json); [acquisition audit](data/fp_acquisition.json).

Figures: [latency strip](figures/fig1_latency_strip.png), [noticer split](figures/fig2_noticer_split.png), [separate A/B FP](figures/fig3_fp_by_signature.png).

## limitations

| Limitation | Consequence |
| --- | --- |
| Partial footprint coverage | Earlier unseen artifacts can change latency. |
| Shared approximate notice anchors | Tight IQR and modal-24h proxy depend on date precision. |
| Missing and selected human revisions | A/B cannot validate classifier performance; English B is mismatched for German S1. |
| IP-based lab inference | Private knowledge and non-disclosure are unconfirmed. |
| Selected incident postures | Asset ownership is not a causal estimate. |

## what would falsify this

The registered descriptive criterion fails if operators account for at least half of independently verified first public notices. Anchored notices cannot settle that test. A matched prospective study can weaken the ownership hypothesis even if this split persists. [Criterion](ANALYSIS_PLAN.md).

## what a real instrument needs

Record UTC request and revision clocks, original bodies, operator alerts, identity evidence and public disclosure. Collect matched human saved edits and independent labels. Keep private awareness, agent attribution and public notice separate. Evaluate frozen rules on held-out data. [Requirements](ANALYSIS_PLAN.md); [M3 proposal](M3_BRIEF.md).

The honeypot is a separate prospective attempt. Controlled probes are excluded. Deployment and completed observation are distinct fields. [Evidence](honeypot/README.md); [metrics](honeypot/metrics.json).

The study gate remains FAIL while the A/B minimum or measured classifier evidence is missing. Engineering checks cannot substitute for research evidence. [Gates](analysis/acceptance.py).
