# Exposure before public disclosure

[![Engineering checks](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/engineering.yml/badge.svg)](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/engineering.yml)
[![Study acceptance](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/study.yml/badge.svg)](https://github.com/Cognilark1/agent-detection-latency/actions/workflows/study.yml)

A source-linked measurement of exposure from the first documented agent artifact to located public disclosure. Shared disclosure anchors do not measure private detection.

The current median exposure is **102 days**, from **14 of 30 sites**: **46.67% coverage** (single-source). Many notice dates are shared publication anchors. The primary burst uses the requested eight-site subset with directly dated notices. It excludes anchors. [Results](results.json) | [Write-up](WRITEUP.md) | [Coverage](coverage.md) | [Source strength](SOURCE_STRENGTH.md).

The [acceptance report](acceptance.json) applies the registered v3 gates and prints achieved A/B1/B2 sizes. A is DSE; B1 is ProWiki; B2 is MediaWiki. Their FP tables are separate. Passing the corpus gate does not validate manual-human labels or detector performance across platforms. Earlier FAIL records remain in [history](history/acceptance.jsonl).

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
.venv\Scripts\python.exe -m mypy analysis honeypot tests e1.py e2.py rates.py protocol_gate.py test_offline.py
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

The [incident-observation protocol](PROTOCOL.md) restores the [supplied original](protocol_original/README.md) and adds phases 10–13. Its three text indicators are distinct from the retrospective composite. E1 reports precision at 50% test prevalence and analytically reweighted to 0.1%, with an FPR uncertainty guard; 100 negatives cannot justify that full gate. E2's 70/30 follow-on requires an uncollected inventory of distinct signature families. Neither experiment has been conducted. Authorisation requires independent policy evidence. These offline harnesses do not start probes or publish signatures.

`rates.py --output protocol_rates.json` reproduces illustrative arithmetic. `protocol_gate.py` checks B1 agreement and preserves the controlling evidence using canonical UTF-8/LF hashes. Its report separates `preservation: PASS` from `research: NOT_RUN`; document checks cannot pass a research gate. Each digest names the earlier commit where it was recorded. Original working-byte digests and earlier protocol acceptance snapshots remain available. Use the input schemas in PROTOCOL.md for actual observations; no real E1/E2 input file is supplied. Validation history is in PROTOCOL_REVIEW.md.

The [honeypot](honeypot/README.md) serves fake keys through a temporary public tunnel. Deployment requires a successful public check; completed observation requires 90 real minutes. Controlled probes are excluded from traffic counts.

```powershell
.venv\Scripts\python.exe -m honeypot.attempt --port 8080 --observe-seconds 5400
.venv\Scripts\python.exe -m honeypot.metrics
```

Fresh source fetches use `python -m analysis.fetch --name NAME --url URL`. The v3 FP collector is `python -m analysis.fp_corpus --fetch`; `--fetch-b2` continues only MediaWiki acquisition. It reads retained archive metadata before selected first-save bodies and sets only a study display preference. Cookie files are excluded from git. Failed access-limit responses are excluded. Use the frozen archive for replay; the older v2 bulk collector is retained as history.

[M3_BRIEF.md](M3_BRIEF.md) describes the next build: an incident recorder, a matched human baseline and a prospective disclosure measurement. Additional build months depend on extension. [Program](https://m3fellowship.com/).
