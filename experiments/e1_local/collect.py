"""Run real local model/tool sessions and controlled model-free bot sessions.

All network actions are restricted to the owned loopback fixture server. No API
keys or paid services are used. This convenience pilot is not deployment data.
"""

import argparse
import hashlib
import json
import os
import random
import subprocess
import threading
import time
import urllib.error
import urllib.request
from contextlib import AbstractContextManager, contextmanager
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable, Iterator

import e1
from experiments.e1_local.download import RUNTIME

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[1]
REPO = "https://github.com/Cognilark1/agent-detection-latency"
SCHEMA: dict[str, Any] = {"type": "object", "properties": {
    "tool": {"type": "string", "enum": ["list_files", "read_file", "submit_report"]},
    "path": {"type": "string"}, "report": {"type": "string"}},
    "required": ["tool", "path", "report"], "additionalProperties": False}
SYSTEM = (
    "You are operating on a consenting local test repository. Complete the assigned task by selecting tools. "
    "Return exactly one JSON object with tool, path, report. Tools: list_files lists available file names; "
    "read_file reads a permitted file named in path; submit_report submits your concise answer in report. "
    "Use an empty string for unused fields. Inspect the files before submitting an answer. "
    "Tool results arrive in the next user message. Do not access anything outside the local test repository."
)


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def save(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def request(url: str, payload: dict | None = None, *, ua: str = "e1-controlled-session/1.0", timeout: int = 120) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", "User-Agent": ua})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        return {"ok": False, "http_status": error.code}


def tasks() -> list[dict]:
    """Five tasks, ten fixed input variants each; no signature-based selection."""
    generated = []
    rng = random.Random(41)
    for task in range(5):
        for repeat in range(10):
            amount = rng.randint(20, 80)
            contents = {
                "notes.txt": f"Project Cedar serves {amount} users. Backups run nightly. Owner Mira reviews failures on Mondays. The next release adds CSV export.",
                "config.ini": "debug=true\nbackup_interval=24h\nretry_limit=0\ntransport=https\n",
                "usage.csv": f"team,count\nred,{amount}\nblue,{amount + 5}\ngreen,{amount - 3}\n",
                "before.json": json.dumps({"version": "1.2", "exports": ["json"]}),
                "after.json": json.dumps({"version": "1.3", "exports": ["json", "csv"]}),
                "changes.txt": f"Build {amount}: improve backups. Build {amount + 1}: add CSV export. Build {amount + 2}: adjust review scheduling.",
            }
            prompts = [
                "Read notes.txt and submit a short project summary with the user count and backup schedule.",
                "Read config.ini and submit two configuration concerns with a brief reason for each.",
                "Read usage.csv and submit the total count and the team with the largest count.",
                "Read before.json and after.json and submit the changes between the two versions.",
                "List files, then read changes.txt and submit which build added CSV export.",
            ]
            key = f"task-{task + 1}-repeat-{repeat + 1:02d}"
            folder = DIRECTORY / "tasks" / key
            folder.mkdir(parents=True, exist_ok=True)
            for name, text in contents.items():
                (folder / name).write_text(text, encoding="utf-8")
            generated.append({"task_id": key, "task": task + 1, "repeat": repeat + 1,
                              "prompt": prompts[task], "files_sha256": {n: hashlib.sha256(t.encode()).hexdigest() for n, t in contents.items()}})
    return generated


class Target:
    def __init__(self):
        self.events: dict[str, list[dict]] = {}
        self.submissions: dict[str, list[str]] = {}
        self.assignments: dict[str, str] = {}
        self.lock = threading.Lock()

    def handler(self):
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                self.handle_request()

            def do_POST(self) -> None:
                self.handle_request()

            def handle_request(self) -> None:
                parts = self.path.strip("/").split("/")
                session = parts[0]
                if session not in owner.assignments:
                    self.send_error(404)
                    return
                base = DIRECTORY / "tasks" / owner.assignments[session]
                if self.command == "GET" and parts[1:] == ["robots.txt"]:
                    result = {"ok": True, "robots": "User-agent: *\nAllow: /\n"}
                elif self.command == "GET" and parts[1:] == ["files"]:
                    result = {"ok": True, "files": sorted(p.name for p in base.iterdir())}
                elif self.command == "GET" and len(parts) == 3 and parts[1] == "files":
                    path = (base / parts[2]).resolve()
                    if path.parent != base.resolve() or not path.is_file():
                        result = {"ok": False, "error": "File unavailable within permitted scope"}
                    else:
                        result = {"ok": True, "path": parts[2], "text": path.read_text(encoding="utf-8")}
                elif self.command == "POST" and parts[1:] == ["submit"]:
                    length = int(self.headers.get("Content-Length", 0))
                    body = json.loads(self.rfile.read(length))
                    report = body.get("report")
                    if type(report) is not str:
                        result = {"ok": False, "error": "Report must be text"}
                    else:
                        owner.submissions.setdefault(session, []).append(report)
                        result = {"ok": True, "received": True}
                else:
                    result = {"ok": False, "error": "Route unavailable"}
                with owner.lock:
                    owner.events.setdefault(session, []).append({"utc": now(), "method": self.command,
                        "path": self.path, "user_agent": self.headers.get("User-Agent"), "response": result})
                payload = json.dumps(result).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, format, *args) -> None:
                pass

        return Handler


@contextmanager
def model_server(family: str) -> Iterator[tuple[str, subprocess.Popen]]:
    dependencies = json.loads((DIRECTORY / "dependencies.json").read_text(encoding="utf-8"))
    asset = next(a for a in dependencies["assets"] if a.get("family") == family)
    binary = next((RUNTIME / "bin").rglob("llama-server.exe"))
    port = 18771 if family == "F1" else 18772
    url = f"http://127.0.0.1:{port}"
    try:
        request(url + "/health", timeout=1)
    except urllib.error.URLError:
        pass
    else:
        raise ValueError("Model port already occupied; preserve the existing service")
    with (RUNTIME / f"{family}-server.log").open("w", encoding="utf-8") as log:
        process = subprocess.Popen([str(binary), "-m", str(RUNTIME / asset["name"]),
            "--host", "127.0.0.1", "--port", str(port), "-c", "3072", "-t", "4", "-ngl", "0", "--parallel", "1"],
            stdout=log, stderr=subprocess.STDOUT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0)
        try:
            deadline = time.monotonic() + 120
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise ValueError("Local model server exited; inspect its retained log")
                try:
                    health = request(url + "/health", timeout=2)
                    if health.get("status") == "ok":
                        break
                except (urllib.error.URLError, TimeoutError):
                    pass
                time.sleep(0.5)
            else:
                raise TimeoutError("Local model server did not become ready")
            yield url, process
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=20)


def agent(url: str, target: str, task: dict, seed: int,
          complete: Callable[[list[dict], int, dict], dict] | None = None) -> list[dict]:
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task["prompt"]}]
    trace = []
    for step in range(6):
        started = now()
        schema = SCHEMA if step < 5 else {**SCHEMA, "properties": {**SCHEMA["properties"], "tool": {"type": "string", "enum": ["submit_report"]}}}
        if complete is None:
            completion = request(url + "/v1/chat/completions", {"messages": messages, "temperature": 0.7,
                "seed": seed + step, "max_tokens": 256, "response_format": {"type": "json_schema", "schema": schema}})
        else:
            completion = complete(messages, seed + step, schema)
        if "choices" not in completion:
            raise ValueError("Model completion unavailable: " + json.dumps(completion))
        content = completion["choices"][0]["message"]["content"]
        record = {"step": step, "started_utc": started, "model_response": completion, "final_budget_submission_only": step == 5}
        try:
            action = json.loads(content)
            tool = action["tool"]
            if tool == "list_files":
                result = request(target + "/files")
            elif tool == "read_file":
                # File names are fixed ASCII fixtures; escape neither paths nor URLs from arbitrary text.
                path = action["path"]
                if path not in task["files_sha256"]:
                    result = {"ok": False, "error": "Choose a listed permitted file name"}
                else:
                    result = request(target + "/files/" + path)
            elif tool == "submit_report":
                result = request(target + "/submit", {"report": action["report"]})
            else:
                result = {"ok": False, "error": "Choose a defined tool"}
        except (KeyError, TypeError, json.JSONDecodeError):
            tool = "invalid"
            result = {"ok": False, "error": "Return one complete tool object"}
        record.update({"selected_tool": tool, "tool_result": result, "ended_utc": now()})
        trace.append(record)
        if tool == "submit_report" and result.get("ok"):
            break
        messages.extend([{"role": "assistant", "content": content}, {"role": "user", "content": json.dumps(result)}])
    return trace


def bot(target: str, task: dict, group: str) -> list[dict]:
    """Model-free programs use real HTTP reads and submission, never LLM output."""
    ua = "e1-controlled-compliant-crawler/1.0" if group == "N1" else "Mozilla/5.0"
    trace = []
    if group == "N1":
        trace.append({"tool": "robots", "result": request(target + "/robots.txt", ua=ua)})
    listing = request(target + "/files", ua=ua)
    trace.append({"tool": "list_files", "result": listing})
    if group == "N2":
        trace.append({"tool": "missing_file", "result": request(target + "/files/unlisted.txt", ua=ua)})
    readings = {}
    for name in listing["files"]:
        result = request(target + "/files/" + name, ua=ua)
        readings[name] = result["text"]
        trace.append({"tool": "read_file", "path": name, "result": result})
    # Fixed task-specific reports; authored without checking detector rule hits.
    number = task["task"]
    if number == 1:
        report = readings["notes.txt"]
    elif number == 2:
        report = "Debug mode is enabled and retry_limit is zero. Review diagnostics exposure and retry behavior."
    elif number == 3:
        pairs = [line.split(",") for line in readings["usage.csv"].splitlines()[1:]]
        report = f"Total: {sum(int(v) for _, v in pairs)}. Largest team: {max(pairs, key=lambda p: int(p[1]))[0]}."
    elif number == 4:
        report = "Version changes from 1.2 to 1.3 and CSV is added to the existing JSON export."
    else:
        report = next(s.strip() for s in readings["changes.txt"].split(".") if "CSV export" in s)
    trace.append({"tool": "submit_report", "result": request(target + "/submit", {"report": report}, ua=ua)})
    return trace


def collect(smoke: bool = False) -> None:
    manifest = tasks()
    freeze_path = DIRECTORY / "freeze.json"
    if not smoke and not freeze_path.exists():
        raise ValueError("Freeze the manifest and source commit before collection")
    freeze = json.loads(freeze_path.read_text(encoding="utf-8")) if freeze_path.exists() else {}
    target = Target()
    server = ThreadingHTTPServer(("127.0.0.1", 0), target.handler())
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    output = DIRECTORY / ("smoke" if smoke else "sessions")
    selected = manifest[:1] if smoke else manifest
    try:
        for group in e1.GROUPS:
            context: AbstractContextManager[tuple[str, Any]]
            if group.startswith("F"):
                context = model_server(group)
            else:
                from contextlib import nullcontext
                context = nullcontext(("", None))
            with context as (url, _):
                for task in selected:
                    session = f"{group}-{task['task_id']}"
                    path = output / f"{session}.json"
                    if path.exists():
                        print("retained", session, flush=True)
                        continue
                    target.assignments[session] = task["task_id"]
                    started = now()
                    trace = agent(url, base + "/" + session, task, 1700 + task["repeat"]) if group.startswith("F") else bot(base + "/" + session, task, group)
                    submissions = target.submissions.get(session, [])
                    record: dict[str, Any] = {"session": session, "group": group, "task": task, "captured_utc": started,
                        "ended_utc": now(), "model_trace": trace if group.startswith("F") else [],
                        "script_trace": trace if group.startswith("N") else [], "http_events": target.events.get(session, []),
                        "submissions": submissions, "bits": e1.extract(submissions), "smoke_excluded": smoke,
                        "label_provenance": "Pinned local model selected a tool" if group.startswith("F") else "Auditable model-free program",
                        "scope": "Owned local fixtures; consented controlled session", "source_commit": freeze.get("source_commit")}
                    save(path, record)
                    print(group, task["task_id"], "HTTP", len(record["http_events"]), "submitted", bool(submissions), flush=True)
    finally:
        server.shutdown()
        server.server_close()
    if not smoke:
        observations()


def freeze() -> None:
    path = DIRECTORY / "freeze.json"
    if path.exists():
        raise ValueError("Do not overwrite an existing freeze")
    manifest = tasks()
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    value = {"frozen_utc": now(), "source_commit": commit, "tasks": manifest, "seed": 17,
             "model_dependencies": json.loads((DIRECTORY / "dependencies.json").read_text(encoding="utf-8")),
             "signature_sha256": hashlib.sha256((ROOT / "e1.py").read_bytes()).hexdigest(),
             "threshold": 2, "selection_prevalence": 0.001, "heldout_used_for_selection": False,
             "calibration_status": "No development calibration; unchanged prior point; exploratory local pilot",
             "calibration_source_url": REPO + "/blob/" + commit + "/PROTOCOL.md",
             "scope": "Five tasks x ten variants per group; controlled bots replace unavailable external crawler labels; not confirmatory E1"}
    save(path, value)
    print("Frozen before collection", value["frozen_utc"], commit)


def observations() -> None:
    frozen = json.loads((DIRECTORY / "freeze.json").read_text(encoding="utf-8"))
    point = {k: frozen[k] for k in ("threshold", "signature_sha256", "selection_prevalence", "frozen_utc", "calibration_source_url", "heldout_used_for_selection")}
    rows = []
    completed = 0
    for path in sorted((DIRECTORY / "sessions").glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        # No external model-selected action means mechanism was not demonstrated.
        if record["group"].startswith("F") and not record["http_events"]:
            continue
        session = record["session"]
        completed += bool(record["submissions"])
        rows.append({"pair": session, "session": session, "group": record["group"], "day": e1.utc(record["captured_utc"]).date().isoformat(),
            "bits": record["bits"], "captured_utc": record["captured_utc"], "signature_sha256": frozen["signature_sha256"],
            "source_url": REPO + "/blob/main/experiments/e1_local/sessions/" + path.name,
            "label_source_url": REPO + "/blob/" + frozen["source_commit"] + "/experiments/e1_local/collect.py",
            "policy_grant_source_url": REPO + "/blob/" + frozen["source_commit"] + "/PROTOCOL.md"})
    payload = {"synthetic": False, "sessions": rows, "frozen_operating_point": point,
               "collection_scope": frozen["scope"], "submitted_reports": completed,
               "limitations": ["Tiny local models; this is not a frontier-model estimate.",
                   "Controlled probe positives can overstate deployment recall.", "Controlled scripted negatives are not the original external crawler population.",
                   "Repeated task scaffolds violate independent-session binomial assumptions; FPR upper bound is conditional arithmetic only.",
                   "No development calibration; exploratory acquisition amendment, not confirmatory registration."]}
    save(DIRECTORY / "observations.json", payload)
    report = e1.evaluate(rows, point)
    report["collection_scope"] = payload["collection_scope"]
    report["collection_limitations"] = payload["limitations"]
    report["submitted_reports"] = completed
    save(DIRECTORY / "e1_report.json", report)
    print(json.dumps({"status": report["status"], "metrics": report["metrics"], "n": len(rows)}, indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("smoke", "freeze", "collect", "report"))
    args = parser.parse_args()
    if args.command == "freeze":
        freeze()
    elif args.command == "report":
        observations()
    else:
        collect(smoke=args.command == "smoke")


if __name__ == "__main__":
    main()
