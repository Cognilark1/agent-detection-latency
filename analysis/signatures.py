"""Candidate coordination signatures; separate controls and missing evidence."""

import fnmatch
import json
import re
from collections import defaultdict, deque
from datetime import datetime
from itertools import groupby

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from analysis.fetch import ROOT

RULES = ["S1", "S2", "S3", "S6", "S7"]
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
        for stamp, tied in groupby(group, key=lambda item: item[0]):
            batch = list(tied)
            cadence: bool | None = None
            if previous is not None:
                delta = (stamp - previous).total_seconds()
                if precision == "second":
                    cadence = delta < 90
                elif precision == "minute_local_unverified":
                    # Minute-rounded times give a conservative delta interval.
                    lower, upper = max(0, delta - 59), delta + 59
                    cadence = True if upper < 90 else False if lower >= 90 else None
            if len(batch) > 1 and cadence is not True:
                # A tied clock does not establish which edit came first.
                cadence = None
            previous = stamp
            # Keep possible members for minute-precision data, then derive bounds.
            horizon = 119 if precision == "minute_local_unverified" else 60
            while window and (stamp - window[0][0]).total_seconds() > horizon:
                window.popleft()
            # Every co-timestamped edit belongs to the inclusive window.
            # Do not let lexical revision IDs decide which one sees a burst.
            window.extend((when, row["page_name"]) for when, row in batch)
            if precision == "unknown":
                burst = None
            elif precision == "second":
                known_pages = {page for _, page in window if page not in UNKNOWN}
                unknown_pages = sum(page in UNKNOWN for _, page in window)
                burst = True if len(known_pages) >= 3 else None if len(known_pages) + unknown_pages >= 3 else False
            else:
                possible = {page for _, page in window if page not in UNKNOWN}
                unknown_pages = sum(page in UNKNOWN for _, page in window)
                guaranteed = {page for when, page in window if (stamp - when).total_seconds() + 59 <= 60 and page not in UNKNOWN}
                burst = True if len(guaranteed) >= 3 else False if len(possible) + unknown_pages < 3 else None
            if (site, username) in missing_context:
                cadence = None if cadence is False else cadence
                burst = None if burst is False else burst
            for _, row in batch:
                output[row["edit_id"]] = (cadence, burst)
    return output


def evaluate(row: dict, timed: tuple[bool | None, bool | None]) -> dict[str, bool | None]:
    text, username, page = row["text"], row["username"], row["page_name"]
    text_missing = text is None or text == "unknown"
    return {"S1": None if text_missing else text.startswith("Beschreibe hier die neue Seite."),
            "S2": None if username in UNKNOWN else any(fnmatch.fnmatchcase(username, p) for p in ("OpenAI*", "OAI*", "*Agent", "*Scout", "*Helper")),
            "S3": timed[0], "S4": timed[1],
            "S6": None if page in UNKNOWN else page.startswith("ZZZ"),
            "S7": None if text_missing else bool(RELAY.search(text))}


def prediction(rules: dict[str, bool | None]) -> tuple[int, int, bool | None]:
    lower = sum(rules.get(rule) is True for rule in RULES)
    upper = lower + sum(rules.get(rule) is None for rule in RULES)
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
                       "total_human_n": len(humans),
                       "unavailable_human_n": len(humans) - len(observed),
                       "fp_rate": hits / len(observed) if observed else None,
                       "population_fp_rate": hits / len(humans) if humans and len(observed) == len(humans) else None,
                       "fp_lower_bound": hits / len(humans) if humans else None,
                       "fp_upper_bound": (hits + len(humans) - len(observed)) / len(humans) if humans else None,
                       "scope": "sourced saved human revisions; observable evidence only"}
    return rates


def rule_recall(scored: list[dict]) -> dict:
    """Recover source-attributed positives; no independent relay labels exist."""
    agents = [r for r in scored if r["label"] == "agent"]
    output = {}
    for rule in RULES:
        observed = [r for r in agents if r["rules"][rule] is not None]
        hits = sum(r["rules"][rule] is True for r in observed)
        missing = len(agents) - len(observed)
        output[rule] = {"true_positives": hits, "total_agent_n": len(agents),
                        "observable_agent_n": len(observed), "unavailable_agent_n": missing,
                        "recall": hits / len(observed) if observed else None,
                        "population_recall": hits / len(agents) if agents and not missing else None,
                        "recall_lower_bound": hits / len(agents) if agents else None,
                        "recall_upper_bound": (hits + missing) / len(agents) if agents else None,
                        "scope": "recovery of source-attributed agent revisions; not validated agent or relay detection"}
    return output


def main() -> None:
    from analysis.dataset import source_text, write_csv
    positives = [r for r in pd.read_csv(ROOT / "data/edits.csv", keep_default_na=False).to_dict("records") if r["label"] == "agent"]
    sets = {name: pd.read_csv(ROOT / f"data/fp_set_{name.lower()}.csv", keep_default_na=False).to_dict("records") for name in ("A", "B1", "B2")}
    context = pd.read_csv(ROOT / "data/edit_context.csv", keep_default_na=False).to_dict("records")
    archive = pd.read_csv(ROOT / "data/fp_archive_metadata.csv", keep_default_na=False).to_dict("records")
    # All archive metadata supplies chronology, including unsampled and unknown authors.
    positive_timed = timing(context)
    negative_timed = timing([{**r, "timestamp_local": "unknown", "timestamp_precision": "second"} for r in archive])
    scored = []
    for name, rows in (("positive", positives), *sets.items()):
        for row in rows:
            timed = positive_timed if name == "positive" else negative_timed
            clocks = timed.get(row["edit_id"], (None, None))
            if name != "positive":
                # A located short interval proves cadence; sparse history cannot prove absence.
                clocks = (True if clocks[0] is True else None, None)
            evidence = evaluate(row, clocks)
            rules = {rule: evidence[rule] for rule in RULES}
            lower, upper, pred = prediction(rules)
            scored.append({"edit_id": row["edit_id"], "label": row["label"], "set": name, "source_url": row["source_url"],
                           "rules": rules, "score_min": lower, "score_max": upper,
                           "descriptive_s4": evidence["S4"] if name == "positive" else "unmeasured_in_fp_corpus",
                           "prediction": "unknown" if pred is None else "agent" if pred else "human"})
    evaluation = [r for r in scored if r["set"] in ("positive", "A")]
    complete = [(r["label"], r["prediction"] == "agent") for r in evaluation if all(v is not None for v in r["rules"].values())]
    bounded = [(r["label"], r["prediction"] == "agent") for r in evaluation if r["prediction"] != "unknown"]
    rates = {name: rule_rates([r for r in scored if r["set"] == name]) for name in ("B1", "B2", "A")}
    positive_scores = [r for r in scored if r["set"] == "positive"]
    complete_positives = [r for r in positive_scores if all(v is not None for v in r["rules"].values())]
    recalls = rule_recall(positive_scores)
    complete_recalls = rule_recall(complete_positives)
    b1_provenance = {"revision_source_urls": sorted({r["source_url"] for r in sets["B1"]}),
                     "identity_source_urls": sorted({r["label_source_url"] for r in sets["B1"]}),
                     "shared_authors_with_a": sorted({r["username"] for r in sets["A"]} & {r["username"] for r in sets["B1"]}),
                     "shared_identity_sources_with_a": sorted({r["label_source_url"] for r in sets["A"]} & {r["label_source_url"] for r in sets["B1"]}),
                     "independence": "not established; shared author and identity evidence with A",
                     "venue": "ProWiki dictionaries; DSE biography is identity evidence, not the revision venue"}
    primary, bounds = metrics(complete), metrics(bounded)
    if len(sets["A"]) < 50:
        primary["precision"] = bounds["precision"] = "insufficient n"
    result = {"version": 3, "status": "descriptive first-save controls; manual authorship unverified",
              "script": "analysis/signatures.py", "scored_rules": RULES, "threshold": 3,
              "signature_scope": "candidate coordination signatures; not a general agent detector",
              "relay_specificity": "unmeasured: no independent relay/non-relay labels",
              "s4_status": "unmeasured_in_fp_corpus", "s4_scored": False,
              "positive_population": "DSE stored revision export only; source-attributed weak labels, not a cross-platform validation set",
              "timing_scope": "Nominal saved-revision clocks. Equal clocks have no assumed ID order. Source timestamp uncertainty is audited separately.",
              "sampled_agent_n": len(positives), "negative_sets": {n: {"n": len(sets[n]), "engine": "MediaWiki" if n == "B2" else "ProWiki", "per_signature_fp": rates[n]} for n in ("B1", "B2", "A")},
              "evaluation_scope": "positive + A only; never pool B1/B2", "primary_complete_evidence": primary,
              "determinate_score_bounds": bounds, "indeterminate_n": sum(r["prediction"] == "unknown" for r in evaluation),
              "per_signature_fp": rates["A"],
              "per_signature_recall": recalls,
              "per_signature_recall_complete_evidence": complete_recalls,
              "b1_provenance": b1_provenance,
              "unavailable_rule_counts": {rule: sum(r["rules"][rule] is None for r in evaluation) for rule in RULES},
              "caveat": "Candidate coordination signatures, not a general agent detector. Relay specificity is unmeasured. A/B1 share author and identity evidence; B2 uses weaker non-bot proxies. Sparse S3 chronology stays unknown. Complete-evidence metrics select on observed cadence."}
    text = source_text("collusion")
    assert "98.5%" in text and "17,000 edits on DSEWiki" in text
    asn = {"status": "unmeasured", "reason": "asn_unmeasured_per_edit", "scored": False,
           "cohort_pct": 98.5, "cohort_denominator": "approximately 17,000 agent-like DSEWiki edits; not the explorer's 7,203-edit census",
           "source_url": "https://collusion.wiki/", "full_ip_available_in_negative_archives": True,
           "caveat": "Full archive IPs do not supply independently verified per-edit ASN; S5 stays outside scoring."}
    results = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    results["signatures"] = result
    results["asn_unmeasured_per_edit"] = asn
    (ROOT / "results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (ROOT / "data/signature_scores.json").write_text(json.dumps(scored, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    recall_rows = [{"population": population, "signature": rule, **info,
                    "script": "analysis/signatures.py", "source_url": "https://collusion.wiki/explorer/download/revisions.jsonl.gz"}
                   for population, table in (("all_sourced_positives", recalls), ("complete_evidence_positives", complete_recalls))
                   for rule, info in table.items()]
    write_csv(ROOT / "data/signature_recall.csv", list(recall_rows[0]),
              [{key: "unknown" if val is None else val for key, val in row.items()} for row in recall_rows])
    for name in ("B1", "B2", "A"):
        rows = [{"signature": rule, **info, "script": "analysis/signatures.py", "source_url": "https://en.uncyclopedia.co/w/api.php" if name == "B2" else "https://wikiservice.at/dict/de/wiki.cgi?action=index" if name == "B1" else "https://prowiki.org/dse/wiki.cgi?action=index"}
                for rule, info in rates[name].items()]
        write_csv(ROOT / f"data/fp_rates_{name.lower()}.csv", [str(key) for key in rows[0]],
                  [{str(key): "unknown" if value is None else value for key, value in row.items()} for row in rows])
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5), sharey=True)
    for ax, name in zip(axes, ("B1", "B2", "A")):
        for i, rule in enumerate(RULES):
            info = rates[name][rule]
            rate = info["population_fp_rate"]
            if rate is None:
                ax.text(i, 0.04, f"unknown\nobserved={info['observable_human_n']}/{info['total_human_n']}", ha="center", fontsize=7)
            else:
                ax.bar(i, rate, color="#286599", width=0.6)
                ax.scatter(i, rate, color="#286599", s=20)
                ax.text(i, rate + 0.04, f"{rate:.0%}\nn={info['observable_human_n']}", ha="center", fontsize=8)
        ax.set_xticks(range(len(RULES)), RULES)
        ax.set_xlim(-0.65, len(RULES) - 0.35)
        ax.set_ylim(-0.02, 1.13)
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
        count = len(sets[name])
        noun = "control" if count == 1 else "controls"
        ax.set_title(f"Set {name}: {count} source-labelled {noun}", loc="left")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("False-positive rate among source-labelled controls")
    fig.text(0.02, 0.02, "Separate engines and sets. S4/S5 outside scoring. Sparse S3 chronology stays unknown. Source: fp_set_a/b1/b2.csv; analysis/signatures.py.", fontsize=8)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(ROOT / "figures/fig3_fp_by_signature.png", dpi=180)
    plt.close(fig)
    print(json.dumps({"set_sizes": {n: len(rows) for n, rows in sets.items()}, "primary_A": primary,
                      "bounded_A": bounds, "per_signature_recall": recalls, "complete_positive_recall": complete_recalls}))


if __name__ == "__main__":
    main()
