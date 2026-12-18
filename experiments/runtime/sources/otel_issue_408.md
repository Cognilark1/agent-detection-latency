## Area(s)

area:gen-ai

## Problem

The current GenAI span conventions ([gen-ai-spans.md](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-spans.md)) are written from the **client / SDK-invocation** perspective. They do not define a way to record, on a span, **where time went inside an inference server** — how a request's end-to-end latency breaks down into queueing, prefill, and decode.

This breakdown is the single most important diagnostic signal when operating a self-hosted LLM engine (vLLM, SGLang, TGI, TensorRT-LLM):

- **queue time** → capacity / batching pressure
- **prefill time** → prompt length, KV-cache cold vs. warm
- **decode time** → output length, memory-bandwidth / batching efficiency

Because there is no convention, every engine ships its own keys, and dashboards can't be built across engines.

## The interesting part: two major engines already converged on identical keys

While auditing the tracing code of **vLLM** and **SGLang** independently, I found that both projects define a `SpanAttributes` class that already emits a *character-for-character identical* set of `gen_ai.latency.*` span attributes. Neither copied the other's constant class — both state in comments that they mirror OTel gen-ai conventions and added the latency keys because the spec lacks them. This is a de-facto standard that already exists in the wild.

Source of record:

- vLLM — [`vllm/tracing/utils.py`](https://github.com/vllm-project/vllm) → `class SpanAttributes`
- SGLang — [`python/sglang/srt/observability/trace.py`](https://github.com/sgl-project/sglang) → `class SpanAttributes`

### Span attribute keys present, identically, in BOTH engines

| Attribute key | Meaning | In current OTel gen-ai semconv? |
|---|---|---|
| `gen_ai.usage.prompt_tokens` | prompt tokens | ✅ (now `input_tokens`) |
| `gen_ai.usage.completion_tokens` | generated tokens | ✅ (now `output_tokens`) |
| `gen_ai.request.max_tokens` | max tokens | ✅ |
| `gen_ai.request.temperature` | temperature | ✅ |
| `gen_ai.request.top_p` | top_p | ✅ |
| `gen_ai.request.n` | number of sequences | ✅ (`choice.count`) |
| `gen_ai.request.id` | request id | ⚠️ only `response.id` exists |
| `gen_ai.response.model` | served model | ✅ |
| **`gen_ai.latency.time_in_queue`** | time waiting in scheduler queue | ❌ **not defined** |
| **`gen_ai.latency.time_to_first_token`** | TTFT | ❌ only a *metric* exists |
| **`gen_ai.latency.e2e`** | end-to-end request latency | ❌ **not defined** |
| **`gen_ai.latency.time_in_model_prefill`** | prefill phase duration | ❌ **not defined** |
| **`gen_ai.latency.time_in_model_decode`** | decode phase duration | ❌ **not defined** |
| **`gen_ai.latency.time_in_model_inference`** | total on-GPU inference duration | ❌ **not defined** |

The 6 bolded `gen_ai.latency.*` keys are the gap: two independent, widely-deployed engines already agree on them, but they are not in the spec.

### Additional latency keys defined in vLLM (candidates for the optional/extended set)

`gen_ai.latency.time_in_scheduler`, `gen_ai.latency.time_in_model_forward`, `gen_ai.latency.time_in_model_execute` — finer-grained breakdown, present in vLLM's class (some defined-but-not-yet-emitted).

## Proposal

Standardize a **span-level latency breakdown** for GenAI inference-server / engine spans. Given the existing convergence, the lowest-friction path is to adopt the already-shared names (aligned to whatever layer namespace the SIG lands on):

```yaml
# on the inference-server / engine span
gen_ai.latency.time_in_queue            # s   time between arrival and scheduling
gen_ai.latency.time_to_first_token      # s   TTFT (span-attribute counterpart to the existing metric)
gen_ai.latency.time_in_model_prefill    # s   prefill phase duration
gen_ai.latency.time_in_model_decode     # s   decode phase duration
gen_ai.latency.time_in_model_inference  # s   total inference (prefill + decode) on GPU
gen_ai.latency.e2e                      # s   end-to-end request latency
```

Open naming questions for the SIG:

1. Namespace: keep the engines' `gen_ai.latency.*`, or nest under the server/engine layer being discussed in #231 (e.g. `gen_ai.engine.latency.*` / `gen_ai.server.latency.*`)?
2. These are span *attributes*. OTel already has `gen_ai.server.time_to_first_token` and `gen_ai.server.time_per_output_token` as *metrics* — the span attributes should be defined consistently with those metric names, so per-request drill-down and aggregate dashboards line up.
3. Units: standardize on seconds (`s`) per OTel duration guidance; both engines currently emit seconds.

## Relationship to existing issues

This is intended to be **complementary, not a duplicate**:

- **#231** (Server-side and inference engine span conventions) proposes the *span layering* (`gen_ai.inference.server` / `gen_ai.engine.inference`) and touches TTFT / prefill / decode / cached tokens. This issue contributes the concrete, cross-framework **evidence** that the latency keys are already standardized in practice, and proposes the exact span-attribute set to slot into that layering.
- **#87** (Server-side inference metrics) proposes prefill/decode/cache as *metrics*. This issue is the **span-attribute** counterpart, so traces and metrics use consistent names.

Happy to fold this into #231 if maintainers prefer to keep it consolidated.

## What I can contribute

- A side-by-side extraction of the vLLM and SGLang `SpanAttributes` classes with source links and per-field semantics (how each duration is computed in each engine).
- A draft YAML attribute definition following the semconv model format.
- Joining a GenAI SIG call to discuss naming/namespace.
