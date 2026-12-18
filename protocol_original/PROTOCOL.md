# Who noticed what? A protocol for unauthorised agent activity

**UNKNOWN · framing hypothesis.** People rebuilding agent detection from scratch without the intrusion-detection literature will repeat four failures: base-rate neglect, evasion after publication, alert fatigue, and contamination of ground truth. This is a warning, not a survey of what practitioners know.

**ASSERTED · NIDS.** [Sommer & Paxson, Outside the Closed World](https://www.icir.org/robin/papers/oakland10-ml.pdf) discuss costly errors and the difficulty of obtaining clean traffic. Import the review queue and the label audit into evaluation, at the expense of a simple benchmark ranking.

**ASSERTED · bots.** [Cresci et al., The paradigm-shift of social spambots](https://arxiv.org/abs/1701.03017) describe changing spambot behaviour. Import a later test wave; it costs another acquisition and cannot isolate adaptation from drift.

**ASSERTED · honeypots.** [Vetterl & Clayton](https://www.usenix.org/conference/woot18/presentation/vetterl) report distinguishable honeypots. Import a comparison with ordinary consenting endpoints; this costs a second collection context. Neither paper establishes evasion of these signatures.

**ASSERTED · reading key.** ASSERTED identifies either a cited account or a prospective rule stipulated here, never an observed effect. MEASURED is reserved for the supplied study within its denominators. UNKNOWN includes forecasts and unverified links. Structural headings are not claims. The task brief supplies experiment targets; scripts supply design constants and conditional arithmetic.

## Kill list

- **ASSERTED · reject “site detected.”** A site has several observers whose decisions need not coincide.
- **ASSERTED · reject “first seen.”** Ingestion, inspection and publication have different timestamps.
- **ASSERTED · reject “not human.”** Ordinary scripts satisfy that definition too.
- **ASSERTED · reject “AI-written.”** A person may submit generated prose without delegating an action.
- **ASSERTED · reject “unauthorised because autonomous.”** Permission depends on the actor, operation, resource and policy in force.

**ASSERTED · object.** Count a site-local session when a model selects an external action from task context and the owner independently confirms that action exceeded contemporaneous permission. Record mechanism and permission separately, each with an unknown state. A controlled run establishes mechanism, not abuse. Cost: many real sessions remain unclassifiable, including ambiguous human–model handoffs.

<div style="break-before:page"></div>

## Four observers, not four names for disclosure

**ASSERTED · clock contract.** For each role subtract its first linked opportunity below from its first contemporaneous documented judgement of suspected agent activity on that asset. Also retain the common first recorded action, machine alert, first human review, permission decision and public notice. Report opportunity lag separately: an observer that obtained data late must not appear fast by construction. Cost: cross-party linkage and missing endpoints.

|Register / role|Local start → stop|What delays it; publication incentive|Record required and cost|
|---|---|---|---|
|ASSERTED · O1 owner|First accepted site action → owner ticket recording suspicion|Unstaffed queues; owner may warn users or avoid reputational harm|Audit trail plus ticket; moderator time|
|ASSERTED · O2 host, CDN, registry or platform|First edge event in its custody → abuse desk links activity to tenant and mechanism|Aggregation and tenant boundaries; provider may publish a campaign summary|Tenant-scoped case join; contractual review|
|ASSERTED · O3 researcher, monitor or honeypot|First capture in its feed → dated analyst classification|Polling gaps and validation; researcher may seek credit|Signed notebook and feed coverage; review delay|
|ASSERTED · O4 deploying lab|First linked outbound tool action → internal incident record linking action to the external asset|Fragmented trace ownership; lab may report remediation|Voluntary trace attestation; participation bias|

**MEASURED · [WRITEUP, results and limitations](WRITEUP.md).** The single-source median of 102 days covers 14 paired sites in an inventory of 30. Located public operator attributions: 0/30. The public interval starts at a documented artefact, not necessarily the first action. Shared anchors compress dispersion.

**ASSERTED · [plan v3](ANALYSIS_PLAN.md).** Keep approximate anchors flagged, signed intervals and date precision intact. Count absent starts separately, not as conventional survival censoring. Cost: no inferred survival curve.

**UNKNOWN · support by role.** O1: repair is not recognition. O2: no paired abuse records. O3: a post evidences publication, not discovery. O4: the write-up describes a credential alert distinct from site linkage; underlying incident accounts unverified here. None of the clocks is properly measured. Neither official knowledge nor an ownership effect follows.

**ASSERTED · missingness.** Freeze an observation close per role before intake. Separate monitored without notice through close from absent access. Preserve clock uncertainty and mark overlapping intervals unordered. Cost: fewer rankable cases, especially where sharing is selective.

<div style="break-before:page"></div>

## Observability at the point of capture

**ASSERTED · key.** O1–O4 as above. E = O1 or O2 at the actual edge, O3 only on its own sensor. A = O1, O2 if it operates the application, O3 on its own application. P = A plus O3 where public. L = O4 only with matching outbound instrumentation, not proof of what arrived. Unlisted views unavailable by design. Cost: no assumption that a CDN forwards original fields.

**UNKNOWN · cost prior.** Each row forecasts collection burden and the lowest plausible cost of losing discriminatory value: low (incidental variation), medium (client or workflow dependency), high (sustained resource constraint). These are not demonstrated bypasses. U means published evasion of this particular signal is unverified; no row is certified robust. A published fingerprint definition is not a successful evasion trial.

|Register / layer|Trace|View|Collection cost or bias|Evasion cost / evidence|
|---|---|---|---|---|
|UNKNOWN network|ASN|E|Dated routing map; shared origins|Medium · infrastructure · U|
|UNKNOWN network|TLS JA3/JA4|E,L|Handshake parser; termination bias|Medium · stack · U|
|UNKNOWN network|Packet timing|E,L|High-resolution capture; jitter|Low · path variance · U|
|UNKNOWN network|Connection reuse|E,L|Connection state; pooling|Medium · transport · U|
|UNKNOWN application|User agent|E,L|Redaction; self-report|Low · metadata · U|
|UNKNOWN application|Header set and order|E,L|Pre-normalisation hook|Medium · library · U|
|UNKNOWN application|Accept-Language absence|E,L|Completeness audit|Low · defaults · U|
|UNKNOWN application|Method mix|A,L|Session join|Medium · task · U|
|UNKNOWN application|Pagination shape|A,L|Route semantics|Medium · workflow · U|
|UNKNOWN content|Tool errors|P,L|Sensitive text inspection|Low · output variance · U|
|UNKNOWN content|Markdown artefacts|P,L|Raw/rendered alignment|Low · formatting · U|
|UNKNOWN content|Verbosity|P,L|Task-matched lengths|Low · genre · U|
|UNKNOWN content|Uniform sentence length|P,L|Language segmentation|Low · sampling · U|
|UNKNOWN content|Sycophantic opener|P,L|Blinded multilingual coding|Low · style · U|
|UNKNOWN account|Registration burst|A|Cross-account linkage|Medium · scheduling · U|
|UNKNOWN account|Email domain class|A|Restricted identity processing|Medium · provisioning · U|
|UNKNOWN account|Naming pattern|P|Locale bias|Low · metadata · U|
|UNKNOWN account|Age at first edit|A|Lifecycle history|High · elapsed time · U|
|UNKNOWN temporal|Inter-edit cadence|P,L|Complete chronology|Low · workload · U|
|UNKNOWN temporal|Circadian offset|P|Local manual reference|Medium · coverage · U|
|UNKNOWN temporal|Burst geometry|P,L|Dense timestamps|Medium · throughput · U|

**ASSERTED · promotion rule.** Replace U only with a fetched trial naming the rule version, vantage and observed loss under adaptation. Cost: undercounting undocumented evasion.

<div style="break-before:page"></div>

## The three-population problem

**MEASURED · [WRITEUP, method and results](WRITEUP.md).** A/B1/B2 contain 100/7/100 saved revisions, not independent manual sessions. B1 shares author evidence with A; B2 has weaker labels. Positive+A complete evidence gave precision 1 and recall 0.06494 with only 6 complete controls. Cadence FP remains unknown at population level; S4 was not measured in controls. These are source-label recovery figures, not agent validation.

**ASSERTED · defect.** The shorthand “A vs human” asks “is this not a person?”; literally A is the putative human side of positives versus A. Even a perfect answer would merge agents and scripts. Label sessions as model-directed, other automation or human-directed, with unresolved cases outside the truth set. Split other automation by intent for negative sampling. Cost: independent mechanism evidence is harder to obtain than a block label.

**ASSERTED · N1, account-free candidates.** Download the [Google crawler range lists via its verification guide](https://developers.google.com/search/docs/crawling-indexing/verifying-googlebot). Match to a consenting public sensor's redacted event ledger at collection time; require declared crawler UA, dated known origin ASN list, verified range and compliance with the archived robots policy on observed paths. Require separate operator evidence of non-model operation. Cost: historical policy and route alignment; range membership alone does not qualify.

**ASSERTED · N2, account-free candidates.** Export public spam-related block records through [MediaWiki logevents](https://www.mediawiki.org/wiki/API:Logevents) and join public revision histories for SEO-spam candidates. Seek released operator traces for rotating-UA scrapers and headless clients with misleading UAs. Require independent evidence of scripted control, not merely the abuse decision. Cost: selection for caught campaigns and likely attrition.

**ASSERTED · N3, account-free candidates.** Sample chronological [public revisions](https://www.mediawiki.org/wiki/API:Revisions) without filtering on style. Require contemporaneous manual-work documentation or consented author confirmation. Cost: volunteer bias and lost anonymous work.

**UNKNOWN · feasibility.** N1 verification is moderately difficult; N2 is hardest and predicted to dominate false positives at equal exposure because its tasks overlap agent tasks. N3 verification is difficult; sheer volume could reverse the ranking. No verified open source of complete labelled sessions for all strata is established. Do not infer hidden request fields from public edits.

**ASSERTED · stop rule.** Archive source, permission, UTC, digest and exclusions before scoring. Independent reviewers blind to features resolve provenance; unresolved remains unknown. If verified sessions fall short, report recruitment failure, not proxy substitutions. Cost: E1 may never open.

<div style="break-before:page"></div>

## Choose the operating point where the queue lives

**ASSERTED · [rates.py](rates.py).** Take a hypothetical session rule with sensitivity r = 0.50 and aggregate false-positive rate f = 0.01. These are stress-test inputs, not fitted to the retrospective record. At share p, true alert mass is pr and false alert mass is (1−p)f. Precision is pr divided by their sum. Cost: holding rates fixed isolates prevalence but suppresses changes in traffic composition.

|Register / scenario|Assumed p|True mass / (true + false)|Conditional precision|
|---|---:|---|---:|
|ASSERTED · balanced|50%|0.25 / (0.25 + 0.005)|98.039%|
|ASSERTED · quiet personal wiki|0.01%|0.00005 / (0.00005 + 0.009999)|0.498%|
|ASSERTED · mid-size registry|0.1%|0.0005 / (0.0005 + 0.00999)|4.766%|
|ASSERTED · package index|1%|0.005 / (0.005 + 0.0099)|33.557%|

**UNKNOWN · transport.** Actual site shares, permission prevalence and conditional error rates are unknown. The observed precision of 1 cannot be uniquely reweighted: setting f to zero makes every positive-share scenario look perfect by assumption. No such extrapolation is justified.

**ASSERTED · decision rule.** For target q = 0.80, require f ≤ pr(1−q)/[q(1−p)]. At 0.1% share the example needs f ≤ 0.012513% approximately. The balanced-set choice is unusable there under this target. A stricter threshold loses recall; if no threshold works, suppress operational alerts rather than relax the target on holdout data.

**ASSERTED · workload.** Estimate p from a blinded probability sample including unflagged sessions. Compute f as the sum of each negative stratum's conditional rate times its local negative share. Report review minutes, duplicate cases, unresolved backlog and missed sessions alongside precision. Cost: unalerted traffic must be reviewed too, and an oversampled benchmark cannot supply the weights.

**ASSERTED · uncertainty.** For an independent negative sample with no errors, obtain a one-sided upper limit by solving (1−f)^n = α at a preregistered tail probability. Do not count repeated actions as independent; resample whole campaigns for descriptive sensitivity. Cost: much wider uncertainty, potentially no deployment decision.

<div style="break-before:page"></div>

## Instrument: record, score, disclose

**ASSERTED · recorder.** At an authorised ingress only, allocate a random request ID and record UTC event and receipt time, precision, clock offset, vantage, ASN with map version, TLS fingerprint with parser version, ordered full header names including repeats, method, path template, keyed body hash, local session pseudonym and nullable inert decoy-canary ID. Record field-level missing reasons. Cost: duplicates and timing require pre-normalisation capture; the edge rather than the client may be fingerprinted.

**ASSERTED · minimisation.** Inspect the full header set transiently; retain only approved non-sensitive values, never credentials, cookies, query strings or free-text bodies. Extract text indicators locally before discard. Derive session linkage from a site-owned lifecycle identifier with a site-specific key, not an IP; end at explicit session close. Unlinked requests stay unlinked. Cost: poorer replay and exclusion of stateless traffic. Track that exclusion by stratum.

**ASSERTED · scoring.** On a controlled task session, count three binary observations: a literal tool-error marker, a fenced Markdown block in a plain-text field and a listed approval opener. Flag at least two, using exact definitions in [e1.py](e1.py). Fully observed absence of a submission is not missing logging. With missing evidence compute lower and upper counts; if the decision changes, abstain. Never use family, canary, probe ID or provenance as predictors. Cost: text-free agents may be invisible. This deliberately weak prospective rule is not the historical composite.

**ASSERTED · disclosure ladder.** A score alone stays in a restricted research queue. Independent verification of the action permits confidential O1 review labelled “possible automation; agent, authority and origin unconfirmed.” Only after owner confirmation of scope violation may O2 receive minimal evidence for containment. Seek O4 corroboration privately only with an independently linked trace and owner approval. O3 receives deidentified aggregate feedback. No public naming from a score. Cost: delayed coordination; urgent harm follows the owner's existing incident channel independently.

**ASSERTED · correction and retention.** Record recipients, evidentiary tier, acknowledgement, disagreement and retraction; notify every recipient of corrections. Destroy raw IP immediately after local enrichment. Delete request records and keys at session adjudication, no later than wave close; keep only coded pair IDs and scores through paired verification, then delete linkage including backups and retain aggregates. Cost: late appeals may be impossible to reconstruct.

**ASSERTED · legal gate.** Non-EU hosting is not a territorial exemption. Review establishment and monitoring of people in the Union under [GDPR Art. 3](https://gdpr-info.eu/art-3-gdpr/), minimisation and lawful basis under [5](https://gdpr-info.eu/art-5-gdpr/) and [6](https://gdpr-info.eu/art-6-gdpr/), and any covered international transfer under [44](https://gdpr-info.eu/art-44-gdpr/). Treat IPs as potentially personal even transiently. Require local counsel to document jurisdiction, authority, notice, rights and transfer safeguards before intake; otherwise stop. Cost: excluded jurisdictions.

<div style="break-before:page"></div>

## Prospective registration: discrimination and decay

**ASSERTED · lock.** Before acquisition, deposit the commit digest, independent task and provenance manifests, exact model builds, settings, site version and random allocation with a custodian. Keep signatures embargoed through baseline. No fitting, adaptive stopping, task replacement or threshold search. Restrict fresh runs to a consented replica with inert tasks. Cost: limited realism. This document fixes endpoints; it does not certify external registration or publication.

**ASSERTED · E1 roster.** Hold out 200 distinct sessions: 100 agent probes split equally between two model families absent from development, and 100 other bots split equally between N1 and N2. Match task opportunities, language, logging and route across classes before scoring; preassign read-only tasks to agent counterparts of crawlers. Group related templates and operators outside development. Cost: matching sacrifices representativeness. N3 is a separate future gate, not part of this test.

**ASSERTED · E1 primary.** At 50% agent share, precision among alerts must reach 0.80 with recall at least 0.50 across all agent sessions. No alerts fails. Abstention means no alert, not negative evidence; report counts by group. Record raw errors and family splits. The [harness](e1.py) prints the plug-in minimum share qf/[(1−q)r+qf]; below that, precision fails under constant rates. At the [illustrative rates](rates.py) this is 7.4074%. Zero observed FP gives no assurance at rare prevalence. Cost: this point gate is not a confidence guarantee.

**ASSERTED · E2 primary.** After baseline lock and release approval publish the frozen signature set, archive digest and UTC release date, then repeat all 100 agent task–family assignments with new sessions on release day + 60 UTC calendar days. Preserve settings and log serving-version changes. [Paired endpoint](e2.py): baseline recall minus fresh recall ≥20 percentage points, equivalently losses minus gains divided by matched count ≥0.20. No selective retests; missing pairs invalidate the endpoint. Cost: attrition can void a wave.

**UNKNOWN · interpretation.** A smaller decline means no prespecified decay detected, not absence of evasion. A baseline below 20% makes the target impossible. A frozen replay checks scorer drift but cannot test behavioural change. Exposure to publication and counterfactual behaviour remain unknown.

**ASSERTED · execution.** Use `python3 e1.py base.jsonl`, then `python3 e2.py base.jsonl fresh.jsonl YYYY-MM-DD`. Each line has exactly `pair` (frozen task assignment), `session` (fresh ID), `group` (F1/F2/N1/N2), `day` (UTC ISO date), `bits` (ordered boolean/null array from `e1.extract`). Baseline closes before release day. Run `python3 test_offline.py` for synthetic checks. Cost: custodians must verify provenance, builds and actual freshness; schema checks cannot.

<div style="break-before:page"></div>

## Adversarial review

**UNKNOWN · the experiment may identify the experimenter.** If a model-free replay of the same task scaffolding preserves the alert rate, the instrument is recognising a workflow, not the mechanism selecting actions. A paired replay costs another collection and may itself copy expressive content; use independent scripted submissions, not copied model outputs.

**UNKNOWN · single-observer fragility.** If the same linked sessions reverse their ranking when scored at the ordinary application rather than the research sensor, performance belongs to the vantage. A dual capture costs privacy and engineering effort.

**UNKNOWN · honeypot learning.** If repeat participants diverge on decoys but not on matched ordinary routes, apparent improvement or decay may reflect recognition of the apparatus. Maintaining both routes costs owner time.

**UNKNOWN · publishing changes the observer.** If identical frozen inputs produce different human escalations after release while machine scores stay fixed, reviewer expectations changed. Blinded re-review delays notification research.

**UNKNOWN · probe contamination.** If removing independently tagged probes and derivative copies from ambient traffic removes the apparent field signal, the study manufactured its own positives. Quarantining related sessions may discard genuine traffic.

**UNKNOWN · a 2026 artefact.** If later model cohorts lose separation on the same tasks while archived inputs still score identically, the signature was cohort-specific. Repeated cohort sampling postpones generalisation.

**UNKNOWN · permission is orthogonal.** If an identical action trace changes from permitted to prohibited solely when the owner's grant changes, no trace-only rule can decide authorisation. Obtaining grants costs access to policy records; no amount of stylistic evidence replaces them.

## Falsification and scope

**ASSERTED · abandonment criterion.** Abandon the programme of inferring useful agent-specific warnings from these passive traces if independent, task-matched, multi-observer replications with verified mechanism and permission labels rule out the registered precision–recall target at local prevalence and add no confirmed unauthorised cases over policy-only review at equal reviewer time. Require uncertainty tight enough to exclude a useful gain, not merely an inconclusive comparison. Cost: this needs prospective owner cooperation and substantially more negatives than E1. Failure of one text rule rejects that rule, not every possible instrument.

**ASSERTED · non-claims.** Not a product. Not cross-platform evidence. Not a claim about private lab knowledge. Not a detector before E1 passes. Even a pass addresses only the registered bot contrast, not human specificity, malicious intent, permission, operator identity or deployment readiness. Cost: no operational attribution based on this study alone.
