"""Bounded Cowrie attempt and a Python endpoint containing only fake keys."""

import argparse
import json
import os
import shutil
import subprocess
import threading
import time
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import cast

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "honeypot"
IMAGE_SOURCE = "https://hub.docker.com/r/cowrie/cowrie"
FAKE_CONFIG = {"api_key": "FAKE_STUDY_KEY_NOT_VALID", "database_password": "FAKE_PASSWORD_NOT_VALID"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        record = {"timestamp_utc": datetime.now(timezone.utc).isoformat(), "ip": self.client_address[0],
                  "user_agent": self.headers.get("User-Agent", ""), "path": self.path,
                  "source_url": f"http://127.0.0.1:{cast(ThreadingHTTPServer, self.server).server_port}{self.path}"}
        with (DIRECTORY / "log.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record) + "\n")
        if self.path == "/api/v1/config":
            payload = json.dumps(FAKE_CONFIG).encode()
            content_type = "application/json"
        elif self.path == "/repo/.env":
            payload = b"API_KEY=FAKE_STUDY_KEY_NOT_VALID\nDB_PASSWORD=FAKE_PASSWORD_NOT_VALID\n"
            content_type = "text/plain"
        elif self.path == "/repo/":
            payload = b'<html><body><a href="/repo/.env">.env</a></body></html>'
            content_type = "text/html"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args) -> None:
        pass


def record_status(status: str, reason: str, started: float) -> None:
    result = {"status": status, "reason": reason, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
              "elapsed_seconds": round(time.monotonic() - started, 3), "source_url": IMAGE_SOURCE,
              "script": "honeypot/attempt.py", "traffic": None}
    (DIRECTORY / "attempt.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    (DIRECTORY / "STATUS.md").write_text(f"{status}: {reason}. Source: {IMAGE_SOURCE}; attempt record: attempt.json.\n", encoding="utf-8")
    print(json.dumps(result))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--observe-seconds", type=int, default=0)
    args = parser.parse_args()
    if not 0 <= args.observe_seconds <= 5400:
        parser.error("observation must fit the stated time box")
    started = time.monotonic()
    deadline = started + 5400
    (DIRECTORY / "log.jsonl").touch(exist_ok=True)
    docker = shutil.which("docker")
    if not docker and os.name == "nt":
        candidate = Path("C:/Program Files/Docker/Docker/resources/bin/docker.exe")
        docker = str(candidate) if candidate.exists() else None
    if not docker:
        record_status("attempted, not deployed", "Docker executable unavailable; no container or endpoint started", started)
        return
    try:
        check = subprocess.run([docker, "info", "--format", "{{.ServerVersion}}"], capture_output=True, text=True, timeout=10, check=False)
        if check.returncode:
            record_status("attempted, not deployed", "Docker daemon unavailable; no container or endpoint started", started)
            return
    except subprocess.TimeoutExpired:
        record_status("attempted, not deployed", "Docker daemon check timed out", started)
        return
    name = "detection-latency-" + uuid.uuid4().hex[:12]
    container_id = None
    server = None
    try:
        launched = subprocess.run([docker, "run", "--detach", "--name", name,
                                   "-p", "127.0.0.1:2222:2222", "cowrie/cowrie:latest"],
                                  capture_output=True, text=True, timeout=max(1, deadline - time.monotonic()), check=False)
        if launched.returncode:
            record_status("attempted, not deployed", "Cowrie startup failed", started)
            return
        container_id = launched.stdout.strip()
        inspect = subprocess.run([docker, "inspect", "--format", "{{.State.Running}}", container_id],
                                 capture_output=True, text=True, timeout=10, check=False)
        if inspect.returncode or inspect.stdout.strip() != "true":
            record_status("attempted, not deployed", "Cowrie is not running", started)
            return
        server = ThreadingHTTPServer(("127.0.0.1", 8001), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        stop = min(deadline, time.monotonic() + args.observe_seconds)
        while time.monotonic() < stop:
            time.sleep(min(1, stop - time.monotonic()))
        log = subprocess.run([docker, "logs", container_id], capture_output=True, text=True, timeout=10, check=False)
        (DIRECTORY / "cowrie_stdout.log").write_text(log.stdout + log.stderr, encoding="utf-8")
        record_status("local observation ended", "Cowrie and fake config served on localhost; no public deployment", started)
    except (subprocess.TimeoutExpired, OSError):
        record_status("attempted, not deployed", "startup or observation failed inside time box", started)
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
        # Remove only the unique container created by this attempt.
        if container_id:
            subprocess.run([docker, "rm", "--force", container_id], capture_output=True, timeout=10, check=False)


if __name__ == "__main__":
    main()
