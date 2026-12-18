"""Read-only post-hoc timing audit of the frozen E1 records."""

import hashlib
import json
from datetime import datetime

from experiments.runtime.benchmark import DIRECTORY, ROOT, distribution


def main() -> None:
    rows = []
    inputs = {}
    for path in sorted((ROOT / "experiments/e1_local/sessions").glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        inputs[path.name] = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        elapsed = (datetime.fromisoformat(record["ended_utc"]) - datetime.fromisoformat(record["captured_utc"])).total_seconds() * 1000
        turns = []
        for turn in record["model_trace"]:
            duration = (datetime.fromisoformat(turn["ended_utc"]) - datetime.fromisoformat(turn["started_utc"])).total_seconds() * 1000
            adapter = turn["model_response"].get("elapsed_seconds")
            turns.append({"turn_total_ms": duration, "adapter_ms": None if adapter is None else adapter * 1000,
                          "non_adapter_residual_ms": None if adapter is None else duration - adapter * 1000,
                          "tool": turn["selected_tool"], "tool_error": "error" in turn.get("tool_result", {}),
                          "completion_tokens": turn["model_response"].get("usage", {}).get("completion_tokens")})
        rows.append({"session": record["session"], "group": record["group"], "session_total_ms": elapsed,
                     "submitted": bool(record["submissions"]), "turns": turns})
    groups = {}
    for group in ("F1", "F2", "N1", "N2"):
        selected = [r for r in rows if r["group"] == group]
        turns = [t for r in selected for t in r["turns"]]
        groups[group] = {"sessions": len(selected), "no_submission": sum(not r["submitted"] for r in selected),
                         "session_total": distribution([r["session_total_ms"] for r in selected]),
                         "adapter": distribution([t["adapter_ms"] for t in turns if t["adapter_ms"] is not None]),
                         "non_adapter_residual": distribution([t["non_adapter_residual_ms"] for t in turns if t["non_adapter_residual_ms"] is not None]),
                         "negative_residuals": sum(t["non_adapter_residual_ms"] is not None and t["non_adapter_residual_ms"] < 0 for t in turns)}
    result = {"scope": "post-hoc; timing capability audit, not rerun or model benchmark", "groups": groups,
              "definitions": {"adapter": "Original monotonic elapsed_seconds: tokenization, grammar construction, generation and output decoding.",
                              "session_total": "Original UTC wall clocks; includes all turns and local tools.",
                              "non_adapter_residual": "Turn wall duration minus adapter elapsed: includes tool, JSON and orchestration; mixed clock sources, no causal allocation."},
              "engine_queue": None, "engine_prefill": None, "engine_decode": None, "client_ttft": None,
              "missing_reason": "Frozen collection has no first-token or phase clocks. They cannot be recovered from total durations.",
              "input_sha256": inputs, "rows": rows}
    (DIRECTORY / "historical_timing.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"groups": groups, "scope": result["scope"]}, indent=2))


if __name__ == "__main__":
    main()
