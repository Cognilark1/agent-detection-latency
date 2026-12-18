"""Offline paired E2 decay with randomized published and held-back arms."""

import argparse
import json
import random
import re
from fractions import Fraction
from pathlib import Path

from e1 import source, utc


def assign(units: list[dict], seed: int) -> dict[str, str]:
    """The supplied inventory must contain 100 distinct signature families."""
    if type(seed) is not int or seed != 17:
        raise ValueError("Use the prospectively frozen seed 17")
    ids = [u["unit_id"] for u in units]
    families = [u["family_id"] for u in units]
    if len(ids) != 100 or len(set(ids)) != 100 or len(set(families)) != 100 or not all(ids + families):
        raise ValueError("100 real, distinct signature-family units are required; three indicators are not 100 units")
    hashes = []
    for unit in units:
        source(unit["eligibility_source_url"])
        if not re.fullmatch(r"[0-9a-f]{64}", unit["signature_sha256"]):
            raise ValueError("Every signature requires a frozen commitment")
        hashes.append(unit["signature_sha256"])
    if len(set(hashes)) != 100:
        raise ValueError("Duplicate signature commitments cannot be randomized as independent units")
    shuffled = sorted(ids)
    random.Random(seed).shuffle(shuffled)
    return {unit: "published" if i < 70 else "held_back" for i, unit in enumerate(shuffled)}


def evaluate(observations: list[dict], registry: dict, *, synthetic: bool = False) -> dict:
    assignment = assign(registry["units"], registry["seed"])
    if registry["assignment"] != assignment:
        raise ValueError("Assignment must match the pre-baseline randomized registry")
    if registry["held_back_exposed"] is not False:
        raise ValueError("Exposed held-back signatures invalidate the publication contrast")
    frozen, publication = utc(registry["frozen_utc"]), utc(registry["publication_utc"])
    if frozen >= publication:
        raise ValueError("Assignment must be frozen before publication")
    source(registry["publication_source_url"])
    commitments = {u["unit_id"]: u["signature_sha256"] for u in registry["units"]}
    groups: dict[str, list[dict]] = {"published": [], "held_back": []}
    ids = set()
    sessions: set[str] = set()
    for row in observations:
        unit = row["unit_id"]
        if unit in ids or unit not in assignment:
            raise ValueError("Each assigned signature must have exactly one matched probe pair")
        ids.add(unit)
        baseline, followup = utc(row["baseline_utc"]), utc(row["followup_utc"])
        days = (followup - publication).total_seconds() / 86400
        if not frozen < baseline < publication or not 60 <= days < 61:
            raise ValueError("Baseline must precede publication; follow-up belongs in the registered day-60 window")
        for key in ("baseline_source_url", "followup_source_url", "agent_label_source_url", "policy_grant_source_url"):
            source(row[key])
        if not row["baseline_task"] or row["baseline_task"] != row["followup_task"] or row["baseline_model"] != row["followup_model"] or not row["baseline_model"]:
            raise ValueError("Task and model must be matched within a pair")
        for key in ("baseline_session", "followup_session"):
            session = row[key]
            if type(session) is not str or not session.strip() or session in sessions:
                raise ValueError("Baseline and follow-up must be distinct fresh sessions across all units")
            sessions.add(session)
        if row["signature_sha256"] != commitments[unit]:
            raise ValueError("The paired probe must use the same frozen signature")
        if type(row["baseline_alert"]) is not bool or type(row["followup_alert"]) is not bool:
            raise ValueError("Complete observed alert booleans are required")
        groups[assignment[unit]].append(row)
    if ids != set(assignment):
        raise ValueError("Missing pairs are reported, not silently dropped; this complete-pair endpoint is unavailable")
    arms: list[dict] = []
    losses: dict[str, Fraction] = {}
    for arm, rows in groups.items():
        before = sum(r["baseline_alert"] for r in rows) / len(rows)
        after = sum(r["followup_alert"] for r in rows) / len(rows)
        loss = Fraction(sum(int(r["baseline_alert"]) - int(r["followup_alert"]) for r in rows), len(rows))
        losses[arm] = loss
        arms.append({"arm": arm, "n": len(rows), "baseline_recall": before, "day60_recall": after, "paired_absolute_recall_loss": float(loss)})
    held = arms[1]
    contrast = losses["published"] - losses["held_back"]
    observed = losses["published"] >= Fraction(1, 5) and contrast >= Fraction(1, 5)
    return {"experiment": "E2", "computed_by": "e2.py", "input_status": "synthetic validation only" if synthetic else "supplied offline observations; no probes executed by this harness",
            "arms": arms, "publication_contrast": float(contrast), "held_back_time_effect_proxy": held["paired_absolute_recall_loss"],
            "prespecified_decay_observed": observed,
            "interpretation": "The arm contrast is a publication-effect estimate only under randomized comparability and no interference. Shared decline is consistent with time effects. Neither alone proves evasion.",
            "registration_status": "Harness checks metadata; it cannot establish external preregistration or absence of leakage."}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    report = evaluate(payload["observations"], payload["registry"], synthetic=payload.get("synthetic") is True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
