# LLM Agent Observability: Tracing What the Agent Actually Did

A tool-calling LLM agent instrumented end to end with OpenTelemetry, exported
over OTLP to Arize Phoenix and Langfuse at the same time, plus the detectors,
judges and incident tools built on top of the traces. The question behind all
of it: when an agent returns a confident, plausible answer, how do you find
out it was wrong, and what did it cost you to be able to ask?

Every number below comes from a real run against a live backend and is recorded
in [`results/experiment_log.txt`](results/experiment_log.txt) (~3,800 lines,
organized by experiment id, e.g. `9.4`). Where an assumption turned out to be
wrong, the log keeps the wrong assumption next to the measurement that killed it.

## Headline results

| Measurement | Value | Source |
|---|---|---|
| Silent failure | tool span `ERROR` at 10.1 ms with truncated JSON, and the agent **still answers "22.2°C"** | `agent/traced_agent.py --seed-failure`, log run `1788146958_fail` |
| One run, two backends | trace `f319913b…` in **both** Phoenix and Langfuse, **5/5 span ids identical** | `agent/traced_agent.py` fan-out, log `3.5` |
| Backend footprint, same 20 spans | Langfuse (6 services) **~21x** Phoenix memory at steady state (2,109 MB vs 99 MB); ratio 21–31x over 15 min | log `3.6` |
| Tracing overhead | **16.90 µs/span** with `BatchSpanProcessor`; a median 7-span, 3.54 s run pays **0.0033%** | log `10.1` |
| The processor that does hurt | `SimpleSpanProcessor` **3.38 ms/span**, **200x** the batch processor | log `10.1` |
| Dead collector | hot path unaffected, but `force_flush()` **blocks 6.52 s** on shutdown | log `10.1` |
| Bug with no anomaly | reported cost ≠ sum of LLM span costs on **6 of 204** runs, median under-report **29.7%** | `agent/check_invariants.py`, log `9.4` |
| Median hides the bug | `tool.fetch` median **0.11 ms**, max **400.72 ms**; bimodal: 187 calls <1 ms, 12 ≥350 ms, **0** in between | `agent/tool_latency.py`, log `9.2` |
| Finding the complaining user's run | **195 → 4** candidates with `run.user`, 195 → 38 without | `agent/find_run.py`, log `8.2` |
| Is the complaint even right? | **50 of 67** "the number is too low" answers were correct | log `8.2` |
| Bug-report export | **15,826 → 2,834 bytes**, redacted on the way out; redaction had been on for only **2 of 198** runs | `agent/export_trace.py`, log `8.5` |
| Online judging tax | LLM-as-judge on 177 live runs: **29%** of the cost of producing them | `agent/judge.py`, log `7.2` |
| Cost at 1M runs/day | inference **$4,320/mo** vs storing every span **$4.32/mo**: **1,001x** | `agent/cost_at_scale.py`, log `10.4` |

## The problem this solves

An agent's return value tells you almost nothing about whether it worked. The
seeded weather run above is the minimal case: the tool fails, the model fills
the gap, the user gets a correct-looking answer, and only the trace records
that the tool never returned a temperature. The research agent scales that up
to a real tool-calling loop (search, fetch, calc, a summarising sub-agent) with
seeded failures that are designed to produce **no error at all**: stale
documents, truncated payloads, hallucinated tool calls, hidden retries, a
prompt injection, and a capstone with three independent faults.

## What the capstone showed

Thirteen capabilities built here were scored against a three-fault incident
(log `9.6`). **Seven contributed nothing**: contract validation, shape
anomalies, empty-result detection, hidden-retry detection, the unified alert,
the LLM judge and drift detection. The judge returned `grounded=true` and was
right to: the answer was grounded in what the tool returned; the tool had just
returned less than it should have.

What found the bugs were techniques, not alerts:

1. **Distribution shape.** A 3,600x spread between median and max, with an
   empty gap from 1 ms to 350 ms, is a code path, not load. It named the cause
   (a fixed sleep) before reading any source.
2. **Quantifying the red herring.** The slow fetch explained 0.80 s of a 2.64 s
   excess. The unexplained residual pointed at the real bug: a truncated
   document that made the model call an extra sub-agent (0.7 vs 0.1 per run).
3. **Arithmetic invariants.** The cost roll-up bug produced no slow span, no
   failed contract and no error. Only adding up numbers the system already
   reported found it.
4. **Matched comparison.** Diffing against an unmatched "good" run produced
   7 plausible structural differences, none of them real.

## Trace-reading traps, measured on one trace

- `max(end) - min(start)` gave **19,781 s** for a run whose root says
  **8.261 s**: a judge verdict span attached five hours later. Wrong by 2,400x.
- Child span durations summed to **10.74 s for an 8.261 s run** (130%) because
  the sub-agent's spans nest inside the tool span. Never sum a flat span list.
- The one red span was a `tool.calc` the agent recovered from. The run was
  correct. Read errors last, and ask what happened after each one.

## Eight instrumentation defects that no unit test could catch

All shipped, all caught by reading the trace (log `10.3`): `set_status` never
called so a real error showed as `UNSET`; redaction off by default (77 runs
carried an email or account number); a silent fallback with no attribute;
OpenAI client retries turning 6 wire attempts into 4 logged ones; an eager
client breaking a read-only path; a judge that could re-grade its own verdicts;
span time grouped by name prefix (double counting, >130%); a cost roll-up off
by one (29.7%). None of them changed a return value.

## Platform vs feature instrumentation

Of 44 `set_attribute` calls, 12 are generic (any agent) and 14 are
domain-specific. Of the 8 attributes that actually solved something, **5 were
domain attributes** a platform team could not have written (`tool.output`,
`tool.contract_ok`, `tool.result_count`, `run.query`/`run.answer`, `run.user`).
(log `10.2`)

## Architecture

```
agent/traced_agent.py      4-step pipeline: classify -> weather_tool -> unit_convert -> synthesize
agent/research_agent.py    tool-calling loop: search / fetch / calc / summarise (sub-agent),
                           seeded failure modes behind flags, cost + attribution attributes
        |  OTLP/HTTP, one BatchSpanProcessor per endpoint (OTEL_ENDPOINT="a;b")
        v
  Arize Phoenix :6006            Langfuse v4 (web, worker, Postgres, ClickHouse, Redis, MinIO)
        |
        v  read back over the Phoenix REST API
agent/*.py analysis and detection tools
  read_trace / diff_traces / find_run / sessions / export_trace     incident workflow
  shape_check / answer_check / silent_failure_alert / budget_alert  detectors and alerts
  judge / judge_writeback / judge_probe / review_queue / drift_check online LLM-as-judge
  injection_check / check_invariants / tool_latency / eliminate     forensic checks
  cost_at_scale                                                     span-size and cost model
```

[`docs/RUNBOOK.md`](docs/RUNBOOK.md) is the incident runbook distilled from 37
logged investigations (32,088 words down to 539).

## How to run

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                       # add OPENAI_API_KEY

# Phoenix (single container)
docker run -d -p 6006:6006 -p 4317:4317 --name phoenix arizephoenix/phoenix:latest

python agent/minimal_first_span.py         # one function, one span
python agent/traced_agent.py               # clean 4-span run
python agent/traced_agent.py --seed-failure
python agent/research_agent.py "What did Q3 storage cost per day?"
# seeded failure flags: --seed-failure --stale --malformed --retry-loop
#                       --poisoned --slow-search --redact --incident
python agent/read_trace.py <trace-id-prefix>
```

Langfuse, and exporting the same spans to both backends:

```bash
cp backends/.env.example backends/.env     # fill in every secret
docker compose -f backends/docker-compose.langfuse.yaml --env-file backends/.env up -d

AUTH=$(printf '<public-key>:<secret-key>' | base64 -w0)
OTEL_ENDPOINT="http://localhost:6006/v1/traces;http://localhost:3000/api/public/otel/v1/traces" \
OTEL_HEADERS=";Authorization=Basic $AUTH" \
  python agent/traced_agent.py --seed-failure
```

Langfuse v4 runs in `events_only` mode: spans land in ClickHouse
`events_core`, and the legacy `/api/public/traces` endpoint returns 404. With
hand-named attributes (`llm.input_tokens` rather than GenAI semantic
conventions) its typed columns stay empty: `type=SPAN`, cost 0, and 0 root
spans detected across 4 traces (log `3.5`).

## Tech stack

Python, OpenTelemetry SDK + OTLP (HTTP and gRPC), Arize Phoenix, Langfuse v4
(ClickHouse, Postgres, Redis, MinIO), Docker Compose, OpenAI `gpt-4o-mini`.

## License

MIT
