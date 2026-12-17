# Source conflicts

The source audit is recorded in data/manual_audit.json. Coverage is computed by analysis/verify.py.

- Explorer discovery credits and earliest located public disclosers are different fields. Neither proves an operator did not notice privately. Source: https://collusion.wiki/explorer/sites/
- Reuters fetch failed after one retry. Author-attributed sites use a marked report-date anchor with the accessible source. These are approximations, not verified site-specific first notices. Source: https://collusion.wiki/
- The requested HF technical timeline is a later publication. The original HF disclosure is linked from it. Source: https://huggingface.co/blog/agent-intrusion-technical-timeline
- HF reconstructed activity starts before the requested worker-exploit milestone. Keep the earliest documented date; also compute the requested milestone contrast separately. Source: https://huggingface.co/blog/agent-intrusion-technical-timeline
- Lab knowledge for the wiki is inferred from IP visits. It is not official confirmation. Source: https://collusion.wiki/
- The current DSE revision views return the default new-page text for deleted pages. That is not historical revision content. Source: https://wikiservice.at/dse/wiki.cgi?action=browse&diff=4&id=MikeBoehnisch
- The DSE list contains only a small number of entries in the requested human date window. Counts and selected metadata will be computed in analysis/prepare_edits.py. Source: https://wikiservice.at/dse/wiki.cgi?action=rc&days=9999&edits=1
- Truncated IP prefixes do not identify each edit's ASN. Unknown evidence stays unavailable. Source: https://collusion.wiki/explorer/download
- Registration preceded fetching and repository results. The requester had already supplied candidate results. This is not a blinded registration. Source: ANALYSIS_PLAN.md and git history.
