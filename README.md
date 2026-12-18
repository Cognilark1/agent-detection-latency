# Exposure before public disclosure

[![Engineering checks](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/engineering.yml/badge.svg)](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/engineering.yml)
[![Study acceptance](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/study.yml/badge.svg)](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/study.yml)

A source-linked measurement of exposure from the first documented agent artifact to located public disclosure. Shared disclosure anchors do not measure private detection.

The current median exposure is **102 days**, from **14 of 30 sites**: **46.67% coverage** (single-source). Many notice dates are shared publication anchors. The primary burst uses the requested eight-site subset with directly dated notices. It excludes anchors. [Results](results.json) | [Write-up](WRITEUP.md) | [Coverage](coverage.md) | [Source strength](SOURCE_STRENGTH.md).

The [acceptance report](acceptance.json) applies the registered v3 gates and prints achieved A/B1/B2 sizes. A is DSE; B1 is ProWiki; B2 is MediaWiki. Their FP tables are separate. Passing the corpus gate does not validate manual-human labels or detector performance across platforms. Earlier FAIL records remain in [history](history/acceptance.jsonl).

The [adversarial audit](DEEP_AUDIT.md) independently recomputes the statistics and records corrected notices, timing errors and source dependencies. [Audit data](data/deep_audit.json).

## Reproduce

Python 3.12. Run from the repository root on Windows:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m analysis.run
```

The replay reads the committed raw files. It does not fetch sources or start a honeypot. It regenerates the dataset, statistics, figures, write-up and acceptance report. Exit code 1 means a research gate failed.

On Linux or macOS, use `.venv/bin/python`. Fresh FP acquisition uses Windows curl; the archived replay uses Python only.

## Check the code

```powershell
.venv\Scripts\python.exe -m ruff check .
.venv\Scripts\python.exe -m mypy analysis honeypot tests experiments e1.py e2.py rates.py protocol_gate.py test_offline.py
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe -m unittest test_offline -v
.venv\Scripts\python.exe protocol_gate.py
```

GitHub runs [engineering checks](.github/workflows/engineering.yml) and [study acceptance](.github/workflows/study.yml) separately. The study job keeps its failing exit code and uploads the report. Unit tests use synthetic edge cases; they never enter the measurement data.

## Read the evidence

| File | What it contains |
| --- | --- |
| [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md) | Original definitions and amendments, with the commit order preserved. |
| [SOURCES.md](SOURCES.md) | Source URLs, fetch times, attempts and raw hashes. |
| [data/sites.csv](data/sites.csv) | The full site inventory, missing dates and notice anchors. |
| [data/fp_corpus_acquisition.json](data/fp_corpus_acquisition.json) | Actual A/B1/B2 sizes, ordered retrieval failures and label limitations. |
| [data/notice_events.csv](data/notice_events.csv) | Exact post times, dated publications and approximate anchors. |
| [data/disclosure_postures.csv](data/disclosure_postures.csv) | Hugging Face, Anthropic and the wiki cohort. |
| [NOTES.md](NOTES.md) | Source conflicts and decisions that changed the analysis. |

Every data row has a source URL. Missing values stay `unknown`. Failed responses are archived for audit and excluded from evidence. Gzip exports retain their original bytes despite the `.html` filenames. [Raw manifest](raw/manifest.json).

The original plan was committed before fetching and repository results. Candidate results were already known. The registration was not blinded. Check the order with `git log --reverse --oneline`.

## Interpretation

The moderator's first documented repair and the first agent attribution are separate measurements. The repair-to-notice interval is a calendar-day gap, not a count of days spent deleting pages. The lab-knowledge date comes from IP attribution. [Operator calculation](analysis/operator_metrics.py) | [Source decisions](NOTES.md).

The retrospective candidate coordination signatures score five rules: S1, S2, S3, S6 and S7. Prospective E1 instead scores three text indicators with threshold two; its outputs are separate from the five-rule replay. They are not a general agent detector. [Per-rule recall](data/signature_recall.csv) reports positive-label recovery and missing evidence. S4 and ASN stay unscored. Only positives+A enter composite evaluation. B1 contains dictionary revisions, with the same author/identity evidence as A; it is not an independent human baseline. [Dictionary retry](data/dictionary_retry.json) records achieved n and exclusions. [Signature analysis](analysis/signatures.py).

## Prospective collection

The [protocol](PROTOCOL.md) separates the three E1 text indicators from the five retrospective rules. E1 contains 200 controlled sessions: 100 Qwen2.5-7B/Mistral-7B probes and 100 model-free scripted clients. Inference ran locally on the Molab GPU, without paid API calls. Tasks, seeds and threshold two were frozen before collection.

The pilot's gate rejects zero recall; the [diagnosis below](WRITEUP.md#e1-diagnosis) identifies which indicators failed.

| E1 result | Observed / calculated value |
| --- | --- |
| TP / FN / FP / TN | 0 / 100 / 0 / 100 |
| Precision at 50% test prevalence | undefined |
| Point precision reweighted to 0.1% | undefined |
| Recall | 0.00% |
| FPR point / one-sided upper bound | 0.00% / 3.00% |
| Precision at the FPR upper bound | 0.00% |
| Conservative E1 gate | **FAIL** |
| E2 | **NOT_RUN**: 100 distinct signature families are unavailable |

All three indicators fired in 0/50 sessions in each stratum. Positive scores 0/1/2/3 were 100/0/0/0. The post-hoc threshold-one sensitivity also produces no alerts. [Per-indicator diagnosis](experiments/e1_local/e1_diagnosis.json).

Precision is undefined without alerts. Probe recall is not deployment recall; scripted negatives replace unavailable verified crawlers. Repeated tasks invalidate binomial independence, so the FPR bound is conditional arithmetic. An interrupted run was resumed with saved sessions intact, and a documented tokenizer correction preceded F2 generation. [Inputs](experiments/e1_local/observations.json) | [Report](experiments/e1_local/e1_report.json) | [Traces](experiments/e1_local/sessions) | [Freeze](experiments/e1_local/freeze.json) | [Notebook](experiments/e1_local/notebook.py).

Replay the recorded E1 observations without running models:

```powershell
.venv\Scripts\python.exe e1.py --input experiments/e1_local/observations.json --output e1_replay.json
.venv\Scripts\python.exe -m experiments.e1_local.audit
.venv\Scripts\python.exe -m experiments.e1_local.summary --diagnose
.venv\Scripts\python.exe protocol_gate.py --output protocol_acceptance.json
```

The E1 evaluator exits 1 for FAIL. [Protocol acceptance](protocol_acceptance.json) reports preservation: PASS, research: PARTIAL, E1: FAIL and E2: NOT_RUN. This is separate from the v3 corpus acceptance. The [original write-up](history/e1_pre_run/WRITEUP.md) and its commit/hash records remain in history. `rates.py` reproduces the separate arithmetic examples.

The [honeypot](honeypot/README.md) serves fake keys through a temporary public tunnel. Deployment requires a successful public check; completed observation requires 90 real minutes. Controlled probes are excluded from traffic counts.

```powershell
.venv\Scripts\python.exe -m honeypot.attempt --port 8080 --observe-seconds 5400
.venv\Scripts\python.exe -m honeypot.metrics
```

Fresh source fetches use `python -m analysis.fetch --name NAME --url URL`. The v3 FP collector is `python -m analysis.fp_corpus --fetch`; `--fetch-b2` continues only MediaWiki acquisition. It reads retained archive metadata before selected first-save bodies and sets only a study display preference. Cookie files are excluded from git. Failed access-limit responses are excluded. Use the frozen archive for replay; the older v2 bulk collector is retained as history.

[M3 brief](M3_BRIEF.md): proposed recorder, matched controls and disclosure study for [problem 08](https://m3fellowship.com/).
