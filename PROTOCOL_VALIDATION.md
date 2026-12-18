# Phases 10–13 validation

The supplied original is transcribed in `protocol_original/`. Its sandbox ZIP and reported original Git objects were not recovered. The local repository retains every prior commit, including the interim repair; the delivery bundle records this repository's actual history.

The active protocol restores the full observer table, qualitative taxonomy, arithmetic table and critique, and promotes the authorisation limit to the abstract. E1 retains three indicators, threshold two and abstention. It reports test-prevalence precision and analytical precision at 0.1%, with an FPR uncertainty guard. E2 reports separate randomized 70/30 arms and their paired loss contrast, but requires a future inventory of 100 real distinct signature families; that inventory is not supplied by the original three indicators or 100 task–family probes.

Local verification:

- Ruff: `python -m ruff check .` passed.
- Type check: `python -m mypy analysis honeypot tests e1.py e2.py rates.py protocol_gate.py test_offline.py` passed for 35 source files.
- Existing regression suite: 27 tests passed.
- Prospective suite: 20 synthetic tests passed, including CLI output, missing evidence, mismatched tasks, reused sessions, and LF/CRLF preservation.
- Protocol gate: 17 documentary checks passed. B1 is seven revisions with shared A identity evidence. All three controlling working-byte hashes match their recorded originals.
- Illustrative rates were regenerated; the minimum under the zero-FP rule-of-three scenario is 23,976 negatives. No E1 or E2 experiment was conducted, and no retrospective replay was run locally.

The 200-session E1 pilot cannot pass the conservative rare-prevalence gate with only 100 negatives. Documentary PASS and synthetic checks do not establish detector validity or publication-associated evasion.

The standalone delivery ZIP contains the prospective files, supplied snapshot, controlling evidence, B1 corpus and acquisition log, preservation ledger, prior protocol acceptance snapshots and a verified Git bundle. Create a virtual environment, install `requirements.txt`, then run the prospective tests and protocol gate described in PROTOCOL.md. The bundle contains the rest of the repository and its history; the standalone subset is not a complete retrospective replay checkout.
