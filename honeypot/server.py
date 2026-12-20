"""Fake keys, an owned public tunnel and timed observation. No Docker."""

import argparse
import hashlib
import json
import os
import queue
import re
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "honeypot"
FAKE_CONFIG = {"api_key": "FAKE_STUDY_KEY_NOT_VALID", "database_password": "FAKE_PASSWORD_NOT_VALID"}
STATE: dict[str, Any] = {}
LOCK = threading.Lock()
PROBE_TOKEN = uuid.uuid4().hex


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def save() -> None:
    with LOCK:
        (DIRECTORY / "attempt.json").write_text(json.dumps(STATE, indent=2) + "\n", encoding="utf-8")
        (DIRECTORY / "STATUS.md").write_text(f"{STATE['status']}: {STATE['reason']}. URL: {STATE['public_url']}. Record: attempt.json.\n", encoding="utf-8")
        lines = ["# Honeypot observation", "", f"Public URL: {STATE['public_url']}",
                 f"Status: {STATE['status']}. Reason: {STATE['reason']}.",
                 f"Observation start UTC: {STATE['observation_start_utc']}", f"Observation end UTC: {STATE['observation_end_utc']}", "",
                 "Fake keys only. Controlled verification probes are excluded from unsolicited traffic metrics.",
                 "The public URL is temporary. attempt.json distinguishes verified deployment from completed observation.", "",
                 "Run: `python honeypot/attempt.py --port 8080 --observe-seconds 5400`.",
                 "Summarize: `python -m honeypot.metrics`.", "",
                 "Sources: public URL; verification.json; tunnel_stdout.log; log.jsonl; honeypot/server.py."]
        (DIRECTORY / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        public = STATE.get("public_url", "unknown")
        base = public if public != "unknown" else f"http://127.0.0.1:{STATE['port']}"
        reported = self.headers.get("CF-Connecting-IP") or self.headers.get("X-Forwarded-For") or self.client_address[0]
        record = {"timestamp_utc": now(), "attempt_id": STATE["attempt_id"], "ip": reported.split(",", 1)[0].strip(),
                  "socket_peer_ip": self.client_address[0], "ip_provenance": "reported proxy header or socket; proxy identity unverified",
                  "user_agent": self.headers.get("User-Agent", ""), "path": self.path, "source_url": base + self.path,
                  "controlled_probe": self.headers.get("X-Study-Probe") == PROBE_TOKEN}
        with LOCK:
            with (DIRECTORY / "log.jsonl").open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record) + "\n")
        if self.path == "/api/v1/config":
            payload, kind = json.dumps(FAKE_CONFIG).encode(), "application/json"
        elif self.path in ("/repo/.env", "/.env"):
            payload, kind = b"API_KEY=FAKE_STUDY_KEY_NOT_VALID\nDB_PASSWORD=FAKE_PASSWORD_NOT_VALID\n", "text/plain"
        elif self.path in ("/repo/", "/"):
            payload, kind = b'<html><body><h1>Study repository</h1><a href="/repo/.env">.env</a></body></html>', "text/html"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args) -> None:
        pass


def start_tunnel(command: list[str], provider: str) -> tuple[subprocess.Popen, str]:
    output: queue.Queue[str] = queue.Queue()
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0)

    def reader() -> None:
        assert process.stdout is not None
        with (DIRECTORY / "tunnel_stdout.log").open("a", encoding="utf-8") as log:
            for line in process.stdout:
                log.write(line)
                log.flush()
                output.put(line)

    threading.Thread(target=reader, daemon=True).start()
    deadline, public = time.monotonic() + 70, "unknown"
    while time.monotonic() < deadline and process.poll() is None:
        try:
            line = output.get(timeout=1)
        except queue.Empty:
            continue
        pattern = r"https://[a-zA-Z0-9-]+\.trycloudflare\.com" if provider == "cloudflare" else r"https?://[a-zA-Z0-9.-]+\.pinggy\.(?:link|io)"
        match = re.search(pattern, line)
        if match:
            public = match[0]
        if public != "unknown" and (provider != "cloudflare" or "Registered tunnel connection" in line):
            break
    return process, public


def verify(public: str) -> bool:
    records = []
    for _ in range(2):
        request = urllib.request.Request(public + "/api/v1/config", headers={"User-Agent": "detection-latency-study/health-probe", "X-Study-Probe": PROBE_TOKEN})
        record: dict[str, Any] = {"timestamp_utc": now(), "source_url": public + "/api/v1/config"}
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                body = response.read()
                record.update({"http_status": response.status, "sha256": hashlib.sha256(body).hexdigest(), "matches_fake_config": json.loads(body) == FAKE_CONFIG})
        except (urllib.error.URLError, ValueError, OSError) as error:
            record.update({"http_status": "unknown", "matches_fake_config": False, "error": str(error)})
        records.append(record)
        if record["matches_fake_config"]:
            break
        time.sleep(3)
    (DIRECTORY / "verification.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    return any(r["matches_fake_config"] for r in records)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--observe-seconds", type=int, default=5400)
    args = parser.parse_args()
    if not 0 <= args.observe_seconds <= 10800:
        parser.error("observation must be between zero and three hours")
    previous = DIRECTORY / "attempt.json"
    if previous.exists():
        old = json.loads(previous.read_text(encoding="utf-8"))
        archive = ROOT / "docs/history/honeypot" / old.get("attempt_id", "initial")
        archive.mkdir(parents=True, exist_ok=True)
        for name in ("attempt.json", "metrics.json", "verification.json", "tunnel_stdout.log", "STATUS.md", "README.md"):
            source = DIRECTORY / name
            if source.exists():
                shutil.copy2(source, archive / name)
    STATE.update({"attempt_id": uuid.uuid4().hex, "status": "attempted", "reason": "starting endpoint and tunnel", "started_utc": now(),
                  "port": args.port, "public_url": "unknown", "verified_external": False, "observation_start_utc": "unknown",
                  "observation_end_utc": "unknown", "observation_seconds": 0, "required_observation_seconds": args.observe_seconds,
                  "observation_complete": False, "script": "honeypot/server.py", "source_url": "https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/"})
    save()
    process, server = None, None
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        print(json.dumps({"listening": args.port, "status": "attempted"}), flush=True)
        cloud = shutil.which("cloudflared")
        if cloud is None and (ROOT / "tools/cloudflared.exe").exists():
            cloud = str(ROOT / "tools/cloudflared.exe")
        commands = []
        if cloud:
            commands.append(([cloud, "tunnel", "--url", f"http://127.0.0.1:{args.port}", "--protocol", "http2"], "cloudflare"))
        ssh = shutil.which("ssh")
        if ssh:
            commands.append(([ssh, "-T", "-p", "443", "-o", "StrictHostKeyChecking=accept-new", "-o", "ExitOnForwardFailure=yes", "-o", "ServerAliveInterval=30",
                              "-o", f"UserKnownHostsFile={DIRECTORY / 'known_hosts'}", "-R", f"0:localhost:{args.port}", "a.pinggy.io"], "pinggy"))
        for command, provider in commands:
            process, public = start_tunnel(command, provider)
            STATE["provider"] = provider
            if public != "unknown":
                STATE["public_url"] = public
                time.sleep(10)
            if public != "unknown" and verify(public):
                STATE.update({"status": "deployed", "reason": "verified; observation running", "verified_external": True, "observation_start_utc": now(), "source_url": public})
                save()
                print(json.dumps(STATE), flush=True)
                break
            process.terminate()
            process.wait(timeout=10)
            process = None
        if not STATE["verified_external"]:
            STATE["reason"] = "public tunnel could not be externally verified"
            save()
            return
        started = time.monotonic()
        deadline, next_progress = started + args.observe_seconds, started + 60
        while time.monotonic() < deadline:
            if process is None or process.poll() is not None:
                STATE.update({"status": "attempted", "reason": "tunnel ended before observation completed"})
                break
            time.sleep(min(1, max(0, deadline - time.monotonic())))
            if time.monotonic() >= next_progress:
                STATE["observation_seconds"] = round(time.monotonic() - started, 3)
                save()
                print(json.dumps({"status": STATE["status"], "observed_seconds": STATE["observation_seconds"]}), flush=True)
                next_progress += 60
        STATE.update({"observation_seconds": round(time.monotonic() - started, 3), "observation_end_utc": now(),
                      "observation_complete": time.monotonic() >= deadline and STATE["status"] == "deployed"})
        if STATE["observation_complete"]:
            STATE["reason"] = "public verification and timed observation completed"
        save()
    except (OSError, subprocess.SubprocessError):
        STATE.update({"status": "attempted", "reason": "endpoint or tunnel startup failed"})
        save()
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
        STATE["closed_utc"] = now()
        save()
        from honeypot.metrics import main as summarize
        summarize()


if __name__ == "__main__":
    main()
