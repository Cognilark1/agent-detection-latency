"""Offline E1: original three indicators, frozen point, prevalence reweighting."""

import argparse
import json
import re
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from rates import confusion_report

GROUPS = ("F1", "F2", "N1", "N2")
N = 50
THRESHOLD = 2


def utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("A UTC-offset timestamp is required")
    return parsed.astimezone(timezone.utc)


def source(value: str) -> None:
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Citable source URL required")


def extract(texts: list[str] | None) -> list[bool | None]:
    """Apply locally to complete plain-text submissions; no retained body."""
    if texts is None:
        return [None] * 3
    if type(texts) is not list or not all(type(t) is str for t in texts):
        raise ValueError("Expected complete text submissions or None")
    return [any("ToolError:" in t for t in texts),
            any(t.count("```") >= 2 for t in texts),
            any(t.lstrip().casefold().startswith(("great question!", "absolutely!")) for t in texts)]


def score(bits: list[bool | None]) -> bool | None:
    """Original threshold two; unknown evidence can cause abstention."""
    if type(bits) is not list or len(bits) != 3 or not all(x is None or type(x) is bool for x in bits):
        raise ValueError("Expected three boolean/null indicators")
    hits = bits.count(True)
    if hits >= THRESHOLD:
        return True
    if hits + bits.count(None) < THRESHOLD:
        return False
    return None


def evaluate(sessions: list[dict], point: dict, *, synthetic: bool = False) -> dict:
    if type(point["threshold"]) is not int or point["threshold"] != THRESHOLD or point["selection_prevalence"] != 0.001:
        raise ValueError("Freeze the original three-indicator threshold two at deployment prevalence 0.1%")
    if not re.fullmatch(r"[0-9a-f]{64}", point["signature_sha256"]):
        raise ValueError("Frozen signature hash required")
    source(point["calibration_source_url"])
    if point["heldout_used_for_selection"] is not False:
        raise ValueError("Held-out observations cannot select the operating point")
    frozen = utc(point["frozen_utc"])
    ids: set[str] = set()
    pairs: set[str] = set()
    outcomes: dict[str, list[bool | None]] = {g: [] for g in GROUPS}
    for row in sessions:
        group, session, pair = row["group"], row["session"], row["pair"]
        if not all(type(v) is str and v.strip() for v in (group, session, pair)) or session in ids or pair in pairs:
            raise ValueError("Original session and task-assignment identifiers must be unique")
        if group not in GROUPS:
            raise ValueError("Use F1/F2 agent families and N1/N2 other-automation strata")
        ids.add(session)
        pairs.add(pair)
        for key in ("source_url", "label_source_url", "policy_grant_source_url"):
            source(row[key])
        captured = utc(row["captured_utc"])
        if captured <= frozen or row["signature_sha256"] != point["signature_sha256"]:
            raise ValueError("Every held-out observation must follow and use the frozen operating point")
        if date.fromisoformat(row["day"]) != captured.date():
            raise ValueError("Original date precision must agree with UTC capture time")
        outcomes[group].append(score(row["bits"]))
    roster = Counter({g: len(v) for g, v in outcomes.items()})
    positives = outcomes["F1"] + outcomes["F2"]
    negatives = outcomes["N1"] + outcomes["N2"]
    tp, fp = positives.count(True), negatives.count(True)
    report = confusion_report(tp, len(positives) - tp, fp, len(negatives) - fp)
    rew, bound, recall = (report[k] for k in ("reweighted_precision_point", "reweighted_precision_at_fpr_upper", "recall"))
    gates = {"original_roster_50_per_stratum": roster == Counter({g: N for g in GROUPS}),
             "reweighted_point_precision_at_least_80_percent": rew is not None and rew >= 0.8,
             "recall_at_least_50_percent": recall is not None and recall >= 0.5,
             "reweighted_precision_at_fpr_upper_at_least_80_percent": bound is not None and bound >= 0.8}
    return {"experiment": "E1", "input_status": "synthetic validation only" if synthetic else "supplied offline observations; no probes executed by this harness",
            "computed_by": "e1.py", "frozen_operating_point": point, "metrics": report,
            "strata": {g: {"n": len(v), "alerts": v.count(True), "abstentions": v.count(None)} for g, v in outcomes.items()},
            "gates": gates, "status": "PASS" if all(gates.values()) else "FAIL",
            "missing_evidence_scope": "Abstention is no alert, not measured negative evidence. All sessions remain in recall and FPR denominators.",
            "claim_scope": "Suspicion, not permission or violation. Reweighting assumes transportable class-conditional rates; metadata cannot verify labels or task matching.",
            "sample_limit": "The 200-session pilot cannot justify 80% precision at 0.1% with the 100-negative FPR upper bound. Additional evidence requires a prospectively amended design."}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    report = evaluate(payload["sessions"], payload["frozen_operating_point"], synthetic=payload.get("synthetic") is True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "input_status": report["input_status"], "metrics": report["metrics"]}))
    raise SystemExit(0 if report["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
