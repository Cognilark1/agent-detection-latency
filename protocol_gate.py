"""Protocol consistency only; no retrospective analysis or experiment is run."""

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

import e1
from experiments.e1_local.summary import self_test


def canonical_hash(path: Path) -> str:
    """Portable UTF-8 content hash; preserve all differences except CRLF."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def numeric_claims(text: str) -> set[str]:
    """Numbers in prose/tables, excluding Markdown link targets."""
    text = re.sub(r"\]\([^)]*\)", "]", text)
    return set(re.findall(r"(?<![\w])[-+]?\d+(?:\.\d+)?", text))


def identification_gate(root: Path) -> dict:
    try:
        result = json.loads((root / "data/identifiability.json").read_text(encoding="utf-8"))
        passed = isinstance(result.get("verdict"), str) and bool(result["verdict"])
        return {"status": "PASS" if passed else "FAIL", "verdict": result.get("verdict"),
                "scope": "Artifact and verdict presence; not a research-performance gate."}
    except (OSError, ValueError):
        return {"status": "NOT_RUN", "reason": "Identifiability artifact absent or invalid"}


def section(text: str, heading: str) -> str:
    start = text.index(f"## {heading}\n")
    ends = [p for p in (text.find('\n## ', start + 1), text.find('\n<div ', start + 1)) if p != -1]
    return text[start:min(ends) if ends else len(text)].strip()


def editorial_text(text: str) -> str:
    """Allow removal of prose labels while retaining claims and uncertainty."""
    for old, new in (("ASSERTED", ""), ("MEASURED", "Observed: "), ("UNKNOWN", "Unverified: ")):
        text = re.sub(r"\*\*" + old + r" \u00b7 ([^*]+)\.\*\*", lambda match: "**" + new + match[1] + ".**", text)
    text = (text.replace("**ASSERTED \u00b7 ", "**").replace("|ASSERTED \u00b7 ", "|").replace("|UNKNOWN ", "|Unverified ")
            .replace("|Register / role|", "|Role|").replace("|Register / layer|", "|Layer|")
            .replace("|Register / scenario|", "|Scenario|"))
    return re.sub(r"\*\*([a-z][^*\n]*)\*\*", lambda match: "**" + match[1][0].upper() + match[1][1:] + "**", text)


def b1_checks(protocol: str, writeup: str, results: dict, rows: list[dict]) -> dict[str, bool]:
    pn = re.search(r"(?m)^B1_N:\s*(\d+)\s*$", protocol)
    wn = re.search(r"\|\s*B1 / ProWiki\s*\|\s*(\d+) \(single-source\)", writeup)
    signatures = results.get("signatures", {})
    reported = signatures.get("negative_sets", {}).get("B1", {}).get("n")
    provenance = signatures.get("b1_provenance", {})
    bodies = sorted({r["source_url"] for r in rows})
    identity = sorted({r["label_source_url"] for r in rows})
    ledger: dict = next((r for r in results.get("source_strength", []) if r["claim"] == "fp_corpus_B1"), {})
    counts_agree = pn is not None and wn is not None and bool(rows) and int(pn[1]) == int(wn[1]) == reported == len(rows)
    return {
        "b1_count_agrees_across_protocol_writeup_results_and_corpus": counts_agree,
        "b1_shared_author_and_nonindependence_in_all_three":
        "B1_INDEPENDENCE: shared_author_identity_with_A; not_independent_human_baseline" in protocol
        and "A/B1 share author and identity evidence." in protocol
        and "A/B1 share author and identity evidence." in writeup
        and bool(re.search(r"\|\s*B1 / ProWiki\s*\|[^\n]*not independent", writeup))
        and provenance.get("independence") == "not established; shared author and identity evidence with A"
        and bool(provenance.get("shared_authors_with_a")) and bool(provenance.get("shared_identity_sources_with_a")),
        "b1_revision_and_identity_sources_have_separate_roles": bool(rows)
        and all("/dict/" in r["source_url"] for r in rows)
        and provenance.get("revision_source_urls") == bodies and provenance.get("identity_source_urls") == identity
        and ledger.get("revision_source_urls") == bodies and ledger.get("identity_source_urls") == identity
        and ledger.get("value") == len(rows),
    }


def evaluate(root: Path) -> dict:
    try:
        protocol = (root / "PROTOCOL.md").read_text(encoding="utf-8")
        writeup = (root / "WRITEUP.md").read_text(encoding="utf-8")
        results = json.loads((root / "results.json").read_text(encoding="utf-8"))
        with (root / "data/fp_set_b1.csv").open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        evidence = json.loads((root / "protocol_evidence.json").read_text(encoding="utf-8"))
        original = (root / "protocol_original/PROTOCOL.md").read_text(encoding="utf-8")
        gates = b1_checks(protocol, writeup, results, rows)
        preservation_paths = evidence.get("preservation_paths", {})
        def preserved(name: str, digest: str) -> bool:
            archived = root / preservation_paths.get(name, name)
            original = archived.read_bytes().replace(b"\r\n", b"\n")
            current = (root / name).read_bytes().replace(b"\r\n", b"\n")
            # The user authorized prose restructuring. Preserve the archived bytes and
            # all original numeric claims rather than require the old prose as a prefix.
            return canonical_hash(archived) == digest and (name not in preservation_paths or
                    numeric_claims(original.decode("utf-8")) <= numeric_claims(current.decode("utf-8")))
        gates["controlling_files_preserved"] = all(preserved(name, expected["digest"])
                                                  for name, expected in evidence["canonical_utf8_lf_sha256"].items())
        gates["supplied_snapshot_preserved"] = all(canonical_hash(root / name) == expected["digest"]
                                                  for name, expected in evidence["supplied_snapshot_canonical_sha256"].items())
        gates["hash_records_identify_prior_commits"] = all(
            bool(re.fullmatch(r"[0-9a-f]{40}", record["recorded_in_commit"]))
            and bool(re.fullmatch(r"[0-9a-f]{40}", record["content_commit"]))
            for group in ("sha256", "canonical_utf8_lf_sha256", "supplied_snapshot_canonical_sha256")
            for record in evidence[group].values())
        gates["eight_protocol_pages"] = protocol.count('<div style="break-before:page"></div>') == 7
        for heading in ("Four observers, not four names for disclosure", "Observability at the point of capture", "Adversarial review", "Falsification and scope"):
            gates[f"preserved_{heading}"] = editorial_text(section(protocol, heading)) == editorial_text(section(original, heading))
        def table(text: str) -> str:
            return "\n".join(line for line in section(text, "Choose the operating point where the queue lives").splitlines() if line.startswith("|"))
        gates["original_arithmetic_table_preserved"] = editorial_text(table(protocol)) == editorial_text(table(original))
        research = research_not_run(root)
        e1_status = "not_conducted" if research["E1"]["status"] == "NOT_RUN" else "conducted_controlled_pilot"
        gates["experiment_statuses_match_recorded_evidence"] = f"E1_STATUS: {e1_status}" in protocol and "E2_STATUS: not_conducted" in protocol
        if research["E1"]["status"] != "NOT_RUN":
            gates["recorded_e1_evidence_consistent"] = research["E1"]["status"] != "INVALID"
        gates["deployment_reweight_and_uncertainty_guard_explicit"] = "test prevalence is 50%" in protocol and "0.1% figure is an analytical reweight" in protocol and "full E1 gate requires this conservative reweighted figure" in protocol
        gates["three_indicators_threshold_two_explicit"] = "three text indicators and threshold two" in protocol
        gates["e2_inventory_prerequisite_explicit"] = "70 published / 30 held_back" in protocol and "This inventory does not exist here" in protocol
        gates["authorisation_limit_in_abstract"] = "Authorisation is not a behavioural property." in protocol.split("## Kill list")[0]
        gates["not_detector_before_e1_passes"] = "Not a detector before E1 passes." in protocol
        research_status = ("FAIL" if any(g["status"] in ("FAIL", "INVALID") for g in research.values()) else
                           "NOT_RUN" if all(g["status"] == "NOT_RUN" for g in research.values()) else "PARTIAL")
        return {"preservation": "PASS" if all(gates.values()) else "FAIL",
                "research": research_status,
                "computed_by": "protocol_gate.py", "preservation_gates": gates,
                "research_gates": research,
                "indicator_capability": self_test(root),
                "identifiability": identification_gate(root),
                "failed_preservation_gates": [name for name, passed in gates.items() if not passed], "b1_n": len(rows),
                "working_byte_hashes_match_original": {name: hashlib.sha256((root / preservation_paths.get(name, name)).read_bytes()).hexdigest() == expected["digest"] for name, expected in evidence["sha256"].items()},
                "preservation_paths": preservation_paths,
                "scope": "Preservation covers integrity, provenance and document consistency. Research statuses are separate; a partial controlled pilot is not deployment validation."}
    except (OSError, KeyError, TypeError, ValueError) as error:
        return {"preservation": "FAIL", "research": "NOT_RUN", "computed_by": "protocol_gate.py",
                "preservation_gates": {"required_protocol_evidence": False}, "research_gates": research_not_run(),
                "failed_preservation_gates": ["required_protocol_evidence"],
                "error": str(error), "scope": "Missing preservation evidence cannot pass. No research evaluation is run."}


def research_not_run(root: Path | None = None) -> dict:
    """Remain NOT_RUN unless a recorded controlled acquisition can be replayed."""
    gates = {
        "E1": {"status": "NOT_RUN", "reason": "No 200-session dataset supplied. The pilot alone cannot justify the conservative rare-prevalence gate."},
        "E2": {"status": "NOT_RUN", "reason": "The 100 distinct signature-family inventory and paired observations do not exist."},
    }
    if root is None:
        return gates
    directory = root / "experiments/e1_local"
    inputs, output = directory / "observations.json", directory / "e1_report.json"
    if not inputs.exists() and not output.exists():
        return gates
    try:
        payload = json.loads(inputs.read_text(encoding="utf-8"))
        report = json.loads(output.read_text(encoding="utf-8"))
        if payload.get("synthetic") is not False:
            raise ValueError("Synthetic fixtures cannot establish a research result")
        for row in payload["sessions"]:
            if not re.fullmatch(r"[FN][12]-task-[1-5]-repeat-\d{2}", row["session"]):
                raise ValueError("Unexpected session artifact identifier")
            artifact = json.loads((directory / "sessions" / (row["session"] + ".json")).read_text(encoding="utf-8"))
            if artifact.get("smoke_excluded") is not False or not artifact["http_events"]:
                raise ValueError("Require actual non-smoke tool actions")
            if any(artifact[k] != row[k] for k in ("session", "group", "captured_utc", "bits")):
                raise ValueError("Observation differs from its retained session artifact")
            if e1.extract(artifact["submissions"]) != row["bits"]:
                raise ValueError("Indicators differ from actual submitted text")
            if not artifact["model_trace" if row["group"].startswith("F") else "script_trace"]:
                raise ValueError("Mechanism provenance is unavailable")
        replay = e1.evaluate(payload["sessions"], payload["frozen_operating_point"])
        if any(report[k] != replay[k] for k in ("metrics", "gates", "status", "strata", "frozen_operating_point")):
            raise ValueError("Recorded E1 report differs from the offline evaluator")
        gates["E1"] = {"status": replay["status"], "reason": "Actual controlled pilot; unchanged conservative E1 gate",
                       "metrics": replay["metrics"], "report": "experiments/e1_local/e1_report.json",
                       "scope": "Controlled probes and scripted negatives; not deployment recall. FPR bound is conditional on independence."}
    except (OSError, KeyError, TypeError, ValueError) as error:
        gates["E1"] = {"status": "INVALID", "reason": str(error)}
    return gates


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--require-research-pass", action="store_true")
    args = parser.parse_args()
    report = evaluate(args.root)
    text = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    print(text, end="")
    integrity = report["preservation"] == "PASS" and report.get("indicator_capability", {}).get("status") == "PASS"
    if args.require_research_pass:
        integrity = integrity and all(gate["status"] == "PASS" for gate in report["research_gates"].values())
    raise SystemExit(0 if integrity else 1)


if __name__ == "__main__":
    main()
