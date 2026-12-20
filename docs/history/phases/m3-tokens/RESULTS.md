# M3 required-expression and source verification

The registered exact 300-word rule is unchanged. WGA tournament expressions belong to WGA; E1/E2 retain their own statuses. The map is pinned to its actual v3.3 publication commit and blob, while source_commit identifies the earlier v3.2 source on archive/pre-hardening.

## ruff

```text
D:\code\agent-detection-latency\.venv\Scripts\python.exe -m ruff check .
All checks passed!

exit: 0
```

## mypy

```text
D:\code\agent-detection-latency\.venv\Scripts\python.exe -m mypy analysis honeypot tests experiments e1.py e2.py rates.py protocol_gate.py test_offline.py
Success: no issues found in 87 source files

exit: 0
```

## unittest

```text
D:\code\agent-detection-latency\.venv\Scripts\python.exe -m unittest discover -s tests -v
test_error_field_presence_and_script_results (test_capability.CapabilityTests.test_error_field_presence_and_script_results) ... ok
test_positive_and_negative_controls_pass (test_capability.CapabilityTests.test_positive_and_negative_controls_pass) ... ok
test_structured_error_does_not_require_a_literal_marker (test_capability.CapabilityTests.test_structured_error_does_not_require_a_literal_marker) ... ok
test_wrong_positive_control_fails (test_capability.CapabilityTests.test_wrong_positive_control_fails) ... ok
test_expanded_focal_links_and_duplicate_ssr_copies (test_deep_audit.DeepAuditTests.test_expanded_focal_links_and_duplicate_ssr_copies) ... ok
test_gate_rejects_impossible_and_naive_revision_clocks (test_deep_audit.DeepAuditTests.test_gate_rejects_impossible_and_naive_revision_clocks) ... ok
test_operator_attribution_is_not_just_first_noticer (test_deep_audit.DeepAuditTests.test_operator_attribution_is_not_just_first_noticer) ... ok
test_reply_marker_is_not_bound_to_focal_timestamp (test_deep_audit.DeepAuditTests.test_reply_marker_is_not_bound_to_focal_timestamp) ... ok
test_tied_burst_does_not_depend_on_revision_id_order (test_deep_audit.DeepAuditTests.test_tied_burst_does_not_depend_on_revision_id_order) ... ok
test_unknown_page_keeps_minute_burst_indeterminate (test_deep_audit.DeepAuditTests.test_unknown_page_keeps_minute_burst_indeterminate) ... ok
test_unverified_pointer_does_not_exclude_confirmed_section (test_deep_audit.DeepAuditTests.test_unverified_pointer_does_not_exclude_confirmed_section) ... ok
test_equal_replay_preserves_crlf_bytes_and_rejects_differences (test_frozen_replay.FrozenReplayTests.test_equal_replay_preserves_crlf_bytes_and_rejects_differences) ... ok
test_variance_identity_and_resolution (test_identifiability.IdentificationTests.test_variance_identity_and_resolution) ... ok
test_burst_boundary_and_username_site_isolation (test_measurement.MeasurementTests.test_burst_boundary_and_username_site_isolation) ... ok
test_fp_denominators_and_undefined_metrics (test_measurement.MeasurementTests.test_fp_denominators_and_undefined_metrics) ... ok
test_minute_rounding_cannot_prove_cadence (test_measurement.MeasurementTests.test_minute_rounding_cannot_prove_cadence) ... ok
test_missing_context_is_not_a_measured_negative (test_measurement.MeasurementTests.test_missing_context_is_not_a_measured_negative) ... ok
test_rule_evidence_and_bounds (test_measurement.MeasurementTests.test_rule_evidence_and_bounds) ... ok
test_signed_and_missing_latency (test_measurement.MeasurementTests.test_signed_and_missing_latency) ... ok
test_timing_uses_full_context_and_strict_cadence (test_measurement.MeasurementTests.test_timing_uses_full_context_and_strict_cadence) ... ok
test_boolean_inputs_and_unique_membership_required (test_recall_v5.ProportionalTests.test_boolean_inputs_and_unique_membership_required) ... ok
test_integration_keeps_research_failure_and_old_numbers (test_recall_v5.ProportionalTests.test_integration_keeps_research_failure_and_old_numbers) ... ok
test_missing_rules_leave_the_denominator (test_recall_v5.ProportionalTests.test_missing_rules_leave_the_denominator) ... ok
test_post_hoc_artifacts_replay_without_replacing_session_e1 (test_recall_v5.ProportionalTests.test_post_hoc_artifacts_replay_without_replacing_session_e1) ... ok
test_s6_does_not_increase_the_four_rule_score (test_recall_v5.ProportionalTests.test_s6_does_not_increase_the_four_rule_score) ... ok
test_two_is_a_floor_and_insufficient_observation_abstains (test_recall_v5.ProportionalTests.test_two_is_a_floor_and_insufficient_observation_abstains) ... ok
test_actual_four_page_artifact_and_two_prospective_paragraphs (test_report_layout_v6.ReportLayoutTests.test_actual_four_page_artifact_and_two_prospective_paragraphs) ... ok
test_markdown_cells_and_escaped_text_are_rendered (test_report_layout_v6.ReportLayoutTests.test_markdown_cells_and_escaped_text_are_rendered) ... ok
test_pdf_count_excludes_pages_collection (test_report_layout_v6.ReportLayoutTests.test_pdf_count_excludes_pages_collection) ... ok
test_history_is_not_creation_body (test_rev1_semantics.RevisionSemanticsTests.test_history_is_not_creation_body) ... ok
test_recorded_responses_replay_without_network (test_rev1_semantics.RevisionSemanticsTests.test_recorded_responses_replay_without_network) ... ok
test_text_hash_input_decodes_entities_and_line_endings (test_rev1_semantics.RevisionSemanticsTests.test_text_hash_input_decodes_entities_and_line_endings) ... ok
test_content_clock_ignores_role_event_and_errors_remain_counted (test_runtime.RuntimeTests.test_content_clock_ignores_role_event_and_errors_remain_counted) ... ok
test_engine_missing_is_distinct_from_zero_and_needs_provenance (test_runtime.RuntimeTests.test_engine_missing_is_distinct_from_zero_and_needs_provenance) ... ok
test_export_failure_is_retained_and_recorder_drains (test_runtime.RuntimeTests.test_export_failure_is_retained_and_recorder_drains) ... ok
test_goodput_requires_quality_and_counts_failed_requests (test_runtime.RuntimeTests.test_goodput_requires_quality_and_counts_failed_requests) ... ok
test_metrics_keep_failures_and_missing_is_not_zero (test_runtime.RuntimeTests.test_metrics_keep_failures_and_missing_is_not_zero) ... ok
test_otlp_fanout_keeps_identical_trace_ids (test_runtime.RuntimeTests.test_otlp_fanout_keeps_identical_trace_ids) ... ok
test_replay_rejects_inconsistent_fixture_and_preserves_output (test_runtime.RuntimeTests.test_replay_rejects_inconsistent_fixture_and_preserves_output) ... ok
test_timeline_counts_parallel_overlap_once (test_runtime.RuntimeTests.test_timeline_counts_parallel_overlap_once) ... ok
test_all_byte_split_positions_preserve_utf8_bom_and_crlf_events (test_runtime_adversarial.AdversarialRuntimeTests.test_all_byte_split_positions_preserve_utf8_bom_and_crlf_events) ... ok
test_attribute_values_must_be_valid_otlp_scalars (test_runtime_adversarial.AdversarialRuntimeTests.test_attribute_values_must_be_valid_otlp_scalars) ... ok
test_benchmark_retains_unexpected_failed_primary_attempts (test_runtime_adversarial.AdversarialRuntimeTests.test_benchmark_retains_unexpected_failed_primary_attempts) ... ok
test_close_is_idempotent_without_hanging (test_runtime_adversarial.AdversarialRuntimeTests.test_close_is_idempotent_without_hanging) ... ok
test_duplicate_span_ids_and_reversed_intervals_are_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_duplicate_span_ids_and_reversed_intervals_are_rejected) ... ok
test_engine_conversion_must_not_overflow (test_runtime_adversarial.AdversarialRuntimeTests.test_engine_conversion_must_not_overflow) ... ok
test_eof_without_terminal_marker_is_not_complete (test_runtime_adversarial.AdversarialRuntimeTests.test_eof_without_terminal_marker_is_not_complete) ... ok
test_http_incomplete_read_is_a_retained_failure (test_runtime_adversarial.AdversarialRuntimeTests.test_http_incomplete_read_is_a_retained_failure) ... ok
test_invalid_collector_ack_is_accounted_without_crashing (test_runtime_adversarial.AdversarialRuntimeTests.test_invalid_collector_ack_is_accounted_without_crashing) ... ok
test_live_bare_cr_delimiters_dispatch_before_eof (test_runtime_adversarial.AdversarialRuntimeTests.test_live_bare_cr_delimiters_dispatch_before_eof) ... ok
test_metrics_reject_negative_or_nonfinite_durations (test_runtime_adversarial.AdversarialRuntimeTests.test_metrics_reject_negative_or_nonfinite_durations) ... ok
test_multiline_event_is_joined_before_json_decoding (test_runtime_adversarial.AdversarialRuntimeTests.test_multiline_event_is_joined_before_json_decoding) ... ok
test_new_spans_after_close_are_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_new_spans_after_close_are_rejected) ... ok
test_nonpositive_capacity_is_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_nonpositive_capacity_is_rejected) ... ok
test_orphan_trace_is_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_orphan_trace_is_rejected) ... ok
test_parallel_branches_at_different_depths_overlap (test_runtime_adversarial.AdversarialRuntimeTests.test_parallel_branches_at_different_depths_overlap) ... ok
test_terminal_marker_stops_content_consumption (test_runtime_adversarial.AdversarialRuntimeTests.test_terminal_marker_stops_content_consumption) ... ok
test_writer_flush_failure_is_reported_and_close_finishes (test_runtime_adversarial.AdversarialRuntimeTests.test_writer_flush_failure_is_reported_and_close_finishes) ... ok
test_name_removed_score_survives_name_mutation (test_selection_v6.SelectionTests.test_name_removed_score_survives_name_mutation) ... ok
test_recorded_ablation_replays_and_remains_separate_from_E1 (test_selection_v6.SelectionTests.test_recorded_ablation_replays_and_remains_separate_from_E1) ... ok
test_unknown_name_is_not_silent_negative (test_selection_v6.SelectionTests.test_unknown_name_is_not_silent_negative) ... ok
test_same_corpus_replay_is_not_replication (test_source_tiers_v6.SourceTierTests.test_same_corpus_replay_is_not_replication) ... ok
test_three_tier_ledger_replays_and_preserves_values (test_source_tiers_v6.SourceTierTests.test_three_tier_ledger_replays_and_preserves_values) ... ok
test_urls_and_one_confirmed_endpoint_do_not_upgrade_the_claim (test_source_tiers_v6.SourceTierTests.test_urls_and_one_confirmed_endpoint_do_not_upgrade_the_claim) ... ok
test_km_no_median_and_negative_duration (test_uncertainty.UncertaintyTests.test_km_no_median_and_negative_duration) ... ok
test_km_tied_events_use_risk_before_censoring (test_uncertainty.UncertaintyTests.test_km_tied_events_use_risk_before_censoring) ... ok
test_wilson_exposes_small_perfect_sample_and_absent_precision (test_uncertainty.UncertaintyTests.test_wilson_exposes_small_perfect_sample_and_absent_precision) ... ok
test_archive_clock_is_original_ts_not_rcs_checkout_date (test_v2.V2Tests.test_archive_clock_is_original_ts_not_rcs_checkout_date) ... ok
test_asn_cannot_change_six_rule_score (test_v2.V2Tests.test_asn_cannot_change_six_rule_score) ... ok
test_fp_sets_are_not_pooled_and_unknown_not_zero (test_v2.V2Tests.test_fp_sets_are_not_pooled_and_unknown_not_zero) ... ok
test_gate_rejects_undersized_or_unsourced_human_sets (test_v2.V2Tests.test_gate_rejects_undersized_or_unsourced_human_sets) ... ok
test_initial_revision_uses_description_metadata (test_v2.V2Tests.test_initial_revision_uses_description_metadata) ... ok
test_modal_window_is_half_open_and_deduplicates_sites (test_v2.V2Tests.test_modal_window_is_half_open_and_deduplicates_sites) ... ok
test_probes_and_other_attempts_do_not_enter_traffic_metrics (test_v2.V2Tests.test_probes_and_other_attempts_do_not_enter_traffic_metrics) ... ok
test_descriptive_burst_cannot_change_five_rule_prediction (test_v3.V3Tests.test_descriptive_burst_cannot_change_five_rule_prediction) ... ok
test_missing_footprint_does_not_exclude_operator_attribution (test_v3.V3Tests.test_missing_footprint_does_not_exclude_operator_attribution) ... ok
test_nonexistent_version_caption_does_not_supply_revision (test_v3.V3Tests.test_nonexistent_version_caption_does_not_supply_revision) ... ok
test_per_rule_recall_keeps_unknowns_and_excludes_humans (test_v3.V3Tests.test_per_rule_recall_keeps_unknowns_and_excludes_humans) ... ok
test_population_fp_is_unknown_when_cadence_missing (test_v3.V3Tests.test_population_fp_is_unknown_when_cadence_missing) ... ok
test_v3_corpus_rejects_forged_body_and_wrong_engine (test_v3.V3Tests.test_v3_corpus_rejects_forged_body_and_wrong_engine) ... ok
test_b1_is_a_single_identified_author_and_not_a_population (test_v5_report.ReportTests.test_b1_is_a_single_identified_author_and_not_a_population) ... ok
test_interpretation_is_additive_and_idempotent (test_v5_report.ReportTests.test_interpretation_is_additive_and_idempotent) ... ok
test_limitations_gate_ignores_table_whitespace_but_rejects_missing_rows (test_v5_report.ReportTests.test_limitations_gate_ignores_table_whitespace_but_rejects_missing_rows) ... ok
test_negative_interval_keeps_sign_and_event_scopes (test_v5_report.ReportTests.test_negative_interval_keeps_sign_and_event_scopes) ... ok
test_negative_spec_example_is_front_page_and_later_interpretation (test_v5_report.ReportTests.test_negative_spec_example_is_front_page_and_later_interpretation) ... ok
test_table_compaction_preserves_cells_and_numbers_within_report_limit (test_v5_report.ReportTests.test_table_compaction_preserves_cells_and_numbers_within_report_limit) ... ok

----------------------------------------------------------------------
Ran 86 tests in 3.765s

OK

exit: 0
```

## test_offline

```text
D:\code\agent-detection-latency\.venv\Scripts\python.exe -m unittest test_offline -v
test_synthetic_e1_cli_writes_failure_with_both_precision_views (test_offline.CLITests.test_synthetic_e1_cli_writes_failure_with_both_precision_views) ... ok
test_synthetic_e2_cli_reports_two_arms (test_offline.CLITests.test_synthetic_e2_cli_reports_two_arms) ... ok
test_abstention_stays_in_denominators_and_reports_stratum (test_offline.E1Tests.test_abstention_stays_in_denominators_and_reports_stratum) ... ok
test_balanced_precision_does_not_pass_deployment_gate (test_offline.E1Tests.test_balanced_precision_does_not_pass_deployment_gate) ... ok
test_frozen_point_and_duplicate_or_missing_evidence (test_offline.E1Tests.test_frozen_point_and_duplicate_or_missing_evidence) ... ok
test_incomplete_roster_cannot_pass_and_dates_are_checked (test_offline.E1Tests.test_incomplete_roster_cannot_pass_and_dates_are_checked) ... ok
test_original_extractor_and_unknown_evidence (test_offline.E1Tests.test_original_extractor_and_unknown_evidence) ... ok
test_zero_observed_fp_cannot_certify_low_base_rate_precision (test_offline.E1Tests.test_zero_observed_fp_cannot_certify_low_base_rate_precision) ... ok
test_changed_task_and_reused_session_cannot_masquerade_as_pair (test_offline.E2Tests.test_changed_task_and_reused_session_cannot_masquerade_as_pair) ... ok
test_equal_time_decay_does_not_establish_publication_decay (test_offline.E2Tests.test_equal_time_decay_does_not_establish_publication_decay) ... ok
test_leakage_missing_pairs_and_changed_signatures_fail (test_offline.E2Tests.test_leakage_missing_pairs_and_changed_signatures_fail) ... ok
test_randomization_is_deterministic_seventy_thirty (test_offline.E2Tests.test_randomization_is_deterministic_seventy_thirty) ... ok
test_twenty_point_boundary_uses_exact_paired_fractions (test_offline.E2Tests.test_twenty_point_boundary_uses_exact_paired_fractions) ... ok
test_missing_documents_do_not_change_research_not_run (test_offline.ProtocolTests.test_missing_documents_do_not_change_research_not_run) ... ok
test_old_one_row_archive_or_independence_claim_fails (test_offline.ProtocolTests.test_old_one_row_archive_or_independence_claim_fails) ... ok
test_protocol_gate_portable_line_endings_and_preservation (test_offline.ProtocolTests.test_protocol_gate_portable_line_endings_and_preservation) ... ok
test_synthetic_artifacts_cannot_upgrade_research_status (test_offline.ProtocolTests.test_synthetic_artifacts_cannot_upgrade_research_status) ... ok
test_exact_minimum_avoids_float_ceiling_off_by_one (test_offline.RateTests.test_exact_minimum_avoids_float_ceiling_off_by_one) ... ok
test_given_base_rate_arithmetic (test_offline.RateTests.test_given_base_rate_arithmetic) ... ok
test_invalid_counts_and_undefined_precision (test_offline.RateTests.test_invalid_counts_and_undefined_precision) ... ok
test_nonzero_fp_uses_exact_binomial_not_rule_of_three (test_offline.RateTests.test_nonzero_fp_uses_exact_binomial_not_rule_of_three) ... ok
test_zero_fp_bound_and_distinct_precision_scenario (test_offline.RateTests.test_zero_fp_bound_and_distinct_precision_scenario) ... ok

----------------------------------------------------------------------
Ran 22 tests in 0.438s

OK

exit: 0
```

## Offline brief and source checks

```json
{
  "state": "CURRENT",
  "supersedes": {
    "path": "docs/history/phases/m3-wga/brief_verification.json",
    "sha256": "ebf1f45e78a0711c8b3e5f52d68dd72b1ac7489032d0a17582c3c224060ab241"
  },
  "brief": {
    "path": "M3_BRIEF.md",
    "sha256": "31b79a5dc9d8303a73e6ff94f7cc5aae289d3b27707e2b5a1d65f39bee27b98d"
  },
  "previous_brief": {
    "path": "docs/history/phases/m3-tokens/M3_BRIEF_before.md",
    "sha256": "5813937b9cf9c316237b14d69f94aec904a38eb49b0eb27db388276df511b5de"
  },
  "previous_brief_commit": "fee09c9beaed712a8d91a6314f0c7fe0ecf233ce",
  "word_budget": {
    "source": "analysis/acceptance.py:244",
    "criterion": "len(brief.split()) == 300",
    "external_form_limit": "UNRECORDED"
  },
  "total_words": 300,
  "wga_paragraph_words": 78,
  "required_wga_expressions": {
    "FAIL/TIE": true,
    "exit 1": true,
    "360/180": true,
    "latency limb unstable": true,
    "X9": true,
    "L3": true,
    "equivalence remains unconfirmed": true
  },
  "wga_source": {
    "repository": "../wga",
    "commit": "d539c7333f6afc1951c8c3e25728a10e22b2aad6",
    "map": {
      "path": "AUDIT_PACK/regulator/art12_map.md",
      "sha256": "7877ebe089057888ea717921ed3a1dfaa25cf4e2b7dd6ec53411b7fdd9caf17a"
    },
    "map_git_blob_oid": "a16b9dfb4e099ad09fdbcf5dd17d138cbe8bf7f7",
    "manifest": {
      "path": "data/regulator_map_v3_3.json",
      "sha256": "ab7d800ee2d13a184336ae6c61bfde88511b9966b0902a0ca0c39d2cd5c597f2"
    },
    "provenance": {
      "path": "data/epoch_o_provenance.json",
      "sha256": "fb47a7a282610e324f947d33f540bfa2f1875ce26441286d64e1ba66144d4fab"
    },
    "metrics": {
      "path": "data/semantic_metrics_epoch_o.json",
      "sha256": "701c754e016da3e674b955676d28ae02219a8f1df90f01e1f7e2d05ff7009489"
    },
    "frozen_manifest": {
      "path": "data/frozen_evidence_phase_a.json",
      "sha256": "56079d95bd724c0f18a7bff5b330efc4c59fc24dc5b8be8a43182a30259c58ca"
    },
    "this_commit": "1658c2560591c4a494167ea60c0ef29de97c8809",
    "this_commit_scope": "Exact published v3.2 source being revised; the v3.3 addition is not contained in that prior commit"
  },
  "frozen_files_checked": 86,
  "frozen_changes": [],
  "tournament_rerun": false,
  "pdf_rendered": false,
  "checks": {
    "registered_exact_300_words": true,
    "no_numeric_threshold_changed": true,
    "program_source_retained": true,
    "latency_body_numeric_claims_preserved": true,
    "required_wga_expressions_present": true,
    "wga_expressions_not_misattributed_to_e1_e2": true,
    "wga_stage_counts_and_exit_match_recorded_provenance": true,
    "wga_fail_and_unrun_statuses_match_provenance": true,
    "e1_fail_e2_not_run_preserved": true,
    "qualified_fpr_preserved": true,
    "three_month_order_preserved": true,
    "separate_final_wga_paragraph": true,
    "no_new_heading_scheme": true,
    "map_statuses_preserved": true,
    "v3_3_map_matches_commit_blob_and_sha256": true,
    "all_86_frozen_files_unchanged": true
  },
  "check_logs": [
    {
      "path": "docs/history/phases/m3-tokens/ruff.txt",
      "sha256": "19491cc1cf416ba8042721d788437dba2a43a12de9cd2d99f59590f6eda08e65"
    },
    {
      "path": "docs/history/phases/m3-tokens/mypy.txt",
      "sha256": "ce136016900d500ef1a7cc86c896dbe96734d562e9cf638ac4478f5747823a75"
    },
    {
      "path": "docs/history/phases/m3-tokens/unittest.txt",
      "sha256": "8ade56155843ef49c4cd5228555e84cad5506a0176e49c17b269a73b9d0c09a1"
    },
    {
      "path": "docs/history/phases/m3-tokens/test_offline.txt",
      "sha256": "a83a9d112275b4c4ec9f1d9a019eabe059373ff66c7eb657306b012b7605d6de"
    }
  ],
  "scope": "WGA tournament expressions apply only to WGA; E1 and E2 retain their own evidence and statuses. Map this_commit points to the published v3.2 source; the v3.3 content is resolved by its actual publication commit and blob.",
  "status": "PASS"
}
```

## Submission hardening

```text
D:\code\agent-detection-latency\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
test_error_field_presence_and_script_results (test_capability.CapabilityTests.test_error_field_presence_and_script_results) ... ok
test_positive_and_negative_controls_pass (test_capability.CapabilityTests.test_positive_and_negative_controls_pass) ... ok
test_structured_error_does_not_require_a_literal_marker (test_capability.CapabilityTests.test_structured_error_does_not_require_a_literal_marker) ... ok
test_wrong_positive_control_fails (test_capability.CapabilityTests.test_wrong_positive_control_fails) ... ok
test_expanded_focal_links_and_duplicate_ssr_copies (test_deep_audit.DeepAuditTests.test_expanded_focal_links_and_duplicate_ssr_copies) ... ok
test_gate_rejects_impossible_and_naive_revision_clocks (test_deep_audit.DeepAuditTests.test_gate_rejects_impossible_and_naive_revision_clocks) ... ok
test_operator_attribution_is_not_just_first_noticer (test_deep_audit.DeepAuditTests.test_operator_attribution_is_not_just_first_noticer) ... ok
test_reply_marker_is_not_bound_to_focal_timestamp (test_deep_audit.DeepAuditTests.test_reply_marker_is_not_bound_to_focal_timestamp) ... ok
test_tied_burst_does_not_depend_on_revision_id_order (test_deep_audit.DeepAuditTests.test_tied_burst_does_not_depend_on_revision_id_order) ... ok
test_unknown_page_keeps_minute_burst_indeterminate (test_deep_audit.DeepAuditTests.test_unknown_page_keeps_minute_burst_indeterminate) ... ok
test_unverified_pointer_does_not_exclude_confirmed_section (test_deep_audit.DeepAuditTests.test_unverified_pointer_does_not_exclude_confirmed_section) ... ok
test_equal_replay_preserves_crlf_bytes_and_rejects_differences (test_frozen_replay.FrozenReplayTests.test_equal_replay_preserves_crlf_bytes_and_rejects_differences) ... ok
test_variance_identity_and_resolution (test_identifiability.IdentificationTests.test_variance_identity_and_resolution) ... ok
test_burst_boundary_and_username_site_isolation (test_measurement.MeasurementTests.test_burst_boundary_and_username_site_isolation) ... ok
test_fp_denominators_and_undefined_metrics (test_measurement.MeasurementTests.test_fp_denominators_and_undefined_metrics) ... ok
test_minute_rounding_cannot_prove_cadence (test_measurement.MeasurementTests.test_minute_rounding_cannot_prove_cadence) ... ok
test_missing_context_is_not_a_measured_negative (test_measurement.MeasurementTests.test_missing_context_is_not_a_measured_negative) ... ok
test_rule_evidence_and_bounds (test_measurement.MeasurementTests.test_rule_evidence_and_bounds) ... ok
test_signed_and_missing_latency (test_measurement.MeasurementTests.test_signed_and_missing_latency) ... ok
test_timing_uses_full_context_and_strict_cadence (test_measurement.MeasurementTests.test_timing_uses_full_context_and_strict_cadence) ... ok
test_boolean_inputs_and_unique_membership_required (test_recall_v5.ProportionalTests.test_boolean_inputs_and_unique_membership_required) ... ok
test_integration_keeps_research_failure_and_old_numbers (test_recall_v5.ProportionalTests.test_integration_keeps_research_failure_and_old_numbers) ... ok
test_missing_rules_leave_the_denominator (test_recall_v5.ProportionalTests.test_missing_rules_leave_the_denominator) ... ok
test_post_hoc_artifacts_replay_without_replacing_session_e1 (test_recall_v5.ProportionalTests.test_post_hoc_artifacts_replay_without_replacing_session_e1) ... ok
test_s6_does_not_increase_the_four_rule_score (test_recall_v5.ProportionalTests.test_s6_does_not_increase_the_four_rule_score) ... ok
test_two_is_a_floor_and_insufficient_observation_abstains (test_recall_v5.ProportionalTests.test_two_is_a_floor_and_insufficient_observation_abstains) ... ok
test_actual_four_page_artifact_and_two_prospective_paragraphs (test_report_layout_v6.ReportLayoutTests.test_actual_four_page_artifact_and_two_prospective_paragraphs) ... ok
test_markdown_cells_and_escaped_text_are_rendered (test_report_layout_v6.ReportLayoutTests.test_markdown_cells_and_escaped_text_are_rendered) ... ok
test_pdf_count_excludes_pages_collection (test_report_layout_v6.ReportLayoutTests.test_pdf_count_excludes_pages_collection) ... ok
test_history_is_not_creation_body (test_rev1_semantics.RevisionSemanticsTests.test_history_is_not_creation_body) ... ok
test_recorded_responses_replay_without_network (test_rev1_semantics.RevisionSemanticsTests.test_recorded_responses_replay_without_network) ... ok
test_text_hash_input_decodes_entities_and_line_endings (test_rev1_semantics.RevisionSemanticsTests.test_text_hash_input_decodes_entities_and_line_endings) ... ok
test_content_clock_ignores_role_event_and_errors_remain_counted (test_runtime.RuntimeTests.test_content_clock_ignores_role_event_and_errors_remain_counted) ... ok
test_engine_missing_is_distinct_from_zero_and_needs_provenance (test_runtime.RuntimeTests.test_engine_missing_is_distinct_from_zero_and_needs_provenance) ... ok
test_export_failure_is_retained_and_recorder_drains (test_runtime.RuntimeTests.test_export_failure_is_retained_and_recorder_drains) ... ok
test_goodput_requires_quality_and_counts_failed_requests (test_runtime.RuntimeTests.test_goodput_requires_quality_and_counts_failed_requests) ... ok
test_metrics_keep_failures_and_missing_is_not_zero (test_runtime.RuntimeTests.test_metrics_keep_failures_and_missing_is_not_zero) ... ok
test_otlp_fanout_keeps_identical_trace_ids (test_runtime.RuntimeTests.test_otlp_fanout_keeps_identical_trace_ids) ... ok
test_replay_rejects_inconsistent_fixture_and_preserves_output (test_runtime.RuntimeTests.test_replay_rejects_inconsistent_fixture_and_preserves_output) ... ok
test_timeline_counts_parallel_overlap_once (test_runtime.RuntimeTests.test_timeline_counts_parallel_overlap_once) ... ok
test_all_byte_split_positions_preserve_utf8_bom_and_crlf_events (test_runtime_adversarial.AdversarialRuntimeTests.test_all_byte_split_positions_preserve_utf8_bom_and_crlf_events) ... ok
test_attribute_values_must_be_valid_otlp_scalars (test_runtime_adversarial.AdversarialRuntimeTests.test_attribute_values_must_be_valid_otlp_scalars) ... ok
test_benchmark_retains_unexpected_failed_primary_attempts (test_runtime_adversarial.AdversarialRuntimeTests.test_benchmark_retains_unexpected_failed_primary_attempts) ... ok
test_close_is_idempotent_without_hanging (test_runtime_adversarial.AdversarialRuntimeTests.test_close_is_idempotent_without_hanging) ... ok
test_duplicate_span_ids_and_reversed_intervals_are_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_duplicate_span_ids_and_reversed_intervals_are_rejected) ... ok
test_engine_conversion_must_not_overflow (test_runtime_adversarial.AdversarialRuntimeTests.test_engine_conversion_must_not_overflow) ... ok
test_eof_without_terminal_marker_is_not_complete (test_runtime_adversarial.AdversarialRuntimeTests.test_eof_without_terminal_marker_is_not_complete) ... ok
test_http_incomplete_read_is_a_retained_failure (test_runtime_adversarial.AdversarialRuntimeTests.test_http_incomplete_read_is_a_retained_failure) ... ok
test_invalid_collector_ack_is_accounted_without_crashing (test_runtime_adversarial.AdversarialRuntimeTests.test_invalid_collector_ack_is_accounted_without_crashing) ... ok
test_live_bare_cr_delimiters_dispatch_before_eof (test_runtime_adversarial.AdversarialRuntimeTests.test_live_bare_cr_delimiters_dispatch_before_eof) ... ok
test_metrics_reject_negative_or_nonfinite_durations (test_runtime_adversarial.AdversarialRuntimeTests.test_metrics_reject_negative_or_nonfinite_durations) ... ok
test_multiline_event_is_joined_before_json_decoding (test_runtime_adversarial.AdversarialRuntimeTests.test_multiline_event_is_joined_before_json_decoding) ... ok
test_new_spans_after_close_are_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_new_spans_after_close_are_rejected) ... ok
test_nonpositive_capacity_is_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_nonpositive_capacity_is_rejected) ... ok
test_orphan_trace_is_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_orphan_trace_is_rejected) ... ok
test_parallel_branches_at_different_depths_overlap (test_runtime_adversarial.AdversarialRuntimeTests.test_parallel_branches_at_different_depths_overlap) ... ok
test_terminal_marker_stops_content_consumption (test_runtime_adversarial.AdversarialRuntimeTests.test_terminal_marker_stops_content_consumption) ... ok
test_writer_flush_failure_is_reported_and_close_finishes (test_runtime_adversarial.AdversarialRuntimeTests.test_writer_flush_failure_is_reported_and_close_finishes) ... ok
test_name_removed_score_survives_name_mutation (test_selection_v6.SelectionTests.test_name_removed_score_survives_name_mutation) ... ok
test_recorded_ablation_replays_and_remains_separate_from_E1 (test_selection_v6.SelectionTests.test_recorded_ablation_replays_and_remains_separate_from_E1) ... ok
test_unknown_name_is_not_silent_negative (test_selection_v6.SelectionTests.test_unknown_name_is_not_silent_negative) ... ok
test_same_corpus_replay_is_not_replication (test_source_tiers_v6.SourceTierTests.test_same_corpus_replay_is_not_replication) ... ok
test_three_tier_ledger_replays_and_preserves_values (test_source_tiers_v6.SourceTierTests.test_three_tier_ledger_replays_and_preserves_values) ... ok
test_urls_and_one_confirmed_endpoint_do_not_upgrade_the_claim (test_source_tiers_v6.SourceTierTests.test_urls_and_one_confirmed_endpoint_do_not_upgrade_the_claim) ... ok
test_km_no_median_and_negative_duration (test_uncertainty.UncertaintyTests.test_km_no_median_and_negative_duration) ... ok
test_km_tied_events_use_risk_before_censoring (test_uncertainty.UncertaintyTests.test_km_tied_events_use_risk_before_censoring) ... ok
test_wilson_exposes_small_perfect_sample_and_absent_precision (test_uncertainty.UncertaintyTests.test_wilson_exposes_small_perfect_sample_and_absent_precision) ... ok
test_archive_clock_is_original_ts_not_rcs_checkout_date (test_v2.V2Tests.test_archive_clock_is_original_ts_not_rcs_checkout_date) ... ok
test_asn_cannot_change_six_rule_score (test_v2.V2Tests.test_asn_cannot_change_six_rule_score) ... ok
test_fp_sets_are_not_pooled_and_unknown_not_zero (test_v2.V2Tests.test_fp_sets_are_not_pooled_and_unknown_not_zero) ... ok
test_gate_rejects_undersized_or_unsourced_human_sets (test_v2.V2Tests.test_gate_rejects_undersized_or_unsourced_human_sets) ... ok
test_initial_revision_uses_description_metadata (test_v2.V2Tests.test_initial_revision_uses_description_metadata) ... ok
test_modal_window_is_half_open_and_deduplicates_sites (test_v2.V2Tests.test_modal_window_is_half_open_and_deduplicates_sites) ... ok
test_probes_and_other_attempts_do_not_enter_traffic_metrics (test_v2.V2Tests.test_probes_and_other_attempts_do_not_enter_traffic_metrics) ... ok
test_descriptive_burst_cannot_change_five_rule_prediction (test_v3.V3Tests.test_descriptive_burst_cannot_change_five_rule_prediction) ... ok
test_missing_footprint_does_not_exclude_operator_attribution (test_v3.V3Tests.test_missing_footprint_does_not_exclude_operator_attribution) ... ok
test_nonexistent_version_caption_does_not_supply_revision (test_v3.V3Tests.test_nonexistent_version_caption_does_not_supply_revision) ... ok
test_per_rule_recall_keeps_unknowns_and_excludes_humans (test_v3.V3Tests.test_per_rule_recall_keeps_unknowns_and_excludes_humans) ... ok
test_population_fp_is_unknown_when_cadence_missing (test_v3.V3Tests.test_population_fp_is_unknown_when_cadence_missing) ... ok
test_v3_corpus_rejects_forged_body_and_wrong_engine (test_v3.V3Tests.test_v3_corpus_rejects_forged_body_and_wrong_engine) ... ok
test_b1_is_a_single_identified_author_and_not_a_population (test_v5_report.ReportTests.test_b1_is_a_single_identified_author_and_not_a_population) ... ok
test_interpretation_is_additive_and_idempotent (test_v5_report.ReportTests.test_interpretation_is_additive_and_idempotent) ... ok
test_limitations_gate_ignores_table_whitespace_but_rejects_missing_rows (test_v5_report.ReportTests.test_limitations_gate_ignores_table_whitespace_but_rejects_missing_rows) ... ok
test_negative_interval_keeps_sign_and_event_scopes (test_v5_report.ReportTests.test_negative_interval_keeps_sign_and_event_scopes) ... ok
test_negative_spec_example_is_front_page_and_later_interpretation (test_v5_report.ReportTests.test_negative_spec_example_is_front_page_and_later_interpretation) ... ok
test_table_compaction_preserves_cells_and_numbers_within_report_limit (test_v5_report.ReportTests.test_table_compaction_preserves_cells_and_numbers_within_report_limit) ... ok

----------------------------------------------------------------------
Ran 86 tests in 3.427s

OK
exit: 0
```

```text
D:\code\agent-detection-latency\.venv\Scripts\python.exe -B -m unittest test_offline -v
test_synthetic_e1_cli_writes_failure_with_both_precision_views (test_offline.CLITests.test_synthetic_e1_cli_writes_failure_with_both_precision_views) ... ok
test_synthetic_e2_cli_reports_two_arms (test_offline.CLITests.test_synthetic_e2_cli_reports_two_arms) ... ok
test_abstention_stays_in_denominators_and_reports_stratum (test_offline.E1Tests.test_abstention_stays_in_denominators_and_reports_stratum) ... ok
test_balanced_precision_does_not_pass_deployment_gate (test_offline.E1Tests.test_balanced_precision_does_not_pass_deployment_gate) ... ok
test_frozen_point_and_duplicate_or_missing_evidence (test_offline.E1Tests.test_frozen_point_and_duplicate_or_missing_evidence) ... ok
test_incomplete_roster_cannot_pass_and_dates_are_checked (test_offline.E1Tests.test_incomplete_roster_cannot_pass_and_dates_are_checked) ... ok
test_original_extractor_and_unknown_evidence (test_offline.E1Tests.test_original_extractor_and_unknown_evidence) ... ok
test_zero_observed_fp_cannot_certify_low_base_rate_precision (test_offline.E1Tests.test_zero_observed_fp_cannot_certify_low_base_rate_precision) ... ok
test_changed_task_and_reused_session_cannot_masquerade_as_pair (test_offline.E2Tests.test_changed_task_and_reused_session_cannot_masquerade_as_pair) ... ok
test_equal_time_decay_does_not_establish_publication_decay (test_offline.E2Tests.test_equal_time_decay_does_not_establish_publication_decay) ... ok
test_leakage_missing_pairs_and_changed_signatures_fail (test_offline.E2Tests.test_leakage_missing_pairs_and_changed_signatures_fail) ... ok
test_randomization_is_deterministic_seventy_thirty (test_offline.E2Tests.test_randomization_is_deterministic_seventy_thirty) ... ok
test_twenty_point_boundary_uses_exact_paired_fractions (test_offline.E2Tests.test_twenty_point_boundary_uses_exact_paired_fractions) ... ok
test_missing_documents_do_not_change_research_not_run (test_offline.ProtocolTests.test_missing_documents_do_not_change_research_not_run) ... ok
test_old_one_row_archive_or_independence_claim_fails (test_offline.ProtocolTests.test_old_one_row_archive_or_independence_claim_fails) ... ok
test_protocol_gate_portable_line_endings_and_preservation (test_offline.ProtocolTests.test_protocol_gate_portable_line_endings_and_preservation) ... ERROR
test_synthetic_artifacts_cannot_upgrade_research_status (test_offline.ProtocolTests.test_synthetic_artifacts_cannot_upgrade_research_status) ... ok
test_exact_minimum_avoids_float_ceiling_off_by_one (test_offline.RateTests.test_exact_minimum_avoids_float_ceiling_off_by_one) ... ok
test_given_base_rate_arithmetic (test_offline.RateTests.test_given_base_rate_arithmetic) ... ok
test_invalid_counts_and_undefined_precision (test_offline.RateTests.test_invalid_counts_and_undefined_precision) ... ok
test_nonzero_fp_uses_exact_binomial_not_rule_of_three (test_offline.RateTests.test_nonzero_fp_uses_exact_binomial_not_rule_of_three) ... ok
test_zero_fp_bound_and_distinct_precision_scenario (test_offline.RateTests.test_zero_fp_bound_and_distinct_precision_scenario) ... ok

======================================================================
ERROR: test_protocol_gate_portable_line_endings_and_preservation (test_offline.ProtocolTests.test_protocol_gate_portable_line_endings_and_preservation)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\code\agent-detection-latency\test_offline.py", line 255, in test_protocol_gate_portable_line_endings_and_preservation
    path.write_bytes((root / name).read_bytes().replace(b"\r\n", b"\n"))
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Cavid\AppData\Local\Programs\Python\Python312\Lib\pathlib.py", line 1019, in read_bytes
    with self.open(mode='rb') as f:
         ^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\Cavid\AppData\Local\Programs\Python\Python312\Lib\pathlib.py", line 1013, in open
    return io.open(self, mode, buffering, encoding, errors, newline)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: 'D:\\code\\agent-detection-latency\\history\\e1_pre_run\\WRITEUP.md'

----------------------------------------------------------------------
Ran 22 tests in 0.326s

FAILED (errors=1)
exit: 1
```

## Current submission checks

Phrase pins: PASS (all eleven).
Word count: 300.
Brief SHA-256: 107ea232c5ef7ddb0a539cae72b7e143c70cb1aff4bd27d77903dbf0ba760374.

```text
D:\code\agent-detection-latency\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
test_error_field_presence_and_script_results (test_capability.CapabilityTests.test_error_field_presence_and_script_results) ... ok
test_positive_and_negative_controls_pass (test_capability.CapabilityTests.test_positive_and_negative_controls_pass) ... ok
test_structured_error_does_not_require_a_literal_marker (test_capability.CapabilityTests.test_structured_error_does_not_require_a_literal_marker) ... ok
test_wrong_positive_control_fails (test_capability.CapabilityTests.test_wrong_positive_control_fails) ... ok
test_expanded_focal_links_and_duplicate_ssr_copies (test_deep_audit.DeepAuditTests.test_expanded_focal_links_and_duplicate_ssr_copies) ... ok
test_gate_rejects_impossible_and_naive_revision_clocks (test_deep_audit.DeepAuditTests.test_gate_rejects_impossible_and_naive_revision_clocks) ... ok
test_operator_attribution_is_not_just_first_noticer (test_deep_audit.DeepAuditTests.test_operator_attribution_is_not_just_first_noticer) ... ok
test_reply_marker_is_not_bound_to_focal_timestamp (test_deep_audit.DeepAuditTests.test_reply_marker_is_not_bound_to_focal_timestamp) ... ok
test_tied_burst_does_not_depend_on_revision_id_order (test_deep_audit.DeepAuditTests.test_tied_burst_does_not_depend_on_revision_id_order) ... ok
test_unknown_page_keeps_minute_burst_indeterminate (test_deep_audit.DeepAuditTests.test_unknown_page_keeps_minute_burst_indeterminate) ... ok
test_unverified_pointer_does_not_exclude_confirmed_section (test_deep_audit.DeepAuditTests.test_unverified_pointer_does_not_exclude_confirmed_section) ... ok
test_equal_replay_preserves_crlf_bytes_and_rejects_differences (test_frozen_replay.FrozenReplayTests.test_equal_replay_preserves_crlf_bytes_and_rejects_differences) ... ok
test_variance_identity_and_resolution (test_identifiability.IdentificationTests.test_variance_identity_and_resolution) ... ok
test_burst_boundary_and_username_site_isolation (test_measurement.MeasurementTests.test_burst_boundary_and_username_site_isolation) ... ok
test_fp_denominators_and_undefined_metrics (test_measurement.MeasurementTests.test_fp_denominators_and_undefined_metrics) ... ok
test_minute_rounding_cannot_prove_cadence (test_measurement.MeasurementTests.test_minute_rounding_cannot_prove_cadence) ... ok
test_missing_context_is_not_a_measured_negative (test_measurement.MeasurementTests.test_missing_context_is_not_a_measured_negative) ... ok
test_rule_evidence_and_bounds (test_measurement.MeasurementTests.test_rule_evidence_and_bounds) ... ok
test_signed_and_missing_latency (test_measurement.MeasurementTests.test_signed_and_missing_latency) ... ok
test_timing_uses_full_context_and_strict_cadence (test_measurement.MeasurementTests.test_timing_uses_full_context_and_strict_cadence) ... ok
test_boolean_inputs_and_unique_membership_required (test_recall_v5.ProportionalTests.test_boolean_inputs_and_unique_membership_required) ... ok
test_integration_keeps_research_failure_and_old_numbers (test_recall_v5.ProportionalTests.test_integration_keeps_research_failure_and_old_numbers) ... ok
test_missing_rules_leave_the_denominator (test_recall_v5.ProportionalTests.test_missing_rules_leave_the_denominator) ... ok
test_post_hoc_artifacts_replay_without_replacing_session_e1 (test_recall_v5.ProportionalTests.test_post_hoc_artifacts_replay_without_replacing_session_e1) ... ok
test_s6_does_not_increase_the_four_rule_score (test_recall_v5.ProportionalTests.test_s6_does_not_increase_the_four_rule_score) ... ok
test_two_is_a_floor_and_insufficient_observation_abstains (test_recall_v5.ProportionalTests.test_two_is_a_floor_and_insufficient_observation_abstains) ... ok
test_actual_four_page_artifact_and_two_prospective_paragraphs (test_report_layout_v6.ReportLayoutTests.test_actual_four_page_artifact_and_two_prospective_paragraphs) ... ERROR
test_markdown_cells_and_escaped_text_are_rendered (test_report_layout_v6.ReportLayoutTests.test_markdown_cells_and_escaped_text_are_rendered) ... ok
test_pdf_count_excludes_pages_collection (test_report_layout_v6.ReportLayoutTests.test_pdf_count_excludes_pages_collection) ... ok
test_history_is_not_creation_body (test_rev1_semantics.RevisionSemanticsTests.test_history_is_not_creation_body) ... ok
test_recorded_responses_replay_without_network (test_rev1_semantics.RevisionSemanticsTests.test_recorded_responses_replay_without_network) ... ok
test_text_hash_input_decodes_entities_and_line_endings (test_rev1_semantics.RevisionSemanticsTests.test_text_hash_input_decodes_entities_and_line_endings) ... ok
test_content_clock_ignores_role_event_and_errors_remain_counted (test_runtime.RuntimeTests.test_content_clock_ignores_role_event_and_errors_remain_counted) ... ok
test_engine_missing_is_distinct_from_zero_and_needs_provenance (test_runtime.RuntimeTests.test_engine_missing_is_distinct_from_zero_and_needs_provenance) ... ok
test_export_failure_is_retained_and_recorder_drains (test_runtime.RuntimeTests.test_export_failure_is_retained_and_recorder_drains) ... ok
test_goodput_requires_quality_and_counts_failed_requests (test_runtime.RuntimeTests.test_goodput_requires_quality_and_counts_failed_requests) ... ok
test_metrics_keep_failures_and_missing_is_not_zero (test_runtime.RuntimeTests.test_metrics_keep_failures_and_missing_is_not_zero) ... ok
test_otlp_fanout_keeps_identical_trace_ids (test_runtime.RuntimeTests.test_otlp_fanout_keeps_identical_trace_ids) ... ok
test_replay_rejects_inconsistent_fixture_and_preserves_output (test_runtime.RuntimeTests.test_replay_rejects_inconsistent_fixture_and_preserves_output) ... ok
test_timeline_counts_parallel_overlap_once (test_runtime.RuntimeTests.test_timeline_counts_parallel_overlap_once) ... ok
test_all_byte_split_positions_preserve_utf8_bom_and_crlf_events (test_runtime_adversarial.AdversarialRuntimeTests.test_all_byte_split_positions_preserve_utf8_bom_and_crlf_events) ... ok
test_attribute_values_must_be_valid_otlp_scalars (test_runtime_adversarial.AdversarialRuntimeTests.test_attribute_values_must_be_valid_otlp_scalars) ... ok
test_benchmark_retains_unexpected_failed_primary_attempts (test_runtime_adversarial.AdversarialRuntimeTests.test_benchmark_retains_unexpected_failed_primary_attempts) ... ok
test_close_is_idempotent_without_hanging (test_runtime_adversarial.AdversarialRuntimeTests.test_close_is_idempotent_without_hanging) ... ok
test_duplicate_span_ids_and_reversed_intervals_are_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_duplicate_span_ids_and_reversed_intervals_are_rejected) ... ok
test_engine_conversion_must_not_overflow (test_runtime_adversarial.AdversarialRuntimeTests.test_engine_conversion_must_not_overflow) ... ok
test_eof_without_terminal_marker_is_not_complete (test_runtime_adversarial.AdversarialRuntimeTests.test_eof_without_terminal_marker_is_not_complete) ... ok
test_http_incomplete_read_is_a_retained_failure (test_runtime_adversarial.AdversarialRuntimeTests.test_http_incomplete_read_is_a_retained_failure) ... ok
test_invalid_collector_ack_is_accounted_without_crashing (test_runtime_adversarial.AdversarialRuntimeTests.test_invalid_collector_ack_is_accounted_without_crashing) ... ok
test_live_bare_cr_delimiters_dispatch_before_eof (test_runtime_adversarial.AdversarialRuntimeTests.test_live_bare_cr_delimiters_dispatch_before_eof) ... ok
test_metrics_reject_negative_or_nonfinite_durations (test_runtime_adversarial.AdversarialRuntimeTests.test_metrics_reject_negative_or_nonfinite_durations) ... ok
test_multiline_event_is_joined_before_json_decoding (test_runtime_adversarial.AdversarialRuntimeTests.test_multiline_event_is_joined_before_json_decoding) ... ok
test_new_spans_after_close_are_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_new_spans_after_close_are_rejected) ... ok
test_nonpositive_capacity_is_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_nonpositive_capacity_is_rejected) ... ok
test_orphan_trace_is_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_orphan_trace_is_rejected) ... ok
test_parallel_branches_at_different_depths_overlap (test_runtime_adversarial.AdversarialRuntimeTests.test_parallel_branches_at_different_depths_overlap) ... ok
test_terminal_marker_stops_content_consumption (test_runtime_adversarial.AdversarialRuntimeTests.test_terminal_marker_stops_content_consumption) ... ok
test_writer_flush_failure_is_reported_and_close_finishes (test_runtime_adversarial.AdversarialRuntimeTests.test_writer_flush_failure_is_reported_and_close_finishes) ... ok
test_name_removed_score_survives_name_mutation (test_selection_v6.SelectionTests.test_name_removed_score_survives_name_mutation) ... ok
test_recorded_ablation_replays_and_remains_separate_from_E1 (test_selection_v6.SelectionTests.test_recorded_ablation_replays_and_remains_separate_from_E1) ... ok
test_unknown_name_is_not_silent_negative (test_selection_v6.SelectionTests.test_unknown_name_is_not_silent_negative) ... ok
test_same_corpus_replay_is_not_replication (test_source_tiers_v6.SourceTierTests.test_same_corpus_replay_is_not_replication) ... ok
test_three_tier_ledger_replays_and_preserves_values (test_source_tiers_v6.SourceTierTests.test_three_tier_ledger_replays_and_preserves_values) ... ok
test_urls_and_one_confirmed_endpoint_do_not_upgrade_the_claim (test_source_tiers_v6.SourceTierTests.test_urls_and_one_confirmed_endpoint_do_not_upgrade_the_claim) ... ok
test_km_no_median_and_negative_duration (test_uncertainty.UncertaintyTests.test_km_no_median_and_negative_duration) ... ok
test_km_tied_events_use_risk_before_censoring (test_uncertainty.UncertaintyTests.test_km_tied_events_use_risk_before_censoring) ... ok
test_wilson_exposes_small_perfect_sample_and_absent_precision (test_uncertainty.UncertaintyTests.test_wilson_exposes_small_perfect_sample_and_absent_precision) ... ok
test_archive_clock_is_original_ts_not_rcs_checkout_date (test_v2.V2Tests.test_archive_clock_is_original_ts_not_rcs_checkout_date) ... ok
test_asn_cannot_change_six_rule_score (test_v2.V2Tests.test_asn_cannot_change_six_rule_score) ... ok
test_fp_sets_are_not_pooled_and_unknown_not_zero (test_v2.V2Tests.test_fp_sets_are_not_pooled_and_unknown_not_zero) ... ok
test_gate_rejects_undersized_or_unsourced_human_sets (test_v2.V2Tests.test_gate_rejects_undersized_or_unsourced_human_sets) ... ok
test_initial_revision_uses_description_metadata (test_v2.V2Tests.test_initial_revision_uses_description_metadata) ... ok
test_modal_window_is_half_open_and_deduplicates_sites (test_v2.V2Tests.test_modal_window_is_half_open_and_deduplicates_sites) ... ok
test_probes_and_other_attempts_do_not_enter_traffic_metrics (test_v2.V2Tests.test_probes_and_other_attempts_do_not_enter_traffic_metrics) ... ok
test_descriptive_burst_cannot_change_five_rule_prediction (test_v3.V3Tests.test_descriptive_burst_cannot_change_five_rule_prediction) ... ok
test_missing_footprint_does_not_exclude_operator_attribution (test_v3.V3Tests.test_missing_footprint_does_not_exclude_operator_attribution) ... ok
test_nonexistent_version_caption_does_not_supply_revision (test_v3.V3Tests.test_nonexistent_version_caption_does_not_supply_revision) ... ok
test_per_rule_recall_keeps_unknowns_and_excludes_humans (test_v3.V3Tests.test_per_rule_recall_keeps_unknowns_and_excludes_humans) ... ok
test_population_fp_is_unknown_when_cadence_missing (test_v3.V3Tests.test_population_fp_is_unknown_when_cadence_missing) ... ok
test_v3_corpus_rejects_forged_body_and_wrong_engine (test_v3.V3Tests.test_v3_corpus_rejects_forged_body_and_wrong_engine) ... ok
test_b1_is_a_single_identified_author_and_not_a_population (test_v5_report.ReportTests.test_b1_is_a_single_identified_author_and_not_a_population) ... ok
test_interpretation_is_additive_and_idempotent (test_v5_report.ReportTests.test_interpretation_is_additive_and_idempotent) ... ok
test_limitations_gate_ignores_table_whitespace_but_rejects_missing_rows (test_v5_report.ReportTests.test_limitations_gate_ignores_table_whitespace_but_rejects_missing_rows) ... ok
test_negative_interval_keeps_sign_and_event_scopes (test_v5_report.ReportTests.test_negative_interval_keeps_sign_and_event_scopes) ... ok
test_negative_spec_example_is_front_page_and_later_interpretation (test_v5_report.ReportTests.test_negative_spec_example_is_front_page_and_later_interpretation) ... ok
test_table_compaction_preserves_cells_and_numbers_within_report_limit (test_v5_report.ReportTests.test_table_compaction_preserves_cells_and_numbers_within_report_limit) ... ok

======================================================================
ERROR: test_actual_four_page_artifact_and_two_prospective_paragraphs (test_report_layout_v6.ReportLayoutTests.test_actual_four_page_artifact_and_two_prospective_paragraphs)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "D:\code\agent-detection-latency\tests\test_report_layout_v6.py", line 20, in test_actual_four_page_artifact_and_two_prospective_paragraphs
    report = validate(ROOT)
             ^^^^^^^^^^^^^^
  File "D:\code\agent-detection-latency\analysis\report_layout_v6.py", line 103, in validate
    raise ValueError("Report source or rendered artifact changed")
ValueError: Report source or rendered artifact changed

----------------------------------------------------------------------
Ran 86 tests in 5.940s

FAILED (errors=1)
exit: 1
```

```text
D:\code\agent-detection-latency\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
test_error_field_presence_and_script_results (test_capability.CapabilityTests.test_error_field_presence_and_script_results) ... ok
test_positive_and_negative_controls_pass (test_capability.CapabilityTests.test_positive_and_negative_controls_pass) ... ok
test_structured_error_does_not_require_a_literal_marker (test_capability.CapabilityTests.test_structured_error_does_not_require_a_literal_marker) ... ok
test_wrong_positive_control_fails (test_capability.CapabilityTests.test_wrong_positive_control_fails) ... ok
test_expanded_focal_links_and_duplicate_ssr_copies (test_deep_audit.DeepAuditTests.test_expanded_focal_links_and_duplicate_ssr_copies) ... ok
test_gate_rejects_impossible_and_naive_revision_clocks (test_deep_audit.DeepAuditTests.test_gate_rejects_impossible_and_naive_revision_clocks) ... ok
test_operator_attribution_is_not_just_first_noticer (test_deep_audit.DeepAuditTests.test_operator_attribution_is_not_just_first_noticer) ... ok
test_reply_marker_is_not_bound_to_focal_timestamp (test_deep_audit.DeepAuditTests.test_reply_marker_is_not_bound_to_focal_timestamp) ... ok
test_tied_burst_does_not_depend_on_revision_id_order (test_deep_audit.DeepAuditTests.test_tied_burst_does_not_depend_on_revision_id_order) ... ok
test_unknown_page_keeps_minute_burst_indeterminate (test_deep_audit.DeepAuditTests.test_unknown_page_keeps_minute_burst_indeterminate) ... ok
test_unverified_pointer_does_not_exclude_confirmed_section (test_deep_audit.DeepAuditTests.test_unverified_pointer_does_not_exclude_confirmed_section) ... ok
test_equal_replay_preserves_crlf_bytes_and_rejects_differences (test_frozen_replay.FrozenReplayTests.test_equal_replay_preserves_crlf_bytes_and_rejects_differences) ... ok
test_variance_identity_and_resolution (test_identifiability.IdentificationTests.test_variance_identity_and_resolution) ... ok
test_burst_boundary_and_username_site_isolation (test_measurement.MeasurementTests.test_burst_boundary_and_username_site_isolation) ... ok
test_fp_denominators_and_undefined_metrics (test_measurement.MeasurementTests.test_fp_denominators_and_undefined_metrics) ... ok
test_minute_rounding_cannot_prove_cadence (test_measurement.MeasurementTests.test_minute_rounding_cannot_prove_cadence) ... ok
test_missing_context_is_not_a_measured_negative (test_measurement.MeasurementTests.test_missing_context_is_not_a_measured_negative) ... ok
test_rule_evidence_and_bounds (test_measurement.MeasurementTests.test_rule_evidence_and_bounds) ... ok
test_signed_and_missing_latency (test_measurement.MeasurementTests.test_signed_and_missing_latency) ... ok
test_timing_uses_full_context_and_strict_cadence (test_measurement.MeasurementTests.test_timing_uses_full_context_and_strict_cadence) ... ok
test_boolean_inputs_and_unique_membership_required (test_recall_v5.ProportionalTests.test_boolean_inputs_and_unique_membership_required) ... ok
test_integration_keeps_research_failure_and_old_numbers (test_recall_v5.ProportionalTests.test_integration_keeps_research_failure_and_old_numbers) ... ok
test_missing_rules_leave_the_denominator (test_recall_v5.ProportionalTests.test_missing_rules_leave_the_denominator) ... ok
test_post_hoc_artifacts_replay_without_replacing_session_e1 (test_recall_v5.ProportionalTests.test_post_hoc_artifacts_replay_without_replacing_session_e1) ... ok
test_s6_does_not_increase_the_four_rule_score (test_recall_v5.ProportionalTests.test_s6_does_not_increase_the_four_rule_score) ... ok
test_two_is_a_floor_and_insufficient_observation_abstains (test_recall_v5.ProportionalTests.test_two_is_a_floor_and_insufficient_observation_abstains) ... ok
test_actual_four_page_artifact_and_two_prospective_paragraphs (test_report_layout_v6.ReportLayoutTests.test_actual_four_page_artifact_and_two_prospective_paragraphs) ... ok
test_markdown_cells_and_escaped_text_are_rendered (test_report_layout_v6.ReportLayoutTests.test_markdown_cells_and_escaped_text_are_rendered) ... ok
test_pdf_count_excludes_pages_collection (test_report_layout_v6.ReportLayoutTests.test_pdf_count_excludes_pages_collection) ... ok
test_history_is_not_creation_body (test_rev1_semantics.RevisionSemanticsTests.test_history_is_not_creation_body) ... ok
test_recorded_responses_replay_without_network (test_rev1_semantics.RevisionSemanticsTests.test_recorded_responses_replay_without_network) ... ok
test_text_hash_input_decodes_entities_and_line_endings (test_rev1_semantics.RevisionSemanticsTests.test_text_hash_input_decodes_entities_and_line_endings) ... ok
test_content_clock_ignores_role_event_and_errors_remain_counted (test_runtime.RuntimeTests.test_content_clock_ignores_role_event_and_errors_remain_counted) ... ok
test_engine_missing_is_distinct_from_zero_and_needs_provenance (test_runtime.RuntimeTests.test_engine_missing_is_distinct_from_zero_and_needs_provenance) ... ok
test_export_failure_is_retained_and_recorder_drains (test_runtime.RuntimeTests.test_export_failure_is_retained_and_recorder_drains) ... ok
test_goodput_requires_quality_and_counts_failed_requests (test_runtime.RuntimeTests.test_goodput_requires_quality_and_counts_failed_requests) ... ok
test_metrics_keep_failures_and_missing_is_not_zero (test_runtime.RuntimeTests.test_metrics_keep_failures_and_missing_is_not_zero) ... ok
test_otlp_fanout_keeps_identical_trace_ids (test_runtime.RuntimeTests.test_otlp_fanout_keeps_identical_trace_ids) ... ok
test_replay_rejects_inconsistent_fixture_and_preserves_output (test_runtime.RuntimeTests.test_replay_rejects_inconsistent_fixture_and_preserves_output) ... ok
test_timeline_counts_parallel_overlap_once (test_runtime.RuntimeTests.test_timeline_counts_parallel_overlap_once) ... ok
test_all_byte_split_positions_preserve_utf8_bom_and_crlf_events (test_runtime_adversarial.AdversarialRuntimeTests.test_all_byte_split_positions_preserve_utf8_bom_and_crlf_events) ... ok
test_attribute_values_must_be_valid_otlp_scalars (test_runtime_adversarial.AdversarialRuntimeTests.test_attribute_values_must_be_valid_otlp_scalars) ... ok
test_benchmark_retains_unexpected_failed_primary_attempts (test_runtime_adversarial.AdversarialRuntimeTests.test_benchmark_retains_unexpected_failed_primary_attempts) ... ok
test_close_is_idempotent_without_hanging (test_runtime_adversarial.AdversarialRuntimeTests.test_close_is_idempotent_without_hanging) ... ok
test_duplicate_span_ids_and_reversed_intervals_are_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_duplicate_span_ids_and_reversed_intervals_are_rejected) ... ok
test_engine_conversion_must_not_overflow (test_runtime_adversarial.AdversarialRuntimeTests.test_engine_conversion_must_not_overflow) ... ok
test_eof_without_terminal_marker_is_not_complete (test_runtime_adversarial.AdversarialRuntimeTests.test_eof_without_terminal_marker_is_not_complete) ... ok
test_http_incomplete_read_is_a_retained_failure (test_runtime_adversarial.AdversarialRuntimeTests.test_http_incomplete_read_is_a_retained_failure) ... ok
test_invalid_collector_ack_is_accounted_without_crashing (test_runtime_adversarial.AdversarialRuntimeTests.test_invalid_collector_ack_is_accounted_without_crashing) ... ok
test_live_bare_cr_delimiters_dispatch_before_eof (test_runtime_adversarial.AdversarialRuntimeTests.test_live_bare_cr_delimiters_dispatch_before_eof) ... ok
test_metrics_reject_negative_or_nonfinite_durations (test_runtime_adversarial.AdversarialRuntimeTests.test_metrics_reject_negative_or_nonfinite_durations) ... ok
test_multiline_event_is_joined_before_json_decoding (test_runtime_adversarial.AdversarialRuntimeTests.test_multiline_event_is_joined_before_json_decoding) ... ok
test_new_spans_after_close_are_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_new_spans_after_close_are_rejected) ... ok
test_nonpositive_capacity_is_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_nonpositive_capacity_is_rejected) ... ok
test_orphan_trace_is_rejected (test_runtime_adversarial.AdversarialRuntimeTests.test_orphan_trace_is_rejected) ... ok
test_parallel_branches_at_different_depths_overlap (test_runtime_adversarial.AdversarialRuntimeTests.test_parallel_branches_at_different_depths_overlap) ... ok
test_terminal_marker_stops_content_consumption (test_runtime_adversarial.AdversarialRuntimeTests.test_terminal_marker_stops_content_consumption) ... ok
test_writer_flush_failure_is_reported_and_close_finishes (test_runtime_adversarial.AdversarialRuntimeTests.test_writer_flush_failure_is_reported_and_close_finishes) ... ok
test_name_removed_score_survives_name_mutation (test_selection_v6.SelectionTests.test_name_removed_score_survives_name_mutation) ... ok
test_recorded_ablation_replays_and_remains_separate_from_E1 (test_selection_v6.SelectionTests.test_recorded_ablation_replays_and_remains_separate_from_E1) ... ok
test_unknown_name_is_not_silent_negative (test_selection_v6.SelectionTests.test_unknown_name_is_not_silent_negative) ... ok
test_same_corpus_replay_is_not_replication (test_source_tiers_v6.SourceTierTests.test_same_corpus_replay_is_not_replication) ... ok
test_three_tier_ledger_replays_and_preserves_values (test_source_tiers_v6.SourceTierTests.test_three_tier_ledger_replays_and_preserves_values) ... ok
test_urls_and_one_confirmed_endpoint_do_not_upgrade_the_claim (test_source_tiers_v6.SourceTierTests.test_urls_and_one_confirmed_endpoint_do_not_upgrade_the_claim) ... ok
test_km_no_median_and_negative_duration (test_uncertainty.UncertaintyTests.test_km_no_median_and_negative_duration) ... ok
test_km_tied_events_use_risk_before_censoring (test_uncertainty.UncertaintyTests.test_km_tied_events_use_risk_before_censoring) ... ok
test_wilson_exposes_small_perfect_sample_and_absent_precision (test_uncertainty.UncertaintyTests.test_wilson_exposes_small_perfect_sample_and_absent_precision) ... ok
test_archive_clock_is_original_ts_not_rcs_checkout_date (test_v2.V2Tests.test_archive_clock_is_original_ts_not_rcs_checkout_date) ... ok
test_asn_cannot_change_six_rule_score (test_v2.V2Tests.test_asn_cannot_change_six_rule_score) ... ok
test_fp_sets_are_not_pooled_and_unknown_not_zero (test_v2.V2Tests.test_fp_sets_are_not_pooled_and_unknown_not_zero) ... ok
test_gate_rejects_undersized_or_unsourced_human_sets (test_v2.V2Tests.test_gate_rejects_undersized_or_unsourced_human_sets) ... ok
test_initial_revision_uses_description_metadata (test_v2.V2Tests.test_initial_revision_uses_description_metadata) ... ok
test_modal_window_is_half_open_and_deduplicates_sites (test_v2.V2Tests.test_modal_window_is_half_open_and_deduplicates_sites) ... ok
test_probes_and_other_attempts_do_not_enter_traffic_metrics (test_v2.V2Tests.test_probes_and_other_attempts_do_not_enter_traffic_metrics) ... ok
test_descriptive_burst_cannot_change_five_rule_prediction (test_v3.V3Tests.test_descriptive_burst_cannot_change_five_rule_prediction) ... ok
test_missing_footprint_does_not_exclude_operator_attribution (test_v3.V3Tests.test_missing_footprint_does_not_exclude_operator_attribution) ... ok
test_nonexistent_version_caption_does_not_supply_revision (test_v3.V3Tests.test_nonexistent_version_caption_does_not_supply_revision) ... ok
test_per_rule_recall_keeps_unknowns_and_excludes_humans (test_v3.V3Tests.test_per_rule_recall_keeps_unknowns_and_excludes_humans) ... ok
test_population_fp_is_unknown_when_cadence_missing (test_v3.V3Tests.test_population_fp_is_unknown_when_cadence_missing) ... ok
test_v3_corpus_rejects_forged_body_and_wrong_engine (test_v3.V3Tests.test_v3_corpus_rejects_forged_body_and_wrong_engine) ... ok
test_b1_is_a_single_identified_author_and_not_a_population (test_v5_report.ReportTests.test_b1_is_a_single_identified_author_and_not_a_population) ... ok
test_interpretation_is_additive_and_idempotent (test_v5_report.ReportTests.test_interpretation_is_additive_and_idempotent) ... ok
test_limitations_gate_ignores_table_whitespace_but_rejects_missing_rows (test_v5_report.ReportTests.test_limitations_gate_ignores_table_whitespace_but_rejects_missing_rows) ... ok
test_negative_interval_keeps_sign_and_event_scopes (test_v5_report.ReportTests.test_negative_interval_keeps_sign_and_event_scopes) ... ok
test_negative_spec_example_is_front_page_and_later_interpretation (test_v5_report.ReportTests.test_negative_spec_example_is_front_page_and_later_interpretation) ... ok
test_table_compaction_preserves_cells_and_numbers_within_report_limit (test_v5_report.ReportTests.test_table_compaction_preserves_cells_and_numbers_within_report_limit) ... ok

----------------------------------------------------------------------
Ran 86 tests in 5.537s

OK
exit: 0
```

```text
D:\code\agent-detection-latency\.venv\Scripts\python.exe -B -m unittest test_offline -v
test_synthetic_e1_cli_writes_failure_with_both_precision_views (test_offline.CLITests.test_synthetic_e1_cli_writes_failure_with_both_precision_views) ... ok
test_synthetic_e2_cli_reports_two_arms (test_offline.CLITests.test_synthetic_e2_cli_reports_two_arms) ... ok
test_abstention_stays_in_denominators_and_reports_stratum (test_offline.E1Tests.test_abstention_stays_in_denominators_and_reports_stratum) ... ok
test_balanced_precision_does_not_pass_deployment_gate (test_offline.E1Tests.test_balanced_precision_does_not_pass_deployment_gate) ... ok
test_frozen_point_and_duplicate_or_missing_evidence (test_offline.E1Tests.test_frozen_point_and_duplicate_or_missing_evidence) ... ok
test_incomplete_roster_cannot_pass_and_dates_are_checked (test_offline.E1Tests.test_incomplete_roster_cannot_pass_and_dates_are_checked) ... ok
test_original_extractor_and_unknown_evidence (test_offline.E1Tests.test_original_extractor_and_unknown_evidence) ... ok
test_zero_observed_fp_cannot_certify_low_base_rate_precision (test_offline.E1Tests.test_zero_observed_fp_cannot_certify_low_base_rate_precision) ... ok
test_changed_task_and_reused_session_cannot_masquerade_as_pair (test_offline.E2Tests.test_changed_task_and_reused_session_cannot_masquerade_as_pair) ... ok
test_equal_time_decay_does_not_establish_publication_decay (test_offline.E2Tests.test_equal_time_decay_does_not_establish_publication_decay) ... ok
test_leakage_missing_pairs_and_changed_signatures_fail (test_offline.E2Tests.test_leakage_missing_pairs_and_changed_signatures_fail) ... ok
test_randomization_is_deterministic_seventy_thirty (test_offline.E2Tests.test_randomization_is_deterministic_seventy_thirty) ... ok
test_twenty_point_boundary_uses_exact_paired_fractions (test_offline.E2Tests.test_twenty_point_boundary_uses_exact_paired_fractions) ... ok
test_missing_documents_do_not_change_research_not_run (test_offline.ProtocolTests.test_missing_documents_do_not_change_research_not_run) ... ok
test_old_one_row_archive_or_independence_claim_fails (test_offline.ProtocolTests.test_old_one_row_archive_or_independence_claim_fails) ... ok
test_protocol_gate_portable_line_endings_and_preservation (test_offline.ProtocolTests.test_protocol_gate_portable_line_endings_and_preservation) ... ok
test_synthetic_artifacts_cannot_upgrade_research_status (test_offline.ProtocolTests.test_synthetic_artifacts_cannot_upgrade_research_status) ... ok
test_exact_minimum_avoids_float_ceiling_off_by_one (test_offline.RateTests.test_exact_minimum_avoids_float_ceiling_off_by_one) ... ok
test_given_base_rate_arithmetic (test_offline.RateTests.test_given_base_rate_arithmetic) ... ok
test_invalid_counts_and_undefined_precision (test_offline.RateTests.test_invalid_counts_and_undefined_precision) ... ok
test_nonzero_fp_uses_exact_binomial_not_rule_of_three (test_offline.RateTests.test_nonzero_fp_uses_exact_binomial_not_rule_of_three) ... ok
test_zero_fp_bound_and_distinct_precision_scenario (test_offline.RateTests.test_zero_fp_bound_and_distinct_precision_scenario) ... ok

----------------------------------------------------------------------
Ran 22 tests in 1.168s

OK
exit: 0
```

```text
D:\code\agent-detection-latency\.venv\Scripts\python.exe -B -m ruff check . --no-cache
All checks passed!
exit: 0
```

```text
D:\code\agent-detection-latency\.venv\Scripts\python.exe -B -m mypy analysis honeypot tests experiments e1.py e2.py rates.py protocol_gate.py test_offline.py
Success: no issues found in 87 source files
exit: 0
```

```text
D:\code\agent-detection-latency\.venv\Scripts\python.exe -B -m analysis.report_layout_v6
{"pages": 4, "words": 1782, "page_size": "A4", "body_font_pt": 10, "pdf_path": "reports/v6/WRITEUP.pdf", "pdf_sha256": "9d5327e0f521e8c95685884eb179765957b048dab0963039a4d28e3f8db06cdd", "source_canonical_sha256": "1d40cad1ba1b53ff305eb4199ecb445981cfe5af029687a93b2732f1e26a0203", "html_sha256": "d0765b13e6e18189bbdd1d007b93c5e6a480f9dcccdace8b4c07dcba3256c41c", "renderer": "msedge.exe", "scope": "Actual page objects in a native-browser PDF. Word count is not used to infer page count; no external assets or sources are loaded."}
exit: 0
```

Final submission verification (2026-12-20): the registered 300-word/program expression from analysis/acceptance.py passed, as did all eleven phrase pins and the required numbers. The final WGA paragraph is 77 words (25.67%). It cites the v3.3 map at 83aef1f9274d9fe46d223e1409f4d3f504a01534 and the original v3.2 source at 1658c25.

Full suite: 86 tests passed in 5.413 seconds. Offline suite: 22 tests passed in 1.136 seconds. Ruff passed, mypy passed (87 files), the four-page PDF/source validation passed, and git fsck --full passed. The report still has 1782 words. Its PDF was re-rendered with the existing native browser after the archived-source link changed; the research numbers were not changed.

| Brief measure | Original archived artifact | Submission |
| --- | ---: | ---: |
| Words / WGA paragraph | 300 / 78 | 300 / 77 |
| Em dashes | 0 | 0 |
| Semicolons | 6 | 2 |
| Technical triads, manually classified | 4 | 3 |
| Sentences | 21 | 26 |
| Sentence mean / population SD | 14.286 / 8.270 | 11.538 / 8.326 |
| Sentences below 8 / above 28 words | 6 / 1 | 12 / 1 |
| Paragraph pairs within 3 words | 6 | 4 |
| Bold / backtick spans / table rows | 1 / 0 / 0 | 1 / 0 / 0 |
| Prose lines containing colon fragments | 3 | 3 |

Paragraph lengths are 27/33/49/31/28/35/20/77. The latest pass changes paragraph placement, not the brief's sentence lengths. Further months require extension moved to month two. The month-three rhetorical list was reduced earlier; technical enumerations remain. The brief is more fragmented than the original baseline, as the mean and count show. The latest instruction forbids another sentence rewrite, so this is a stated residue, not a claimed improvement.

All tracked Markdown, JSON and Python files were scanned for stale local history/ paths. The sole remaining literal is in docs/history/e1_pre_run/WRITEUP.md, whose canonical protected text is unchanged (SHA-256 85075fcbee212badbb64aea8a37eca31281fd09d2670948684f3e08008e2957e). Windows CRLF bytes differ from the canonical LF digest; the repository preservation check explicitly normalizes them. baseline.json remains at its verified read path.

Public surface: README links the brief and current results. History stays tracked under docs/history, with undated m3-wga and m3-tokens phase names. The two old verification receipts remain explicitly ARCHIVED; current word/phrase/hash checks are above. application/ is ignored scratch. analysis/acceptance.py remains whole because gates and tests import it. Seven recent main commits received the supplied author email; the original archive and older 18 December ancestry retain their identities.

Cold read: No conformity assessment stays terse because it is a real limitation. The existing A second, smaller direction label remains the sole bold span. The baseline warning and undefined-precision sentences remain because dropping them would change the evidence. No further polish justified altering the frozen scope or the word budget. System vocabulary and strict/partial annotation choices were retained rather than renamed.

The README now opens with the sourced interval and the failed detector, before the replay machinery. The aphorism and badge explanation are removed; author details are reduced to contact and course admission. The required later-interpretation note remains below the evidence index. Every previously published README number remains. The source dates do not support a July escape story, and the located public notices do not establish a private-detection upper bound, so neither claim was added.

The brief explains the recorder before the study results. It remains exactly 300 words, with all eleven phrase pins and the 77-word final WGA paragraph. Short sentences fell from 12 to 9, sentence count from 26 to 23. Its v3.3 citation now resolves to `bb883d238ebc7a702698474a4217636f8c30283e`; the original `1658c25` source remains archived. The current brief SHA-256 is `107ea232c5ef7ddb0a539cae72b7e143c70cb1aff4bd27d77903dbf0ba760374`.

The 86-test suite and 22 offline tests passed. Ruff and mypy passed, and both v5/v6 integration gates retained their research outcomes and published numbers. The four-page PDF and its source are unchanged. Prior submission statistics above describe the earlier artifact on `393e587`.
