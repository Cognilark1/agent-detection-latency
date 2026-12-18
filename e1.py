"""Offline E1 evaluation of supplied observations at a frozen operating point."""

import argparse
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from rates import confusion_report, count


def utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("A UTC-offset timestamp is required")
    return parsed


def source(value: str) -> None:
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Citable source URL required")


def evaluate(sessions: list[dict], point: dict, *, synthetic: bool = False) -> dict:
    threshold = point["threshold"]
    count(threshold)
    if threshold > 5 or point["selection_prevalence"] != 0.001:
        raise ValueError("The five-rule operating point must be selected at deployment prevalence 0.1%")
    if not re.fullmatch(r"[0-9a-f]{64}", point["signature_sha256"]):
        raise ValueError("Frozen signature hash required")
    source(point["calibration_source_url"])
    if point["heldout_used_for_selection"] is not False:
        raise ValueError("Held-out observations cannot select the operating point")
    frozen = utc(point["frozen_utc"])
    ids = set()
    pairs: dict[str, Counter] = {}
    tp = fn = fp = tn = 0
    for row in sessions:
        if not row["session_id"] or row["session_id"] in ids:
            raise ValueError("Session identifiers must be unique")
        ids.add(row["session_id"])
        if row["label"] not in ("agent", "other_automation"):
            raise ValueError("E1 compares independently labelled agents and other automation")
        for key in ("source_url", "label_source_url", "policy_grant_source_url"):
            source(row[key])
        if utc(row["captured_utc"]) <= frozen or row["signature_sha256"] != point["signature_sha256"]:
            raise ValueError("Every held-out observation must follow and use the frozen operating point")
        count(row["score"])
        if row["score"] > 5 or not row["pair_id"]:
            raise ValueError("A five-rule score and matched scaffold identifier are required")
        pairs.setdefault(row["pair_id"], Counter())[row["label"]] += 1
        alert = row["score"] >= threshold
        if row["label"] == "agent":
            tp += int(alert)
            fn += int(not alert)
        else:
            fp += int(alert)
            tn += int(not alert)
    report = confusion_report(tp, fn, fp, tn)
    rew, bound, recall = (report[k] for k in ("reweighted_precision_point", "reweighted_precision_at_fpr_upper", "recall"))
    gates = {"labelled_pilot_is_100_plus_100": tp + fn == 100 and fp + tn == 100,
             "scaffolds_matched": len(pairs) == 100 and all(p == Counter(agent=1, other_automation=1) for p in pairs.values()),
             "reweighted_point_precision_at_least_80_percent": rew is not None and rew >= 0.8,
             "recall_at_least_50_percent": recall is not None and recall >= 0.5,
             "reweighted_precision_at_fpr_upper_at_least_80_percent": bound is not None and bound >= 0.8}
    return {"experiment": "E1", "input_status": "synthetic validation only" if synthetic else "supplied offline observations; no probes executed by this harness",
            "computed_by": "e1.py", "frozen_operating_point": point, "metrics": report, "gates": gates,
            "status": "PASS" if all(gates.values()) else "FAIL",
            "claim_scope": "Suspicion, not permission or violation. Reweighting assumes transportable class-conditional rates.",
            "sample_limit": "The 200-session labelled pilot cannot justify 80% precision at 0.1% with the 100-negative FPR upper bound. Additional evidence requires a prospectively amended design."}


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
