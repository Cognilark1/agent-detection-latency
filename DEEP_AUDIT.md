# Adversarial audit

The arithmetic can be reproduced. The study is not validated. FP acceptance still fails.

All numbers below are computed by [analysis/deep_audit.py](analysis/deep_audit.py). Inputs and checks: [data/deep_audit.json](data/deep_audit.json).
The comparison starts from the published [baseline](https://github.com/Cognilark1/agent-detection-latency/tree/f35e87b4d5979539a2de3e936bfe3f9d04886a78). The audit was registered after results were known. [Plan](ANALYSIS_PLAN.md).

## What changed

HN item 49564286 names Ludism as well as the paste site. The focal X post names TextEditors as well as the chemistry wiki. Both notices were omitted from the mappings.
Sources: https://news.ycombinator.com/item?id=49564286 and https://x.com/j0wimo/status/2095893688140370181.
Paired community/report-author counts are now 7/7. The median remains 102 days. The source correction changes attribution, not the onset definition.

Bitily was only an explicitly unverified pointer. Its notice date is now unknown; its dated post and quote remain as an excluded candidate in the evidence ledger. This weakens the primary burst. Source: https://x.com/timotheechauvin/status/2095949422421000275.
The modal proxy falls from 27/30 to 26/30. It is a date-normalized proxy, not an exact physical disclosure interval.

X text is now restricted to the focal post, with its canonical URL, expanded links and publication metadata. Replies cannot borrow the focal timestamp. The original Twitter ID implementation independently reproduces the same metadata second for every retained X post. [Clock records](data/deep_audit.json); [implementation source](raw/audit_snowflake.html).

S4 now includes all co-timestamped edits. Lexical revision IDs cannot decide which edit sees a burst. Missing page names remain indeterminate when they could supply the third distinct page. S3 does not guess the first member of a tied group. Synthetic counterexamples have regression tests. [Tests](tests/test_deep_audit.py).

Operator attribution now considers located operator events before the dossier day, even when a third party disclosed first. Same-day ordering stays unknown. The FP gate rejects impossible and timezone-free revision clocks. The required sample sizes are unchanged.

## Independent recomputation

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
| separate fp denominators | consistent |
| honeypot counts | consistent |

Paired median/Q1/Q3: 102/101/103. Python statistics, datetime and a brute-force window calculation were used without importing the measurement helpers.
Using precise notice times while retaining midnight footprint dates gives a nominal median of 102.331 days. Conditional within-day median bounds are 101.331 to 102.649 days. These do not bound the true first notice.

The full-inventory median is unidentified: missing starts outnumber dated sites. Missingness is selected by platform and record retention. More unseen footprints can make measured latency too short; missed earlier notices can make it too long. Their effects do not cancel by assumption.

## Source independence

| Claim | Evidence families | What is still missing |
| --- | --- | --- |
| Wiki starts and inventory | [Explorer](https://collusion.wiki/explorer/sites/), site cards and exports belong to the same dossier family. | Independent recovery of each site's original first artifact. |
| Moderator repair and employee-IP visit | [Dossier account](https://collusion.wiki/). | Independent operator log; official lab knowledge and its date. |
| HF site onset | [OpenAI](https://openai.com/index/hugging-face-incident-and-the-road-ahead/) and [METR](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/) accounts. METR used supplied OpenAI records. | Independent earliest-possible onset; shared logs are not separate experiments. |
| HF public disclosure | [HF publication](https://huggingface.co/blog/security-incident-july-2026); OpenAI explicitly confirms the disclosure day. | Proof that no earlier public disclosure exists. |
| Anthropic notice | [Original company publication](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents). | Incident-specific footprint dates and a matched population. |
| Post dates | [X metadata](https://x.com/j0wimo/status/2095893688140370181) plus encoded IDs; [HN epoch timestamp](https://hacker-news.firebaseio.com/v0/item/49564286.json). | These check clocks, not complete discovery history or author identity. |

Primary sources were refreshed and saved with UTC times and hashes. Quotations, including unavailable markers, are in [data/audit_sources.json](data/audit_sources.json). Four independent confirmations do not exist for every claim. Multiple URLs from one publisher or one supplied dataset cannot supply them.

A post clock also does not reconstruct edit history. The archived focal text is known; the first appearance of every link within that post has not been independently recovered. Second-precision metadata must not be read as second-precision incident knowledge.

## What the classifier actually says

The six-rule threshold predicts agent for 8/77 complete-evidence source-labelled DSE revisions (10.4%). This weak-label recovery fraction is not validated recall. Precision and the registered positive+A metrics remain unknown.
The positive sample is restricted to DSE. Export labels are source attribution, not independent ground truth. S1 is a generic software default; names, cadence, ZZZ and relay text are hypotheses rather than exclusive signs of an agent. No performance claim transfers to other platforms.
B's only recovered save is an old dictionary update, not a matched new-page creation sample. Its German-template test is also mismatched to the observed English default. Its zero hit supplies no reliable estimate of S1 on human-created pages. A has no recovered saved human revisions. Do not pool them.

The source ledger also records extra failed requests to a legacy endpoint across acquisition and probe phases. A global two-attempt interpretation was not met there. Those responses are not evidence and were not fetched again in this audit. The record is retained rather than erased. [Request audit](data/deep_audit.json).

## Competing explanations

The notice burst partly measures a shared publication anchor. The direct-source subset also clusters, but it was found through the same disclosure episode. It is not a random sample of independent incidents. Shared hosts and common authors further reduce independence.
Asset ownership is confounded with incident, platform, institutional resources, access to logs and source selection. The three postures do not identify ownership as a cause. The registered operator-share falsifier tests the descriptive noticer split; it cannot by itself falsify the causal ownership hypothesis.

```mermaid
flowchart LR
  incident[Incident and platform] --> owner[Asset owner and response]
  incident --> logs[Available logs]
  owner --> disclosure[Public disclosure]
  logs --> selection[Evidence selected for the study]
  disclosure --> selection
  anchor[Shared publication anchor] --> measured[Measured latency and burst]
  selection --> measured
```

## Honeypot

Traffic counts agree with the independent log replay. Unlabelled requests can include previews or third-party checks. The observed fast sessions do not identify agents. The timer used a monotonic clock; UTC endpoint timestamps differ slightly. This is a listening window with initial external verification, not continuous external-availability measurement.

## Remaining verdict

Source mappings and temporal code errors found in this audit were repaired. Arithmetic replay agrees with the inputs. Unknowns, weaker results and previous failures remain. The FP sets are still undersized. No ownership effect or validated detector is claimed. [Acceptance](acceptance.json).
