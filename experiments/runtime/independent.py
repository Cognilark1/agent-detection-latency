"""Stdlib recalculation and post-hoc sensitivity, separate from measurement code."""

import csv
import json
import math
import random
from datetime import datetime
from statistics import mean, median, variance

from experiments.runtime.benchmark import DIRECTORY, ROOT


def quantile(values: list[float], probability: float) -> float:
    if not values or not 0 <= probability <= 1 or any(not math.isfinite(x) for x in values):
        raise ValueError("invalid quantile inputs")
    ordered = sorted(values)
    index = (len(ordered) - 1) * probability
    lower = math.floor(index)
    upper = min(lower + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (index - lower)


def distribution(values: list[float]) -> dict:
    return {"n": len(values), **{f"p{q}_ms": quantile(values, q / 100) if values else None for q in (50, 95, 99)}}


def bootstrap(values: list[float], block: int) -> dict:
    rng = random.Random(20261218)
    estimates = []
    for _ in range(10000):
        sample: list[float] = []
        while len(sample) < len(values):
            start = rng.randrange(len(values))
            sample.extend(values[(start + i) % len(values)] for i in range(block))
        estimates.append(median(sample[:len(values)]))
    return {"block_length": block, "resamples": 10000, "seed": 20261218,
            "lower_95_ms": quantile(estimates, .025), "upper_95_ms": quantile(estimates, .975),
            "rng": "CPython random; distinct from the original NumPy bootstrap", "scope": "Post-hoc circular-block sensitivity, not a validated dependence model."}


def main() -> None:
    folder = DIRECTORY / "results/fixture"
    report = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
    rows = [json.loads(line) for line in (folder / "turns.jsonl").read_text(encoding="utf-8").splitlines()]
    successes = [r for r in rows if r["ok"]]
    totals = distribution([r["total_ms"] for r in successes])
    first = distribution([r["first_content_ms"] for r in successes])
    pairs: dict[int, list[dict]] = {}
    for row in rows:
        if row["scenario"] == "stream":
            pairs.setdefault(row["pair"], []).append(row)
    if any(len(p) != 2 or {r["instrumented"] for r in p} != {True, False} for p in pairs.values()):
        raise ValueError("invalid paired roster")
    deltas = [next(r["total_ms"] for r in pair if r["instrumented"]) - next(r["total_ms"] for r in pair if not r["instrumented"])
              for pair in pairs.values()]
    order = {}
    for instrumented_first in (False, True):
        values = [d for d, pair in zip(deltas, pairs.values(), strict=True) if pair[0]["instrumented"] is instrumented_first]
        order[str(instrumented_first)] = {"n": len(values), "median_delta_ms": median(values)}
    values = []
    with (ROOT / "data/sites.csv").open(encoding="utf-8", newline="") as handle:
        sites = list(csv.DictReader(handle))
    for site in sites:
        if "unknown" not in (site["first_footprint_utc"], site["first_notice_utc"]):
            values.append((datetime.fromisoformat(site["first_notice_utc"]) - datetime.fromisoformat(site["first_footprint_utc"])).total_seconds() / 86400)
    study = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    study_recalculation = {"n": len(values), "median": median(values), "q1": quantile(values, .25), "q3": quantile(values, .75),
                           "min": min(values), "max": max(values), "coverage_pct": 100 * len(values) / len(sites), "variance": variance(values)}
    checks = {
        "success_percentiles": all(math.isclose(totals[k], report["summary"]["success_total"][k], rel_tol=1e-12) for k in totals),
        "first_content_percentiles": all(math.isclose(first[k], report["summary"]["client_first_content"][k], rel_tol=1e-12) for k in first),
        "paired_median": math.isclose(median(deltas), report["overhead"]["median_ms"], abs_tol=1e-12),
        "study_points": all(math.isclose(study_recalculation[k], study[k], rel_tol=1e-12) for k in ("n", "median", "q1", "q3", "min", "max", "coverage_pct")),
        "request_clocks_ordered": all(r["first_event_ms"] <= r["first_content_ms"] <= r["total_ms"] for r in successes),
        "original_successes_quality": all(r["http_status"] == 200 and r["quality_pass"] for r in successes),
    }
    completed_seconds = sum(r["total_ms"] for r in rows) / 1000
    result = {"status": "PASS" if all(checks.values()) else "FAIL", "checks": checks,
              "original_fixture": {"totals": totals, "first_content": first, "paired_median_ms": median(deltas),
                                   "paired_mean_ms": mean(deltas), "order_strata": order,
                                   "completed_request_seconds": completed_seconds,
                                   "non_request_window_seconds": report["summary"]["measured_window_seconds"] - completed_seconds,
                                   "window_scope": "Request window also includes SQLite writes and loop bookkeeping; goodput is harness-window throughput."},
              "dependence_sensitivity": [bootstrap(deltas, block) for block in (1, 5, 10)],
              "study_recalculation": study_recalculation,
              "identification_limit": "The burst/IQR heuristic is not an identification theorem. Footprint intervals differ measurably; no magnitude of those differences identifies an unobserved private detection clock.",
              "source_limit": "Four primary technical source families do not corroborate the local timings or the single-source wiki incident numbers independently.",
              "scope": "Post-hoc stdlib recalculation and sensitivity; no frozen number replaced, no causal instrumentation or tool speedup estimated."}
    (DIRECTORY / "audit/independent.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)


if __name__ == "__main__":
    main()
