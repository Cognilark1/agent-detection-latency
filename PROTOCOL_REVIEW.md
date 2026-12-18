# Protocol repair review

This file records repair history. Read WRITEUP.md for measured results and PROTOCOL.md for the active design; earlier status statements below describe the historical plan.

Status: the protocol archive, PROTOCOL.md, e1.py, e2.py, rates.py, test_offline.py and its nine-commit history are not present in this checkout. The original archive location has been requested. This document does not replace the protocol or certify those deliverables.

The user supplied the controlling WRITEUP text in reply, rather than an archive path. Add new prospective protocol/harness files from the supplied specification to this checkout, preserving the existing study. Do not claim to have recovered or verified an unseen nine-commit archive. Keep the supplied observer definitions and objection paragraphs verbatim. E2 requires a future inventory of real signature units; synthetic test identifiers never become that inventory.

## Phase 10: prevalence and uncertainty

The labelled E1 design has 100 agent and 100 other-automation sessions: test prevalence 50%. Deployment prevalence 0.1% is an analytical reweight, not an observed sample. Keep the frozen operating point. Report balanced precision, reweighted point precision and precision at the negative FPR upper bound. A proposed conservative acceptance requires reweighted precision at that upper bound at least 0.80 and observed recall at least 0.50. Balanced precision cannot pass the deployment criterion.

Use the approximate one-sided 95% rule of three, min(1, 3/n), only when zero false positives were observed. For nonzero FP counts use an exact one-sided binomial upper bound. The FPR-only sensitivity holds recall fixed; it is not a joint precision confidence interval. The assumed 1% FPR illustration and the hypothetical zero-FP sensitivity are different scenarios, not the endpoints of one confidence interval.

The helper rates.py will compute these arithmetic examples and minimum negative sample size. All illustrations are explicitly unmeasured. No E1 or E2 experiment and no retrospective replay will be run locally for this review.

## Phase 11: decay control

The original signature inventory and E2 harness must be read before changing the randomization unit. A 70/30 split requires 100 real eligible units; it cannot be invented from the current five scored rules. Freeze the assignment before baseline outcomes. Keep private units out of public code and artifacts; use commitments to audit their existence.

Report paired baseline-minus-day-60 recall for published and held-back arms separately. The publication contrast is published-arm loss minus held-back-arm loss. Shared decline is consistent with time effects; arm differences can identify a publication effect only with randomized assignment, comparable probes and no leakage/interference. Neither proves evasion by itself. Preserve the four-observer table and original section 4.

## Phase 12: B1 consistency

Current results.json, data/fp_set_b1.csv and WRITEUP.md agree on B1 n=7. B1 revision bodies are on German/English dictionary wikis. The DSE biography supports author identity and is shared with A. B1 is not an independent human baseline. The old archive must be reconciled to this source-backed state, not used to overwrite newer evidence.

Once PROTOCOL.md is available, add a gate that compares all three documents' value and independence statement to the corpus. Missing or conflicting protocol evidence fails that gate. Current body/history/identity provenance is in results.json and data/dictionary_retry.json.

## Phase 13: authorisation limit

Promote this limitation to the abstract: authorisation is not a behavioural property. An identical action trace may be permitted or prohibited solely because the owner's grant differs. A passive instrument reports suspicion, not violation; deciding permission needs independent policy evidence. Preserve the existing section 4 and the statement "not a detector before E1 passes". Do not claim this is the first publication of that argument without a literature review.

Controlling retrospective files remain unchanged. The original protocol's eight sections, observer clocks, arithmetic and history cannot be verified or edited until the archive is located.

## Source-driven correction after supplied transcript

The user subsequently supplied the complete original protocol and Python code in the conversation. They are transcribed in `protocol_original/`; no original ZIP bytes or Git objects were recovered. The interim phase 10 five-rule E1 was incorrect: active E1 now retains the supplied three indicators, threshold two and F1/F2/N1/N2 strata, with coded missing evidence. The original observer table, taxonomy, arithmetic table and critique are restored and compared by the gate. Authorisation's limitation is promoted to the abstract.

The revised 70/30 E2 evaluator remains a separate follow-on needing 100 actual distinct signature families. The original three-indicator rule and 100 task–family pairs are not such an inventory. No publication or probes have occurred. Preserve the interim commits and prior documentary acceptance alongside this correction. Canonical UTF-8/LF hashes make content preservation portable while the original Windows-byte hashes remain in the ledger.

# Phases 10–13 validation

The supplied original is transcribed in `protocol_original/`. Its sandbox ZIP and reported original Git objects were not recovered. The local repository retains every prior commit, including the interim repair; the delivery bundle records this repository's actual history.

The active protocol restores the full observer table, qualitative taxonomy, arithmetic table and critique, and promotes the authorisation limit to the abstract. E1 retains three indicators, threshold two and abstention. It reports test-prevalence precision and analytical precision at 0.1%, with an FPR uncertainty guard. E2 reports separate randomized 70/30 arms and their paired loss contrast, but requires a future inventory of 100 real distinct signature families; that inventory is not supplied by the original three indicators or 100 task–family probes.

Local verification:

- Ruff: `python -m ruff check .` passed.
- Type check: `python -m mypy analysis honeypot tests e1.py e2.py rates.py protocol_gate.py test_offline.py` passed for 35 source files.
- Existing regression suite: 27 tests passed.
- Prospective suite: 20 synthetic tests passed, including CLI output, missing evidence, mismatched tasks, reused sessions, and LF/CRLF preservation.
- The previous flat report had 17 documentary checks. It is superseded by separate preservation and research statuses; the experiments remain NOT_RUN. B1 is seven revisions with shared A identity evidence. All three controlling working-byte hashes matched their recorded originals.
- Illustrative rates were regenerated; the minimum under the zero-FP rule-of-three scenario is 23,976 negatives. No E1 or E2 experiment was conducted, and no retrospective replay was run locally.

The 200-session E1 pilot cannot pass the conservative rare-prevalence gate with only 100 negatives. Documentary PASS and synthetic checks do not establish detector validity or publication-associated evasion.

The standalone delivery ZIP contains the prospective files, supplied snapshot, controlling evidence, B1 corpus and acquisition log, preservation ledger, prior protocol acceptance snapshots and a verified Git bundle. Create a virtual environment, install `requirements.txt`, then run the prospective tests and protocol gate described in PROTOCOL.md. The bundle contains the rest of the repository and its history; the standalone subset is not a complete retrospective replay checkout.

## Final correction validation

The final correction separates preservation and research gates, anchors every digest to its earlier recorded commit, aggregates fences across submissions, and states the low-recall and runnable prerequisites in the abstract. PROTOCOL_VALIDATION.md is merged here. Local Ruff and type checking passed; 27 existing tests and 21 prospective synthetic tests passed. The current report is `preservation: PASS`, `research: NOT_RUN`. Every prior recorded digest was checked against the named Git ledger; canonical content blobs and unchanged controlling working bytes were also verified. No experiments were conducted.
