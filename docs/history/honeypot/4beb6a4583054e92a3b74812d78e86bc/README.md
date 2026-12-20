# Honeypot observation

Public URL: unknown
Status: attempted. Reason: public tunnel could not be externally verified.
Observation start UTC: unknown
Observation end UTC: unknown

Fake keys only. Controlled verification probes are excluded from unsolicited traffic metrics.
The public URL is temporary. attempt.json distinguishes verified deployment from completed observation.

Run: `python honeypot/attempt.py --port 8080 --observe-seconds 5400`.
Summarize: `python -m honeypot.metrics`.

Sources: public URL; verification.json; tunnel_stdout.log; log.jsonl; honeypot/server.py.
