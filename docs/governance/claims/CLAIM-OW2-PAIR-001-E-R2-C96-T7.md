# Claim — OW2-PAIR-001.e adversarial f3/f4 integration tests

- **Claim ID:** CLAIM-OW2-PAIR-001-E-R2-C96-T7
- **Run / cycle / turn:** Run 2 / Global Cycle 96 / Turn 7
- **Claimant:** ChatGPT inline continuation; manual, not scheduled Worker03.
- **Claimed at:** 2026-12-14 (local session date; repository records use UTC where available).
- **Bounded slice:** Add deterministic synthetic integration tests that pass canonical record fixtures through the composed provenance, source-group, semantic/lineage, and TEMP-A temporal grouping path. Explicitly expose fixed-gap false-merge and fragmentation counterexamples without tuning G or asserting an optimal method.
- **Acceptance criteria:**
  1. Valid fixtures with unique, identity-valid source hashes reach the temporal grouper; invalid/leaking fixtures fail closed or abstain before grouping.
  2. Source-group, split, timebase, source-clock, and normalized-label boundaries remain isolated.
  3. Fixed-gap false-merge and fragmentation cases are retained as known limitations, with observed-support intervals not misrepresented as ground-truth boundaries.
  4. Input ordering does not alter deterministic output.
  5. Unknown, ambiguous, unreviewed, rejected, timestamp-only, and mixed-coordinate records do not become grouped positive events.
  6. Member uncertainty, evidence references, parent lineage, and record identity survive the combined path.
  7. Exact-commit CI and Python compilation are checked; no local/CI result is claimed until observed.
- **Evidence class:** DEFINITION + DERIVATION + SIMULATION (synthetic tests only).
- **Dependencies:** OW2-PAIR-001.a provenance contract; .b source-group audit; .c semantic/lineage audit; .d TEMP-A fixed-gap implementation.
- **Limits:** No real/private dataset, clock calibration, frame-rate conversion, Windows execution, performance benchmark, training, live game/provider/account/network, bridge, device, or production validation.
- **Shared queue:** OUTSTANDING_TASKS.md remains unreconciled from the earlier large-file update failure. This dedicated claim is a fallback record, not a queue status update.
- **Implementation:** Added `modules/overwatch-2/tools/dataset-audit/tests/test_f3_f4_integration.py` (10 integration tests); commit `b009a1186341a441ac6ad4ad798727005befc793`.
- **CI:** GitHub Actions run 49467123752 / job 152278192652 SUCCESS; 95/95 repository tests PASS; explicit py_compile PASS on the exact test commit. Runner: Ubuntu / Python 3.12.
- **Observed counterexamples:** fixed-gap G=1 merges two constructed adjacent same-label independent events; G=1 splits a constructed sparsely observed single event. Both outputs are explicitly observed-support envelopes, not ground-truth boundaries.
- **Status:** IMPLEMENTED_AND_SYNTHETICALLY_CHECKED; focus-pair acceptance remains OPEN.
- **Limits:** no real/private data, event truth, Windows execution, performance, clock calibration, frame-rate mapping, training, live game/provider/account/network, bridge, device, or production validation.
- **Next:** continue the connected f3/f4 evaluation path with explicit event-level metrics and retained synthetic raw results; do not promote TEMP-A based on these tests.
