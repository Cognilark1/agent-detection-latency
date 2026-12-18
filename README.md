# Agent detection latency

Status: incomplete measurement pilot. No incident narrative. Latency uses explicit disclosure anchors. The full historical human FP test is unavailable. Acceptance must fail while it is missing. Public repository: https://github.com/Cognilark1/agent-detection-latency. Verified publication is recorded in publication.json.

The registration commit predates fetching and results. Proposed numbers had already been supplied by the requester. This was not blinded. See [ANALYSIS_PLAN.md](ANALYSIS_PLAN.md) and `git log --reverse --oneline`.

## Reproduce from archived sources

Python is the only implementation language. On Windows, use these commands from the repository root:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m analysis.dataset
.venv\Scripts\python.exe -m analysis.verify
.venv\Scripts\python.exe -m analysis.latency
.venv\Scripts\python.exe -m analysis.prepare_edits
.venv\Scripts\python.exe -m analysis.fp_acquire
.venv\Scripts\python.exe -m analysis.signatures
.venv\Scripts\python.exe -m analysis.operator_metrics
.venv\Scripts\python.exe -m analysis.notice_burst
.venv\Scripts\python.exe -m analysis.postures
.venv\Scripts\python.exe -m analysis.writeup
.venv\Scripts\python.exe -m analysis.acceptance
```

The last command returns a non-zero exit code for unmet acceptance gates. Unknown data do not become zero. The pipeline can also be run with `python -m analysis.run` after installing dependencies. It uses archived sources and does not start services.

On Linux/macOS, replace `.venv\Scripts\python.exe` with `.venv/bin/python`. Fresh acquisition uses `python -m analysis.fetch`; the fetcher uses `curl.exe` on Windows and `curl` elsewhere. Then run `python -m analysis.acquire_sites`. Supplemental source URLs are listed in [SOURCES.md](SOURCES.md); `python -m analysis.fetch --name NAME --url URL` archives one source with a retry. Frozen supplemental evidence is needed to reproduce this exact run.

Every source response is archived under `raw/`. [raw/manifest.json](raw/manifest.json) records URLs, UTC fetch times, status, attempts and byte hashes. Failed HTTP or challenge responses are not evidence. Binary gzip exports retain their original bytes even though their archive filenames end in `.html`.

## Checks

```powershell
.venv\Scripts\python.exe -m ruff check analysis tests honeypot
.venv\Scripts\python.exe -m mypy analysis honeypot
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe -m analysis.acceptance
git log --oneline
```

Tests use synthetic cases for timing boundaries, missing evidence and denominator handling. They are not measurement data. Acceptance checks raw hashes, sourced rows, commit order, coverage, missing starts, FP availability and the write-up's five-row limitations table. Engineering checks can pass while study acceptance fails.

## Honeypot attempt

```powershell
.venv\Scripts\python.exe -m honeypot.attempt --observe-seconds 5400
.venv\Scripts\python.exe -m honeypot.metrics
```

The Python endpoint binds to localhost and serves fake keys and a fake repo page. It uses Cloudflare, then Pinggy if necessary. Deployed means the public URL resolved and returned the expected fake JSON. Completed observation requires 90 real minutes. Controlled verification probes and requests outside the observation window are excluded. Failed deployment has unknown traffic counts. See honeypot/README.md.

## Outputs

- [data/sites.csv](data/sites.csv): source-derived inventory, dates, notice anchors and uncertainty.
- [coverage.md](coverage.md): coverage and the recorded source audit.
- [results.json](results.json): descriptive statistics, platform and noticer splits, HF comparison and signature availability.
- [WRITEUP.md](WRITEUP.md): short report generated from results.
- [figures](figures): latency strip, noticer counts and per-signature FP availability.
- [data/human_candidates.csv](data/human_candidates.csv): negative-window metadata. Current default templates are not historical bodies.
- [honeypot/STATUS.md](honeypot/STATUS.md): deployment attempt. Empty logs are not observed zero traffic.

The earliest documented HF activity predates the requested worker-exploit milestone. Both intervals are reported separately. The wiki lab interval is IP attribution, not confirmed continuous lab knowledge. Source links and caveats are in [NOTES.md](NOTES.md).

Publication attempt: [publication.json](publication.json). The browser login succeeded and the public repository was pushed. `python -m analysis.publish` publishes committed work and verifies the remote commit. It never saves credentials. Study acceptance remains separate from repository visibility.

## Amended experiment

A and B are separate. A is DSE saved human revisions from 2025-01-01 through 2026-04-30. B is the same-engine dictionary comparator. Current samples are undersized; read [data/fp_acquisition.json](data/fp_acquisition.json). S5 is unmeasured and outside the six-rule score. [data/notice_events.csv](data/notice_events.csv) preserves exact post dates, day precision and approximate anchors. [data/disclosure_postures.csv](data/disclosure_postures.csv) contains three descriptive arms. The operator repair date is separate from an unknown first deletion date.

Replay without network or services:

```powershell
.venv\Scripts\python.exe -m analysis.run
```

The command returns 1 while any research gate fails. Each acceptance run appends snapshots to history/runs and history/acceptance.jsonl. Keep those FAIL records. The initial phase-8 report remains in history/phase8.

Fresh FP acquisition is Windows-specific and optional: `python -m analysis.fp_acquire --fetch`. Read archive metadata before sampled text. This sets a study display name and timezone preference; it never edits wiki content. Cookie files are excluded from git. Current archive responses show a rate limit; do not restart bulk acquisition against a blocked site. Failed responses are not evidence. Use the frozen evidence for replay.

The M3 proposal is [M3_BRIEF.md](M3_BRIEF.md). It maps to incident detection and response. The extra two build months depend on extension; the application has not been submitted.
