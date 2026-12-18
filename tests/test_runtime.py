"""Capability controls for clocks, errors, replay and asynchronous OTLP export."""

import hashlib
import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from experiments.runtime.benchmark import Handler, summarize, tools
from experiments.runtime.client import FixtureStore, replay_stream, stream
from experiments.runtime.telemetry import Recorder
from experiments.runtime.diagnostics import timeline
from experiments.runtime.engine import attach
from experiments.runtime.metrics import aggregate


class RuntimeTests(unittest.TestCase):
    def test_metrics_keep_failures_and_missing_is_not_zero(self):
        row = {"scenario": "empty", "instrumented": True, "ok": False, "total_ms": 2.,
               "first_event_ms": 1., "first_content_ms": None}
        metrics = aggregate([row], 10, 20)["resourceMetrics"][0]["scopeMetrics"][0]["metrics"]
        self.assertEqual(metrics[0]["histogram"]["dataPoints"][0]["count"], "1")
        self.assertEqual(sum(map(int, metrics[0]["histogram"]["dataPoints"][0]["bucketCounts"])), 1)
        self.assertEqual(metrics[2]["histogram"]["dataPoints"], [])

    def test_export_failure_is_retained_and_recorder_drains(self):
        with tempfile.TemporaryDirectory() as directory:
            recorder = Recorder(Path(directory) / "spans.jsonl", endpoints=["http://127.0.0.1:0/v1/traces"])
            with recorder.span("failure control"):
                pass
            result = recorder.close()
            self.assertEqual(result["written"], 1)
            self.assertEqual(result["export_errors"], 1)

    def test_engine_missing_is_distinct_from_zero_and_needs_provenance(self):
        row = {"engine_queue_ms": None, "engine_decode_ms": None}
        with self.assertRaises(ValueError):
            attach(row, {"gen_ai.latency.time_in_queue": 0}, {"clock_origin": "client"})
        result = attach(row, {"gen_ai.latency.time_in_queue": 0},
                        {"clock_origin": "engine", "engine_version": "fixture", "source": "owned", "request_join": "x"})
        self.assertEqual(result["engine_queue_ms"], 0)
        self.assertIsNone(result["engine_decode_ms"])

    def test_timeline_counts_parallel_overlap_once(self):
        root = {"traceId": "x", "spanId": "r", "name": "root", "startTimeUnixNano": "0", "endTimeUnixNano": "100"}
        a = {**root, "spanId": "a", "parentSpanId": "r", "name": "a", "startTimeUnixNano": "10", "endTimeUnixNano": "70"}
        b = {**a, "spanId": "b", "name": "b", "startTimeUnixNano": "40", "endTimeUnixNano": "90"}
        result = timeline([root, a, b])
        self.assertEqual(result["partition_sum_ms"], result["root_elapsed_ms"])
        self.assertEqual(result["partition_ms"]["parallel overlap"], 30 / 1e6)

    def test_content_clock_ignores_role_event_and_errors_remain_counted(self):
        with tempfile.TemporaryDirectory() as directory:
            recorder = Recorder(Path(directory) / "spans.jsonl")
            server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}"
                good, body = stream(base + "/chat/stream", recorder)
                self.assertTrue(good["ok"])
                self.assertGreater(good["first_content_ms"], good["first_event_ms"])
                self.assertEqual(replay_stream(body), "OK")
                self.assertIsNone(good["engine_queue_ms"])
                empty, _ = stream(base + "/chat/empty", recorder)
                failure, _ = stream(base + "/chat/error", recorder)
                self.assertFalse(empty["ok"])
                self.assertFalse(failure["ok"])
                self.assertIsNone(empty["first_content_ms"])
                self.assertEqual(failure["http_status"], 503)
                self.assertEqual(tools(base, recorder, True)["result"], tools(base, recorder, False)["result"])
            finally:
                server.shutdown()
                server.server_close()
                thread.join()
                recorder.close()
            roots = [s for s in recorder.spans if "parentSpanId" not in s]
            self.assertEqual(len(roots), 5)
            self.assertTrue(any(span["status"]["code"] == 2 for span in roots))

    def test_replay_rejects_inconsistent_fixture_and_preserves_output(self):
        with tempfile.TemporaryDirectory() as directory:
            store = FixtureStore(Path(directory) / "fixture.sqlite")
            try:
                store.put("x", 200, b"same")
                store.put("x", 200, b"same")
                self.assertEqual(store.get("x"), (200, b"same"))
                with self.assertRaises(ValueError):
                    store.put("x", 200, b"different")
            finally:
                store.close()

    def test_goodput_requires_quality_and_counts_failed_requests(self):
        good = {"ok": True, "quality_pass": True, "first_content_ms": 4, "total_ms": 8}
        bad = {**good, "quality_pass": False}
        failed = {**good, "ok": False, "quality_pass": False}
        report = summarize([good, bad, failed], 2, {"client_slo_ms": {"first_content": 10, "total": 20}})
        self.assertEqual(report["content_goodput_rps"], .5)
        self.assertEqual(report["failures"], 1)
        self.assertIsNone(report["token_goodput_rps"])

    def test_otlp_fanout_keeps_identical_trace_ids(self):
        captured = []
        class Collector(BaseHTTPRequestHandler):
            def do_POST(self):
                captured.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"{}")
            def log_message(self, format, *args):
                pass
        server = ThreadingHTTPServer(("127.0.0.1", 0), Collector)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as directory:
                url = f"http://127.0.0.1:{server.server_port}"
                recorder = Recorder(Path(directory) / "spans.jsonl", endpoints=[url + "/a", url + "/b"])
                with recorder.span("chat fixture"):
                    with recorder.span("tool"):
                        hashlib.sha256(b"fixture").hexdigest()
                report = recorder.close()
                self.assertEqual(report["export_errors"], 0)
                self.assertEqual(len(captured), 2)
                self.assertEqual(captured[0], captured[1])
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
