# Footprint-to-disclosure intervals

**Negative calibration example under the later staged spec.** We deliberately treat this study as a negative example for private detection timing: the 102-day footprint-to-disclosure interval includes shared publication anchors, not a measured detection endpoint. `d_anchor_inference` rejects the missing site-local event clocks; `d_mean_only` rejects presenting the median alone as a tail-complete runtime summary. The corpus integrity gate still passes. This is a later interpretation, not a claim that the original study was designed to fail. [Spec section 4](SPEC.md#4-measurement-checks-and-the-negative-calibration-example); [executed detector outputs](data/spec_negative_v5.json).

## what is unmeasured

In the Hugging Face incident, public notice preceded OpenAI's reported security alert by 3 days (single-source). Hugging Face disclosed on 2026-07-16; OpenAI monitoring alerted on 2026-07-19. The alert concerned Artifactory credentials; Hugging Face linkage followed on 20 July. [HF disclosure](https://huggingface.co/blog/security-incident-july-2026); [OpenAI account](https://openai.com/index/hugging-face-incident-and-the-road-ahead/); [calculation](analysis/exposure.py).

|Disclosure posture|Public notice|Footprint-to-disclosure interval|Source|
|---|---|---|---|
|victim disclosed|2026-07-16 (single-source)|6 days (single-source)|[Source](https://huggingface.co/blog/security-incident-july-2026)|
|self audited|2026-09-09 (single-source)|unknown|[Source](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents)|
|volunteer archaeology|2026-09-04 (single-source)|102 days (single-source)|[Source](https://collusion.wiki/explorer/sites/)|

DSE awareness_to_disclosure_days is 94 calendar days (single-source). The dossier dates a changelog repair to 2 June, not first deletion or agent attribution. Exact repair-to-midnight-anchor sensitivity is 93.025 days. [Source](https://collusion.wiki/); [script](analysis/operator_metrics.py).

The directly dated subset covers 8/8 sites. Span: 1 calendar day, 0.512 elapsed days, 2 calendar dates touched (single-source). Modal 24 hours: 8/8 (100.0%; single-source). No common dossier anchors enter this calculation. [Events](data/notice_events.csv); [script](analysis/notice_burst.py).

Postures are consistent with the ownership hypothesis; causation and private detection remain unidentified. [Plan](ANALYSIS_PLAN.md).

## Negative notice-to-lab-alert interval

**hf_notice_minus_lab_days = -3.0**: Hugging Face's public notice on 2026-07-16 preceded OpenAI's documented security alert on 2026-07-19. The negative sign is retained: the victim disclosed before that lab alert. This is consistent with the ownership reading and weakens a universal assumption that labs detect first, but it does not establish ownership causation or exclude earlier undocumented lab awareness. The alert concerned Artifactory credentials; OpenAI linked the activity to Hugging Face on 20 July. The lab-alert date remains single-source and the two events have different scopes. [Victim notice](https://huggingface.co/blog/security-incident-july-2026); [lab account](https://openai.com/index/hugging-face-incident-and-the-road-ahead/); [Signed-interval audit](data/hf_interval_v5.json).

## method

exposure_days = (t_notice - t_first)/86400. Starts are documented artifacts; notices include approximate anchors. Dates normalize to UTC days; signed intervals remain. [Data](data/sites.csv); [script](analysis/exposure.py).

The inventory has 18 directly dated sites; eight form the requested primary subset (single-source). Eight is the primary subset. HN epoch 1788525032 is 4 September 2026 12:30:32 UTC; 1788528253 is 4 September 13:24:13 UTC. The first item names DSE, fractal and probier. Ludism occurs in the second. [HN 49563657](https://hacker-news.firebaseio.com/v0/item/49563657.json); [HN 49564286](https://hacker-news.firebaseio.com/v0/item/49564286.json).

browse revision=1 and oldid=1 returned current content. The RCS fallback recovered listed version 1.1 bodies; empty versions were excluded. A uses DSE first saves. B1 revisions come from ProWiki dictionaries; their DSE biography identifies the author. A/B1 share author and identity evidence. B2 uses MediaWiki saves with weaker non-bot proxies. Manual authorship remains unverified. [Methods](data/fp_corpus_acquisition.json); [dictionary retry](data/dictionary_retry.json).

Candidate signatures recover source labels; agent identity remains unvalidated. Five scored rules: S1, S2, S3, S6, S7; threshold 3. S4 is descriptive and unmeasured in controls; S5 stays unscored. Sparse chronology leaves S3 unknown. A/B1/B2 stay separate. Precision/recall use positives+A only. Relay specificity is unvalidated. [Signature analysis](analysis/signatures.py).

Registration preceded repository results, with candidate numbers known. Prior FAILs remain. [Registration](ANALYSIS_PLAN.md); [history](history/acceptance.jsonl).

## Selection dependence

The corpus is source-selected on agent attribution that includes self-identification as OpenAI. Names such as OpenAI* are therefore part of the selection evidence, not an independent agent identity test. The export is not documented as an exclusive OpenAI* filter.

S2 appears in 26/29 composite hits; removing S2 loses 21/29. S2-alone recall measures name-rule matching, while the composite requires another cue. Unlabelled-agent deployments should expect lower recall absent independently validated behavioral signals; this cohort does not measure deployment recall.

|Variant|TP/positive n|Recall|FP/A n|
|---|---|---|---|
|S2-alone|36/100|0.36|0/100|
|S2-removed|8/100|0.08|0/100|
|composite|29/100|0.29|0/100|

S2-removed scores S1/S3/S7 at the same minimum threshold two and is invariant to name substitution. S3 remains low-observability. S1 A retains its published 2/100 observed firings; the rev-1 audit marks creation-text comparison unmeasured because cmd=full supplies history, while 1.1 text matches the frozen body and differs from 1.2. [Ablation and metadata challenge](data/selection_v6.json); [rev-1 audit](data/rev1_semantics.json).

## results

|Measure|Value|
|---|---|
|Paired sites / inventory|14/30 (single-source)|
|Coverage|46.67% (single-source)|
|Missing starts / notices|16/2 (single-source)|
|Median footprint-to-disclosure interval / Q1 / Q3|102/101/103 days (single-source)|
|Interval min / max|74/116 days (single-source)|
|Located operator attribution|0/30 (single-source)|
|Paired community / report authors|10/4 (single-source)|
|HF notice minus lab detection|-3 days (single-source)|

[Results](results.json); [source dependencies](SOURCE_STRENGTH.md). One account's URLs form one source family.

The 102-day footprint-to-disclosure median rests on 14 sites clustered in May-June. Shared anchors constrain interpretation; missing origins are not conventional censoring. The employee-IP-to-dossier interval is 75 days (single-source). It is IP attribution, not official lab knowledge. [Source](https://collusion.wiki/); [audit](DEEP_AUDIT.md).

|Set / engine|n|Why this n|
|---|---|---|
|A / ProWiki|100 (single-source)|target reached|
|B1 / ProWiki|7 (single-source)|Dictionary revisions; shared author/identity evidence with A, not independent; indexes exhausted.|
|B2 / MediaWiki|100 (single-source)|target reached|

[B1 provenance](results.json); [exclusions](data/dictionary_retry.json).

B1 is a **single-author control**: n=7, one identified author (HelmutLeitner), not a population. A/B1 share author and identity evidence. Identity attribution does not prove manual authorship of every revision. [Identity and revision sources](data/b1_control_v5.json).

|Rule|Complete-positive hits / n|Recall, complete|Full-sample hits / observable n|Recall, full population|
|---|---|---|---|---|
|S1|8/77|10.39%|9/100|9.00%|
|S2|30/77|38.96%|36/100|36.00%|
|S3|37/77|48.05%|37/77|unknown|
|S6|1/77|1.30%|1/100|1.00%|
|S7|12/77|15.58%|18/100|18.00%|

Full positive sample n=100 (single-source). Denominators are rule-specific; missingness leaves population recall unknown. [Bounds](data/signature_recall.csv). These measure source-label recovery.

|Set|Rule|FP hits / total n|Observable n|Population FP|
|---|---|---|---|---|
|B1|S1|0/7|7|0.0% (single-source)|
|B1|S2|0/7|7|0.0% (single-source)|
|B1|S3|0/7|0|unknown (single-source)|
|B1|S6|0/7|7|0.0% (single-source)|
|B1|S7|0/7|7|0.0% (single-source)|
|B2|S1|0/100|100|0.0% (single-source)|
|B2|S2|0/100|100|0.0% (single-source)|
|B2|S3|0/100|0|unknown (single-source)|
|B2|S6|0/100|100|0.0% (single-source)|
|B2|S7|0/100|100|0.0% (single-source)|
|A|S1|2/100|100|2.0% (single-source)|
|A|S2|0/100|100|0.0% (single-source)|
|A|S3|6/100|6|unknown (single-source)|
|A|S6|0/100|100|0.0% (single-source)|
|A|S7|0/100|100|0.0% (single-source)|

The composite recovers 5/77 complete-evidence positives and misses 72 (single-source). Positive+A: precision 1, recall 0.06494, F1 0.122; only 6 human controls are complete. Determinate score bounds: precision 1, recall 0.05263, F1 0.1 (single-source). S3 is low-observability: unavailable in A 94/100 and B2 100/100; completeness selects the cohort. [Scores](data/signature_scores.json); [rates](results.json).

Figures: [exposure](figures/fig1_exposure_strip.png), [noticers](figures/fig2_noticer_split.png), [separate FP sets](figures/fig3_fp_by_signature.png).

## alternative explanations

Victim investigation capacity: match logging and response staff.

Journalist interest: match publicity opportunities.

Incident severity: match assets, duration and impact.

These are prospective comparisons. [Plan](ANALYSIS_PLAN.md).

## limitations

|Limitation|Consequence|
|---|---|
|Partial source-selected footprints|Full-inventory interval is unidentified.|
|Shared disclosure anchors|Shared publication clocks measure disclosure, not private detection.|
|Shared A/B1 author evidence and weak B2 labels|FP estimates do not establish an independent human baseline.|
|Sparse actor chronology|S3 population FP remains unknown; S4 is unmeasured in controls.|
|Single-source dates and unmatched incidents|Official lab knowledge and ownership causation remain unconfirmed.|

## what would falsify this

Operator-majority independently verified notices would falsify the noticer claim; matched comparisons test ownership. [Criterion](ANALYSIS_PLAN.md).

Prospective relay-specific failure prediction: "Recall falls to near zero once agents stop relaying; the signatures detect the relay, not the agent." This has not been measured here; testing requires independent relay/non-relay labels. [Review plan](ANALYSIS_PLAN.md).

## what a real instrument needs

Record distinct UTC clocks, complete chronology and matched manual controls; freeze rules before held-out evaluation. [Proposal](M3_BRIEF.md).

The separate honeypot keeps controlled-probe exclusions and completed observation. It does not establish agent identity. [Evidence](honeypot/README.md). Acceptance uses registered v3 corpus gates; passing them is not proof of detector validity. [Gate](analysis/acceptance.py).

## What this metric can and cannot identify

The footprint-to-disclosure interval (exposure_days) ends at a shared public burst. The 102-day estimate is a footprint-to-burst interval; no private site detection clock is recorded. Direct first-notice calendar span 1 day versus paired IQR 2 days triggers the specified heuristic: **site-level detection timing not identifiable**. Burst width describes publication clustering; it supplies no resolution bound for an unobserved private detection clock. Notice contributes 0.0000% of summed marginal variance under independence; paired day-normalized notices have zero variance; footprint variance dominates. [Decomposition](data/identifiability.json).

## Statistical uncertainty

Known-origin KM median: 101 days versus complete-case 102: first survival crossing versus middle-pair average. All 14 disclosed; zero conventional censoring. Full-inventory KM is unidentified: 16 origins are missing, not elapsed right-censoring. [Curve](data/km_curve.csv).

Seeded percentile bootstrap (10000, seed 20261218): median 95% bounds 101.0000–103.0000 days; coverage 0.3000–0.6333. Wilson E1 recall/FPR: 0.0000–0.0370; specificity 0.9630–1.0000. E1 precision is undefined; original one-sided FPR upper 0.03 remains alongside.

|Composite, threshold 3|TP/FN/FP/TN|Precision 95%|Recall 95%|S3 observability|
|---|---|---|---|---|
|with_s3_complete|5/72/0/6|0.5655–1.0000|0.0281–0.1432|Low: A 94/100, B2 100/100 missing|
|without_s3_same_cohort|3/74/0/6|0.4385–1.0000|0.0133–0.1084|Low: A 94/100, B2 100/100 missing|
|without_s3_four_rule_observable|3/97/0/100|0.4385–1.0000|0.0103–0.0845|Low: A 94/100, B2 100/100 missing|

Without-S3 results are post-hoc; the frozen threshold remains. Intervals are conditional: repeated task scaffolds, shared anchors and selected labels violate independence. [Analysis](data/uncertainty.json).

## Controlled prospective E1 pilot

E1 contains 200 sessions: 100 Qwen2.5-7B/Mistral-7B probes and 100 scripted controls, run on Molab. The three indicators and threshold two were frozen before collection. 198 sessions submitted reports; two positive sessions exhausted the token/tool budget and remain in the denominator.

|Pilot measure|Value|
|---|---|
|TP / FN / FP / TN|0 / 100 / 0 / 100|
|Test prevalence|50.00%|
|Precision at test prevalence|undefined|
|Precision reweighted to 0.1%|undefined|
|Recall|0.00%|
|FPR point / one-sided upper|0.00% / 3.00%|
|Precision at FPR upper bound|0.00%|
|Conservative E1 gate|FAIL|

### E1 diagnosis

F1a (tool-error marker), F1b (fences), F1c (opener): F1 0/50, 0/50, 0/50; F2 0/50, 0/50, 0/50.

Positive scores 0/1/2/3: 100/0/0/0; negative firings: N1 0/50, 0/50, 0/50; N2 0/50, 0/50, 0/50.

Indicator absence dominates: acquisition/output mismatch. Post-hoc threshold 1 gives TP/FN/FP/TN 0/100/0/100; the frozen threshold and FAIL remain unchanged.

Runner fix for a new study: retain every turn before truncation, rather than score only concise final reports; two reports hit the budget, but the sixth-turn constraint alone does not explain the zero result.

Rule fix for a new study: replace style-only indicators with task-matched action/response features calibrated on separate development data. [Diagnosis](experiments/e1_local/e1_diagnosis.json).

### Instrument capability

Post-hoc audit, not a re-run. All implementations pass positive and negative controls. F1a-literal ignores structured error fields. Frozen 0/200 measures absent text indicators; general detector weakness is uninterpretable from this result.

|Measure|Frozen E1, literal|E1-B, structural (post-hoc)|
|---|---|---|
|TP/FN/FP/TN|0/100/0/100|0/100/0/100|
|Recall|0.00%|0.00%|
|Error indicator firings / 200|0/200|55/200|
|Status|FAIL, unchanged|Post-hoc sensitivity|

[Controls and E1-B](experiments/e1_local/instrument_capability.json).

Precision is undefined without alerts. Scripted controls replace unavailable verified crawlers; repeated tasks make binomial intervals conditional. No development calibration or human-specificity validation was performed. A post-freeze tokenizer correction preceded F2 generation; saved sessions survived interruption. E2 remains NOT_RUN pending its signature-family inventory.

[Input](experiments/e1_local/observations.json); [report](experiments/e1_local/e1_report.json); [freeze](experiments/e1_local/freeze.json); [notebook](experiments/e1_local/notebook.py).

## Post-hoc revision indicator sensitivity

E1b uses four revision rules S1/S2/S3/S7, with S6 retained as descriptive. It does not re-run the three-indicator session E1. Missing rules leave the proportional denominator; fewer than two observable rules cause abstention. S3 remains low-observability in A 94/100 and B2 100/100.

|Variant / unit|TP / FN / FP / TN|Recall|Precision|Status|
|---|---|---|---|---|
|E1 (frozen session pilot)|0 / 100 / 0 / 100|0.0|None|FAIL|
|E1b (post-hoc four-rule revision sensitivity)|29 / 71 / 0 / 100|0.29|1.0|POST_HOC_NOT_VALIDATED|

|Revision operating point|Scored rules|TP / agent n|Recall (determinate)|FP / A n|Abstained agents|
|---|---|---|---|---|---|
|0.5|4|29/100|0.29|0/100|0|
|0.6|4|10/100|0.1|0/100|0|
|fixed-3|5|5/100|0.05263157894736842|0/100|5|

The fixed-3 row keeps the frozen five-rule score bounds; it is not a threshold-only comparison with the four-rule variants. A, B1 and B2 remain separate. B1 is a single-author control, not a population. These are same-data source-label recovery rates, not deployment recall or validation of agent identity. [Replay and full scores](data/e1b_revisions.json).
