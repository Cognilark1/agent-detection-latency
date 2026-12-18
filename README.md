# Agent detection latency

[![Engineering checks](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/engineering.yml/badge.svg)](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/engineering.yml)
[![Study acceptance](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/study.yml/badge.svg)](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/study.yml)

A source-linked measurement of the gap between an agent's first recorded activity and the first public notice that a site was used.

The current median is **102 days**, from **14 of 30 sites**: **46.67% coverage**. Many notice dates are shared publication anchors. The result describes the available record; the true first disclosure may be earlier. [Results](results.json) | [Write-up](WRITEUP.md) | [Coverage audit](coverage.md).

The study is **FAIL**. Set A has no verified saved human revisions; set B has one. Both need at least 50. Precision and recall remain unknown. The [acceptance report](acceptance.json) names each unmet gate. Earlier failures remain in [history](history/acceptance.jsonl).

The [adversarial audit](DEEP_AUDIT.md) checks the full inventory, recomputes statistics independently and cross-checks post clocks. It corrected two omitted notices and temporal edge cases. It also records where sources share an investigation, where dates are approximate and why the ownership contrast cannot establish causation. [Audit data](data/deep_audit.json).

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
.venv\Scripts\python.exe -m mypy analysis honeypot tests
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

GitHub runs [engineering checks](.github/workflows/engineering.yml) and [study acceptance](.github/workflows/study.yml) separately. The study job keeps its failing exit code and uploads the report. Unit tests use synthetic edge cases; they never enter the measurement data.

## Read the evidence

| File | What it contains |
| --- | --- |
| [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md) | Original definitions and amendments, with the commit order preserved. |
| [SOURCES.md](SOURCES.md) | Source URLs, fetch times, attempts and raw hashes. |
| [data/sites.csv](data/sites.csv) | The full site inventory, missing dates and notice anchors. |
| [data/fp_acquisition.json](data/fp_acquisition.json) | Actual A/B sample sizes and missing bodies. |
| [data/notice_events.csv](data/notice_events.csv) | Exact post times, dated publications and approximate anchors. |
| [data/disclosure_postures.csv](data/disclosure_postures.csv) | Hugging Face, Anthropic and the wiki cohort. |
| [NOTES.md](NOTES.md) | Source conflicts and decisions that changed the analysis. |

Every data row has a source URL. Missing values stay `unknown`. Failed responses are archived for audit and excluded from evidence. Gzip exports retain their original bytes despite the `.html` filenames. [Raw manifest](raw/manifest.json).

The original plan was committed before fetching and repository results. Candidate results were already known. The registration was not blinded. Check the order with `git log --reverse --oneline`.

## Interpretation

The moderator's first documented repair and the first agent attribution are separate measurements. The repair-to-notice interval is a calendar-day gap, not a count of days spent deleting pages. The lab-knowledge date comes from IP attribution. [Operator calculation](analysis/operator_metrics.py) | [Source decisions](NOTES.md).

The FP test scores six rules. ASN is outside the score because per-edit attribution is unavailable. A and B stay separate, and only A enters classifier evaluation with the positive sample. The English dictionary default also limits what B can say about the German S1 rule. [Classifier](analysis/signatures.py).

## Prospective collection

The [honeypot](honeypot/README.md) serves fake keys through a temporary public tunnel. Deployment requires a successful public check; completed observation requires 90 real minutes. Controlled probes are excluded from traffic counts.

```powershell
.venv\Scripts\python.exe -m honeypot.attempt --port 8080 --observe-seconds 5400
.venv\Scripts\python.exe -m honeypot.metrics
```

Fresh source fetches use `python -m analysis.fetch --name NAME --url URL`. The optional FP collector is `python -m analysis.fp_acquire --fetch`. It reads archive metadata before selected revision bodies and sets only a study display preference. Cookie files are excluded from git. The current source returned rate-limit pages; use the frozen archive for replay.

[M3_BRIEF.md](M3_BRIEF.md) describes the next build: an incident recorder, a matched human baseline and a prospective disclosure measurement. Additional build months depend on extension. [Program](https://m3fellowship.com/).
