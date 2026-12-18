"""Bounded asynchronous span recording and optional OTLP/HTTP JSON export."""

import contextvars
import json
import queue
import threading
import time
import urllib.request
import uuid
from contextlib import contextmanager
from pathlib import Path

_current: contextvars.ContextVar[tuple[str, str, int, int] | None] = contextvars.ContextVar("runtime_span", default=None)


def attributes(values: dict) -> list[dict]:
    result = []
    for key, value in values.items():
        if value is None:
            continue
        kind = "boolValue" if isinstance(value, bool) else "intValue" if isinstance(value, int) else "doubleValue" if isinstance(value, float) else "stringValue"
        result.append({"key": key, "value": {kind: str(value) if kind == "intValue" else value}})
    return result


def otlp(spans: list[dict]) -> dict:
    return {"resourceSpans": [{"resource": {"attributes": attributes({"service.name": "agent-runtime-lab"})},
                              "scopeSpans": [{"scope": {"name": "agent-runtime-lab", "version": "1"}, "spans": spans}]}]}


class Recorder:
    def __init__(self, path: Path, *, enabled: bool = True, capacity: int = 4096, endpoints: list[str] | None = None):
        self.enabled, self.path, self.endpoints = enabled, path, list(endpoints or [])
        self.pending: queue.Queue[dict | None] = queue.Queue(maxsize=capacity)
        self.dropped = self.export_errors = self.written = 0
        self.spans: list[dict] = []
        self.worker: threading.Thread | None = None
        if enabled:
            path.parent.mkdir(parents=True, exist_ok=True)
            self.handle = path.open("w", encoding="utf-8", newline="\n")
            self.worker = threading.Thread(target=self._write, daemon=True)
            self.worker.start()

    def _write(self) -> None:
        with self.handle as handle:
            while True:
                span = self.pending.get()
                try:
                    if span is None:
                        return
                    handle.write(json.dumps(span, separators=(",", ":")) + "\n")
                    if len(self.spans) < self.pending.maxsize:
                        self.spans.append(span)
                    self.written += 1
                except (OSError, TypeError, ValueError):
                    self.export_errors += 1
                finally:
                    self.pending.task_done()

    @contextmanager
    def span(self, name: str, values: dict | None = None, *, kind: int = 1):
        if not self.enabled:
            yield
            return
        parent = _current.get()
        trace_id = parent[0] if parent else uuid.uuid4().hex
        span_id = uuid.uuid4().hex[:16]
        monotonic = time.perf_counter_ns()
        start = time.time_ns() if parent is None else parent[3] + monotonic - parent[2]
        token = _current.set((trace_id, span_id, parent[2] if parent else monotonic, parent[3] if parent else start))
        status, fields = {"code": 1}, dict(values or {})
        try:
            yield
        except Exception as error:
            status = {"code": 2}
            fields["error.type"] = type(error).__name__
            raise
        finally:
            elapsed = time.perf_counter_ns() - monotonic
            record = {"traceId": trace_id, "spanId": span_id, "name": name, "kind": kind,
                      "startTimeUnixNano": str(start), "endTimeUnixNano": str(start + elapsed),
                      "attributes": attributes(fields), "status": status}
            if parent:
                record["parentSpanId"] = parent[1]
            _current.reset(token)
            try:
                self.pending.put_nowait(record)
            except queue.Full:
                self.dropped += 1

    def close(self) -> dict:
        if self.worker is not None:
            self.pending.put(None)
            self.pending.join()
            self.worker.join()
        if self.endpoints and self.enabled:
            # Export after timing closes: no network collector in the hot path.
            try:
                with self.path.open(encoding="utf-8") as handle:
                    batch: list[dict] = []
                    for line in handle:
                        batch.append(json.loads(line))
                        if len(batch) == 256:
                            for endpoint in self.endpoints:
                                self._safe_export(batch, endpoint)
                            batch = []
                    if batch:
                        for endpoint in self.endpoints:
                            self._safe_export(batch, endpoint)
            except (OSError, ValueError):
                self.export_errors += self.written or 1
        return {"written": self.written, "dropped": self.dropped, "export_errors": self.export_errors,
                "capacity": self.pending.maxsize, "memory_preview_n": len(self.spans), "external_export": bool(self.endpoints)}

    def _safe_export(self, batch: list[dict], endpoint: str) -> None:
        try:
            self._export(batch, endpoint)
        except (OSError, ValueError, TypeError):
            self.export_errors += len(batch)

    def _export(self, batch: list[dict], endpoint: str) -> None:
        request = urllib.request.Request(endpoint, json.dumps(otlp(batch)).encode(),
                                         {"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(request, timeout=10) as response:
            result = json.loads(response.read() or b"{}")
        self.export_errors += int(result.get("partialSuccess", {}).get("rejectedSpans", 0))
