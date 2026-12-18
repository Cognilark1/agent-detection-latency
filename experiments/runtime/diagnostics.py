"""Timeline partition, bounded-load capability and explicit offline profiler cost."""

import cProfile
import argparse
import json
import time
from collections import defaultdict
from pathlib import Path

from experiments.runtime.client import FixtureStore, replay_stream
from experiments.runtime.telemetry import Recorder


def timeline(spans: list[dict]) -> dict:
    totals: dict[str, int] = defaultdict(int)
    roots = [s for s in spans if "parentSpanId" not in s]
    by_trace: dict[str, list[dict]] = defaultdict(list)
    for span in spans:
        by_trace[span["traceId"]].append(span)
    expected = anomalies = 0
    if spans and not roots:
        raise ValueError("trace has no root")
    for records in by_trace.values():
        trace_roots = [s for s in records if "parentSpanId" not in s]
        if len(trace_roots) != 1 or len({s["spanId"] for s in records}) != len(records):
            raise ValueError("trace needs one root and unique span IDs")
        root = trace_roots[0]
        start, end = int(root["startTimeUnixNano"]), int(root["endTimeUnixNano"])
        expected += end - start
        lookup = {s["spanId"]: s for s in records}
        ancestors: dict[str, set[str]] = {}
        for span in records:
            left, right = int(span["startTimeUnixNano"]), int(span["endTimeUnixNano"])
            if left > right:
                raise ValueError("span time runs backwards")
            parent, seen = span.get("parentSpanId"), set()
            while parent is not None:
                if parent in seen or parent not in lookup:
                    raise ValueError("invalid trace ancestry")
                seen.add(parent)
                ancestor = lookup[parent]
                if left < int(ancestor["startTimeUnixNano"]) or right > int(ancestor["endTimeUnixNano"]):
                    raise ValueError("child outside parent interval")
                parent = lookup[parent].get("parentSpanId")
            ancestors[span["spanId"]] = seen
            anomalies += int(int(span["startTimeUnixNano"]) < start or int(span["endTimeUnixNano"]) > end)
        boundaries = sorted({start, end, *(max(start, min(end, int(s[key]))) for s in records
                                         for key in ("startTimeUnixNano", "endTimeUnixNano"))})
        for left, right in zip(boundaries, boundaries[1:]):
            active = [s for s in records if int(s["startTimeUnixNano"]) <= left and int(s["endTimeUnixNano"]) >= right]
            # Active leaf branches can have unequal depths; depth-max drops work.
            parent_ids = set().union(*(ancestors[s["spanId"]] for s in active))
            deepest = [s for s in active if s["spanId"] not in parent_ids]
            label = deepest[0]["name"] if len(deepest) == 1 else "parallel overlap"
            totals[label] += right - left
    return {"root_n": len(roots), "root_elapsed_ms": expected / 1e6, "partition_ms": {k: v / 1e6 for k, v in totals.items()},
            "partition_sum_ms": sum(totals.values()) / 1e6, "clock_anomalies": anomalies,
            "scope": "Observed wall-time partition; overlapping sibling work is counted once. It does not infer causal critical paths or engine phases."}


def stress(output: Path, count: int = 10000) -> dict:
    recorder = Recorder(output, capacity=256)
    start = time.perf_counter_ns()
    for _ in range(count):
        with recorder.span("controlled-load"):
            pass
    seconds = (time.perf_counter_ns() - start) / 1e9
    result = recorder.close()
    return {**result, "attempted": count, "producer_seconds": seconds, "producer_rate": count / seconds,
            "accounted": result["written"] + result["dropped"] == count,
            "scope": "Synthetic burst exercises bounded queue/drop accounting, not sustainable 10k traces/s or remote collector throughput."}


def profile_replay(database: Path, output: Path, request_key: str, count: int = 1000) -> dict:
    store = FixtureStore(database)
    profile = cProfile.Profile()
    def replay() -> None:
        for _ in range(count):
            replay_stream(store.get(request_key)[1])
    try:
        replay_stream(store.get(request_key)[1])
        start = time.perf_counter_ns()
        replay()
        plain = (time.perf_counter_ns() - start) / 1e6
        start = time.perf_counter_ns()
        profile.runcall(replay)
        measured = (time.perf_counter_ns() - start) / 1e6
    finally:
        store.close()
    functions = [{"name": entry.code.co_name if hasattr(entry.code, "co_name") else str(entry.code),
                  "calls": entry.callcount, "total_seconds": entry.totaltime, "inline_seconds": entry.inlinetime}
                 for entry in sorted(profile.getstats(), key=lambda x: x.totaltime, reverse=True)[:20]]
    result = {"n": count, "unprofiled_ms": plain, "profiled_ms": measured, "additional_ms": measured - plain,
              "functions": functions, "scope": "Offline SQLite/SSE replay profiler capability; one sequential pair, conditional on cache and ordering. No GPU diagnosis."}
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("runtime-diagnostics-local"))
    parser.add_argument("--fixture", type=Path, default=Path("experiments/runtime/results/fixture"))
    args = parser.parse_args()
    if args.output.exists():
        parser.error("choose a new output directory to preserve earlier measurements")
    args.output.mkdir(parents=True)
    spans = [json.loads(line) for line in (args.fixture / "spans.jsonl").read_text(encoding="utf-8").splitlines()]
    partition = timeline(spans)
    (args.output / "timeline.json").write_text(json.dumps(partition, indent=2) + "\n", encoding="utf-8")
    load = stress(args.output / "stress_spans.jsonl")
    (args.output / "stress.json").write_text(json.dumps(load, indent=2) + "\n", encoding="utf-8")
    profile = profile_replay(args.fixture / "fixtures.sqlite", args.output / "profile.json", "stream-0")
    print(json.dumps({"timeline": partition, "stress": load, "profile": profile}, indent=2))


if __name__ == "__main__":
    main()
