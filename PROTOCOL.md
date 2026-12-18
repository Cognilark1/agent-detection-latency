# Prospective incident-observation protocol

Status: newly added from the supplied specification and controlling evidence. The earlier protocol archive and its claimed nine phase commits were not supplied. This file does not certify that unseen archive.

E1_STATUS: not_conducted
E2_STATUS: not_conducted
B1_N: 7
B1_INDEPENDENCE: shared_author_identity_with_A; not_independent_human_baseline

## 1. Abstract and scope

Build an incident recorder with separate observation clocks, then test discrimination from other automation and signature decay. The retrospective median measures public exposure, not private detection. The prospective experiments have no collected observations. The deliverables are a protocol and offline harnesses. [Controlling evidence](WRITEUP.md).

## 2. The four observer clocks

| Observer | Clock starts | Clock stops |
| --- | --- | --- |
| O1 — Asset owner | First accepted site action | Owner records suspicion of agent activity |
| O2 — Intermediary | First linked event in intermediary custody | Abuse team links activity to tenant and mechanism |
| O3 — Third-party observer | First capture in its observation feed | Analyst records a dated classification |
| O4 — Deploying lab | First linked outbound tool action | Internal incident record links activity to the external asset |

MEASURED: The retrospective study measures none of these clocks properly. Its 102-day median concerns public exposure across 14 paired sites, not private detection latency. Unknown private clocks remain unknown. [Evidence](WRITEUP.md); [data](results.json).

## 3. E1 — discrimination and the operating point

The labelled pilot has 200 held-out sessions: 100 controlled agent sessions and 100 other-automation sessions. Its test prevalence is 50%. Match each agent session with model-free automation performing the same task scaffolding. Label identity and policy grants independently of the scored signatures. This is a convenience pilot, not a power-derived deployment sample. [Harness](e1.py).

Select the operating point using a separate development set reweighted to deployment prevalence 0.1%, before inspecting held-out outcomes. Freeze its threshold, signature hash, selection prevalence, UTC time and calibration source. The harness rejects test-derived calibration, mixed signature hashes, duplicate sessions and missing label or policy evidence. Scores belong to the five candidate retrospective rules; this does not establish that the rules identify agents.

H1 point targets: analytical precision at 0.1% at least 0.80, and recall at least 0.50. Both must hold at the frozen point. Report test-prevalence precision separately; it never passes the deployment criterion. Also report precision at the upper FPR bound. The full E1 gate requires this conservative reweighted figure at least 0.80. This is a stronger evidence guard, not permission to select a different threshold after the test.

The 200 sessions are the labelled set. The 0.1% figure is an analytical reweight, not a sampled prevalence. Transport requires unchanged class-conditional rates. The pilot's negative sample cannot justify the full deployment gate under the FPR uncertainty bound; an adequately sized follow-on needs a new plan before collection. E1 has not passed. Not a detector before E1 passes.

Input JSON contains `sessions` and `frozen_operating_point`. A session has `session_id`, `pair_id`, `label`, `score`, `signature_sha256`, `captured_utc`, `source_url`, `label_source_url`, `policy_grant_source_url`. The frozen point has `threshold`, `signature_sha256`, `selection_prevalence`, `frozen_utc`, `calibration_source_url`, `heldout_used_for_selection=false`. Other automation is a comparator class, not a claim that it is unauthorized.

## 4. Strongest objection against the programme

The experiment may identify the experimenter.

If independent, model-free reproduction of the same task scaffolding preserves the alert rate, the instrument is recognising a workflow rather than the mechanism selecting actions.

There is a deeper identification problem: authorisation is not a behavioural property. An identical action trace can be permitted or prohibited solely because the owner's grant differs. No passive behavioural classifier can resolve that distinction without independent policy evidence.

## 5. Base rate, uncertainty and sample size

ASSERTED: illustrative assumptions, not empirical estimates — recall 50%, false-positive rate 1%. [Arithmetic](rates.py); [reproducible output](protocol_rates.json).

| Scenario | Assumed agent share | Precision |
| --- | --- | --- |
| Balanced evaluation | 50% | 98.039% |
| Quiet personal wiki | 0.01% | 0.498% |
| Mid-size registry | 0.1% | 4.766% |
| Package index | 1% | 33.557% |

Precision = prevalence × recall / (prevalence × recall + (1 − prevalence) × FPR). At 0.1% the illustration is 0.0005 / (0.0005 + 0.00999) = 4.766%. At these fixed illustrative rates, the 80% precision target requires prevalence at least 7.4074%. Historical precision 1.0 cannot become deployment precision without an independently supported FPR. [Evidence](WRITEUP.md).

In a separate hypothetical case with zero FP among 100 negatives, the approximate one-sided 95% rule-of-three upper FPR is 3/100 = 3%. Holding recall at 50%, reweighted precision at that bound is 0.0005 / (0.0005 + 0.02997) = 1.641%. The zero-FP point estimate would instead give 100% precision. The 1.641% sensitivity and the assumed 4.766% scenario are not one confidence interval. No zero-FP E1 sample has been collected.

Use rule of three only with zero FP; for nonzero counts the harness uses an exact one-sided binomial upper bound. This bounds FPR while holding recall fixed, not a joint precision interval. At recall 50% and prevalence 0.1%, reaching precision 80% requires FPR at most 0.0125125%. Zero-FP rule-of-three justification needs at least 23,976 negatives. Exact rational arithmetic avoids a floating-point ceiling error. This conditional calculation is not a power analysis or a guarantee of such low FPR. [Script](rates.py).

## 6. E2 — paired decay with a held-back arm

This future experiment requires an inventory of 100 real, distinct signature-family units with eligibility sources and frozen hash commitments. The inventory does not exist here. The current five public rules cannot be renamed as 100 independent signatures. Synthetic fixture units are not candidates or observations. No E2 publication has occurred. [Harness](e2.py).

Before baseline outcomes, randomize the inventory with frozen seed 17: publish 70 units and hold back 30. Freeze the assignment, signatures and publication UTC time. Keep held-back bodies out of public code, appendices and agent-accessible artifacts. Commitments can establish existence without exposing patterns. Matched families must not share an exposed underlying signal across arms; hashes alone do not prove semantic independence or absence of leakage.

For every unit collect a controlled-agent baseline before publication and a fresh matched probe in the UTC interval [publication + 60 days, publication + 61 days). Keep task, model and signature fixed within the pair. Independently label agent identity and owner grant. Missing or duplicate pairs make the complete-pair endpoint unavailable; never discard them to increase apparent decay.

Report exactly two arm rows: n, baseline recall, day-60 recall and paired absolute recall loss. The primary contrast is published-arm loss minus held-back-arm loss. Revised H2 requires published-arm loss at least 20 percentage points and the publication contrast at least 20 percentage points. A smaller contrast means prespecified publication-associated decay was not observed. It does not establish that evasion is absent.

The contrast estimates publication effects only under randomized comparability, no interference and verified exposure separation. Decline in both arms is consistent with time effects; the held-back loss is a time-effect proxy under those assumptions. Neither an arm decline nor an arm difference alone proves evasion. Use exact fractions for threshold comparisons. This follow-on inventory is not a claim that E1 validated a larger detector.

Input JSON contains `registry` and `observations`. Registry: `units`, `seed`, `assignment`, `frozen_utc`, `publication_utc`, `publication_source_url`, `held_back_exposed=false`. Units: `unit_id`, `family_id`, `signature_sha256`, `eligibility_source_url`. Observations: `unit_id`, `task_id`, `baseline_utc`, `followup_utc`, `baseline_alert`, `followup_alert`, `baseline_model`, `followup_model`, `signature_sha256`, `baseline_source_url`, `followup_source_url`, `agent_label_source_url`, `policy_grant_source_url`.

## 7. Controlling evidence and acceptance

B1 contains 7 dictionary revisions. A/B1 share author and identity evidence. B1 is not an independent human baseline. Its German/English dictionary body URLs and its DSE biography URL have different roles. Do not replace current evidence with an older one-row archive. [Results](results.json); [write-up](WRITEUP.md); [corpus](data/fp_set_b1.csv); [retry](data/dictionary_retry.json).

The protocol consistency gate must fail when the B1 count or independence claims disagree across PROTOCOL.md, WRITEUP.md and results.json. Preserve the controlling files and retrospective history; this repair does not rerun retrospective measurements. Research gates, synthetic test success and actual experiment success are separate states.

Run `python protocol_gate.py --output protocol_acceptance.json`. This checks the corpus, three documents and the controlling-file hashes in [protocol_evidence.json](protocol_evidence.json). PASS means documentary consistency, not that either experiment passed.

External preregistration, E2 signature publication and live probe collection have not occurred. Evasion costs are hypotheses; no operational bypass was tested. These signatures do not establish private lab knowledge, permission or cross-platform validity.

## 8. Reproduce and preserve

Python only. The harnesses read supplied files; they never start agents, publish signatures or probe a site. No E1/E2 observation file is supplied. Synthetic tests are explicitly marked and excluded from research data.

```powershell
.venv\Scripts\python.exe rates.py --output protocol_rates.json
.venv\Scripts\python.exe -m unittest test_offline -v
.venv\Scripts\python.exe e1.py --input E1_INPUT.json --output E1_OUTPUT.json
.venv\Scripts\python.exe e2.py --input E2_INPUT.json --output E2_OUTPUT.json
```

The last two commands require real input files and are not run for validation. Preserve WRITEUP.md, ANALYSIS_PLAN.md and results.json separately in any archive. Verify its Git bundle against actual local history; never claim an unseen nine-commit history was recovered.

Not a product. Not cross-platform validation. Not evidence of private lab knowledge. Not a detector before E1 passes.
