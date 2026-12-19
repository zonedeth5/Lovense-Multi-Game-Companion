# Claim — OW2-PAIR-001.f event-level synthetic evaluation contract

- **Claim ID:** CLAIM-OW2-PAIR-001-F-R2-C96-T8
- **Run / cycle / turn:** Run 2 / Global Cycle 96 / Turn 8
- **Claimant:** ChatGPT inline continuation; manual, not scheduled Worker03.
- **Claimed before implementation:** 2026-12-14.
- **Bounded slice:** Implement a deterministic offline evaluator for TEMP-A candidate intervals against explicitly authored synthetic ground-truth intervals. Report event-level matching, precision/recall/F1, temporal IoU, onset/offset error, unmatched events, observation coverage, and explicit non-computation of false-events-per-minute when no verified frame-rate mapping exists.
- **Acceptance criteria:**
  1. Validate prediction and truth interval shapes, identity fields, nonnegative integer frame coordinates, and half-open interval semantics.
  2. Match events one-to-one only within identical source-group, timebase, source-clock, and normalized-label partitions, using a declared temporal-IoU threshold.
  3. Use deterministic maximum-cardinality bipartite matching; retain matched pair IoU and onset/offset absolute errors, plus unmatched prediction/truth IDs.
  4. Report precision, recall, and F1 with explicit undefined cases; do not silently assign a score when denominator is zero.
  5. Report frame-based temporal errors only; false-events-per-minute remains NOT_COMPUTED unless a separately verified frame-rate mapping is supplied.
  6. Preserve raw predicted groups and synthetic truth references in the JSON report; report abstention/coverage separately from event correctness.
  7. Include adversarial tests for duplicate predictions, partition mismatch, threshold boundaries, deterministic tie handling, invalid/reversed intervals, and empty prediction/truth sets.
  8. Exact-commit CI and Python compilation must pass before claiming synthetic verification.
- **Evidence class:** DEFINITION + DERIVATION + SIMULATION (synthetic evaluation only).
- **Dependencies:** OW2-PAIR-001.a provenance contract; .b source-group audit; .c semantic/lineage audit; .d TEMP-A; .e combined adversarial integration tests.
- **Limits:** Synthetic truth is constructed test truth, not real annotation truth. No private dataset, clock calibration, frame-rate inference, Windows execution, performance benchmark, training, live game/provider/account/network, bridge, device, or production validation.
- **Shared queue:** OUTSTANDING_TASKS.md remains unreconciled from the earlier large-file update failure. This claim is a fallback record, not a queue status update.
- **Implementation:** Added `modules/overwatch-2/tools/dataset-audit/evaluate_temporal_events.py` and `tests/test_temporal_event_evaluation.py`; evaluator source commit `a1a7b914f8d7c50a3a21f02cc44a1511e7227eb9`; regression-test commit `174322c0c5d8178a89e5242703c27684b97b6351`; workflow compile-list commit `70a5c865e253c9039dc1aec42ffe0926885f67ea`; documentation commit `a34cb21429439c928b07a8fd06f78c9c8996df10`.
- **Verification:** First coverage-accounting CI run 49467960217 failed because the evaluator allowed unaccounted observations. The evaluator was tightened to require grouped + abstained observations = records checked. Follow-up GitHub Actions run 49467984039 / job 152281010929 SUCCESS; 107/107 tests PASS; explicit py_compile PASS, including evaluator and tests.
- **Observed method:** Deterministic maximum-cardinality one-to-one matching within source-group/timebase/source-clock/label partitions; temporal-IoU threshold; stable tie ordering; explicit unmatched IDs; frame onset/offset errors; precision/recall/F1 with undefined empty-denominator cases. False-events-per-minute is NOT_COMPUTED without verified frame-rate mapping.
- **Sequencing qualification:** This implementation was completed as a manual parallel contribution while the nine-stage Turn 8 process had .f marked CLAIMED during Stage 1. It does not complete the separate Stage 2 orthogonal-concept research requirement and does not authorize skipping that stage. Keep the evaluator UNPROMOTED pending Stage 2 review and later matched-method evaluation.
- **Status:** IMPLEMENTED_AND_SYNTHETICALLY_CHECKED; STAGE_3_MATHEMATICAL_REVIEW_REQUIRED; FOCUS_PAIR_ACCEPTANCE_OPEN.
- **Next:** Complete Stage 3 mathematical decomposition as recorded in the current module handoff: formalize maximum-cardinality versus pure IoU-maximizing assignment and construct a minimal counterexample. Then compare TEMP-A with materially distinct methods on matched synthetic fixtures. Preserve competing methods and do not select a winner from synthetic results alone.
