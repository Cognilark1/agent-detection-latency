"""Fetch pinned public project descriptions; never install or execute third-party code."""

import base64
import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIRECTORY = ROOT / "experiments/runtime"
REPOSITORIES = (
    "open-telemetry/semantic-conventions-genai", "traceloop/openllmetry", "langfuse/langfuse", "Arize-ai/phoenix",
    "Arashomranpour/AgentTrace", "agentops-ai/agentops", "mrigankad/llm-observability", "FERBIN12/llm-agent-observability",
    "guruambati/llm-observability-tracing", "ArtificialAnalysis/aa-agentperf-local", "GetStream/agents-benchmark",
    "Raushang4/agent-latency-bench", "nidhijain16/AgentEval-Latency-Suite", "openbenchmarks-labs/voice-agent-latency",
    "the-open-agent/agentbench", "eyupcodes/AgentBench", "grafana/pyroscope", "grafana/k6", "vllm-project/vllm",
    "sgl-project/sglang", "RudrenduPaul/agent-observability", "Marianandrade23/agent-tracer",
    "juanmmm21/llm-observability-tracer", "ZhengjunSun/llm-observability-starter",
    "ContextJet-ai/awesome-llm-observability", "danielt69/awesome-agent-observability",
    "fingerprintjs/BotD", "rebrowser/rebrowser-bot-detector", "neoprintjs/neoprint", "antoinevastel/fpscanner",
    "allimist/bot-detection-lab", "niespodd/browser-fingerprinting")


def api(endpoint: str) -> dict:
    for _ in range(2):
        result = subprocess.run(["gh", "api", endpoint], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=45)
        if result.returncode == 0:
            return json.loads(result.stdout)
    raise ValueError(result.stderr.decode("utf-8", errors="replace").strip())


def fetch(repo: str) -> dict:
    record: dict = {"repository": repo, "url": "https://github.com/" + repo,
              "fetched_utc": datetime.now(timezone.utc).isoformat(), "installation": "not installed"}
    try:
        info = api("repos/" + repo)
        revision = api("repos/" + repo + "/commits/" + info["default_branch"])["sha"]
        readme = api("repos/" + repo + "/readme?ref=" + revision)
        content = base64.b64decode(readme["content"])
        path = DIRECTORY / "sources" / (repo.replace("/", "__") + ".md")
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(content)
        record.update({"status": "verified repository and pinned README", "commit": revision,
                       "readme_path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(content).hexdigest(),
                       "readme_url": f"https://github.com/{repo}/blob/{revision}/{readme['path']}",
                       "description": info["description"], "license_spdx": (info.get("license") or {}).get("spdx_id"),
                       "stars_at_fetch": info["stargazers_count"], "archived": info["archived"]})
    except (ValueError, subprocess.TimeoutExpired) as error:
        record.update({"status": "unverified after one retry", "error": str(error)})
    return record


def main() -> None:
    DIRECTORY.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as executor:
        records = list(executor.map(fetch, REPOSITORIES))
    issue = api("repos/open-telemetry/semantic-conventions-genai/issues/408")
    body = issue["body"]
    (DIRECTORY / "sources/otel_issue_408.md").write_text(body, encoding="utf-8")
    documents = []
    semconv = records[0]["commit"]
    for name in ("client-inference.md", "execute-tool.md", "server-inference.md"):
        result = api(f"repos/open-telemetry/semantic-conventions-genai/contents/docs/gen-ai/{name}?ref={semconv}")
        content = base64.b64decode(result["content"])
        (DIRECTORY / "sources" / ("otel_" + name)).write_bytes(content)
        documents.append({"path": result["path"], "commit": semconv, "sha256": hashlib.sha256(content).hexdigest(),
                          "url": f"https://github.com/open-telemetry/semantic-conventions-genai/blob/{semconv}/{result['path']}"})
    review = {"computed_by": "experiments/runtime/source_audit.py", "repositories": records,
              "semantic_documents": documents,
              "issue_408": {"url": issue["html_url"], "title": issue["title"], "state": issue["state"],
                            "sha256": hashlib.sha256(body.encode()).hexdigest(), "status": "proposal, not stable semantic convention"},
              "corrections": ["2253 - 646 = 1607 ms; the supplied 1147 ms is not that residual.",
                              "Client request-to-first-content timing includes upstream wait; it does not separate engine phases.",
                              "The supplied AgentOps link is a curated list; agentops-ai/agentops is the SDK repository.",
                              "Trace sampling saves only selected downstream costs; collectors still process incoming spans.",
                              "Goodput counts successful requests meeting per-request SLOs per second, not a condition on two cohort percentiles.",
                              "Profiler overhead, cache improvements, cardinality limits and speedups need local measurements."],
              "scope": "README and license metadata verification is not execution, scalability or performance validation."}
    (DIRECTORY / "source_audit.json").write_text(json.dumps(review, indent=2) + "\n", encoding="utf-8")
    for record in records:
        print(record["repository"], record["status"], record.get("license_spdx"))


if __name__ == "__main__":
    main()
