# Footprint-to-disclosure interval for an agent-edited wiki cohort

The [application answer](M3_BRIEF.md) is 300 words. [RESULTS.md](docs/history/phases/m3-tokens/RESULTS.md) records the submission checks.

**Negative calibration example under the later staged spec.** We deliberately treat this study as a negative example for private detection timing: the 102-day footprint-to-disclosure interval includes shared publication anchors, not a measured detection endpoint. `d_anchor_inference` rejects the missing site-local event clocks; `d_mean_only` rejects presenting the median alone as a tail-complete runtime summary. The corpus integrity gate still passes. This is a later interpretation, not a claim that the original study was designed to fail. [Spec section 4](SPEC.md#4-measurement-checks-and-the-negative-calibration-example); [executed detector outputs](data/spec_negative_v5.json).

[![Engineering checks](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/engineering.yml/badge.svg)](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/engineering.yml)
[![Study acceptance](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/study.yml/badge.svg)](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/study.yml)

Engineering badge = code health. Study badge = research gate; red is expected while E1 fails and E2 remains unrun. Successful replay checks preserve those research outcomes.

**Status:** pre-registered before repository computation, with candidate numbers known and no blinding; corpus gate **PASS** under v3; frozen E1 **FAIL**, reported unchanged; E2 **NOT_RUN** pending its signature-family inventory.

Validated: the archived corpus passes its registered evidence and reproduction checks, and hand-written controls verify indicator capability. Unvalidated: agent specificity, deployment performance, private detection clocks and ownership causation have no supporting validation here.

| Finding | Number | Scope |
| --- | --- | --- |
| Public disclosure burst | **8/8** primary sites in a **1-day** calendar span; **0.512** elapsed days; **100.0%** in the modal 24 hours | Requested directly dated subset; single-source components, not an independent burst replication. |
| Located operator notices | **0/30** inventory sites | Earliest located public attribution; incomplete searches and anchors leave private awareness unobserved. |
| Resolution diagnostic | **1-day** direct first-notice span versus **2-day** paired IQR | Requested heuristic, not an identification theorem or a bound on private detection timing; paired day-normalized notices have zero variance. |
| Instrument capability | Literal error **0/200**; structural error **55/200**; E1 and E1-B alerts **0/200** | Hand-written controls pass; E1-B is post-hoc and retains threshold two. Frozen E1 remains FAIL. |

[Findings](results.json) | [Resolution](data/identifiability.json) | [Capability](experiments/e1_local/instrument_capability.json) | [Write-up](WRITEUP.md).

[Four-page PDF](reports/v6/WRITEUP.pdf) retains all published numbers and adds the name-ablation table. Native-browser page count and source hashes are recorded in [report_layout_v6.json](data/report_layout_v6.json).

**Limitations:** the source-selected inventory has **46.67%** paired coverage (**14/30**); headline estimates depend on one source family for necessary components. Shared anchors are public publication clocks. Registration was not blinded. S3 is unavailable in **94/100** of A and **100/100** of B2, so complete-evidence classifier rates select a small cohort. Human labels and probe tasks have additional selection bias.

The repo name and "latency" are legacy labels. The measured quantity is the **footprint-to-disclosure interval (exposure_days)**, with a complete-case median of **102 days**, rather than private detection latency.

## Reproduce

Use Python 3.12 and the committed archive. Replay reads saved sources, regenerates derived analyses and refuses changes to protected evidence. It neither fetches sources nor starts model collection.

```powershell
$env:PYTHONIOENCODING='utf-8'
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m analysis.run
```

On Linux use `.venv/bin/python`. The corpus replay succeeds when the v3 gate passes. Run the separate research gate to obtain the expected failing exit code:

```powershell
$env:PYTHONIOENCODING='utf-8'
.venv/Scripts/python.exe protocol_gate.py --output protocol_acceptance.json --require-research-pass
```

## Check the code

```powershell
$env:PYTHONIOENCODING='utf-8'
.venv/Scripts/python.exe -m ruff check .
.venv/Scripts/python.exe -m mypy analysis honeypot tests experiments e1.py e2.py rates.py protocol_gate.py test_offline.py
.venv/Scripts/python.exe -m unittest discover -s tests -v
.venv/Scripts/python.exe -m unittest test_offline -v
.venv/Scripts/python.exe -m experiments.e1_local.summary --self-test
.venv/Scripts/python.exe -m experiments.e1_local.audit
.venv/Scripts/python.exe -m analysis.v5_gate
.venv/Scripts/python.exe -m analysis.v6_gate
```

Synthetic checks verify implementation only; fixture records never enter the measured corpus. [Engineering workflow](.github/workflows/engineering.yml) and [study workflow](.github/workflows/study.yml) separate successful reproduction from a failed research gate.

## Evidence index

| Read | Content |
| --- | --- |
| [WRITEUP.md](WRITEUP.md) | Findings, uncertainty and the frozen E1 failure. |
| [results.json](results.json) | Retrospective measurements; existing values retained. |
| [SOURCES.md](SOURCES.md), [SOURCE_STRENGTH.md](SOURCE_STRENGTH.md) | Fetch records, hashes and source dependencies. |
| [data/sites.csv](data/sites.csv), [data/notice_events.csv](data/notice_events.csv) | Full inventory, missing origins and publication clocks. |
| [data/uncertainty.json](data/uncertainty.json), [data/km_curve.csv](data/km_curve.csv) | Conditional intervals, known-origin survival and S3 sensitivity. |
| [experiments/e1_local](experiments/e1_local) | Frozen observations, report, traces, audit and post-hoc diagnosis. |
| [PROTOCOL.md](PROTOCOL.md), [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md) | Prospective design and historical registrations. |
| [DEEP_AUDIT.md](DEEP_AUDIT.md), [NOTES.md](NOTES.md) | Corrected source errors and unresolved uncertainty. |
| [history](docs/history) | Earlier FAIL snapshots, archived write-up and phase checks. Original commits remain on `archive/pre-hardening`. |

Missing values remain `unknown`; failed source responses remain archived and excluded. Each source family's multiple URLs contribute one dependency, not multiple confirmations.

## Interpretation

The 102-day interval measures a documented footprint's distance to public disclosure. The moderator's content repair, agent attribution and publication are distinct clocks. Prospective owner records are needed to observe private detection.

The retrospective composite scores five rules, threshold three. A/B1/B2 contain **100/7/100** revisions, reported separately; A/B1 share author evidence and B2 has weaker manual labels. Only positives+A enter classifier metrics. S3 has low observability as stated above; [without-S3 sensitivity](data/uncertainty.json) retains the frozen threshold.

**Single-author control (B1): n=7, one identified author (HelmutLeitner), not a population.** The DSE biography supplies identity evidence shared with A; it does not establish manual authorship of each dictionary revision. [Control label and sources](data/b1_control_v5.json).

The [E1b post-hoc revision analysis](data/e1b_revisions.json) scores S1/S2/S3/S7, keeps S6 descriptive, and uses `max(2, ceil(0.5 * observable))`. Its sensitivity table compares 0.5, 0.6 and the original five-rule fixed-3 score bounds. These are revision source-label recovery rates on reused data. **E1 remains the separate frozen three-indicator session pilot, FAIL with recall 0.0**; E1b is not a re-run or deployment validation. A/B1/B2 remain separate, and S3's missing evidence is reported alongside the scores.

Known-origin Kaplan?Meier uses **14** disclosed sites with zero conventional censoring. Its median **101 days** is the first survival crossing; the complete-case median **102 days** averages the middle pair. The full-inventory survival curve is unidentified because **16** origins are missing. [Conditional uncertainty](data/uncertainty.json) retains both estimates.

## Prospective collection

The local E1 acquisition used **100** Qwen2.5-7B/Mistral-7B probes and **100** model-free scripted clients on the Molab GPU without paid API calls. The three text indicators and threshold two were frozen before collection. Scripted clients substitute for unavailable verified crawlers; repeated tasks invalidate binomial independence.

| Frozen E1 | Value | Limitation |
| --- | --- | --- |
| TP / FN / FP / TN | 0 / 100 / 0 / 100 | Controlled probes and scripted clients, not field traffic. |
| Precision at 50% / reweighted to 0.1% | undefined / undefined | No alerts; reweighting assumes unchanged conditional rates. |
| Recall | 0.00% | Selected probe tasks, not deployment recall. |
| FPR point / one-sided upper bound | 0.00% / 3.00% | Original conditional rule-of-three upper bound; Wilson bounds are alongside in the uncertainty artifact. |
| Precision at FPR upper bound | 0.00% | FPR-only sensitivity at point recall, not a joint confidence interval. |
| Research gate / E2 | FAIL / NOT_RUN | E2 requires 100 distinct signature families absent here. |

All original indicators fired **0/50** in each stratum; positive scores 0/1/2/3 were **100/0/0/0**. The post-hoc threshold-one sensitivity still yields no alerts. Structural errors fire in **5/50** F1 and **50/50** N2; the other strata remain zero. [Diagnosis](experiments/e1_local/e1_diagnosis.json) and [E1-B](experiments/e1_local/instrument_capability.json) audit feature/channel mismatch without replacing E1.

Replay the frozen pilot with `python e1.py --input experiments/e1_local/observations.json --output e1_replay.json`; exit 1 records FAIL. New collection requires a fresh registration with task-matched controls, full tool chronology and separate development calibration. E2 waits for its signature inventory and paired collection.

The [honeypot](honeypot/README.md) completed **90 minutes** of observation; controlled health probes are excluded and captured traffic does not establish agent identity. [M3 proposal](M3_BRIEF.md) maps the recorder and disclosure study to problem 08.

The separate [runtime performance study](experiments/runtime/README.md) records client streaming clocks, instrumentation overhead, tool concurrency and offline replay. It has its own [fixture regression workflow](.github/workflows/runtime.yml); its results do not change the disclosure metric or the E1 research gate.

Control decides what may run; measurement decides what we know ran. The receipt is where they meet. The incident corpus tests sourced field artifacts; runtime archives test controlled execution. [Shared contract](SPEC.md#1-named-events-and-clocks) names those endpoints without equating disclosure, agent classification and execution latency.

## Author

Rovnag Nadirov | GitHub: [Cognilark1](https://github.com/Cognilark1) | [rovnag.nadirov@sparkstack.systems](mailto:rovnag.nadirov@sparkstack.systems) | [Contact on LinkedIn](https://linkedin.com/in/rovnag-nadirov-spark).

Independent; admitted to BlueDot Impact courses. This records course admission, not employment or a research appointment. Cognilark1 is the account name; ronyclarton is the commit identity of the same person.
