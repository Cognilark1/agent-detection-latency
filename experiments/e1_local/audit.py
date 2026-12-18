"""Audit retained controlled-session traces against the precollection freeze."""

import hashlib
import json
from collections import Counter
from pathlib import Path

import e1

DIRECTORY = Path(__file__).resolve().parent


def main() -> None:
    frozen = json.loads((DIRECTORY / "freeze.json").read_text(encoding="utf-8"))
    payload = json.loads((DIRECTORY / "observations.json").read_text(encoding="utf-8"))
    cells = json.loads((DIRECTORY / "notebook_cells.json").read_text(encoding="utf-8"))
    correction = json.loads((DIRECTORY / "adapter_fix.json").read_text(encoding="utf-8"))
    tasks = {task["task_id"]: task for task in frozen["tasks"]}
    files = sorted((DIRECTORY / "sessions").glob("*.json"))
    records = [json.loads(path.read_text(encoding="utf-8")) for path in files]
    rows = {row["session"]: row for row in payload["sessions"]}
    checks = {
        "all_200_attempts_retained_in_input": len(files) == len(rows) == 200
        and set(rows) == {record["session"] for record in records},
        "frozen_evaluator_unchanged": hashlib.sha256(
            (DIRECTORY.parents[1] / "e1.py").read_bytes().replace(b"\r\n", b"\n")
        ).hexdigest() == frozen["signature_sha256"],
        "other_frozen_upstream_cells_unchanged": all(
            hashlib.sha256(next(cell["code"] for cell in cells if cell["id"] == cid).encode()).hexdigest() == digest
            for cid, digest in frozen["upstream_notebook_code_sha256"].items() if cid != correction["cell"]),
        "adapter_change_is_only_documented_unsupported_argument_removal":
        correction["cell"] == "UWrO" and correction["retained_sessions_at_fix"] == 50
        and hashlib.sha256(correction["before_code"].encode()).hexdigest()
        == correction["before_sha256"] == frozen["upstream_notebook_code_sha256"]["UWrO"]
        and correction["after_code"] == correction["before_code"].replace(
            '    _inputs = {k: v.to(_model.device) for k, v in _inputs.items()}\n',
            '    _inputs = {k: v.to(_model.device) for k, v in _inputs.items()}\n    _inputs.pop("token_type_ids", None)\n')
        and next(cell["code"] for cell in cells if cell["id"] == "UWrO") == correction["after_code"]
        and hashlib.sha256(correction["after_code"].encode()).hexdigest() == correction["after_sha256"],
        "frozen_acquisition_cell_unchanged": hashlib.sha256(
            next(cell["code"] for cell in cells if cell["name"] == "e1_acquisition").encode()
        ).hexdigest() == frozen["planned_acquisition_cell_sha256"],
        "all_fixture_contents_match_freeze": all(
            hashlib.sha256((DIRECTORY / "tasks" / tid / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
            for tid, task in tasks.items() for name, digest in task["files_sha256"].items()),
    }
    checks["session_provenance_and_clock_order"] = all(
        record["source_commit"] == frozen["source_commit"] and record["smoke_excluded"] is False
        and record["task"] == tasks[record["task"]["task_id"]]
        and record["session"] == record["group"] + "-" + record["task"]["task_id"]
        and e1.utc(frozen["frozen_utc"]) < e1.utc(record["captured_utc"]) <= e1.utc(record["ended_utc"])
        and record["http_events"] and record["model_trace" if record["group"].startswith("F") else "script_trace"]
        and all(e1.utc(record["captured_utc"]) <= e1.utc(event["utc"]) <= e1.utc(record["ended_utc"])
                for event in record["http_events"])
        for record in records)
    prior = json.loads((DIRECTORY / "retained_before_resume.json").read_text(encoding="utf-8"))
    checks["all_preinterruption_sessions_unchanged"] = len(prior) == 47 and all(
        hashlib.sha256((DIRECTORY / "sessions" / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
        for name, digest in prior.items())
    checks["f2_acquisition_follows_compatibility_fix"] = all(
        e1.utc(record["captured_utc"]) > e1.utc(correction["recorded_utc"])
        for record in records if record["group"] == "F2")
    checks["actual_text_indicators_and_model_submissions"] = all(
        record["bits"] == e1.extract(record["submissions"])
        and (not record["group"].startswith("F") or record["submissions"] == [
            json.loads(turn["model_response"]["choices"][0]["message"]["content"])["report"]
            for turn in record["model_trace"] if turn["selected_tool"] == "submit_report" and turn["tool_result"].get("ok")])
        for record in records)
    groups = {group: {
        "n": sum(record["group"] == group for record in records),
        "submitted": sum(record["group"] == group and bool(record["submissions"]) for record in records),
        "http_actions": sum(len(record["http_events"]) for record in records if record["group"] == group),
        "indicator_hits": [sum(record["bits"][i] is True for record in records if record["group"] == group) for i in range(3)],
    } for group in e1.GROUPS}
    report = {
        "checks": checks, "status": "PASS" if all(checks.values()) else "FAIL", "groups": groups,
        "selected_tools": dict(Counter(turn["selected_tool"] for record in records for turn in record["model_trace"])),
        "budget_exhausted_without_submission": [record["session"] for record in records
                                                if record["group"].startswith("F") and not record["submissions"]],
        "start_utc": min(record["captured_utc"] for record in records),
        "end_utc": max(record["ended_utc"] for record in records),
        "session_sha256": {path.name: hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for path in files},
        "adapter_correction": "adapter_fix.json; unsupported token_type_ids removed after freeze and before F2 generation",
        "scope": "Trace and freeze integrity only. Does not validate independent labels, deployment recall, or binomial independence.",
    }
    (DIRECTORY / "session_audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("status", "checks", "groups", "selected_tools", "budget_exhausted_without_submission")}))
    raise SystemExit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
