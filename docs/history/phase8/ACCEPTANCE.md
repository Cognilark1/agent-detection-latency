# Acceptance

Result: FAIL. Computed by `python -m analysis.acceptance`.

Coverage: 46.67%. Missing starts retained: 16.

- [x] exact_schema
- [x] source_url_every_data_row_or_explicit_unknown
- [x] unverified_local_clocks_not_fabricated_as_utc
- [x] all_explorer_sites_retained
- [x] registration_commit_before_results
- [x] coverage_printed_and_nonzero
- [x] right_censored_counted_without_dropping
- [x] per_signature_fp_fields_present
- [ ] per_signature_fp_actually_measured
- [ ] classifier_evaluated_with_human_and_agent_evidence
- [x] limitations_exactly_five_lines
- [x] short_writeup
- [x] reproduction_steps
- [x] raw_archive_byte_integrity
- [x] figures_present
- [ ] public_repository
- [ ] committed_study_pushed

A present null FP field is unavailable evidence, not a measured rate.
Engineering test success does not satisfy the missing study evidence.
Numeric provenance is recorded in acceptance.json. Source interpretation remains subject to the documented limitations.
