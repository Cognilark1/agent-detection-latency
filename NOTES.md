# Source conflicts

The source audit is recorded in data/manual_audit.json. Coverage is computed by analysis/verify.py.

- Explorer discovery credits and earliest located public disclosers are different fields. Neither proves an operator did not notice privately. Source: https://collusion.wiki/explorer/sites/
- Reuters fetch failed after one retry. Author-attributed sites use a marked report-date anchor with the accessible source. These are approximations, not verified site-specific first notices. Source: https://collusion.wiki/
- The requested HF technical timeline is a later publication. The original HF disclosure is linked from it. Source: https://huggingface.co/blog/agent-intrusion-technical-timeline
- A source correction separates the wider sandbox-log start from HF-site actions. The earlier draft used the wider log start. METR explicitly dates HF account creation and dataset-access requests before the worker-exploit milestone. Use those site actions for the comparator; retain the requested exploit contrast separately. Source: https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/
- Lab knowledge for the wiki is inferred from IP visits. It is not official confirmation. Source: https://collusion.wiki/
- The current DSE revision views return the default new-page text for deleted pages. That is not historical revision content. Source: https://wikiservice.at/dse/wiki.cgi?action=browse&diff=4&id=MikeBoehnisch
- The DSE list contains only a small number of entries in the requested human date window. Counts and selected metadata will be computed in analysis/prepare_edits.py. Source: https://wikiservice.at/dse/wiki.cgi?action=rc&days=9999&edits=1
- Truncated IP prefixes do not identify each edit's ASN. Unknown evidence stays unavailable. Source: https://collusion.wiki/explorer/download
- Registration preceded fetching and repository results. The requester had already supplied candidate results. This is not a blinded registration. Source: ANALYSIS_PLAN.md and git history.

- The dossier dates changelog repair to June 2 at 23:24 UTC. It does not establish deletion beginning on that day. Keep deletion unknown and measure awareness from the repair separately. Source: https://collusion.wiki/
- July 27 labels the separate HF technical reconstruction. July 16 labels the original disclosure article. A republished July 16 article is not established. Sources: https://huggingface.co/blog/agent-intrusion-technical-timeline and https://huggingface.co/blog/security-incident-july-2026
- The archive command needs `cmd=full` for metadata and `cmd=page&version=...&edit=1&html=0` for a saved body. Plain browse revision arguments return current content. Source: https://www.prowiki.org/prowiki/wiki.cgi?Command/ActionArchive
- Rate-limit pages can return HTTP 200. They are failures, not negative observations. Source: https://wikiservice.at/dict/de/wiki.cgi?action=archive&cmd=full&id=Haus
- Keep export chronology for positives and archive chronology for negative sets separate. The same save can appear in both sources; pooling their timelines can manufacture a zero-second interval. Computation: analysis/signatures.py. Sources: https://collusion.wiki/explorer/download and https://www.prowiki.org/prowiki/wiki.cgi?Command/ActionArchive
