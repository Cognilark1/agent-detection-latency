# Agent runtime clocks, replay and regression

This study measures the runtime of an owned streaming client and independent read-only tools. It is separate from the wiki footprint-to-disclosure interval and the frozen E1 identity experiment. Runtime fixture gates pass; E1 remains FAIL and E2 remains NOT_RUN.

## Recorded results

The [contract](contract.json) and measurement code were committed before execution at `a80e797`. Raw attempts, spans, SQLite responses, environment and code hashes are archived alongside each report. These are single-machine Windows observations; fixture sleeps, operating-system scheduling and a repeated tiny model prompt limit transfer to production.

| Measurement | Recorded result | Scope |
| --- | --- | --- |
| Owned loopback stream | 200 successful requests; 2 retained failure controls; total p50/p95/p99 **27.79/31.90/32.96 ms** | No LLM inference; failures are HTTP 503 and an empty stream. |
| First nonempty content | p50/p95/p99 **23.78/28.01/28.60 ms** | Client clock includes upstream wait. It does not separate queue, prefill or decode. |
| Instrumentation overhead | Paired median **0.347 ms**, bootstrap interval **[-1.429, 2.164] ms**, 100 pairs | Conditional percentile bootstrap; the interval includes zero. External network export occurs after timing. |
| Content-goodput | **41.195 requests/s**, 200 SLO-qualified requests in **4.855 s** | Sequential loopback workload, exact `OK`, first-content and total budgets; not sustainable serving capacity. Token-goodput is unknown. |
| Independent tools | Serial/parallel median **46.12/9.92 ms**, 10 runs each, identical outputs | Serial cohort precedes parallel cohort; scheduling/order confounding prevents a causal speedup estimate. |
| Offline HTTP replay | **0.218 ms** mean, 100 exact replays | Reuses stored responses; performs no fresh model inference. |
| Normal trace archive | **696 written, 0 dropped, 0 exporter errors** | Includes warmup and tool spans, whereas the primary request rows exclude warmup. |
| Bounded producer burst | **478 written, 9,522 dropped**, 10,000 attempted, capacity 256 | Drop accounting passes. This overload is evidence against a lossless high-rate claim. |
| Offline profiling | Unprofiled/profiled **165.90/193.91 ms**, 1,000 replays | One sequential pair; observed extra cost **28.01 ms**, not a universal profiler overhead. |
| Existing local Qwen CPU model | **10/10** exact responses; total p95 **46.81 ms**, first-content p95 **29.12 ms** | Reduced smoke test, 3,072 context budget and 8 maximum output tokens. No held-out quality, cold-prefill or full-context claim. |

Sources: [fixture summary](results/fixture/summary.json), [raw attempts](results/fixture/turns.jsonl), [tool runs](results/fixture/tools.json), [burst](results/diagnostics/stress.json), [profile](results/diagnostics/profile.json), [model summary](results/local_model/summary.json). The [archive check](verification.json) reconciles raw counts, percentiles, replay, clocks and pinned code.

The [post-hoc cache audit](results/local_model/cache_audit.json) finds 10 prefix-similarity slot selections. The warmup evaluated 42 prompt tokens; later tasks evaluated one each. The original summary did not parse those log diagnostics. This is a warm-prefix smoke result. Task IDs have no explicit HTTP request join, so server log timings are not attached to client requests.

## Clocks and failures

`first_event_ms` ends at the first SSE data event; a role-only event can end it. `first_content_ms` ends at the first nonempty content event. Both start before the HTTP call and use the monotonic clock. `total_ms` includes streaming and output validation. Content chunk gaps are not token intervals.

Engine queue, prefill, decode, TTFT and TPOT remain null unless an engine supplies measurements with version, source and request-join evidence. [engine.py](engine.py) rejects nonfinite/negative durations and missing provenance. Missing is distinct from measured zero.

Empty output, HTTP errors, malformed event data and timeouts remain failed attempts. Automatic retries are disabled; HTTP read timeouts bound individual blocking operations rather than guarantee a global trickle-stream deadline. The fixture CI gate checks quality, p95 total time, pair count, error controls, replay equivalence and exporter accounting. A latency regression triggers an **offline** replay profile after the workload; that profile does not recreate the original stall.

The audit introduces client version two: UTF-8/BOM, CR/LF and multiline SSE data are joined at blank-event boundaries; incomplete HTTP reads and missing terminal markers remain failures. First-event timing now means event dispatch. Requiring `[DONE]` belongs to the owned chat-stream contract; WHATWG SSE itself has no such marker. Every primary HTTP attempt gets a separate SQLite key. The original archive and its timings remain unchanged; version-two timing/goodput is reported separately.

The [E1 timing audit](historical_timing.json) reads all 200 frozen session files without altering them. F1/F2 session p95 values are **35,415.45/18,471.87 ms**. Their original adapter timer includes tokenization, grammar construction, generation and decoding. The residual includes tool/JSON/orchestration work and mixes clock sources. These cohorts are not a matched runtime model comparison; the audit supplies no recoverable first-token or engine-phase clock.

## Telemetry path

```mermaid
flowchart LR
  R[Owned workload] --> Q[Bounded asynchronous span queue]
  Q --> F[Local JSONL archive]
  F --> T[Optional OTLP trace fanout after timing]
  R --> M[All-attempt metric aggregation]
  M --> H[Optional OTLP metrics export]
  T --> C[Collector: errors, slow traces and sample]
  H --> A[Unsampled metric aggregates]
```

[telemetry.py](telemetry.py) writes OTLP/HTTP JSON span envelopes with shared trace IDs and a common monotonic-to-UTC anchor. Parallel tool contexts retain their parent. The [timeline](results/fixture/timeline.json) partitions **3,008.02 ms** of root time with **0** clock anomalies; overlapping siblings are counted once. This is a wall-time partition, not a causal critical-path model.

OpenTelemetry GenAI documents are pinned at `be91a29c007560828cf82358377c5cf9a6d4f1c9` and explicitly **Development**. Issue 408 is a proposal. Scripted tools and custom metrics use the `runtime` namespace; real chat spans use the model name and a CLIENT span kind. This is partial naming alignment, not certified semantic-convention conformance. Custom histograms use seconds, include failure cohorts and aggregate every attempt before optional trace sampling. Prompt bodies and endpoint credentials are absent from span attributes.

## Reproduce without paid APIs

Run from the repository root with the existing environment. Choose a fresh output directory each time; archived measurements are preserved.

```powershell
$env:PYTHONIOENCODING='utf-8'
.venv/Scripts/python.exe -m experiments.runtime.benchmark --output runtime-local
.venv/Scripts/python.exe -m experiments.runtime.diagnostics --output runtime-diagnostics-local
.venv/Scripts/python.exe -m experiments.runtime.historical
.venv/Scripts/python.exe -m experiments.runtime.verify
.venv/Scripts/python.exe -m unittest discover -s tests -v
.venv/Scripts/python.exe -m unittest test_offline -v
```

On Linux use `.venv/bin/python`. The [runtime workflow](../../.github/workflows/runtime.yml) runs the owned fixture on Ubuntu and Windows and uploads every request, trace and response fixture. A tiny workload passing this gate is code/regression evidence, not detector or serving validation.

The optional CPU smoke run uses existing model/binary files and performs no download:

```powershell
$env:PYTHONIOENCODING='utf-8'
.venv/Scripts/python.exe -m experiments.runtime.local_model --binary tools/e1-runtime/bin/llama-server.exe --model tools/e1-runtime/qwen.gguf --output runtime-model-local
```

The wrapper binds loopback, launches its own hidden server, checks readiness, and terminates only that owned process. Its model and executable hashes are recorded. The request fixture can be replayed offline, so debugging needs no new API calls.

## Integration decisions

[source_audit.json](source_audit.json) verifies 31 of 32 supplied repository pointers with pinned README hashes; the voice-agent-latency pointer returned 404 after retry. [integrations.json](integrations.json) records each pointer's role, metadata and execution status plus the ten evaluation criteria. README verification establishes availability, not performance. All third-party deployments, load tools and cross-tool comparisons remain **NOT_RUN**.

| Supplied layer | Applied here | Remaining validation |
| --- | --- | --- |
| OTel / OpenLLMetry | Pinned clock/naming contract, OTLP JSON, separate client/engine clocks | SDK-specific and backend conformance; no SDK installed. |
| Langfuse / Phoenix / AgentTrace / AgentOps and other trace platforms | Shared-ID fanout capability is tested against an owned mock collector | Authenticated real backends, retention, cost and agent-driven debugging. |
| AA agentperf / framework, RAG, voice and other benchmarks | Paired baseline, raw failed attempts, exact-output checks, commit pins | Original workloads, full context, serving versions and held-out task quality. |
| k6 / Pyroscope / vLLM / SGLang / DCGM / Nsight | Bounded producer audit, explicit profiler cost, provenance gate for engine clocks | Sustained load, live CPU/GPU profiles and joined engine stages. |
| Record/replay and regression projects | SQLite exact-response replay, fixture CI, profile on regression | New tasks, observers and realistic load; replay cannot test changed model behavior. |
| Browser automation tools | Kept outside runtime timing and the E1 identity claims | Browser/headless/TLS signals need a separately labelled consented experiment. |

The optional [Collector configuration](integrations/collector.yaml) uses memory limits, batching and separate trace-sampling/unsampled-metric pipelines. With an installed `otelcol-contrib`, start it with `otelcol-contrib --config experiments/runtime/integrations/collector.yaml`, then run a fresh benchmark with `--otlp-endpoint http://127.0.0.1:4318/v1/traces --otlp-metrics-endpoint http://127.0.0.1:4318/v1/metrics`. The shipped exporter is local debug only; real Langfuse/Phoenix routes and authentication require deployment-specific configuration.

With an installed k6, serve the owned fixture using `python -m experiments.runtime.benchmark --serve`, then run `k6 run experiments/runtime/integrations/k6.js`. That script uses open arrival rate, exact-output checks, p95 and error/drop gates. Its HTTP response is buffered: it measures total-time/quality goodput and leaves first-content/token SLOs unobserved. Neither external executable is installed or run by default.

The supplied arithmetic **2253 - 646 = 1607 ms**, rather than 1147 ms, is a correction to an example, not a new project measurement. Sampling does not imply a fixed cost saving. Cache speedups, speculative execution, sustainable throughput and world-leading performance require matched measured workloads; this archive makes none of those claims.

## Adversarial audit

The first twelve new counterexamples all failed on the previous code: incomplete/multiline streams, post-terminal consumption, incomplete HTTP reads, invalid capacities, repeated-close deadlock, invalid OTLP values/acknowledgements, orphan/overlapping traces, and nonfinite metrics. [Failure output](../../docs/history/phases/AUDIT0_reproduced_failures.txt) remains archived. Eighteen added tests now cover those cases plus byte-fragment boundaries, flush failure, late spans, malformed graphs and retention of failed benchmark attempts. A model smoke failure now also returns a failing CLI status.

The [independent recalculation](audit/independent.json) uses stdlib order statistics rather than the measurement function. Original p95 **31.90 ms**, paired median **0.347 ms**, study median **102 days** and coverage **46.67%** agree. Original overhead order strata have medians **-2.114/+1.603 ms**; the original interval includes zero. Original goodput also includes **0.437 s** of SQLite/loop work outside timed requests, so it is harness-window throughput. None of these checks estimates a general causal instrumentation cost.

The [registered audit extension](audit/repetition_contract.json) precedes its [new observations](audit/repeated/summary.json). Each of three version-two runs retains **200 successes and 2 failure controls**; total p95 is **27.18/30.07/29.91 ms**, with zero trace drops/errors. New timing/event capture and SQLite bookkeeping differ from version one; this is repeatability evidence, not a before/after serving speedup.

The randomized read-only tool comparison has **100 pairs**, median parallel-minus-serial **-7.392 ms**. This replaces causal interpretation of the earlier blocked cohorts, while preserving their numbers. Ten randomized offline profiler pairs have median extra cost **74.404 ms** but a conservative paired-median interval **[-109.446, 165.541] ms** under independence. [Order-statistic and block sensitivities](audit/contrast_sensitivity.json) show that a full-length circular block at sample size ten gives a degenerate interval; the registered block sensitivity is not a precision guarantee. Neither comparison establishes production throughput or live profiler overhead.

[Four primary technical source families](audit/sources.json)—WHATWG, CPython, OpenTelemetry and llama.cpp—support the protocol assumptions. They do not independently replicate these timings or the single-source incident numbers. [Current software provenance](audit/software_manifest.json) records packaged libraries; the historical smoke report omitted DLL hashes, so historical build attestation remains incomplete. The burst/IQR heuristic is a descriptive diagnostic, not an identification theorem: measured footprint intervals can differ while every private detection clock remains unobserved.

The [GGUF metadata](audit/model_metadata.json), from the file matching the original model hash, names `qwen2.5-0.5b-instruct` and declares size label `630M`. Those are metadata labels, not a measured parameter count. This tiny smoke model is distinct from the 7B E1 probes; their timings are not comparable.

Unresolved scope: no global trickle-stream deadline, bounded queue item count rather than a total byte budget, no engine-origin attestation, no sustained load guarantee, no real external backend/AA/vLLM/SGLang deployment validation. Passing code, fixture or archive checks does not remove those limits.
