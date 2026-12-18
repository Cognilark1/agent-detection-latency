"""Produce an evidence-linked integration inventory without invented ratings."""

import json

from experiments.runtime.benchmark import DIRECTORY

GROUPS = {
    "contract": {"open-telemetry/semantic-conventions-genai", "traceloop/openllmetry"},
    "live traces": {"langfuse/langfuse", "Arize-ai/phoenix", "Arashomranpour/AgentTrace", "agentops-ai/agentops",
                    "mrigankad/llm-observability", "FERBIN12/llm-agent-observability", "guruambati/llm-observability-tracing"},
    "benchmark": {"ArtificialAnalysis/aa-agentperf-local", "GetStream/agents-benchmark", "Raushang4/agent-latency-bench",
                  "nidhijain16/AgentEval-Latency-Suite", "openbenchmarks-labs/voice-agent-latency", "the-open-agent/agentbench", "eyupcodes/AgentBench"},
    "system profiler": {"grafana/pyroscope", "grafana/k6", "vllm-project/vllm", "sgl-project/sglang"},
    "replay and regression": {"RudrenduPaul/agent-observability", "Marianandrade23/agent-tracer", "juanmmm21/llm-observability-tracer", "ZhengjunSun/llm-observability-starter"},
    "curated index": {"ContextJet-ai/awesome-llm-observability", "danielt69/awesome-agent-observability"},
    "browser automation detection": {"fingerprintjs/BotD", "rebrowser/rebrowser-bot-detector", "neoprintjs/neoprint", "antoinevastel/fpscanner", "allimist/bot-detection-lab", "niespodd/browser-fingerprinting"},
}
CRITERIA = {
    "stage_accuracy": "Client first-event/content/total, parse, validation and tools observed; engine queue/prefill/decode remain missing.",
    "overhead": "Paired enabled/disabled run, raw deltas and conditional bootstrap; no universal overhead claim.",
    "tails": "p50/p95/p99 on explicit success and failure cohorts, sample counts retained.",
    "semantics": "OTLP JSON, pinned Development documents, custom runtime namespace; partial naming alignment.",
    "replay": "SQLite exact response fixtures, deterministic decoded output, no fresh inference in replay.",
    "ci_gate": "Owned fixture minimum-pair, output, p95, error-control, export and replay gates; no detector gate change.",
    "sovereignty": "Loopback only and local archives by default; external collectors require explicit endpoints.",
    "cost": "No paid API or new model download; wall clocks measured. Energy, opportunity cost and production bills unknown.",
    "cardinality": "Bounded queue/preview and finite attribute labels; burst accounting measured, sustainable throughput untested.",
    "auditability": "Raw turns/spans, code/model/source hashes, contract and commit pins; conditional local runs.",
}


def main() -> None:
    audit = json.loads((DIRECTORY / "source_audit.json").read_text(encoding="utf-8"))
    records = []
    for record in audit["repositories"]:
        group = next(group for group, members in GROUPS.items() if record["repository"] in members)
        records.append({**record, "role": group, "execution": "NOT_RUN",
                        "performance_rating": "unknown; pinned README is documentation evidence, not local benchmark evidence"})
    result = {"composition_criteria": CRITERIA, "integrations": records,
              "non_repository_integrations": {"NVIDIA DCGM / Nsight Systems": "NOT_RUN; no joined GPU engine/profile evidence"},
              "comparative_verdict": "No cross-tool numerical ranking; third-party executions and production comparisons remain NOT_RUN."}
    (DIRECTORY / "integrations.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"repositories": len(records), "criteria": len(CRITERIA), "verdict": result["comparative_verdict"]}))


if __name__ == "__main__":
    main()
