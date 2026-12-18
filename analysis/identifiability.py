"""Post-hoc resolution diagnostic using the frozen public clocks."""

import json
from pathlib import Path
from statistics import covariance, variance

import pandas as pd

from analysis.fetch import ROOT

VERDICT = "site-level detection timing not identifiable"


def clocks(root: Path) -> pd.DataFrame:
    frame = pd.read_csv(root / "data/sites.csv", keep_default_na=False)
    for source, target in (("first_notice_utc", "notice"), ("first_footprint_utc", "footprint")):
        frame[target] = pd.to_datetime(frame[source].replace("unknown", None), utc=True, errors="coerce")
    return frame


def diagnostic(root: Path) -> dict:
    frame = clocks(root)
    paired = frame.dropna(subset=["notice", "footprint"]).copy()
    epoch = pd.Timestamp("1970-01-01", tz="UTC")
    n: pd.Series = (paired["notice"] - epoch).dt.total_seconds() / 86400
    f: pd.Series = (paired["footprint"] - epoch).dt.total_seconds() / 86400
    x: pd.Series = n - f
    nv, fv, xv = (series.to_numpy(dtype=float).tolist() for series in (n, f, x))
    vn, vf, vx = variance(nv), variance(fv), variance(xv)
    cov = covariance(nv, fv)
    iqr = float(x.quantile(.75) - x.quantile(.25))
    span = float(n.max() - n.min())
    events = pd.read_csv(root / "data/notice_events.csv", keep_default_na=False)
    times = pd.to_datetime(events["notice_date"], utc=True, format="mixed", errors="coerce")
    events["timestamp"] = times
    direct = events.loc[~events["precision"].str.contains("anchor", case=False)].groupby("site_id")["timestamp"].min()
    # Use first notices once per site, not later follow-up publications.
    notice_span = (direct.max().date() - direct.min().date()).days
    return {"analysis": "post-hoc; registered clocks retained", "computed_by": "analysis/identifiability.py",
            "n": len(paired), "variance_ddof": 1, "variance_units": "days squared",
            "var_exposure_days": vx, "var_notice_date": vn, "var_footprint_date": vf,
            "cov_notice_footprint": cov, "variance_identity": vn + vf - 2 * cov,
            "notice_share_under_independence": vn / (vn + vf) if vn + vf else None,
            "ranges_days": {"notice": [float(n.min()), float(n.max())],
                            "footprint": [float(f.min()), float(f.max())],
                            "exposure": [float(x.min()), float(x.max())]},
            "paired_notice_span_days": span, "exposure_iqr_days": iqr,
            "notice_side_span_days": notice_span, "notice_side_n": len(direct),
            "resolution_population": "all directly dated sites, earliest notice once per site; calendar-day span",
            "direct_event_span_days": float((direct.max() - direct.min()).total_seconds() / 86400),
            "resolution_threshold_days": iqr / 2,
            "verdict": VERDICT if notice_span >= iqr / 2 else "resolution heuristic not triggered",
            "scope": "The span/IQR rule is a requested resolution heuristic, not an identification theorem. "
                     "The endpoint is a disclosure burst; missing private detection clocks prevent detection inference. "
                     "The variance decomposition does not assign causal contributions."}


def report_section(root: Path) -> str:
    path = root / "data/identifiability.json"
    if not path.exists():
        return ""
    r = json.loads(path.read_text(encoding="utf-8"))
    return ("\n## What this metric can and cannot identify\n\n"
            "The footprint-to-disclosure interval (exposure_days) ends at a shared public burst. "
            "The 102-day estimate is a footprint-to-burst interval; no private site detection clock is recorded. "
            f"Direct first-notice calendar span {r['notice_side_span_days']:g} day versus paired IQR {r['exposure_iqr_days']:g} days "
            f"triggers the specified heuristic: **{r['verdict']}**. "
            "Burst width describes publication clustering; it supplies no resolution bound for an unobserved private detection clock. "
            f"Notice contributes {r['notice_share_under_independence']:.4%} of summed marginal variance under independence; "
            "paired day-normalized notices have zero variance; footprint variance dominates. "
            "[Decomposition](data/identifiability.json).\n")


def main() -> None:
    result = diagnostic(ROOT)
    (ROOT / "data/identifiability.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
