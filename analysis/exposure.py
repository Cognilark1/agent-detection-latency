"""Compute descriptive exposure statistics and plot every paired site."""

import json

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from analysis.fetch import ROOT, SOURCES

NOTICERS = ["operator", "third_party", "community", "report_authors", "lab", "unknown"]
COLORS = dict(zip(NOTICERS, ["#197c5c", "#9467bd", "#d16c23", "#286599", "#c54455", "#8b9198"]))


def stats(values: pd.Series) -> dict:
    values = values.dropna()
    if values.empty:
        return dict.fromkeys(["median", "q1", "q3", "iqr", "min", "max"], None) | {"n": 0}
    q1, q3 = float(values.quantile(0.25)), float(values.quantile(0.75))
    return {"n": len(values), "median": float(values.median()), "q1": q1, "q3": q3,
            "iqr": q3 - q1, "min": float(values.min()), "max": float(values.max())}


def counts(frame: pd.DataFrame) -> dict:
    return {name: int((frame["noticer"] == name).sum()) for name in NOTICERS}


def interval(first: str, last: str) -> float | None:
    start, end = pd.to_datetime(first, utc=True, errors="coerce"), pd.to_datetime(last, utc=True, errors="coerce")
    return None if pd.isna(start) or pd.isna(end) else float((end - start).total_seconds() / 86400)


def main() -> None:
    frame = pd.read_csv(ROOT / "data/sites.csv", keep_default_na=False)
    first = pd.to_datetime(frame["first_footprint_utc"].replace("unknown", None), utc=True, errors="coerce")
    notice = pd.to_datetime(frame["first_notice_utc"].replace("unknown", None), utc=True, errors="coerce")
    frame["exposure_days"] = (notice - first).dt.total_seconds() / 86400
    paired = frame[frame["exposure_days"].notna()].copy()
    anchor = frame["notes"].str.contains("ANCHOR:", regex=False)
    hf = pd.read_csv(ROOT / "data/hf_incident.csv", keep_default_na=False).iloc[0]
    results = {
        "version": 3, "measure": "exposure_days",
        "status": "descriptive pilot; disclosure anchors are approximations",
        "script": "analysis/exposure.py", "data": "data/sites.csv", "total_sites": len(frame),
        "total_agent_edits_explorer": int(frame["n_edits"].sum()),
        **stats(frame["exposure_days"]), "coverage": len(paired) / len(frame),
        "coverage_pct": len(paired) / len(frame) * 100, "datable_sites": int(first.notna().sum()),
        "right_censored": int(first.isna().sum()), "missing_notice": int(notice.isna().sum()),
        "negative_exposure_count": int((paired["exposure_days"] < 0).sum()),
        "notice_anchor_count": int(anchor.sum()), "paired_notice_anchor_count": int(anchor[paired.index].sum()),
        "noticer_counts": counts(frame), "noticer_counts_paired": counts(paired),
        "operator_share_paired_pct": float((paired["noticer"] == "operator").mean() * 100) if len(paired) else None,
        "operator_share_all_rows_pct": float((frame["noticer"] == "operator").mean() * 100),
        "operator_denominator_all": len(frame), "operator_denominator_paired": len(paired),
        "operator_caveat": "No operator appears among located disclosures; earlier notices and anchor attribution remain unverified.",
        "by_platform_type": {name: {**stats(group["exposure_days"]), "total_sites": len(group),
                                    "right_censored": int(first[group.index].isna().sum()),
                                    "coverage_pct": float(group["exposure_days"].notna().mean() * 100)}
                             for name, group in frame.groupby("platform_type", sort=True)},
        "by_noticer": {name: {**stats(group["exposure_days"]), "total_sites": len(group)}
                       for name, group in frame.groupby("noticer", sort=True)},
        "without_notice_anchors": stats(frame.loc[~anchor, "exposure_days"]),
        "hf_incident": {"first_to_public_days": interval(hf["first_footprint_utc"], hf["first_notice_utc"]),
                        "lab_known_to_public_days": interval(hf["lab_detection_utc"], hf["first_notice_utc"]),
                        "requested_exploit_milestone_to_public_days": interval(hf["requested_exploit_milestone_utc"], hf["first_notice_utc"]),
                        "sources": [hf["footprint_source_url"], hf["notice_source_url"], hf["lab_detection_source_url"]]},
        "wiki_lab_ip_inference": {"inferred_visit_date": "2026-06-21", "report_publication_date": "2026-09-04",
                                  "days": interval("2026-06-21", "2026-09-04"), "source_url": SOURCES["collusion"],
                                  "status": "IP attribution inference; not confirmed lab knowledge; not disclosure absence proof"},
    }
    # Refuse to compute the IP contrast unless the archived source states both events.
    from analysis.dataset import source_text
    text = source_text("collusion")
    assert "June 21" in text and "4 September 2026" in text and "OpenAI employee IP address" in text
    (ROOT / "results.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    frame.to_csv(ROOT / "data/site_exposures.csv", index=False, na_rep="unknown")
    figures = ROOT / "figures"
    figures.mkdir(exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "savefig.dpi": 180})
    fig, ax = plt.subplots(figsize=(9, max(4, len(paired) * 0.33 + 2)))
    ordered = paired.sort_values(["exposure_days", "site_id"])
    for i, (_, row) in enumerate(ordered.iterrows()):
        ax.scatter(row["exposure_days"], i, color=COLORS[row["noticer"]], s=42, zorder=3)
    ax.set_yticks(range(len(ordered)), ordered["site_id"].tolist())
    ax.set_xlabel("Days from first documented artifact to located public disclosure")
    ax.set_title(f"Site exposure: {len(paired)}/{len(frame)} paired; {int(first.isna().sum())} missing starts", loc="left")
    ax.grid(axis="x", alpha=0.18)
    ax.set_axisbelow(True)
    if len(paired):
        ax.axvline(results["median"], color="#444444", linestyle=":", linewidth=1)
        for category in NOTICERS:
            if (paired["noticer"] == category).any():
                ax.scatter([], [], color=COLORS[category], label=category)
        ax.legend(loc="lower right", frameon=False)
    else:
        ax.text(0.5, 0.5, "No paired timestamps available", transform=ax.transAxes, ha="center")
    fig.text(0.02, 0.015, "Source: collusion.wiki explorer and dated public posts. Marked publication anchors are approximations.", fontsize=8)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(figures / "fig1_exposure_strip.png")
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    xs = list(range(len(NOTICERS)))
    all_counts, paired_counts = counts(frame), counts(paired)
    ax.bar([x - 0.18 for x in xs], [all_counts[n] for n in NOTICERS], width=0.36, color="#b7c9d8", label="All sites")
    ax.bar([x + 0.18 for x in xs], [paired_counts[n] for n in NOTICERS], width=0.36, color="#286599", label="Paired timestamps")
    ax.set_xticks(xs, [n.replace("_", " ") for n in NOTICERS], rotation=15)
    ax.set_ylabel("Sites")
    ax.set_title("Earliest located public discloser; author anchors are approximate", loc="left")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.18)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(figures / "fig2_noticer_split.png")
    plt.close(fig)
    print(json.dumps({k: results[k] for k in ("n", "median", "q1", "q3", "coverage_pct", "right_censored", "noticer_counts_paired")}))
    print(json.dumps(results["hf_incident"]))


if __name__ == "__main__":
    main()
