# Detection latency: a measurement pilot

## what is unmeasured

The requested HF exploit milestone took 5 days to public notice. The earliest documented HF activity took 6 days. The wiki cohort has a 102-day median using marked publication anchors. The wiki IP-visit-to-report interval is 75 days. It is an inference, not confirmed lab knowledge. [Computation](results.json); [HF site activity](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/); [HF disclosure](https://huggingface.co/blog/security-incident-july-2026); [wiki report](https://collusion.wiki/).

The dataset does not establish each site's first private detection or first public disclosure. No operator appears among located disclosures. This does not establish that no operator noticed first. The noticer split combines dated public posts with report-author anchors. [Source](data/sites.csv).

## method

The inventory comes from archived explorer HTML. The start of each stated date range is the first documented artifact. Missing dates remain unknown. Date-only evidence is normalized to a UTC day. X publication metadata supplies UTC timestamps. [Inventory](https://collusion.wiki/explorer/sites/); [sources](SOURCES.md); [schema](ANALYSIS_PLAN.md).

Notice uses a dated site-specific public post when available. Other author-attributed rows use a marked report-date anchor. The requested Reuters URL failed after a retry. The accessible report supports the publication day, not every site's earliest disclosure. [Data and notes](data/sites.csv); [fetch audit](raw/manifest.json).

Registration was committed before fetching and repository results. The requester had already supplied proposed numbers. This was not blinded. Definitions and thresholds stayed fixed. [Plan](ANALYSIS_PLAN.md); [history](README.md).

Negative latency is retained. Missing starts use the requested right-censored label; they are not conventional survival censoring. The analysis is descriptive. [Script](analysis/latency.py).

Revision metadata was read before selected text. Positive labels come from the published agent export. They are dataset attributions. Human candidates come from the stated pre-incident DSE window. Current new-page templates were excluded from historical text. [Selection](analysis/prepare_edits.py); [negative audit](data/human_candidates.csv).

## results

All numbers below are computed in [results.json](results.json) and [coverage.json](data/coverage.json).

| Measure | Value |
| --- | --- |
| Sites | 30 |
| Paired timestamps | 14 |
| Coverage | 46.67% |
| Missing starts, requested right-censored count | 16 |
| Missing notices | 1 |
| Median latency | 102 days |
| Q1 / Q3 | 101 / 103 days |
| Min / max | 74 / 116 days |
| Located operator notices in paired cohort | 0 / 14 |
| Community / author anchors, paired | 5 / 9 |
| Direct-notice subset median / n | 101 days / 5 |
| HF public notice minus lab detection | -3 days |

The 102-day median rests on 14 sites clustered in May-June. The 101-103 IQR reflects the documentation window and common notice anchors, not activity density. [Site dates](data/sites.csv); [computation](analysis/latency.py).

The 2026-06-21 date is IP attribution. It is not official confirmation of lab knowledge. A later report discusses related activity; this is distinct from a site-specific public disclosure. No claim of continuous lab knowledge or proven non-disclosure is made. [Evidence](https://collusion.wiki/).

![Site latency](figures/fig1_latency_strip.png)

![Noticer split](figures/fig2_noticer_split.png)

The positive sample has 100 dataset-attributed revisions. The negative window has 4 candidate recent-change entries, 2 with documented human identity and 0 recovered historical bodies. These are not a balanced saved-revision test. [Preparation](data/edit_preparation.json); [source](https://wikiservice.at/dse/wiki.cgi?action=rc&days=9999&edits=1).

| Signature | Observable human entries | FP hits | FP rate |
| --- | --- | --- | --- |
| S1 | 0 | unknown | unknown |
| S2 | 2 | 0 | 0% |
| S3 | 0 | unknown | unknown |
| S4 | 2 | 0 | 0% |
| S5 | 0 | unknown | unknown |
| S6 | 2 | 0 | 0% |
| S7 | 0 | unknown | unknown |

Rates apply only to available metadata. They do not validate FP on saved human revisions. Primary precision, recall and F1 are unknown. Missing per-edit ASN prevents complete evidence. S1 cannot be ranked as the weakest rule from this negative set. [Scores](data/signature_scores.json); [script](analysis/signatures.py).

![Per-signature FP](figures/fig3_fp_by_signature.png)

## limitations

Coverage is partial; undocumented artifacts can precede the observed start.
Publication anchors and day precision cannot establish the earliest public noticer.
Missing starts are not standard right censoring; no survival model was fitted.
Deleted human bodies and truncated IPs prevent a complete signature FP test.
Lab knowledge is IP inference; the asset-ownership claim is not identified causally.

## what would falsify this

The registered descriptive thesis fails if operators account for at least half of independently verified first public notices. The current anchored split cannot settle that test. [Registered criterion](ANALYSIS_PLAN.md).

## what a real instrument needs

Collect server timestamps, original revision bodies, identity and ASN evidence, operator alerts and public disclosures. Use a matched human baseline and independent labels. Keep private detection separate from public notice. Test these requirements before claiming classifier performance. [Measurement requirements](ANALYSIS_PLAN.md).

Honeypot status and traffic remain separate from the retrospective dataset. [Attempt](honeypot/STATUS.md).

The acceptance run fails while a full per-signature human FP test is unavailable. [Gate implementation](analysis/acceptance.py).
