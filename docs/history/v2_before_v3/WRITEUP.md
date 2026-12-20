# Detection latency and disclosure

## what is unmeasured

| Disclosure posture | Public notice | Latency | Source |
| --- | --- | --- | --- |
| victim disclosed | 2026-07-16 | 6 days (single incident interval) | [Source](https://huggingface.co/blog/security-incident-july-2026) |
| self audited | 2026-09-09 | unknown (onset unavailable; no latency inference) | [Source](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents) |
| volunteer archaeology | 2026-09-04 | 102 days (median paired site intervals; common approximate notice anchors) | [Source](https://collusion.wiki/explorer/sites/) |

The moderator was already responding to the content: the dossier dates a changelog repair to 2 June. The gap to the notice anchor is 94 calendar days. Using the repair's UTC timestamp and a midnight notice anchor gives 93.025 days. The first deletion date and the date of agent recognition are unknown. [Dossier](https://collusion.wiki/); [computation](analysis/operator_metrics.py).

The first notices cluster around 4-5 September. Their span is 1 calendar day and 1.033 elapsed days. The midnight-normalized modal 24-hour proxy contains 26/30 sites (87%); among known notices, 92.9%. Without approximate anchors, 15/15 directly dated sites fit within 24 hours. Many rows share the 4 September publication anchor. That makes the latency distribution mechanically tight. The records contain several publications in a short window. [Events](data/notice_events.csv); [computation](analysis/notice_burst.py).

The comparison motivates a prospective test of asset ownership and disclosure. It does not establish a causal effect. Private detection and unlocated public disclosures remain unmeasured. [Plan](ANALYSIS_PLAN.md). The inventory shares hosts and one disclosure episode. It does not supply independent ownership experiments. [Adversarial audit](DEEP_AUDIT.md).

## method

The beginning of each explorer date range is the first documented artifact. Missing starts remain unknown; signed latency is kept. Notice dates come from focal X posts and HN timestamps or marked dossier anchors. Replies cannot borrow the focal post's date. The Reuters fetch failed after its retry. Bitily's explicitly unverified pointer is excluded; its notice stays unknown. Fortune's generic venue references do not establish a dated, named cohort site. [Inventory](data/sites.csv); [fetch evidence](SOURCES.md); [source exclusions](results.json).

The original plan was committed before fetching and repository results. Candidate numbers had already been supplied. The amendment was committed before the additional measurements. The registration was not blinded. [Plan and amendment](ANALYSIS_PLAN.md); [history](docs/history/acceptance.jsonl).

Revision lists were read before selected bodies. ProWiki's versioned archive supplies the saved text; its TS field supplies the original save time. Account identity has a separate citation. The archive cannot establish every unsaved change or who manually wrote each save. A uses the registered DSE date window. B uses the dictionary wikis on the same engine. Their FP tables are separate. Only A enters classifier evaluation with the positives. [Acquisition](analysis/fp_acquire.py); [audit](data/fp_acquisition.json).

The score uses S1, S2, S3, S4, S6 and S7, with the registered threshold of 3. Missing features remain unavailable. S5 is outside the score: there is no verified per-edit ASN attribution. A full historical IP alone does not resolve it. [Classifier](analysis/signatures.py); [score bounds](data/signature_scores.json).

## results

| Measure | Value |
| --- | --- |
| Paired sites / inventory | 14 / 30 |
| Coverage | 46.67% |
| Missing starts, requested right-censored count | 16 |
| Missing notice | 2 |
| Median / Q1 / Q3 | 102 / 101 / 103 days |
| Min / max | 74 / 116 days |
| Located operator attribution, paired | 0 / 14 |
| Community / report authors, paired | 7 / 7 |
| HF exploit milestone to notice | 5 days |
| HF notice minus lab detection | -3 days |

Values: [results.json](results.json). Scripts: [latency](analysis/latency.py), [operator metrics](analysis/operator_metrics.py).

The 102-day median rests on 14 sites clustered in May-June. The tight IQR (101-103) reflects the date window and shared anchors, not edit density. The inventory retains the missing starts. The requested right-censored label is not conventional survival censoring. [Coverage](coverage.md); [data](data/sites.csv).

The 2026-06-21 lab-knowledge date is IP attribution, not official confirmation. Its interval to the dossier is 75 days. This does not prove continuous lab knowledge or absence of all earlier disclosure. [Source](https://collusion.wiki/); [computation](analysis/latency.py).

B is shown first because it tests the template rule. The dictionary default observed here is English; the fixed S1 rule is German. Its S1 rate is based on one revision, so it cannot establish how often the German default appears in human-created pages. [Dictionary response](raw/fp_b_de_rc520.html); [FP tables](data/fp_rates_b.csv).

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

A has 0 sourced saved human revisions; B has 1. Positive sample: 100 dataset-attributed revisions. Precision / recall / F1 on positive+A: unknown / unknown / unknown. The baseline is too small to evaluate the detector or rank the rules. The acceptance gate therefore fails. [Measurements](results.json); [acquisition audit](data/fp_acquisition.json). The positive sample is DSE-only and weakly labelled. Its low source-label recovery is reported separately; it is not validated recall. [Independent audit](data/deep_audit.json).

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

The registered claim would fail if operators supplied at least half of independently verified first public notices. Anchored notices cannot settle that test. A matched prospective study can weaken the ownership hypothesis even if this split persists. [Criterion](ANALYSIS_PLAN.md).

## what a real instrument needs

Record UTC request and revision clocks, original bodies, operator alerts, identity evidence and public disclosure. Collect matched human saved edits and independent labels. Keep private awareness, agent attribution and public notice separate. Evaluate frozen rules on held-out data. [Requirements](ANALYSIS_PLAN.md); [M3 proposal](M3_BRIEF.md).

The honeypot is a separate prospective attempt. Controlled probes are excluded. Deployment and completed observation are distinct fields. [Evidence](honeypot/README.md); [metrics](honeypot/metrics.json).

Acceptance remains FAIL while the human baseline and classifier evidence are missing. Engineering checks cannot substitute for research evidence. [Gates](analysis/acceptance.py).
