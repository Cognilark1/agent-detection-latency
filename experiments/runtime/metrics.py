"""OTLP JSON histograms from all attempts, independently of trace sampling."""

import json
import time
import urllib.request
from collections import defaultdict
from pathlib import Path

from experiments.runtime.telemetry import attributes

FIELDS = {"total_ms": "runtime.client.duration", "first_event_ms": "runtime.client.first_sse_event",
          "first_content_ms": "runtime.client.first_content"}
BOUNDS = [.001, .005, .01, .025, .05, .1, .25, .5, 1., 5., 10., 30., 60.]


def aggregate(rows: list[dict], start_ns: int, end_ns: int) -> dict:
    metrics = []
    for field, name in FIELDS.items():
        groups: dict[tuple, list[float]] = defaultdict(list)
        for row in rows:
            if row[field] is not None:
                groups[(row["scenario"], row["instrumented"], row["ok"])].append(row[field] / 1000)
        points = []
        for (scenario, instrumented, ok), values in groups.items():
            counts = [0] * (len(BOUNDS) + 1)
            for value in values:
                counts[sum(value > bound for bound in BOUNDS)] += 1
            points.append({"attributes": attributes({"runtime.scenario": scenario, "runtime.instrumented": instrumented,
                                                    "runtime.outcome": "success" if ok else "failure"}),
                           "startTimeUnixNano": str(start_ns), "timeUnixNano": str(end_ns),
                           "count": str(len(values)), "sum": sum(values), "min": min(values), "max": max(values),
                           "explicitBounds": BOUNDS, "bucketCounts": [str(n) for n in counts]})
        metrics.append({"name": name, "unit": "s", "histogram": {"aggregationTemporality": 2, "dataPoints": points}})
    return {"resourceMetrics": [{"resource": {"attributes": attributes({"service.name": "agent-runtime-lab"})},
                                 "scopeMetrics": [{"scope": {"name": "agent-runtime-lab", "version": "1"}, "metrics": metrics}]}]}


def save(rows: list[dict], path: Path, start_ns: int, endpoints: list[str] | None = None) -> dict:
    payload = aggregate(rows, start_ns, time.time_ns())
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    failures = 0
    for endpoint in endpoints or []:
        try:
            request = urllib.request.Request(endpoint, json.dumps(payload).encode(), {"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(request, timeout=10) as response:
                result = json.loads(response.read() or b"{}")
            failures += int(result.get("partialSuccess", {}).get("rejectedDataPoints", 0))
        except (OSError, ValueError, TypeError):
            failures += 1
    return {"attempts_included": len(rows), "endpoint_n": len(endpoints or []), "export_errors": failures,
            "scope": "All attempts before trace sampling; custom runtime metrics in seconds. No engine phase or token metrics."}
