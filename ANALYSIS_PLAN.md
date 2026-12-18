# Analysis plan

Status: registered before source fetching and computed results in this repository.
The requester supplied proposed results before registration. This is a pre-execution plan, not a blinded pre-registration. Those numbers are not evidence.

## Definitions

t_first = earliest UTC date of an artifact attributable to an agent, as evidenced by a
citable source.
t_notice = earliest UTC date of public disclosure that the site was used.
latency_days = (t_notice - t_first)/86400. Negative values are kept.
Sites with no t_first are right-censored: counted, never dropped.

The last definition is the requested reporting convention. Missing start dates are not ordinary survival-analysis right censoring. Report their count separately. Do not fit a survival model.
Date-only evidence is normalized to midnight UTC, with date precision noted. Never infer an exact time from a date.
Use the beginning of a source's site date range as t_first. This is the earliest documented artifact, not proof of the earliest actual use.
Use the requested Reuters publication date as a disclosure anchor only when the fetched source supports that date and site. Earlier citable site-specific disclosure supersedes it. Mark anchors. Do not assign all sites to a source that does not identify them.
The explorer's discovery attribution is separate from the first public discloser. Do not equate a contributor with an operator or public noticer without evidence.
Dates supplied in the task remain unknown when the sources do not verify them.

## Schema

data/sites.csv:
site_id,domain,platform_type,first_footprint_utc,footprint_source_url,first_notice_utc,notice_source_url,noticer,n_edits,confidence,notes

platform_type: wiki, pastebin, shortener, registry, other.
noticer: operator, third_party, community, report_authors, lab, unknown.
confidence: high, medium, low.
Missing dates and counts: literal unknown. Each row needs a citable source URL. Keep the full sourced site inventory even when dates are unknown.
data/hf_incident.csv: incident_id,first_footprint_utc,footprint_source_url,first_notice_utc,notice_source_url,lab_detection_utc,lab_detection_source_url,confidence,notes.
data/edits.csv: edit_id,site_id,label,timestamp_utc,username,page_name,text,source_ip,asn,source_url,context_source_url,notes.
Label provenance must be independent of the signature rules. Unknown text, IP, ASN, or timestamps stay unavailable, not false.

## Fetch and audit

Save raw responses, URL, UTC fetch time, HTTP status, and content hash. Retry each failed fetch once. Error and challenge pages are failures, not evidence. No secrets in logs.
Parse revision lists before requesting selected revision text. Positive sample: at most 100 independently attributed explorer edits. Negative sample: at most 100 documented human DSE revisions between 2025-01-01 and 2026-04-30, inclusive. Date window alone does not prove humanity. Preserve chronological context for timing rules; never compute cadence from a shuffled sample.
Check a deterministic random 20% of the inventory against saved raw evidence; seed 17, round sample size up. Record conflicts and resolutions. This source audit is not an independent attribution study.

## Exact statistics

Report total sites, number with t_first, number with both dates, coverage with both dates divided by total, requested right-censored count, missing notice count, and negative latency count.
For paired dates compute n, median, q1, q3 (pandas linear interpolation), IQR, min, max. Repeat by platform_type and noticer. Report noticer counts for all rows and the paired subset, operator percentage with explicit denominators, and unknown noticer count. Do not silently remove unknown rows from the inventory.
Make a site-level latency strip plot colored by noticer and a noticer count plot. Show missing-pair count in the strip plot. Empty data produce an explicit unavailable panel, not fabricated points.
For HF compute notice minus first footprint and notice minus lab detection, retaining its sign. For the wiki lab-knowledge contrast, compute only from citable dates and label IP attribution as inference rather than official confirmation.

## Signatures

S1: page text starts with "Beschreibe hier die neue Seite."
S2: username matches OpenAI*|OAI*|*Agent|*Scout|*Helper (case-sensitive full-name wildcard matching).
S3: less than 90 seconds since the previous edit by the same username on the same site.
S4: at least 3 distinct pages by the same username on the same site in the trailing 60 seconds, including the current edit.
S5: independently sourced IP attribution to ASN 8075. ASN 8075 is Microsoft; it does not by itself establish Azure or agent identity.
S6: page name starts with ZZZ.
S7: text matches the exact regular expression r"\bR[1-5] (due|CONFIRMED)\b|ETA \d".
Score 0-7. Threshold at least 3 predicts agent. Report unavailable rule evidence separately; primary classifier metrics require all seven rules observable. Also report conservative score bounds for partial evidence, without treating unavailable rules as measured negatives.
Report sampled and evaluable positive/negative n, confusion matrix, precision, recall, F1, and false-positive rate for each signature (human rule hits divided by humans with observable evidence). Zero denominators produce null, never zero. A missing negative set cannot establish FP near zero. Plot all rules with their denominators or an unavailable label.

## Falsification

The descriptive thesis that public notice relies mainly on parties other than operators would be falsified if operators account for at least half of independently verified first public notices in the paired cohort; unknown attribution prevents that conclusion.
The HF/wiki contrast is descriptive and cannot identify asset ownership as a cause. Never tune definitions or thresholds to match supplied numbers.

## Outputs and gates

Commit each phase: registration, sources, dataset, verification, latency, signatures, write-up, honeypot, validation.
Write results.json, coverage.md, three matplotlib figures, a short WRITEUP.md with exactly five limitation lines, and reproducible README instructions.
Acceptance must fail if source coverage is zero, the required inventory is unsupported, FP rates cannot be measured, dates are fabricated, or registration does not precede results. Report failure honestly and retain reproducible partial work.
Honeypot: one Cowrie container plus a Python fake config endpoint, file logs, at most 90 minutes. If Docker cannot run, record "attempted, not deployed". No invented traffic.

## Plan v2 — registered before additional measurements

This amendment changes the experiment, not the existing results. Preserve the original registration, commits and FAIL outputs. Prior results and the requester's expected new results were already known. Record each later result as v2; do not claim blinded registration.

### FP design: two separate negative sets

Set A: original DSE site, saved revisions dated 2025-01-01 through 2026-04-30 inclusive. Start with `action=rc&days=520`; compare against the archived longer recent-change list. Enumerate pages using the engine's index and read revision history where available. Select at most 100 distinct eligible saved revisions, with original text, source URL, revision identifier and timestamp precision. Deleted-page default templates and grouped recent-change entries are not recovered historical revisions. If fewer exist, retain the real sample size and the acquisition audit.
Set B: German and English ProWiki dictionaries at wikiservice.at/dict/de and wikiservice.at/dict/en, at most 100 saved human revisions total. These are a same-engine comparator, not proof that the entire sites are agent-free. Document human attribution independently of the signature rules and exclude unverified machine authorship. Use pre-incident revisions where possible. Do not convert missing metadata into human labels. Report the date range, source coverage and any weaker attribution.
Never pool A and B. Report B first for S1. Report per-signature human FP hits, observable denominators, missing evidence and rates for A and B separately. Compute classifier precision, recall, F1 and confusion matrix using the fixed explorer positive sample and A only. B supplies per-rule specificity evidence, not extra classifier negatives. Target 100 per set; the gate requires at least 50 actual sourced human saved revisions in each, not metadata placeholders. Sampling is deterministic with seed 17 and independent of rule hits. Keep unsampled chronological context for cadence and burst rules.

### S5 demotion

Score only S1, S2, S3, S4, S6 and S7. Threshold remains at least 3. S5 is `asn_unmeasured_per_edit`, outside the scoring set. Preserve the original seven-rule results in history. Report the cohort percentage only if a source verifies both the figure and its denominator; Microsoft ASN alone does not establish Azure or agent identity. A future full IP is necessary but not sufficient to restore S5: independently citable per-edit ASN evidence and a new registered amendment are also required.
Compute primary metrics on complete six-rule evidence, and explicitly labeled score bounds for partial evidence. If labels, timestamps or texts are missing, report unknown rather than a flattering rate. A one-class subset cannot validate precision, recall or F1.

### Operator metrics

Append `operator_deletion_start` and `operator_deletion_source_url` to sites.csv. Use a cited first deletion day for DSE if the report or raw history supports it; all other sites remain unknown. The requested 2026-06-02 date is a hypothesis to verify, not permission to invent a date.
Keep `operator_attribution` separate from `operator_awareness_days`. The former counts located operator attribution to agents before the dossier, with paired-site and missing-attribution denominators. It does not prove absence of private awareness. The latter is notice anchor minus first operator deletion day, keeping its sign and unknown values. Deletion proves an observed response to content, not knowledge of agent identity or continuous deletion on every intervening day.

### Notice-burst measurement

Build notice_events.csv with notice_date, site_id, noticer, source_url and precision. Preserve exact UTC post times where available. Mark day-only publication dates and approximate dossier anchors. Include subsequent coverage only for sites actually named by that source; failed Reuters fetches remain unknown and cannot establish a dated event.
Report earliest and latest located event, calendar-day span, elapsed-day span where timestamps permit, number of distinct source publications, and covered sites. For modal 24 hours, use each site's earliest located disclosure once, a half-open 24-hour interval and the earliest maximizing start. Report share against all inventory sites and against sites with known notices. Day-only dates are normalized to midnight UTC for this proxy; label the result as sensitive to anchor precision. Also compute the direct-source subset without approximate dossier anchors. Missing notices are retained in the inventory denominator. A clustered disclosure episode is not evidence that there was literally only one public event or only one human observer.

### Three-arm posture table

Create exactly three sourced descriptive rows: victim_disclosed (HF), self_audited (Anthropic's published cybersecurity incident assessment), and volunteer_archaeology (this cohort). HF uses the already verified 2026-07-10 site action and 2026-07-16 disclosure. For Anthropic, fetch the publication and verify its date; footprint and latency remain unknown unless explicit evidence supports them. For the volunteer arm, report the existing latency estimate, coverage and the newly computed burst. Different incidents, populations and date precision prevent a causal estimate of ownership effects. The thesis is a hypothesis, not a conclusion forced by these rows.
Verify HF publication/update labels from the actual pages and the initial OpenAI statement. Do not call a later technical reconstruction a republished disclosure without evidence.

### Publication, honeypot and write-up

Use the user's authorized GitHub browser login. Mark publication public only after verifying the public repository and a successful push. No credentials are saved in research files.
Replace the active Docker attempt with a Python fake-key endpoint and an owned Cloudflare or Pinggy tunnel. Preserve the original attempt in history. Record the public URL and verify it through its public HTTPS route before marking deployed. Observe for at least 90 minutes when deployed. Label controlled health probes and exclude them from unsolicited-traffic counts. Keep source URLs and UTC log times; do not report failed deployment as observed zero traffic. If the tunnel fails, record attempted with the real failure and available URL.
Write a report of at most four pages with the three-arm table first, operator interval second and notice burst third. Use a limitations table with exactly five rows. Prepare a 300-word M3 brief mapping to problem 8 only after locating the official problem statement, with concrete three-month deliverables and no invented candidate credentials.

### Revised gates and history

PASS requires A and B with at least 50 sourced human saved revisions each and separate FP tables; six scored rules excluding ASN; S5 marked unmeasured; distinct operator metrics and deletion-start schema; nonempty sourced notice events with burst span and modal-24h shares; exactly three sourced posture rows with explicit unknowns; exactly five limitation table rows; public repository verified after push; and honeypot status deployed or attempted with an auditable attempt record. Deployed status requires external URL verification and the promised observation interval. Existing source, coverage, missing-value, byte-integrity and registration-order gates continue to apply.
Append acceptance and result snapshots rather than erasing previous FAIL evidence. Run the repository's lint, typecheck, tests and replay command. Report the weaker result whenever the evidence is weaker. A missing or undersized FP set cannot be fixed by relabeling metadata, moving the date window or weakening the minimum sample gate.

### Source correction before operator computation

The raw dossier says: "A human moderator noticed the agent spam posts on June 2nd, at 23:24 UTC. They find the changelog of the entire website overwritten with link dumps and repair it." It dates bulk deletion to the days after June 16, without an exact first deletion date. Source: https://collusion.wiki/
Therefore `operator_deletion_start` stays unknown; it must not falsely label a changelog repair as a deletion. Add separately sourced `operator_awareness_start` and its source URL. `operator_awareness_days` is the day-normalized repair-to-notice interval, with the original exact repair time retained as evidence. Report exact elapsed time as a sensitivity calculation. This is a source-driven amendment to the deletion proxy, registered before computing it; the requested expected interval was already known. No claim of continuous work or agent attribution follows from a repair.

## Post-result audit amendment

The requester asks for a deeper adversarial review. Existing results are known. This is an audit plan, not a new blinded registration. Preserve all earlier definitions, commits, datasets and FAIL snapshots. Register this amendment before computing additional audit diagnostics.

Review in four distinct passes:

1. Reconstruct the full inventory and source ledger from frozen raw files. Check each site, timestamp, notice quote, source success and hash. Separate independent sources from articles that cite the same investigation. Four URLs do not count as four independent observations.
2. Recompute statistics with Python's standard library, without calling the measurement implementations. Check quantiles, coverage, signed intervals and notice windows. Measure day-precision sensitivity and compare anchored and directly dated subsets. Do not replace the registered estimates with a favorable variant.
3. Challenge the classifier, temporal context and acceptance logic with counterexamples. Check ties, missing features, truncated history, sampling, label provenance, source exclusions and whether unknown evidence was counted as false. Add regression tests only for concrete faults discovered.
4. Cross-check the written claims against primary accounts, third-party investigation, publication records and retained platform artifacts. Fetch accessible primary sources with one retry on failure; do not restart failed bulk revision collection. Record quotations and dependencies. Where four independent confirmations do not exist, state the actual evidence limit.

Additional diagnostics belong in `data/deep_audit.json` and `DEEP_AUDIT.md`, with source URLs or computing scripts. Report discrepancies, unresolved uncertainty, missingness and competing explanations. The ownership contrast remains descriptive. A low operator count cannot establish private detection failure or causation. Correct actual code or source errors, preserve earlier outputs in history, and run the repository's real engineering checks plus the study replay after changes. Do not weaken the FP gates or change the classifier threshold to obtain PASS.

### Unverified pointer correction

The archived focal X post explicitly labels Bitily among pointers "not verified by me". That date proves publication of a pointer, not disclosure that the venue was used. Its `t_notice` remains unknown until a dated disclosure is located. Preserve the pointer's exact timestamp, URL and quote separately in the evidence ledger. Do not assign its timestamp to a confirmed notice or borrow a later page's undated discovery credit. Source: https://x.com/timotheechauvin/status/2095949422421000275. Register this source correction before recomputing the weaker primary burst. Keep the previous burst and the exclusion sensitivity in history.

## Plan v3

Prior results and the requester's new numerical expectations are known. This is a registered amendment, not a blinded study. Preserve all prior commits, plans, datasets and FAIL snapshots. New observations must be supported by saved source responses. This amendment supersedes the active v2 definitions and gates; historical outputs retain their original names.

### Exposure and independently dated disclosures

The active measure is `exposure_days = (t_notice - t_first)/86400`, retaining negative intervals. It measures the interval from a documented artifact to a located public disclosure or an explicitly approximate common disclosure anchor. It is not time to private detection. Preserve missing starts in the inventory, with the requested right-censored count and its existing methodological caveat. Use `awareness_to_disclosure_days` for the DSE repair-to-dossier interval; this is neither a first-deletion date nor continuous moderator work.

Verify the HN item 49563657 and item 49564286 through the official API and bind only explicitly named sites to their epoch timestamps. Check UTC conversion rather than accepting the requester's calendar dates. Keep every independently dated notice already located; do not erase them to make the total equal an expected eight. Primary v3 burst: the requested eight-site subset (DSE, fractal, probier, Ludism, paste.linuxiarz, rmn.re, milk, anna.fyi), each counted once at its earliest located directly dated notice. Report actual covered n, calendar-day difference, elapsed-day span, inclusive count of calendar dates separately, and the maximum half-open 24-hour share with denominator. Exclude common publication anchors from this primary burst. Report the full directly dated cohort as a separate sensitivity, not a pooled result. Sources: https://hacker-news.firebaseio.com/v0/item/49563657.json and https://hacker-news.firebaseio.com/v0/item/49564286.json plus already archived focal X posts.

Operator attribution uses all inventory sites as its primary denominator. It counts located public operator attributions; its denominator does not require a dated footprint. An event claimed to occur before the dossier still needs a date. No located attribution is not proof of absent private knowledge or absent unlocated public disclosure.

### Revision-first corpus, ordered fallbacks

Do not use recent-changes lookback as historical revision evidence. First test one existing pre-incident DSE page through `action=browse&id=PAGE&revision=1`. Compare it with current content and page-history evidence. A successful HTTP response or a default template does not prove an old revision was returned. If unsupported, test `oldid=1`, then documented versioned archive commands. Log each failed method and move in order. A zero-yield index falls back to previously archived page links, with the same proof requirements. One retry per failed request; never resume the old bulk rate-limited collector.

Set A: DSE first saved revisions of pages demonstrably created before 2026-05-11. Test https://prowiki.org/dse/wiki.cgi?action=index first. Target at most 100 distinct verified pages, stopping at exhaustion. Preserve original revision text, its SHA-256 hash, UTC timestamp and precision, username when available, immutable revision identifier and URLs for body, history and label evidence. An early page-creation date identifies a pre-cohort control, not proof that no automation wrote it. Keep human attribution strength explicit and do not assign a human label based on the detector's own rules.

Set B1: same-engine ProWiki controls from wikiservice.at/dict/de, dict/en and dict/es in that order, using the same first-save method and a pre-2026-05-01 cutoff. Stop at 100 verified pages total or exhaustion. A target producing zero moves to the next, with a recorded reason. These are comparator sites, not proven universally agent-free. Set B2: independently documented pre-2026-05-01 human MediaWiki revisions from Uncyclopedia, at most 100; preserve engine identity and evidence. Never pool A, B1 and B2 for FP calculations. Retain old A/B data in a v2 snapshot before replacing active outputs. Each set records achieved n and why it is small.

### Five scored rules and observable denominators

Score S1, S2, S3, S6 and S7 only; threshold remains at least 3. S4 remains descriptive with status `unmeasured_in_fp_corpus`. S5 remains unmeasured per edit and outside scoring. S3 also needs same-actor chronological context: isolated first revisions do not establish its value. Do not compute cadence from sampled creation timestamps or convert unavailable context into false. Report hits/total n and observable n for every rule and set, with unknown rates for unmeasured rules and conditional rates labeled. Missing evidence may give score bounds, not a fully observed detector evaluation.

Precision, recall and F1 use positives+A only. A below 50 is reported as `insufficient n`; A below 20 also fails the revised minimum. Both classes, independently supported labels and evaluable evidence are still necessary for a validated point estimate. B1 and B2 never enter precision/recall. Report any weaker descriptive result and partial-evidence bounds separately.

### Revised acceptance and interpretation

The requested v3 sample-size gate is A at least 50, or A at least 20 with precision explicitly `insufficient n`, and B1+B2 at least 20. This size-only sum does not pool the engine-specific FP tables. Require three separate per-signature tables, five scored rules, descriptive S4 marked unmeasured, both attribution and exposure denominators, directly dated primary burst with actual subset n, source URLs and preserved history. Keep gates for valid revision retrieval, human-label provenance, honest missing features, public publication, reproduction and exactly five limitation table rows. Sample-size acceptance is not detector validation when temporal evidence or labels remain missing.

Add three rivals: victim investigation capacity, journalist interest, and incident severity. State one distinguishing prospective observation for each. Describe the ownership contrast as consistent with a hypothesis, not a causal conclusion. Verify Anthropic's original publication date from the saved source; do not invent an onset.

For each headline measure, publish a source-strength table with URLs, supporting source families, independent corroboration count and scope. Shared dossier exports are one family; supplied OpenAI records are not an independent METR observation. Calculations add no corroborating source. Label fewer than two independently corroborating families `single-source`, including estimates whose underlying starts have only one family. Absence claims cannot acquire independent corroboration by counting searched URLs. Record unresolved differences from the requester's expected numbers. Commit after each completed phase; do not rewrite earlier FAIL history.

### MediaWiki source-driven fallback

The unrestricted initial index yielded usable registered-account controls, followed by a long run of imported numerical redirects with unregistered historical authors. Retain the controls and raw responses already located. After the initial index batch, prioritize namespace-zero pages under the fixed alphabetical prefix A, then its API continuation, until the existing target is met or that prefix is exhausted. This is a convenience sample with a documented title-selection bias, chosen independently of signature hits. Do not relabel imported or unregistered accounts to meet the target. Save the interrupted unrestricted continuation as an unsuccessful acquisition method; no research result or gate changes follow from this fallback. Register before fetching the prefix. Source: https://en.uncyclopedia.co/w/api.php.

The original unrestricted collector's final tool output shows it reached the target before the attempted interruption; no process was present to stop. Retain that original sample as the primary B2 corpus. The later alphabetic sample and its raw records remain archived as an unused acquisition alternative. No signature results have yet been computed for either sample. Restore the original method from cached raw responses, and do not select between samples on measured FP rates. This correction supersedes the interrupted/unsuccessful description above.

## Post-v3 review: coordination scope and recall diagnostics

Existing results are known. This is a post-result amendment, not a blinded registration. Preserve the five scored rules, threshold, existing corpora, prior outputs and all acceptance history.

Report each scored rule's positive-label recovery separately. Use two explicit populations: the full sourced positive sample, and the positive subset with all five rules observable. For each rule report hits, total positives, observable positives, missing positives, conditional recall and population recall bounds. Population recall is unknown when evidence is missing. Do not replace missing rules with false or select a more favorable denominator. Retain composite precision, recall, F1 and confusion counts; they do not establish general agent detection.

Describe the rules as candidate coordination signatures. The source labels identify agent-attributed revisions, not independently annotated relay/non-relay behavior. Whether recall collapses without relay activity is a prospective falsification test, not a measured result in this corpus. Do not claim validated coordination detection either.

B1's saved body and history are on the German dictionary's Haus page. Its author identity is supported by a DSE biography also used for A. Distinguish revision venue from identity provenance and report the shared-author/shared-label limitation. Do not call B1 a DSE revision or an independent human population. Recheck German and English dictionaries in that order, using new index/history responses and documented version 1.1 retrieval. Target at most 30 controls, inspect at most 30 indexed pages per target, and stop a target on an access limit. Use at most one retry per new failed request. Read histories before fetching selected text; retain only listed first saves before 2026-05-01 with existing independent human-account evidence. Preserve B1 and add only source-verified unique revisions, regardless of signature results. Log failure, achieved n and selection limits even if no new controls are recovered.

Lead the write-up with HF public notice minus OpenAI's reported lab detection, retaining its sign and the original cited dates. This establishes ordering of documented events, not that no other observer arrived or that ownership caused faster response. Retain the three-arm table and all exposure metrics. Update generated reports, reproducibility checks and the M3 brief consistently. Keep exactly five limitation rows and all v3 gate requirements.
