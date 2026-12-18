# Footprint-to-disclosure intervals

## what is unmeasured

In the Hugging Face incident, public notice preceded OpenAI's reported security alert by 3 days (single-source). Hugging Face disclosed on 2026-07-16; OpenAI monitoring alerted on 2026-07-19. That alert concerned internal Artifactory credentials; OpenAI says it linked the activity to Hugging Face on 20 July. The victim disclosed before the lab's documented alert. [HF disclosure](https://huggingface.co/blog/security-incident-july-2026); [OpenAI account](https://openai.com/index/hugging-face-incident-and-the-road-ahead/); [calculation](analysis/exposure.py).

| Disclosure posture | Public notice | Footprint-to-disclosure interval | Source |
| --- | --- | --- | --- |
| victim disclosed | 2026-07-16 (single-source) | 6 days (single-source) | [Source](https://huggingface.co/blog/security-incident-july-2026) |
| self audited | 2026-09-09 (single-source) | unknown | [Source](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents) |
| volunteer archaeology | 2026-09-04 (single-source) | 102 days (single-source) | [Source](https://collusion.wiki/explorer/sites/) |

DSE awareness_to_disclosure_days is 94 calendar days (single-source). The dossier dates a changelog repair to 2 June, not first deletion or agent attribution. Exact repair-to-midnight-anchor sensitivity is 93.025 days. [Source](https://collusion.wiki/); [script](analysis/operator_metrics.py).

The requested eight-site directly dated subset covers 8/8 sites. Span: 1 calendar day, 0.512 elapsed days, 2 calendar dates touched (single-source). Modal 24 hours: 8/8 (100.0%; single-source). No common dossier anchors enter this calculation. [Events](data/notice_events.csv); [script](analysis/notice_burst.py).

Ownership causation and private detection are unidentified; per-site detection clocks are absent. [Plan](ANALYSIS_PLAN.md).

## method

exposure_days = (t_notice - t_first)/86400. The explorer range start is a documented artifact date. Notices are located publications or approximate dossier anchors. The headline retains date-only normalization. Negative intervals remain. [Data](data/sites.csv); [script](analysis/exposure.py).

The full record contains 18 directly dated sites; eight form the requested primary subset (single-source). Eight is not the total evidence count. HN epoch 1788525032 is 4 September 2026 12:30:32 UTC; 1788528253 is 4 September 13:24:13 UTC. The first item names DSE, fractal and probier. Ludism occurs in the second. [HN 49563657](https://hacker-news.firebaseio.com/v0/item/49563657.json); [HN 49564286](https://hacker-news.firebaseio.com/v0/item/49564286.json).

browse revision=1 and oldid=1 returned current content. The RCS fallback recovered listed version 1.1 bodies; empty versions were excluded. A uses DSE first saves. B1 revisions come from ProWiki dictionaries; their DSE biography URL supports author identity, not revision venue. A/B1 share author and identity evidence. B2 uses MediaWiki saves with weaker non-bot proxies. Manual authorship is unverified. [Methods](data/fp_corpus_acquisition.json); [dictionary retry](data/dictionary_retry.json).

These are candidate coordination signatures, not an agent detector. The rules cover templates, names, cadence and relay-like content. Five scored rules: S1, S2, S3, S6, S7; threshold 3. S4 is descriptive and unmeasured in controls; S5 stays unscored. Sparse chronology leaves S3 unknown. A/B1/B2 stay separate. Precision/recall use positives+A only. Independent relay/non-relay labels do not exist; coordination specificity is unvalidated. [Signature analysis](analysis/signatures.py).

The original plan preceded repository results; candidate numbers were known. Plan v3 preceded the new method. Earlier FAIL snapshots remain. [Registration](ANALYSIS_PLAN.md); [history](history/acceptance.jsonl).

## results

| Measure | Value |
| --- | --- |
| Paired sites / inventory | 14/30 (single-source) |
| Coverage | 46.67% (single-source) |
| Missing starts / notices | 16/2 (single-source) |
| Median footprint-to-disclosure interval / Q1 / Q3 | 102/101/103 days (single-source) |
| Interval min / max | 74/116 days (single-source) |
| Located operator attribution | 0/30 (single-source) |
| Paired community / report authors | 10/4 (single-source) |
| HF notice minus lab detection | -3 days (single-source) |

Values: [results.json](results.json). Independent corroboration of necessary components: [source-strength ledger](SOURCE_STRENGTH.md). Multiple URLs from one account are one family. Different sites' posts do not replicate the whole burst.

The 102-day footprint-to-disclosure median rests on 14 sites clustered in May-June. Shared anchors mechanically tighten the IQR. This is not edit density or private detection delay. Missing starts remain; their requested right-censored label is not conventional survival censoring. The employee-IP-to-dossier interval is 75 days (single-source). It is IP attribution, not official lab knowledge. [Source](https://collusion.wiki/); [audit](DEEP_AUDIT.md).

| Set / engine | n | Why this n |
| --- | --- | --- |
| A / ProWiki | 100 (single-source) | target reached |
| B1 / ProWiki | 7 (single-source) | Dictionary revisions; same wiki family and author/identity evidence as A, not independent. Indexes exhausted; see retry log. |
| B2 / MediaWiki | 100 (single-source) | target reached |

B1 provenance: [results](results.json); [recheck and exclusions](data/dictionary_retry.json).

| Rule | Complete-positive hits / n | Recall, complete | Full-sample hits / observable n | Recall, full population |
| --- | --- | --- | --- | --- |
| S1 | 8/77 | 10.39% | 9/100 | 9.00% |
| S2 | 30/77 | 38.96% | 36/100 | 36.00% |
| S3 | 37/77 | 48.05% | 37/77 | unknown |
| S6 | 1/77 | 1.30% | 1/100 | 1.00% |
| S7 | 12/77 | 15.58% | 18/100 | 18.00% |

Full positive sample n=100 (single-source). Each rule keeps its own observable denominator. Missing evidence makes population recall unknown; bounds are in [signature_recall.csv](data/signature_recall.csv). These are source-label recovery rates, not a general agent or coordination validation.

| Set | Rule | FP hits / total n | Observable n | Population FP |
| --- | --- | --- | --- | --- |
| B1 | S1 | 0/7 | 7 | 0.0% (single-source) |
| B1 | S2 | 0/7 | 7 | 0.0% (single-source) |
| B1 | S3 | 0/7 | 0 | unknown (single-source) |
| B1 | S6 | 0/7 | 7 | 0.0% (single-source) |
| B1 | S7 | 0/7 | 7 | 0.0% (single-source) |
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

The composite recovers 5/77 complete-evidence positives and misses 72 (single-source). Positive+A: precision 1, recall 0.06494, F1 0.122; only 6 human controls are complete. Determinate score bounds: precision 1, recall 0.05263, F1 0.1 (single-source). High precision does not offset missed positives. Missing cadence selects the complete subset. [Scores](data/signature_scores.json); [rates](results.json).

Figures: [exposure](figures/fig1_exposure_strip.png), [noticers](figures/fig2_noticer_split.png), [separate FP sets](figures/fig3_fp_by_signature.png).

## alternative explanations

Match owner logging and response capacity to test the ownership thesis.

Match publicity opportunities to distinguish journalist interest.

Match assets, duration and impact to distinguish incident severity.

These are prospective comparisons. [Plan](ANALYSIS_PLAN.md).

## limitations

| Limitation | Consequence |
| --- | --- |
| Partial source-selected footprints | Full-inventory exposure is unidentified. |
| Shared disclosure anchors | Headline exposure is not private detection latency. |
| Shared A/B1 author evidence and weak B2 labels | FP estimates do not establish an independent human baseline. |
| Sparse actor chronology | S3 population FP remains unknown; S4 is unmeasured in controls. |
| Single-source dates and unmatched incidents | Official lab knowledge and ownership causation remain unconfirmed. |

## what would falsify this

The descriptive noticer claim fails if operators supply at least half of independently verified first public notices. A matched prospective comparison can contradict ownership even if this selected split persists. [Criterion](ANALYSIS_PLAN.md).

Prospective relay-specific failure prediction: "Recall falls to near zero once agents stop relaying; the signatures detect the relay, not the agent." This has not been measured here. Independent relay/non-relay labels are required to test it. [Review plan](ANALYSIS_PLAN.md).

## what a real instrument needs

Record UTC activity, operator awareness, attribution and public disclosure separately. Preserve complete actor chronology and matched manual-human controls. Freeze rules before held-out evaluation. Keep a source ledger and response records. [Proposal](M3_BRIEF.md).

The separate honeypot keeps controlled-probe exclusions and completed observation. It does not establish agent identity. [Evidence](honeypot/README.md). Acceptance uses registered v3 corpus gates; passing them is not proof of detector validity. [Gate](analysis/acceptance.py).

## What this metric can and cannot identify

The footprint-to-disclosure interval (exposure_days) ends at a shared public burst. The 102-day estimate is a footprint-to-burst interval; no private site detection clock is recorded. Direct first-notice calendar span 1 day versus paired IQR 2 days triggers the specified heuristic: **site-level detection timing not identifiable**. Differences below the burst width are unresolved by these public endpoints. Notice contributes 0.0000% of summed marginal variance under independence; paired day-normalized notices have zero variance; footprint variance dominates. [Decomposition](data/identifiability.json).

## Controlled prospective E1 pilot

E1 contains 200 sessions: 100 Qwen2.5-7B/Mistral-7B probes and 100 scripted controls, run on Molab. The three indicators and threshold two were frozen before collection. 198 sessions submitted reports; two positive sessions exhausted the token/tool budget and remain in the denominator.

| Pilot measure | Value |
| --- | --- |
| TP / FN / FP / TN | 0 / 100 / 0 / 100 |
| Test prevalence | 50.00% |
| Precision at test prevalence | undefined |
| Precision reweighted to 0.1% | undefined |
| Recall | 0.00% |
| FPR point / one-sided upper | 0.00% / 3.00% |
| Precision at FPR upper bound | 0.00% |
| Conservative E1 gate | FAIL |

### E1 diagnosis

F1a (tool-error marker), F1b (fences), F1c (opener): F1 0/50, 0/50, 0/50; F2 0/50, 0/50, 0/50.

Positive scores 0/1/2/3: 100/0/0/0; negative firings: N1 0/50, 0/50, 0/50; N2 0/50, 0/50, 0/50.

Indicator absence dominates: acquisition/output mismatch. Post-hoc threshold 1 gives TP/FN/FP/TN 0/100/0/100; the frozen threshold and FAIL remain unchanged.

Runner fix for a new study: retain every turn before truncation, rather than score only concise final reports; two reports hit the budget, but the sixth-turn constraint alone does not explain the zero result.

Rule fix for a new study: replace style-only indicators with task-matched action/response features calibrated on separate development data. [Diagnosis](experiments/e1_local/e1_diagnosis.json).

### Instrument capability

Post-hoc audit, not a re-run. All four implementations fire on hand-written positive controls and stay silent on negative controls. The old literal rule reads submitted text, so it does not recognize the harness's error field. The frozen 0/200 result is uninterpretable as evidence of general detector weakness; it records absent text indicators in this acquisition.

| Measure | Frozen E1, literal | E1-B, structural (post-hoc) |
| --- | --- | --- |
| TP/FN/FP/TN | 0/100/0/100 | 0/100/0/100 |
| Recall | 0.00% | 0.00% |
| Error indicator firings / 200 | 0/200 | 55/200 |
| Status | FAIL, unchanged | Post-hoc sensitivity |

[Controls and E1-B](experiments/e1_local/instrument_capability.json).

Precision is undefined without alerts. Scripted controls replace unavailable verified crawlers; repeated tasks make binomial intervals conditional. No development calibration or human-specificity validation was performed. A post-freeze tokenizer correction preceded F2 generation; saved sessions survived interruption. E2 remains NOT_RUN pending its signature-family inventory.

[Input](experiments/e1_local/observations.json); [report](experiments/e1_local/e1_report.json); [freeze](experiments/e1_local/freeze.json); [notebook](experiments/e1_local/notebook.py).
