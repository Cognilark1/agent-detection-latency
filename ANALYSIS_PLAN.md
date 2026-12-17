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
