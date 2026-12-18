# Honeypot observation

Public URL: https://journalism-somehow-optical-popularity.trycloudflare.com
Status: deployed. Reason: public verification and timed observation completed.
Observation start UTC: 2026-12-17T23:58:18.858048+00:00
Observation end UTC: 2026-12-18T01:28:18.400836+00:00

The observation is complete. The endpoint and tunnel were stopped at 2026-12-18T01:28:18.922686+00:00. `deployed` records the verified observation; the URL is no longer live. Source: [attempt.json](attempt.json).

Observed for 5,400.016 seconds: 8 unlabelled requests, 3 proxy-reported IPs, 1 User-Agent, and 3 IP/User-Agent sessions with consecutive requests under 2 seconds. The controlled probe is excluded. Link previews or third-party checks may explain these requests; none is attributed to an agent. Source: [metrics.json](metrics.json); computation: [metrics_v2.py](metrics_v2.py).

Fake keys only. Controlled verification probes are excluded from unsolicited traffic metrics.
The public URL is temporary. attempt.json distinguishes verified deployment from completed observation.

Run: `python honeypot/attempt.py --port 8080 --observe-seconds 5400`.
Summarize: `python -m honeypot.metrics`.

Sources: public URL; verification.json; tunnel_stdout.log; log.jsonl; honeypot/server.py.
