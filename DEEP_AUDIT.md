# Independent v3 audit

Arithmetic consistency is not detector validation or ownership causation. All numbers below are computed by [analysis/deep_audit.py](analysis/deep_audit.py). [Inputs](data/deep_audit.json).

## Results

Footprint-to-disclosure interval (exposure_days) median/Q1/Q3: 102/101/103 days (single-source). The full-inventory median remains unidentified. Missing starts outnumber paired sites.
Direct eight-site burst: 1 calendar day, 0.512 elapsed days; modal 24 hours 8/8 (single-source). No dossier anchors enter this subset.
First-save control sizes A/B1/B2: 100/7/100 (single-source). They are never pooled for FP statistics.

## Independent checks

| Check | Result |
| --- | --- |
| full inventory | consistent |
| raw hashes | consistent |
| published expanded export hash | consistent |
| statistics | consistent |
| notice windows | consistent |
| coverage | consistent |
| all scored rules | consistent |
| x id clocks | consistent |
| missing counts | consistent |
| noticer counts | consistent |
| hf signed intervals | consistent |
| ip inference interval only | consistent |
| operator awareness intervals | consistent |
| operator attribution events | consistent |
| operator attribution inventory denominator | consistent |
| primary direct burst | consistent |
| five rules s4 descriptive | consistent |
| separate fp denominators | consistent |
| first save body hashes | consistent |
| per rule recall denominators and bounds | consistent |
| honeypot counts | consistent |

The audit uses a standard-library inventory parser, statistics.quantiles and brute-force temporal windows. It does not call measurement helpers. It checks working raw hashes and the publisher's expanded export checksum.

## Source corrections

HN 49563657's epoch is 4 September 2026 12:30:32 UTC, not 3 September. It names DSE, fractal and probier, not Ludism. HN 49564286 names Ludism and paste.linuxiarz at 4 September 13:24:13 UTC. [First item](https://hacker-news.firebaseio.com/v0/item/49563657.json); [second item](https://hacker-news.firebaseio.com/v0/item/49564286.json).
Existing X notices remain focal-post-specific. Encoded ID clocks agree with metadata seconds; that does not independently reconstruct post edit history or incident knowledge. Bitily's unverified pointer stays excluded. [Source ledger](data/site_evidence.json).
Operator attribution counts all inventory sites. Missing footprint dates do not remove a site from the denominator. A before-dossier claim still needs dated attribution. The DSE interval is changelog-repair awareness to disclosure, not continuous deletion. [Operator computation](analysis/operator_metrics.py).

## Corpus and temporal evidence

Direct revision=1 and oldid=1 probes returned current content. The documented RCS fallback can recover listed version 1.1. A missing version may yield an empty textarea with a fabricated-looking caption; such responses are excluded. [Acquisition](data/fp_corpus_acquisition.json).
A selects first saves from a documented human account. B1 contains dictionary revisions, not DSE revisions, but shares A's author and DSE identity biography. It is not an independent human baseline. B2 uses weaker registered non-bot proxies. Historical dates and present account groups cannot prove manual authorship of each save. [Bounded recheck](data/dictionary_retry.json).
Five rules are scored. S4 is descriptive and unmeasured in the FP corpus. S5 is not scored. Sparse first-save history cannot prove S3 absence. Located short intervals are measurable positives; other missing chronology stays unknown. Population rates and observable rates have different denominators. [Scores](data/signature_scores.json).

These are candidate coordination signatures, not a general agent detector. The audit checks per-rule positive recovery on the full sample and complete-evidence subset separately. No independently labelled relay/non-relay split exists, so relay specificity remains unmeasured. [Per-rule recall](data/signature_recall.csv).

## Source strength and competing explanations

The dossier inventory, site cards and export belong to one source family. METR used OpenAI-supplied records. HF and OpenAI corroborate the HF disclosure day, but the earliest site action and lab detection have weaker corroboration. Anthropic's original publication time is recorded; onset remains unknown. [Strength table](SOURCE_STRENGTH.md).
The three postures are consistent with an ownership hypothesis. Victim response capacity, journalist interest and incident severity remain rival explanations. Matching those factors prospectively is necessary to distinguish them. Source selection and shared publication dates can affect exposure.
A nominal precise-notice sensitivity does not bound true first disclosure. Unseen artifacts may make exposure too short; missed earlier notices may make it too long. The full inventory has selected missingness.

## Provenance and prospective logs

Prior commits, failed runs and the failed multi-page MediaWiki query remain archived. Legacy extra failed requests are retained and excluded. The v3 corpus does not use recent-changes lookback as historical text evidence.
Honeypot counts reproduce from the saved logs. Controlled probes are excluded. A listening window with initial route verification does not establish continuous availability or agent identity. [Log metrics](honeypot/metrics.json).

## Verdict

The registered v3 corpus gate is reported separately from detector validity. Passing a sample-size/reporting gate cannot certify labels, complete chronology or causal ownership. [Acceptance](acceptance.json).
