# OW2 Stage 8 — v1 compatibility and v2 regression CI evidence

- Date: 2026-12-16
- Repository: `zonedeth5/Lovense-Multi-Game-Companion`
- Branch: `community-development`
- Triggering commit: `4f14da064aea6561f4496cbc138b0807819a5b03`
- GitHub Actions run: `49741151936`
- Job: `synthetic-eligibility-compatibility` (`153229896710`)
- Job conclusion: `success`
- Python: 3.12.16
- Evidence class: OBSERVATION (GitHub Actions output)
- Scope: offline synthetic compatibility only; no product runtime, live game/provider/account, real/private assets, bridge, device, or actuation.

## Commands executed

1. `python -S -m unittest -v test_eligibility_oracle test_eligibility_envelope`
2. `python -S -m unittest -v test_eligibility_envelope_v2`
3. `python -S -m py_compile eligibility_oracle.py test_eligibility_oracle.py eligibility_envelope.py test_eligibility_envelope.py eligibility_envelope_v2.py test_eligibility_envelope_v2.py`

## Raw test output — v1 primitive and typed envelope

```text
test_all_true_only_marks_supplied_predicates_true (test_eligibility_oracle.ExistingEligibilityOracleTests.test_all_true_only_marks_supplied_predicates_true) ... ok
2026-12-16T07:09:39.2107904Z test_empty_name_rejected (test_eligibility_oracle.ExistingEligibilityOracleTests.test_empty_name_rejected) ... ok
2026-12-16T07:09:39.2108819Z test_empty_predicates_rejected (test_eligibility_oracle.ExistingEligibilityOracleTests.test_empty_predicates_rejected) ... ok
2026-12-16T07:09:39.2128914Z test_exhaustive_seven_predicate_kleene_conjunction (test_eligibility_oracle.ExistingEligibilityOracleTests.test_exhaustive_seven_predicate_kleene_conjunction) ... ok
2026-12-16T07:09:39.2129960Z test_false_dominates_unknown (test_eligibility_oracle.ExistingEligibilityOracleTests.test_false_dominates_unknown) ... ok
2026-12-16T07:09:39.2130625Z test_invalid_states_rejected (test_eligibility_oracle.ExistingEligibilityOracleTests.test_invalid_states_rejected) ... ok
2026-12-16T07:09:39.2131334Z test_unknown_denies_without_becoming_false (test_eligibility_oracle.ExistingEligibilityOracleTests.test_unknown_denies_without_becoming_false) ... ok
2026-12-16T07:09:39.2132053Z test_generator_supported (test_eligibility_oracle.PrimitiveHardeningTests.test_generator_supported) ... ok
2026-12-16T07:09:39.2149463Z test_non_iterable_rejected_as_value_error (test_eligibility_oracle.PrimitiveHardeningTests.test_non_iterable_rejected_as_value_error) ... ok
2026-12-16T07:09:39.2150184Z test_result_does_not_claim_authorization (test_eligibility_oracle.PrimitiveHardeningTests.test_result_does_not_claim_authorization) ... ok
2026-12-16T07:09:39.2150849Z test_scalar_bytes_rejected (test_eligibility_oracle.PrimitiveHardeningTests.test_scalar_bytes_rejected) ... ok
2026-12-16T07:09:39.2151430Z test_scalar_string_rejected (test_eligibility_oracle.PrimitiveHardeningTests.test_scalar_string_rejected) ... ok
2026-12-16T07:09:39.2857716Z test_binding_digest_changes_for_revision_purpose_component_and_evidence_revision (test_eligibility_envelope.TypedEnvelopeContractTests.test_binding_digest_changes_for_revision_purpose_component_and_evidence_revision) ... ok
2026-12-16T07:09:39.2859295Z test_binding_digest_changes_when_policy_version_changes (test_eligibility_envelope.TypedEnvelopeContractTests.test_binding_digest_changes_when_policy_version_changes) ... ok
2026-12-16T07:09:39.2861163Z test_binding_digest_is_stable_under_component_and_predicate_order (test_eligibility_envelope.TypedEnvelopeContractTests.test_binding_digest_is_stable_under_component_and_predicate_order) ... ok
2026-12-16T07:09:39.2862892Z test_component_inventory_rejects_unlisted_extra_component (test_eligibility_envelope.TypedEnvelopeContractTests.test_component_inventory_rejects_unlisted_extra_component) ... ok
2026-12-16T07:09:39.2864216Z test_evaluation_timestamp_requires_explicit_timezone (test_eligibility_envelope.TypedEnvelopeContractTests.test_evaluation_timestamp_requires_explicit_timezone) ... ok
2026-12-16T07:09:39.2865699Z test_evidence_backed_not_applicable_maps_to_true (test_eligibility_envelope.TypedEnvelopeContractTests.test_evidence_backed_not_applicable_maps_to_true) ... ok
2026-12-16T07:09:39.2866999Z test_evidence_observed_after_evaluation_is_rejected (test_eligibility_envelope.TypedEnvelopeContractTests.test_evidence_observed_after_evaluation_is_rejected) ... ok
2026-12-16T07:09:39.2868423Z test_evidence_reference_has_explicit_status_field (test_eligibility_envelope.TypedEnvelopeContractTests.test_evidence_reference_has_explicit_status_field) ... ok
2026-12-16T07:09:39.2869664Z test_evidence_timestamp_requires_timezone (test_eligibility_envelope.TypedEnvelopeContractTests.test_evidence_timestamp_requires_timezone) ... ok
2026-12-16T07:09:39.2870858Z test_not_applicable_rejects_revoked_evidence (test_eligibility_envelope.TypedEnvelopeContractTests.test_not_applicable_rejects_revoked_evidence) ... ok
2026-12-16T07:09:39.2872301Z test_not_applicable_requires_reason_and_evidence (test_eligibility_envelope.TypedEnvelopeContractTests.test_not_applicable_requires_reason_and_evidence) ... ok
2026-12-16T07:09:39.2873541Z test_policy_rejects_scalar_string_as_identifier_set (test_eligibility_envelope.TypedEnvelopeContractTests.test_policy_rejects_scalar_string_as_identifier_set) ... ok
2026-12-16T07:09:39.2883885Z test_rejects_asset_revision_or_policy_version_mismatch (test_eligibility_envelope.TypedEnvelopeContractTests.test_rejects_asset_revision_or_policy_version_mismatch) ... ok
2026-12-16T07:09:39.2885047Z test_rejects_duplicate_component_ids (test_eligibility_envelope.TypedEnvelopeContractTests.test_rejects_duplicate_component_ids) ... ok
2026-12-16T07:09:39.2886167Z test_rejects_duplicate_predicate_names (test_eligibility_envelope.TypedEnvelopeContractTests.test_rejects_duplicate_predicate_names) ... ok
2026-12-16T07:09:39.2887309Z test_rejects_invalid_or_duplicate_evidence_identifiers (test_eligibility_envelope.TypedEnvelopeContractTests.test_rejects_invalid_or_duplicate_evidence_identifiers) ... ok
2026-12-16T07:09:39.2888623Z test_rejects_missing_required_component (test_eligibility_envelope.TypedEnvelopeContractTests.test_rejects_missing_required_component) ... ok
2026-12-16T07:09:39.2890229Z test_rejects_missing_required_predicate (test_eligibility_envelope.TypedEnvelopeContractTests.test_rejects_missing_required_predicate) ... ok
2026-12-16T07:09:39.2891618Z test_rejects_non_string_predicate_state_cleanly (test_eligibility_envelope.TypedEnvelopeContractTests.test_rejects_non_string_predicate_state_cleanly) ... ok
2026-12-16T07:09:39.2893556Z test_rejects_true_or_false_without_evidence_reference (test_eligibility_envelope.TypedEnvelopeContractTests.test_rejects_true_or_false_without_evidence_reference) ... ok
2026-12-16T07:09:39.2894967Z test_rejects_unsupported_purpose (test_eligibility_envelope.TypedEnvelopeContractTests.test_rejects_unsupported_purpose) ... ok
2026-12-16T07:09:39.2896330Z test_result_changes_when_revision_purpose_or_component_set_changes (test_eligibility_envelope.TypedEnvelopeContractTests.test_result_changes_when_revision_purpose_or_component_set_changes) ... ok
2026-12-16T07:09:39.2897577Z test_result_exposes_binding_digest (test_eligibility_envelope.TypedEnvelopeContractTests.test_result_exposes_binding_digest) ... ok
2026-12-16T07:09:39.2898654Z test_revoked_evidence_cannot_support_true_or_false (test_eligibility_envelope.TypedEnvelopeContractTests.test_revoked_evidence_cannot_support_true_or_false) ... ok
2026-12-16T07:09:39.2900245Z test_unknown_applicability_rejects_malformed_evidence_reference (test_eligibility_envelope.TypedEnvelopeContractTests.test_unknown_applicability_rejects_malformed_evidence_reference) ... ok
2026-12-16T07:09:39.2901826Z test_unknown_applicability_rejects_untyped_evidence_reference (test_eligibility_envelope.TypedEnvelopeContractTests.test_unknown_applicability_rejects_untyped_evidence_reference) ... ok
2026-12-16T07:09:39.2903551Z test_unknown_applicability_remains_unknown (test_eligibility_envelope.TypedEnvelopeContractTests.test_unknown_applicability_remains_unknown) ... ok
2026-12-16T07:09:39.2904997Z test_valid_request_returns_bound_non_authorizing_result (test_eligibility_envelope.TypedEnvelopeContractTests.test_valid_request_returns_bound_non_authorizing_result) ... ok
2026-12-16T07:09:39.2906047Z 
2026-12-16T07:09:39.2906316Z ----------------------------------------------------------------------
2026-12-16T07:09:39.2906876Z Ran 40 tests in 0.081s
2026-12-16T07:09:39.2907170Z 
2026-12-16T07:09:39.2907369Z OK
2026-12-16T07:09:39.2983412Z
```

## Raw test output — v2 synthetic envelope

```text
test_all_unprovisioned_trust_gates_remain_unknown_and_no_authorization (test_eligibility_envelope_v2.EligibilityEnvelopeV2ContractTests.test_all_unprovisioned_trust_gates_remain_unknown_and_no_authorization) ... ok
2026-12-16T07:09:39.3431663Z test_atomic_records_keep_scope_and_exact_evidence_association (test_eligibility_envelope_v2.EligibilityEnvelopeV2ContractTests.test_atomic_records_keep_scope_and_exact_evidence_association) ... ok
2026-12-16T07:09:39.3433863Z test_complete_atomic_inventory_has_five_plus_two_per_component (test_eligibility_envelope_v2.EligibilityEnvelopeV2ContractTests.test_complete_atomic_inventory_has_five_plus_two_per_component) ... ok
2026-12-16T07:09:39.3435665Z test_content_aggregate_is_recomputed_from_atomic_records (test_eligibility_envelope_v2.EligibilityEnvelopeV2ContractTests.test_content_aggregate_is_recomputed_from_atomic_records) ... ok
2026-12-16T07:09:39.3438278Z test_digest_binds_component_identity (test_eligibility_envelope_v2.EligibilityEnvelopeV2ContractTests.test_digest_binds_component_identity) ... ok
2026-12-16T07:09:39.3441096Z test_digest_is_invariant_to_evidence_reference_order (test_eligibility_envelope_v2.EligibilityEnvelopeV2ContractTests.test_digest_is_invariant_to_evidence_reference_order) ... ok
2026-12-16T07:09:39.3447474Z test_digest_is_order_independent_and_binds_semantic_inputs (test_eligibility_envelope_v2.EligibilityEnvelopeV2ContractTests.test_digest_is_order_independent_and_binds_semantic_inputs) ... ok
2026-12-16T07:09:39.3448988Z test_missing_extra_duplicate_and_empty_records_are_rejected (test_eligibility_envelope_v2.EligibilityEnvelopeV2ContractTests.test_missing_extra_duplicate_and_empty_records_are_rejected) ... ok
2026-12-16T07:09:39.3451227Z test_not_applicable_never_becomes_true_from_caller_reason_or_current_label (test_eligibility_envelope_v2.EligibilityEnvelopeV2ContractTests.test_not_applicable_never_becomes_true_from_caller_reason_or_current_label) ... ok
2026-12-16T07:09:39.3452344Z test_package_owned_predicate_baseline_is_exact (test_eligibility_envelope_v2.EligibilityEnvelopeV2ContractTests.test_package_owned_predicate_baseline_is_exact) ... ok
2026-12-16T07:09:39.3453383Z test_public_request_has_no_caller_trust_or_policy_injection_fields (test_eligibility_envelope_v2.EligibilityEnvelopeV2ContractTests.test_public_request_has_no_caller_trust_or_policy_injection_fields) ... ok
2026-12-16T07:09:39.3453921Z 
2026-12-16T07:09:39.3454058Z ----------------------------------------------------------------------
2026-12-16T07:09:39.3454368Z Ran 11 tests in 0.003s
2026-12-16T07:09:39.3454539Z 
2026-12-16T07:09:39.3454656Z OK
2026-12-16T07:09:39.3534237Z
```

## Result

- v1 primitive + typed-envelope suite: 40 tests, 0 failures, 0 errors.
- v2 synthetic-envelope suite: 11 tests, 0 failures, 0 errors.
- Total: 51 tests passed.
- Compilation: all six v1/v2 source and test modules compiled successfully (CI step conclusion: success).
- This is not full repository CI and does not validate legal rights, evidence truth, inventory completeness, production trust, or operational authorization.
- F3 remains EXTERNALLY_BLOCKED; all unprovisioned trust gates remain U; authorization remains NOT_EVALUATED.
