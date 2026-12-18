"""Pin four primary source families; they do not replicate local measurements."""

import hashlib
import json
import urllib.error
import urllib.request

from experiments.runtime.benchmark import DIRECTORY

SOURCES = [
    ("WHATWG", "whatwg/html", "da2035843288f2058aadf19d7b9bba80e7bc2502", "source",
     ["Interpreting an event stream", "data buffer", "end of the file"]),
    ("CPython", "python/cpython", "0cc81280367df838c4b199f8f0378837165071c2", "Lib/http/client.py",
     ["class IncompleteRead", "def readline", "def _safe_read"]),
    ("CPython", "python/cpython", "0cc81280367df838c4b199f8f0378837165071c2", "Doc/library/queue.rst",
     ["less than or equal to zero", "task_done", "join()"]),
    ("OpenTelemetry", "open-telemetry/opentelemetry-proto", "0373fe874d44dc914aff4d7e9bc1e064d4a10a50", "docs/specification.md",
     ["JSON Protobuf Encoding", "partial_success", "rejected_spans"]),
    ("OpenTelemetry", "open-telemetry/opentelemetry-proto", "0373fe874d44dc914aff4d7e9bc1e064d4a10a50", "opentelemetry/proto/common/v1/common.proto",
     ["message AnyValue", "int64 int_value", "double double_value"]),
    ("llama.cpp", "ggml-org/llama.cpp", "3740a6b6097193dd048f37b678ca900887a868f7", "tools/server/README.md",
     ["stream", "OpenAI", "cache_prompt"]),
    ("llama.cpp", "ggml-org/llama.cpp", "3740a6b6097193dd048f37b678ca900887a868f7", "tools/server/server-stream.cpp",
     ["EventSource", "text/event-stream", "finalizes"]),
]


def main() -> None:
    folder = DIRECTORY / "audit"
    folder.mkdir(exist_ok=True)
    records = []
    for family, repository, commit, path, needles in SOURCES:
        url = f"https://raw.githubusercontent.com/{repository}/{commit}/{path}"
        record: dict = {"family": family, "repository": repository, "commit": commit, "path": path, "url": url}
        try:
            for attempt in range(2):
                try:
                    with urllib.request.urlopen(url, timeout=30) as response:
                        raw = response.read()
                    break
                except (OSError, urllib.error.URLError):
                    if attempt:
                        raise
            text = raw.decode("utf-8")
            excerpts = []
            for needle in needles:
                offset = text.find(needle)
                excerpts.append({"needle": needle, "found": offset >= 0, "character_offset": offset,
                                 "text": text[max(0, offset - 300):offset + 1800] if offset >= 0 else ""})
            record.update({"status": "FETCHED", "bytes": len(raw), "full_source_sha256": hashlib.sha256(raw).hexdigest(), "excerpts": excerpts})
        except (OSError, ValueError) as error:
            record.update({"status": "UNVERIFIED", "reason": type(error).__name__})
        records.append(record)
        print(family, path, record["status"])
    result = {"sources": records, "fetched_source_families": sorted({r["family"] for r in records if r["status"] == "FETCHED"}),
              "scope": "Four primary technical source families support protocol/implementation assumptions. Local empirical numbers remain one measurement family; neither four documents nor four code checks are independent experimental replications. The llama.cpp source pin is not proof of the archived executable's build revision."}
    (folder / "sources.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"families": result["fetched_source_families"], "scope": result["scope"]}))


if __name__ == "__main__":
    main()
