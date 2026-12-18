"""Summarize actual traffic; exclude labeled verification probes."""

import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent


def main() -> None:
    attempt = json.loads((DIRECTORY / "attempt.json").read_text(encoding="utf-8"))
    path = DIRECTORY / "log.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] if path.exists() else []
    rows = [row for row in rows if row.get("attempt_id") == attempt.get("attempt_id")]
    probes = [row for row in rows if row.get("controlled_probe", False)]
    traffic = [row for row in rows if not row.get("controlled_probe", False)]
    start = attempt.get("observation_start_utc", "unknown")
    end = attempt.get("observation_end_utc", "unknown")
    if start != "unknown":
        start_time = datetime.fromisoformat(start)
        end_time = datetime.fromisoformat(end) if end != "unknown" else None
        traffic = [row for row in traffic if datetime.fromisoformat(row["timestamp_utc"]) >= start_time
                   and (end_time is None or datetime.fromisoformat(row["timestamp_utc"]) <= end_time)]
    sessions = defaultdict(list)
    for row in traffic:
        sessions[(row["ip"], row["user_agent"])].append(datetime.fromisoformat(row["timestamp_utc"]))
    bursts = 0
    for times in sessions.values():
        times.sort()
        bursts += any((b - a).total_seconds() < 2 for a, b in zip(times, times[1:]))
    measured = attempt.get("verified_external", False)
    result = {"status": attempt["status"], "source_url": attempt["public_url"], "script": "honeypot/metrics_v2.py", "attempt_id": attempt["attempt_id"],
              "observation_seconds": attempt["observation_seconds"], "observation_complete": attempt["observation_complete"],
              "controlled_probes": len(probes), "unsolicited_requests": len(traffic) if measured else "unknown",
              "unique_ips": len({r["ip"] for r in traffic}) if measured else "unknown", "user_agent_diversity": len({r["user_agent"] for r in traffic}) if measured else "unknown",
              "sessions_with_cadence_under_2s": bursts if measured else "unknown", "session_definition": "IP and User-Agent pair during observation",
              "caveat": "Proxy-reported IPs are unverified. Unlabelled requests may include link previews or third-party checks. Fast cadence does not prove an AI agent. Zero traffic is not evidence of low agent prevalence."}
    (DIRECTORY / "metrics.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result), flush=True)
