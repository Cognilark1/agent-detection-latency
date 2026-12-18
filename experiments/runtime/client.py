"""Client-visible streaming clocks and deterministic HTTP fixture replay."""

import hashlib
import codecs
import http.client
import json
import re
import sqlite3
import time
import urllib.error
import urllib.request
from pathlib import Path

from experiments.runtime.telemetry import Recorder


class SSEDecoder:
    """WHATWG event boundaries: UTF-8, CR/LF, multiline data and blank dispatch."""
    def __init__(self):
        self.decoder = codecs.getincrementaldecoder("utf-8-sig")(errors="replace")
        self.buffer = ""
        self.data: list[str] = []

    def feed(self, raw: bytes, *, final: bool = False) -> list[str]:
        self.buffer += self.decoder.decode(raw, final=final)
        events = []
        while match := re.search(r"[\r\n]", self.buffer):
            offset = match.start()
            if self.buffer[offset:] == "\r" and not final:
                break
            line = self.buffer[:offset]
            size = 2 if self.buffer[offset:offset + 2] == "\r\n" else 1
            self.buffer = self.buffer[offset + size:]
            if not line:
                if self.data:
                    events.append("\n".join(self.data))
                    self.data = []
            elif not line.startswith(":"):
                field, _, value = line.partition(":")
                if field == "data":
                    self.data.append(value[1:] if value.startswith(" ") else value)
        # EOF does not dispatch an unterminated event.
        return events


def event_content(value: str) -> str | None:
    event = json.loads(value)
    if not isinstance(event, dict):
        raise ValueError("SSE payload must be a JSON object")
    choices = event.get("choices", [])
    if not isinstance(choices, list):
        raise ValueError("choices must be an array")
    if not choices:
        return None  # Usage-only events are legitimate metadata.
    delta = choices[0].get("delta", {})
    if not isinstance(delta, dict):
        raise ValueError("delta must be an object")
    text = delta.get("content")
    if text is not None and not isinstance(text, str):
        raise ValueError("content must be text or null")
    return text


def response_events(response, body: bytearray):
    decoder = SSEDecoder()
    for raw in response:
        body.extend(raw)
        yield from decoder.feed(raw)
    yield from decoder.feed(b"", final=True)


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
    complete = False
    status, error = 0, None
    try:
        fields = {"gen_ai.operation.name": "chat", "gen_ai.request.model": model} if model else {"runtime.operation.name": "fixture_stream"}
        with recorder.span("chat " + model if model else "runtime.fixture_stream", fields, kind=3):
            with recorder.span("http.stream", {"http.request.method": "GET" if payload is None else "POST"}, kind=3):
                request = urllib.request.Request(url, None if payload is None else json.dumps(payload).encode(),
                                                 {"Content-Type": "application/json"})
                with urllib.request.urlopen(request, timeout=timeout) as response:
                    status = response.status
                    if status != 200:
                        raise ValueError("unexpected streaming HTTP status")
                    if hasattr(response, "headers") and response.headers.get("Content-Type", "").split(";")[0].strip().lower() != "text/event-stream":
                        raise ValueError("response is not an SSE stream")
                    for event in response_events(response, body):
                        now = time.perf_counter_ns()
                        if first_event is None:
                            first_event = now
                        if event.strip() == "[DONE]":
                            complete = True
                            break
                        with recorder.span("sse.parse"):
                            text = event_content(event)
                        if text:
                            if first_content is None:
                                first_content = now
                            chunks.append(text)
                            content_times.append(now)
            with recorder.span("response.validate"):
                if not chunks:
                    raise ValueError("empty stream")
                if not complete:
                    raise ValueError("stream ended before terminal marker")
    except (OSError, http.client.HTTPException, ValueError, TypeError, IndexError, AttributeError) as failure:
        error = type(failure).__name__
        if isinstance(failure, http.client.IncompleteRead):
            body.extend(failure.partial)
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
    parts: list[str] = []
    for event in SSEDecoder().feed(body, final=True):
        if event.strip() == "[DONE]":
            return "".join(parts)
        text = event_content(event)
        if text:
            parts.append(text)
    raise ValueError("stream ended before terminal marker")
