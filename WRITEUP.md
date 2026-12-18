# Exposure before public disclosure

## what is unmeasured

| Disclosure posture | Public notice | Exposure | Source |
| --- | --- | --- | --- |
| victim disclosed | 2026-07-16 (single-source) | 6 days (single-source) | [Source](https://huggingface.co/blog/security-incident-july-2026) |
| self audited | 2026-09-09 (single-source) | unknown | [Source](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents) |
| volunteer archaeology | 2026-09-04 (single-source) | 102 days (single-source) | [Source](https://collusion.wiki/explorer/sites/) |

DSE awareness_to_disclosure_days is 94 calendar days (single-source). The dossier dates a changelog repair to 2 June, not first deletion or agent attribution. Exact repair-to-midnight-anchor sensitivity is 93.025 days. [Source](https://collusion.wiki/); [script](analysis/operator_metrics.py).

The requested eight-site directly dated subset covers 8/8 sites. Span: 1 calendar day, 0.512 elapsed days, 2 calendar dates touched (single-source). Modal 24 hours: 8/8 (100.0%; single-source). No common dossier anchors enter this calculation. [Events](data/notice_events.csv); [script](analysis/notice_burst.py).

The contrast is consistent with the ownership hypothesis. Ownership causation remains unidentified. True detection requires a per-site detection clock; public notice alone does not measure private detection. [Plan](ANALYSIS_PLAN.md).

## method

exposure_days = (t_notice - t_first)/86400. The explorer range start is a documented artifact date. Notices are located publications or approximate dossier anchors. The headline retains date-only normalization. Negative intervals remain. [Data](data/sites.csv); [script](analysis/exposure.py).

The full record contains 18 directly dated sites; eight form the requested primary subset (single-source). Eight is not the total evidence count. HN epoch 1788525032 is 4 September 2026 12:30:32 UTC; 1788528253 is 4 September 13:24:13 UTC. The first item names DSE, fractal and probier. Ludism occurs in the second. [HN 49563657](https://hacker-news.firebaseio.com/v0/item/49563657.json); [HN 49564286](https://hacker-news.firebaseio.com/v0/item/49564286.json).

browse revision=1 and oldid=1 returned current content. The documented RCS fallback recovered listed version 1.1 bodies. Empty unavailable versions were excluded. A uses pre-11-May DSE first saves from independently documented accounts. B1 uses ProWiki dictionaries. B2 uses pre-May MediaWiki saves and weaker non-bot account proxies. These are source-labelled controls; manual authorship is unverified. [Methods](data/fp_corpus_acquisition.json); [collector](analysis/fp_corpus.py).

Five scored rules: S1, S2, S3, S6, S7; threshold 3. S4 is descriptive, unmeasured_in_fp_corpus. S5 stays outside scoring. Isolated first saves do not provide complete actor chronology. Observed short S3 intervals can be positive; missing intervals cannot be false. Report observable denominators and bounds. A/B1/B2 are never pooled. Precision/recall use positives+A only. [Classifier](analysis/signatures.py).

The original plan preceded repository results; candidate numbers were known. Plan v3 preceded the new method. Earlier FAIL snapshots remain. [Registration](ANALYSIS_PLAN.md); [history](history/acceptance.jsonl).

## results

| Measure | Value |
| --- | --- |
| Paired sites / inventory | 14/30 (single-source) |
| Coverage | 46.67% (single-source) |
| Missing starts / notices | 16/2 (single-source) |
| Median exposure / Q1 / Q3 | 102/101/103 days (single-source) |
| Exposure min / max | 74/116 days (single-source) |
| Located operator attribution | 0/30 (single-source) |
| Paired community / report authors | 10/4 (single-source) |
| HF notice minus lab detection | -3 days (single-source) |

Values: [results.json](results.json). Independent corroboration of necessary components: [source-strength ledger](SOURCE_STRENGTH.md). Multiple URLs from one account are one family. Different sites' posts do not replicate the whole burst.

The 102-day exposure median rests on 14 sites clustered in May-June. Shared anchors mechanically tighten the IQR. This is not edit density or private detection delay. Missing starts remain; their requested right-censored label is not conventional survival censoring. The employee-IP-to-dossier interval is 75 days (single-source). It is IP attribution, not official lab knowledge. [Source](https://collusion.wiki/); [audit](DEEP_AUDIT.md).

| Set / engine | n | Why this n |
| --- | --- | --- |
| A / ProWiki | 100 (single-source) | target reached |
| B1 / ProWiki | 1 (single-source) | see ordered target logs; no pooling with MediaWiki |
| B2 / MediaWiki | 100 (single-source) | target reached |

| Set | Rule | FP hits / total n | Observable n | Population FP |
| --- | --- | --- | --- | --- |
| B1 | S1 | 0/1 | 1 | 0.0% (single-source) |
| B1 | S2 | 0/1 | 1 | 0.0% (single-source) |
| B1 | S3 | 0/1 | 0 | unknown (single-source) |
| B1 | S6 | 0/1 | 1 | 0.0% (single-source) |
| B1 | S7 | 0/1 | 1 | 0.0% (single-source) |
| B2 | S1 | 0/100 | 100 | 0.0% (single-source) |
| B2 | S2 | 0/100 | 100 | 0.0% (single-source) |
| B2 | S3 | 0/100 | 0 | unknown (single-source) |
| B2 | S6 | 0/100 | 100 | 0.0% (single-source) |
| B2 | S7 | 0/100 | 100 | 0.0% (single-source) |
| A | S1 | 2/100 | 100 | 2.0% (single-source) |
| A | S2 | 0/100 | 100 | 0.0% (single-source) |
| A | S3 | 6/100 | 6 | unknown (single-source) |
| A | S6 | 0/100 | 100 | 0.0% (single-source) |
| A | S7 | 0/100 | 100 | 0.0% (single-source) |

Positive sample: 100 source-labelled DSE revisions. Complete-evidence positive+A: precision 1, recall 0.06494, F1 0.122; evaluable human n=6 (single-source). Determinate score bounds: precision 1, recall 0.05263, F1 0.1 (single-source). Missing cadence selects the complete subset. Selected authors and proxy labels prevent broad performance claims. [Scores](data/signature_scores.json); [rates](results.json).

Figures: [exposure](figures/fig1_exposure_strip.png), [noticers](figures/fig2_noticer_split.png), [separate FP sets](figures/fig3_fp_by_signature.png).

## alternative explanations

Victim investigation capacity: compare owners matched on logging and response staff; an ownership difference persisting after matching would distinguish the ownership thesis.

Journalist interest: compare otherwise similar incidents with equal publicity opportunities; notice following coverage rather than owner response would support this rival.

Incident severity: match incidents on affected assets, duration and operational impact; differences explained by severity would weaken the ownership thesis.

These are prospective distinguishing observations, not effects estimated by the three-arm table. [Plan](ANALYSIS_PLAN.md).

## limitations

| Limitation | Consequence |
| --- | --- |
| Partial source-selected footprints | Full-inventory exposure is unidentified. |
| Shared disclosure anchors | Headline exposure is not private detection latency. |
| Selected authors and non-bot proxies | FP estimates do not transfer to all human edits. |
| Sparse actor chronology | S3 population FP remains unknown; S4 is unmeasured in controls. |
| Single-source dates and unmatched incidents | Official lab knowledge and ownership causation remain unconfirmed. |

## what would falsify this

The descriptive noticer claim fails if operators supply at least half of independently verified first public notices. A matched prospective comparison can contradict ownership even if this selected split persists. [Criterion](ANALYSIS_PLAN.md).

## what a real instrument needs

Record UTC activity, operator awareness, attribution and public disclosure separately. Preserve complete actor chronology and matched manual-human controls. Freeze rules before held-out evaluation. Keep a source ledger and response records. [Proposal](M3_BRIEF.md).

The separate honeypot keeps controlled-probe exclusions and completed observation. It does not establish agent identity. [Evidence](honeypot/README.md). Acceptance uses registered v3 corpus gates; passing them is not proof of detector validity. [Gate](analysis/acceptance.py).
