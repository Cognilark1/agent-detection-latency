"""Failure injections for protocol completion, trace lifecycle and archive maths."""

import http.client
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from experiments.runtime.client import SSEDecoder, replay_stream, stream
from experiments.runtime.diagnostics import timeline
from experiments.runtime.engine import attach
from experiments.runtime.metrics import aggregate
from experiments.runtime.telemetry import Recorder, attributes
from experiments.runtime.benchmark import run


class AdversarialRuntimeTests(unittest.TestCase):
    def test_multiline_event_is_joined_before_json_decoding(self):
        body = b'data: {"choices":\ndata: [{"delta":{"content":"OK"}}]}\n\ndata: [DONE]\n\n'
        self.assertEqual(replay_stream(body), "OK")

    def test_eof_without_terminal_marker_is_not_complete(self):
        with self.assertRaises(ValueError):
            replay_stream(b'data: {"choices":[{"delta":{"content":"OK"}}]}\n\n')

    def test_terminal_marker_stops_content_consumption(self):
        body = b'data: {"choices":[{"delta":{"content":"OK"}}]}\n\ndata: [DONE]\n\ndata: invalid\n\n'
        self.assertEqual(replay_stream(body), "OK")

    def test_http_incomplete_read_is_a_retained_failure(self):
        class Response:
            status = 200
            def __enter__(self):
                return self
            def __exit__(self, *args):
                pass
            def __iter__(self):
                yield b'data: {"choices":[{"delta":{"content":"O"}}]}\n\n'
                raise http.client.IncompleteRead(b"partial", 12)
        with tempfile.TemporaryDirectory() as directory:
            recorder = Recorder(Path(directory) / "trace.jsonl")
            try:
                with patch("urllib.request.urlopen", return_value=Response()):
                    result, body = stream("http://owned.invalid", recorder)
                self.assertFalse(result["ok"])
                self.assertEqual(result["error_type"], "IncompleteRead")
                self.assertIn(b"partial", body)
            finally:
                recorder.close()

    def test_nonpositive_capacity_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            for capacity in (0, -1):
                recorder = None
                rejected = False
                try:
                    recorder = Recorder(Path(directory) / "trace.jsonl", capacity=capacity)
                except ValueError:
                    rejected = True
                finally:
                    if recorder is not None:
                        recorder.close()
                self.assertTrue(rejected)

    def test_close_is_idempotent_without_hanging(self):
        script = "from pathlib import Path\nfrom tempfile import TemporaryDirectory\nfrom experiments.runtime.telemetry import Recorder\nwith TemporaryDirectory() as d:\n r=Recorder(Path(d)/'trace.jsonl')\n with r.span('owned'):\n  pass\n a=r.close()\n b=r.close()\n assert a==b\n"
        result = subprocess.run([sys.executable, "-c", script], capture_output=True, timeout=3)
        self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_attribute_values_must_be_valid_otlp_scalars(self):
        for value in ({"x": 1}, [1, 2], float("nan"), float("inf")):
            with self.assertRaises((ValueError, TypeError)):
                attributes({"runtime.invalid": value})

    def test_orphan_trace_is_rejected(self):
        span = {"traceId": "x", "spanId": "a", "parentSpanId": "missing", "name": "a", "startTimeUnixNano": "0", "endTimeUnixNano": "10"}
        with self.assertRaises(ValueError):
            timeline([span])

    def test_parallel_branches_at_different_depths_overlap(self):
        root = {"traceId": "x", "spanId": "r", "name": "root", "startTimeUnixNano": "0", "endTimeUnixNano": "100"}
        a = {**root, "spanId": "a", "parentSpanId": "r", "name": "a", "endTimeUnixNano": "70"}
        nested = {**a, "spanId": "c", "parentSpanId": "a", "name": "nested", "startTimeUnixNano": "10", "endTimeUnixNano": "60"}
        b = {**a, "spanId": "b", "name": "b", "startTimeUnixNano": "40", "endTimeUnixNano": "90"}
        result = timeline([root, a, nested, b])
        self.assertEqual(result["partition_ms"]["parallel overlap"], 30 / 1e6)

    def test_engine_conversion_must_not_overflow(self):
        with self.assertRaises(ValueError):
            attach({}, {"gen_ai.latency.time_in_queue": 1e308},
                   {"clock_origin": "engine", "engine_version": "test", "source": "owned", "request_join": "a"})

    def test_metrics_reject_negative_or_nonfinite_durations(self):
        for value in (-1., float("nan"), float("inf")):
            row = {"scenario": "stream", "instrumented": True, "ok": True, "total_ms": value,
                   "first_event_ms": None, "first_content_ms": None}
            with self.assertRaises(ValueError):
                aggregate([row], 10, 20)

    def test_invalid_collector_ack_is_accounted_without_crashing(self):
        class Response:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                pass
            def read(self):
                return json.dumps([]).encode()
        with tempfile.TemporaryDirectory() as directory:
            recorder = Recorder(Path(directory) / "trace.jsonl", endpoints=["http://owned.invalid"])
            with recorder.span("owned"):
                pass
            with patch("urllib.request.urlopen", return_value=Response()):
                result = recorder.close()
            self.assertEqual(result["export_errors"], 1)

    def test_all_byte_split_positions_preserve_utf8_bom_and_crlf_events(self):
        body = b'\xef\xbb\xbf:comment\r\ndata: {"choices":[{"delta":{"content":"\xc3\xa9"}}]}\r\n\r\ndata: [DONE]\r\n\r\n'
        expected = ['{"choices":[{"delta":{"content":"\u00e9"}}]}', '[DONE]']
        for offset in range(len(body) + 1):
            decoder = SSEDecoder()
            values = decoder.feed(body[:offset]) + decoder.feed(body[offset:]) + decoder.feed(b"", final=True)
            self.assertEqual(values, expected, offset)

    def test_live_bare_cr_delimiters_dispatch_before_eof(self):
        class Response:
            status = 200
            def __enter__(self):
                return self
            def __exit__(self, *args):
                pass
            def __iter__(self):
                yield b'data: {"choices":[{"delta":{"content":"OK"}}]}\r\rdata: [DONE]\r\r'
        with tempfile.TemporaryDirectory() as directory:
            recorder = Recorder(Path(directory) / "trace.jsonl")
            try:
                with patch("urllib.request.urlopen", return_value=Response()):
                    result, _ = stream("http://owned.invalid", recorder)
                self.assertTrue(result["ok"])
            finally:
                recorder.close()

    def test_writer_flush_failure_is_reported_and_close_finishes(self):
        class BrokenFile:
            def write(self, value):
                pass
            def flush(self):
                raise OSError("injected disk failure")
            def close(self):
                pass
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(Path, "open", return_value=BrokenFile()):
                recorder = Recorder(Path(directory) / "trace.jsonl")
            with recorder.span("owned"):
                pass
            self.assertEqual(recorder.close()["export_errors"], 1)

    def test_new_spans_after_close_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            recorder = Recorder(Path(directory) / "trace.jsonl")
            recorder.close()
            with self.assertRaises(ValueError):
                with recorder.span("late"):
                    pass

    def test_duplicate_span_ids_and_reversed_intervals_are_rejected(self):
        root = {"traceId": "x", "spanId": "r", "name": "root", "startTimeUnixNano": "0", "endTimeUnixNano": "100"}
        for records in ([root, root], [{**root, "startTimeUnixNano": "101"}]):
            with self.assertRaises(ValueError):
                timeline(records)

    def test_benchmark_retains_unexpected_failed_primary_attempts(self):
        row = {"ok": False, "total_ms": 1., "first_content_ms": None, "first_event_ms": None, "http_status": 503, "error_type": "HTTPError"}
        with tempfile.TemporaryDirectory() as directory:
            with patch("experiments.runtime.benchmark.stream", side_effect=lambda *args: (dict(row), b"unexpected error")):
                result = run(Path(directory) / "run", pairs=1)
            self.assertEqual(result["status"], "FAIL")
            self.assertEqual(result["summary"]["attempts"], 4)
            self.assertEqual(result["summary"]["failures"], 4)
            self.assertTrue((Path(directory) / "run/turns.jsonl").is_file())
