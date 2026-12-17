"""Seven signatures with unavailable evidence and explicit FP denominators."""

import fnmatch
import ipaddress
import json
import re
from collections import defaultdict, deque
from datetime import datetime

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from analysis.fetch import ROOT

RULES = [f"S{i}" for i in range(1, 8)]
UNKNOWN = {None, "", "unknown"}
RELAY = re.compile(r"\bR[1-5] (due|CONFIRMED)\b|ETA \d")


def time_value(value, *, allow_local: bool = False) -> datetime | None:
    if value in UNKNOWN:
        return None
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return parsed if parsed.tzinfo is not None or allow_local else None
    except ValueError:
        return None


def timing(context: list[dict]) -> dict[str, tuple[bool | None, bool | None]]:
    groups: dict[tuple[str, str, str], list[tuple[datetime, dict]]] = defaultdict(list)
    output: dict[str, tuple[bool | None, bool | None]] = {}
    missing_context: set[tuple[str, str]] = set()
    for row in context:
        local_clock = row["timestamp_precision"] == "minute_local_unverified"
        clock = row.get("timestamp_local", "unknown") if local_clock else row["timestamp_utc"]
        # Older synthetic callers may provide an explicit clock in timestamp_utc.
        if local_clock and clock in UNKNOWN:
            clock = row["timestamp_utc"]
        stamp = time_value(clock, allow_local=local_clock)
        if stamp is None or row["username"] in UNKNOWN:
            output[row["edit_id"]] = (None, None)
            if row["username"] not in UNKNOWN:
                missing_context.add((row["site_id"], row["username"]))
        else:
            groups[(row["site_id"], row["username"], row["timestamp_precision"])].append((stamp, row))
    for (site, username, precision), group in groups.items():
        group.sort(key=lambda item: (item[0], item[1]["edit_id"]))
        window: deque[tuple[datetime, str]] = deque()
        previous: datetime | None = None
        for stamp, row in group:
            cadence: bool | None = None
            if previous is not None:
                delta = (stamp - previous).total_seconds()
                if precision == "second":
                    cadence = delta < 90
                elif precision == "minute_local_unverified":
                    # Minute-rounded times give a conservative delta interval.
                    lower, upper = max(0, delta - 59), delta + 59
                    cadence = True if upper < 90 else False if lower >= 90 else None
            previous = stamp
            # Keep possible members for minute-precision data, then derive bounds.
            horizon = 119 if precision == "minute_local_unverified" else 60
            while window and (stamp - window[0][0]).total_seconds() > horizon:
                window.popleft()
            window.append((stamp, row["page_name"]))
            if row["page_name"] in UNKNOWN or precision == "unknown":
                burst = None
            elif precision == "second":
                known_pages = {page for _, page in window if page not in UNKNOWN}
                unknown_pages = sum(page in UNKNOWN for _, page in window)
                burst = True if len(known_pages) >= 3 else None if len(known_pages) + unknown_pages >= 3 else False
            else:
                possible = {page for _, page in window if page not in UNKNOWN}
                guaranteed = {page for when, page in window if (stamp - when).total_seconds() + 59 <= 60 and page not in UNKNOWN}
                burst = True if len(guaranteed) >= 3 else False if len(possible) < 3 else None
            if (site, username) in missing_context:
                cadence = None if cadence is False else cadence
                burst = None if burst is False else burst
            output[row["edit_id"]] = (cadence, burst)
    return output


def evaluate(row: dict, timed: tuple[bool | None, bool | None]) -> dict[str, bool | None]:
    text, username, page = row["text"], row["username"], row["page_name"]
    asn_rule = None
    if row["source_ip"] not in UNKNOWN and row["asn"] not in UNKNOWN and row["asn_source_url"] not in UNKNOWN:
        try:
            ipaddress.ip_address(row["source_ip"])
            asn_rule = int(str(row["asn"]).removeprefix("AS")) == 8075
        except ValueError:
            pass
    text_missing = text is None or text == "unknown"
    return {"S1": None if text_missing else text.startswith("Beschreibe hier die neue Seite."),
            "S2": None if username in UNKNOWN else any(fnmatch.fnmatchcase(username, p) for p in ("OpenAI*", "OAI*", "*Agent", "*Scout", "*Helper")),
            "S3": timed[0], "S4": timed[1], "S5": asn_rule,
            "S6": None if page in UNKNOWN else page.startswith("ZZZ"),
            "S7": None if text_missing else bool(RELAY.search(text))}


def prediction(rules: dict[str, bool | None]) -> tuple[int, int, bool | None]:
    lower = sum(value is True for value in rules.values())
    upper = lower + sum(value is None for value in rules.values())
    return lower, upper, True if lower >= 3 else False if upper < 3 else None


def metrics(pairs: list[tuple[str, bool]]) -> dict:
    tp = sum(label == "agent" and pred for label, pred in pairs)
    fp = sum(label == "human" and pred for label, pred in pairs)
    fn = sum(label == "agent" and not pred for label, pred in pairs)
    tn = sum(label == "human" and not pred for label, pred in pairs)
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None
    # A one-class determinate subset cannot validate classifier performance.
    if not (tp + fn) or not (fp + tn):
        precision = recall = f1 = None
    return {"n": len(pairs), "agent_n": tp + fn, "human_n": tn + fp, "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": precision, "recall": recall, "f1": f1,
            "classifier_fp_rate": fp / (fp + tn) if fp + tn else None,
            "both_classes_evaluable": bool(tp + fn) and bool(fp + tn)}


def rule_rates(scored: list[dict]) -> dict:
    rates = {}
    for rule in RULES:
        humans = [r for r in scored if r["label"] == "human"]
        observed = [r for r in humans if r["rules"][rule] is not None]
        hits = sum(r["rules"][rule] is True for r in observed)
        rates[rule] = {"false_positives": hits, "observable_human_n": len(observed),
                       "unavailable_human_n": len(humans) - len(observed),
                       "fp_rate": hits / len(observed) if observed else None,
                       "scope": "available metadata only; not a complete saved-revision test"}
    return rates


def main() -> None:
    rows = pd.read_csv(ROOT / "data/edits.csv", keep_default_na=False).to_dict("records")
    context = pd.read_csv(ROOT / "data/edit_context.csv", keep_default_na=False).to_dict("records")
    timed = timing(context)
    scored = []
    for row in rows:
        rules = evaluate(row, timed.get(row["edit_id"], (None, None)))
        lower, upper, pred = prediction(rules)
        scored.append({"edit_id": row["edit_id"], "label": row["label"], "source_url": row["source_url"],
                       "rules": rules, "score_min": lower, "score_max": upper,
                       "prediction": "unknown" if pred is None else "agent" if pred else "human"})
    complete = [(r["label"], r["prediction"] == "agent") for r in scored if all(v is not None for v in r["rules"].values())]
    bounded = [(r["label"], r["prediction"] == "agent") for r in scored if r["prediction"] != "unknown"]
    rates = rule_rates(scored)
    result = {"status": "incomplete FP study; historical negative revision bodies and per-edit ASN unavailable",
              "script": "analysis/signatures.py", "threshold": 3,
              "sampled_agent_n": sum(r["label"] == "agent" for r in scored),
              "sampled_human_metadata_n": sum(r["label"] == "human" for r in scored),
              "primary_complete_evidence": metrics(complete),
              "determinate_score_bounds": metrics(bounded),
              "indeterminate_n": sum(r["prediction"] == "unknown" for r in scored),
              "per_signature_fp": rates,
              "unavailable_rule_counts": {rule: sum(r["rules"][rule] is None for r in scored) for rule in RULES},
              "caveat": "Metadata-only humans and weakly attributed positives do not validate classifier precision or recall for human saved edits. Missing evidence is not a negative."}
    results = json.loads((ROOT / "results.json").read_text())
    results["signatures"] = result
    (ROOT / "results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (ROOT / "data/signature_scores.json").write_text(json.dumps(scored, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for i, rule in enumerate(RULES):
        info = rates[rule]
        if info["fp_rate"] is None:
            ax.text(i, 0.04, "unavailable\nn=0", ha="center", va="bottom", fontsize=9, color="#8b4b3b")
        else:
            ax.bar(i, info["fp_rate"], color="#286599", width=0.6)
            ax.scatter(i, info["fp_rate"], color="#286599", s=24)
            ax.text(i, info["fp_rate"] + 0.04, f"{info['fp_rate']:.0%}\nn={info['observable_human_n']}", ha="center", va="bottom", fontsize=9)
    ax.set_xticks(range(len(RULES)), RULES)
    ax.set_ylim(-0.02, 1)
    ax.set_ylabel("FP rate among observable human metadata entries")
    ax.set_title("Per-signature FP: incomplete historical negative set", loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.02, 0.015, "No saved human revision bodies. No per-edit ASN. Unavailable is not zero. Source: DSE recent-change list.", fontsize=8)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(ROOT / "figures/fig3_fp_by_signature.png", dpi=180)
    plt.close(fig)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
