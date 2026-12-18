"""Protocol consistency only; no retrospective analysis or experiment is run."""

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path


def b1_checks(protocol: str, writeup: str, results: dict, rows: list[dict]) -> dict[str, bool]:
    pn = re.search(r"(?m)^B1_N:\s*(\d+)\s*$", protocol)
    wn = re.search(r"\| B1 / ProWiki \| (\d+) \(single-source\)", writeup)
    signatures = results.get("signatures", {})
    reported = signatures.get("negative_sets", {}).get("B1", {}).get("n")
    provenance = signatures.get("b1_provenance", {})
    bodies = sorted({r["source_url"] for r in rows})
    identity = sorted({r["label_source_url"] for r in rows})
    ledger = next((r for r in results.get("source_strength", []) if r["claim"] == "fp_corpus_B1"), {})
    return {
        "b1_count_agrees_across_protocol_writeup_results_and_corpus": bool(pn and wn and rows)
        and int(pn[1]) == int(wn[1]) == reported == len(rows),
        "b1_shared_author_and_nonindependence_in_all_three":
        "B1_INDEPENDENCE: shared_author_identity_with_A; not_independent_human_baseline" in protocol
        and "A/B1 share author and identity evidence." in protocol
        and "A/B1 share author and identity evidence." in writeup
        and bool(re.search(r"\| B1 / ProWiki .*not independent", writeup))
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
        gates = b1_checks(protocol, writeup, results, rows)
        gates["controlling_files_preserved"] = all(hashlib.sha256((root / name).read_bytes()).hexdigest() == expected
                                                  for name, expected in evidence["sha256"].items())
        gates["eight_protocol_sections"] = len(re.findall(r"(?m)^## [1-8]\. ", protocol)) == 8
        gates["experiments_explicitly_unconducted"] = "E1_STATUS: not_conducted" in protocol and "E2_STATUS: not_conducted" in protocol
        gates["deployment_reweight_and_uncertainty_guard_explicit"] = "test prevalence is 50%" in protocol and "0.1% figure is an analytical reweight" in protocol and "full E1 gate requires this conservative reweighted figure" in protocol
        gates["not_detector_before_e1_passes"] = "Not a detector before E1 passes." in protocol
        return {"status": "PASS" if all(gates.values()) else "FAIL", "computed_by": "protocol_gate.py", "gates": gates,
                "failed_gates": [name for name, passed in gates.items() if not passed], "b1_n": len(rows),
                "scope": "Protocol consistency and preservation only; not E1/E2 validation"}
    except (OSError, KeyError, TypeError, ValueError) as error:
        return {"status": "FAIL", "computed_by": "protocol_gate.py", "failed_gates": ["required_protocol_evidence"],
                "error": str(error), "scope": "Missing evidence cannot pass the gate"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = evaluate(args.root)
    text = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    print(text, end="")
    raise SystemExit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
