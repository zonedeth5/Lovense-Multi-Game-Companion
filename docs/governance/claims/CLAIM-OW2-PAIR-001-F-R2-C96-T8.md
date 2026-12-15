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
- **Status:** CLAIMED; implementation and CI NOT_RUN.
- **Next:** Compare TEMP-A against at least one materially distinct temporal method on matched synthetic fixtures after this evaluator is independently tested. Preserve competing methods and do not select a winner from synthetic results alone.
