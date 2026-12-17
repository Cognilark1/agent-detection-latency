"""Summarize real endpoint requests only after an actual deployment."""

import json
from collections import defaultdict
from datetime import datetime

from honeypot.attempt import DIRECTORY


def main() -> None:
    attempt = json.loads((DIRECTORY / "attempt.json").read_text())
    records = [json.loads(line) for line in (DIRECTORY / "log.jsonl").read_text().splitlines() if line.strip()]
    if attempt["status"] == "attempted, not deployed":
        results = {"status": attempt["status"], "unique_ips": None, "user_agent_diversity": None,
                   "sessions_with_cadence_under_2s": None, "script": "honeypot/metrics.py", "source_url": attempt["source_url"]}
    else:
        sessions = defaultdict(list)
        for row in records:
            sessions[(row["ip"], row["user_agent"])].append(datetime.fromisoformat(row["timestamp_utc"]))
        bursts = 0
        for times in sessions.values():
            times.sort()
            bursts += any((b - a).total_seconds() < 2 for a, b in zip(times, times[1:]))
        results = {"status": attempt["status"], "unique_ips": len({r["ip"] for r in records}),
                   "user_agent_diversity": len({r["user_agent"] for r in records}),
                   "sessions_with_cadence_under_2s": bursts, "session_definition": "IP and User-Agent pair over this observation",
                   "script": "honeypot/metrics.py", "source_url": attempt["source_url"]}
    (DIRECTORY / "metrics.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results))


if __name__ == "__main__":
    main()
