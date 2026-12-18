"""Client-visible streaming clocks and deterministic HTTP fixture replay."""

import hashlib
import json
import sqlite3
import time
import urllib.error
import urllib.request
from pathlib import Path

from experiments.runtime.telemetry import Recorder


class FixtureStore:
    def __init__(self, path: Path):
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS fixtures (request_key TEXT PRIMARY KEY, status INTEGER, body BLOB)")

    def put(self, key: str, status: int, body: bytes) -> None:
        existing = self.db.execute("SELECT status, body FROM fixtures WHERE request_key=?", (key,)).fetchone()
        if existing is not None and existing != (status, body):
            raise ValueError("same request key produced different evidence")
        self.db.execute("INSERT OR IGNORE INTO fixtures VALUES (?,?,?)", (key, status, body))
        self.db.commit()

    def get(self, key: str) -> tuple[int, bytes]:
        row = self.db.execute("SELECT status, body FROM fixtures WHERE request_key=?", (key,)).fetchone()
        if row is None:
            raise KeyError(key)
        return row[0], row[1]

    def close(self) -> None:
        self.db.close()


def stream(url: str, recorder: Recorder, *, timeout: float = 5., payload: dict | None = None, model: str | None = None) -> tuple[dict, bytes]:
    started = time.perf_counter_ns()
    first_event = first_content = None
    chunks: list[str] = []
    body = bytearray()
    content_times: list[int] = []
    status, error = 0, None
    try:
        fields = {"gen_ai.operation.name": "chat", "gen_ai.request.model": model} if model else {"runtime.operation.name": "fixture_stream"}
        with recorder.span("chat " + model if model else "runtime.fixture_stream", fields, kind=3):
            with recorder.span("http.stream", {"http.request.method": "GET" if payload is None else "POST"}, kind=3):
                request = urllib.request.Request(url, None if payload is None else json.dumps(payload).encode(),
                                                 {"Content-Type": "application/json"})
                with urllib.request.urlopen(request, timeout=timeout) as response:
                    status = response.status
                    for line in response:
                        body.extend(line)
                        if not line.startswith(b"data:"):
                            continue
                        now = time.perf_counter_ns()
                        if first_event is None:
                            first_event = now
                        content = line[5:].strip()
                        if content == b"[DONE]":
                            continue
                        with recorder.span("sse.parse"):
                            event = json.loads(content)
                            text = event.get("choices", [{}])[0].get("delta", {}).get("content")
                        if isinstance(text, str) and text:
                            if first_content is None:
                                first_content = now
                            chunks.append(text)
                            content_times.append(now)
            with recorder.span("response.validate"):
                if not chunks:
                    raise ValueError("empty stream")
    except (OSError, ValueError, TypeError, IndexError, AttributeError) as failure:
        error = type(failure).__name__
        if isinstance(failure, urllib.error.HTTPError):
            status = failure.code
            body.extend(failure.read())
    ended = time.perf_counter_ns()
    return {"ok": error is None, "http_status": status, "error_type": error,
            "total_ms": (ended - started) / 1e6,
            "first_event_ms": None if first_event is None else (first_event - started) / 1e6,
            "first_content_ms": None if first_content is None else (first_content - started) / 1e6,
            "content_chunk_gaps_ms": [(b - a) / 1e6 for a, b in zip(content_times, content_times[1:])],
            "response_sha256": hashlib.sha256("".join(chunks).encode()).hexdigest(),
            "engine_queue_ms": None, "engine_prefill_ms": None, "engine_decode_ms": None,
            "engine_ttft_ms": None, "token_tpot_ms": None,
            "missing_reason": "No trusted engine/token clocks; SSE chunks need not correspond to single tokens."}, bytes(body)


def replay_stream(body: bytes) -> str:
    parts = []
    for line in body.splitlines():
        if not line.startswith(b"data:") or line[5:].strip() == b"[DONE]":
            continue
        payload = json.loads(line[5:])
        text = payload.get("choices", [{}])[0].get("delta", {}).get("content")
        if isinstance(text, str) and text:
            parts.append(text)
    return "".join(parts)
