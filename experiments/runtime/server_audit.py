"""Post-hoc cache evidence from the owned local server log, without request joins."""

import hashlib
import json
import re

from experiments.runtime.benchmark import DIRECTORY


def main() -> None:
    directory = DIRECTORY / "results/local_model"
    path = directory / "server.log"
    text = path.read_text(encoding="utf-8")
    prompts = [{"task": int(task), "prompt_eval_ms": float(duration), "evaluated_prompt_tokens": int(tokens)}
               for task, duration, tokens in re.findall(r"task\s+(\d+)\s+\| prompt eval time =\s+([\d.]+) ms /\s+(\d+) tokens", text)]
    result = {"scope": "post-hoc server-log audit; no new inference", "server_log_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
              "lcp_slot_selections": text.count("selected slot by LCP similarity"), "prompt_evaluations": prompts,
              "request_join": None, "request_join_reason": "Task IDs are not explicitly joined to HTTP request IDs; do not attach task clocks to client rows.",
              "interpretation": "Repeated-prompt prefix reuse is visible in the server log. The measured smoke cohort is warm, not a cold-prefill comparison. The original summary did not parse these cache diagnostics."}
    (directory / "cache_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
