"""Classify claim-level dependencies; shared URLs and arithmetic replay add no tier."""

import json
from pathlib import Path

from analysis.fetch import ROOT

TIERS = ("single-source", "corroborated", "replicated")
COMPONENTS = {
    "exposure_median": [("artifact_start", ["dossier"]), ("paired_inventory", ["dossier"])],
    "coverage_pct": [("selected_inventory_and_pairs", ["dossier"])],
    "operator_attribution": [("located_notice_ledger_and_search_coverage", ["dossier"])],
    "awareness_to_disclosure_days": [("repair_clock", ["dossier"]), ("disclosure_clock", ["dossier"])],
    "wiki_employee_ip_to_dossier_days": [("IP_inference_clock", ["dossier"]), ("disclosure_clock", ["dossier"])],
    "hf_exposure_days": [("onset_from_OpenAI_supplied_records", ["OpenAI"]), ("public_notice", ["HuggingFace", "OpenAI"])],
    "hf_notice_minus_lab_days": [("lab_security_alert", ["OpenAI"]), ("public_notice", ["HuggingFace", "OpenAI"])],
    "anthropic_notice_date": [("company_publication", ["Anthropic"])],
    "direct_burst_span_days": [("each_focal_site_first_disclosure", ["one_publication_per_site"])],
    "direct_modal_24h_share": [("each_focal_site_first_disclosure", ["one_publication_per_site"])],
    "fp_corpus_A": [("revision_bodies_and_save_history", ["DSE_archive"]), ("human_account_identity", ["DSE_biography"])],
    "fp_corpus_B1": [("dictionary_revision_bodies", ["ProWiki_dictionary_archive"]), ("human_account_identity", ["DSE_biography"])],
    "fp_corpus_B2": [("revision_bodies_and_nonbot_proxy", ["Uncyclopedia_API"])],
}


def classify(components: list[dict], replications: list[dict]) -> str:
    if not components or any(not c.get("families") for c in components):
        raise ValueError("Every necessary component requires a source-family ledger")
    confirmed = min(len(set(c["families"])) for c in components)
    original_sources = {digest for c in components for digest in c.get("source_sha256", [])}
    independent_repeats = {r["acquisition_id"] for r in replications if r.get("acquisition_id")
        and r.get("same_quantity") is True and r.get("source_sha256") and original_sources
        and not original_sources.intersection(r["source_sha256"]) and r.get("independent_collection") is True}
    if confirmed >= 2 and independent_repeats:
        return "replicated"
    return "corroborated" if confirmed >= 2 else "single-source"


def build(root: Path = ROOT) -> dict:
    legacy = json.loads((root / "data/source_strength.json").read_text(encoding="utf-8"))
    if {r["claim"] for r in legacy} != set(COMPONENTS):
        raise ValueError("Source ledger and component specification differ")
    rows = []
    for row in legacy:
        components = [{"name": name, "families": families, "source_urls": row["source_urls"]}
                      for name, families in COMPONENTS[row["claim"]]]
        rows.append({**row, "label": classify(components, []), "components": components, "independent_replications": []})
    return {"tiers": list(TIERS), "counts": {tier: sum(r["label"] == tier for r in rows) for tier in TIERS}, "rows": rows,
            "definitions": {"single-source": "At least one necessary component has only one independent source family.",
                            "corroborated": "Every necessary component has at least two independently originating supporting source families.",
                            "replicated": "Corroborated, with a separately collected independent repetition of the same measured quantity."},
            "scope": "Claim-level source dependency ledger, not a census of the field. METR/OpenAI supplied onset records are one origin; independent HF notice does not corroborate onset. Different sites are components, not repetitions. Linux replay of the same corpus is not replication. Independence is a documented provenance classification, not mechanically authenticated."}


def write(root: Path = ROOT) -> dict:
    report = build(root)
    (root / "data/source_tiers_v6.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    path = root / "SOURCE_STRENGTH.md"
    text = path.read_text(encoding="utf-8").split("\n## Three-tier dependency classification")[0].rstrip()
    c = report["counts"]
    text += ("\n\n## Three-tier dependency classification\n\n"
             "Single-source: one necessary component has one independent origin. Corroborated: every necessary component has at least two independent origins. Replicated: corroborated and repeated on independently collected evidence. Multiple URLs, different sites and same-data Linux replay do not raise a tier.\n\n"
             f"Claim counts: **single-source {c['single-source']} / corroborated {c['corroborated']} / replicated {c['replicated']}**. Zero corroborated describes this headline ledger; it does not show that the entire field has no other evidence. [Component ledger](data/source_tiers_v6.json).\n")
    path.write_text(text, encoding="utf-8")
    print(json.dumps({"source_tier_counts": c}))
    return report


if __name__ == "__main__":
    write()
