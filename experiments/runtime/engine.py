"""Accept only explicitly sourced engine phase measurements; no proxy substitution."""

import math

FIELDS = {"gen_ai.latency.time_in_queue": "engine_queue_ms",
          "gen_ai.latency.time_in_model_prefill": "engine_prefill_ms",
          "gen_ai.latency.time_in_model_decode": "engine_decode_ms",
          "gen_ai.latency.time_to_first_token": "engine_ttft_ms"}


def attach(row: dict, engine: dict, provenance: dict) -> dict:
    if provenance.get("clock_origin") != "engine" or not all(provenance.get(key) for key in ("engine_version", "source", "request_join")):
        raise ValueError("requires engine version, source, request join and engine clock origin")
    result = dict(row)
    for key, target in FIELDS.items():
        value = engine.get(key)
        if value is None:
            continue
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            raise ValueError("engine duration must be finite nonnegative seconds")
        converted = value * 1000
        if not math.isfinite(converted):
            raise ValueError("engine milliseconds overflow")
        result[target] = converted
    result["engine_provenance"] = provenance
    return result
