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
- **Status:** CLAIMED; implementation and acceptance NOT_YET_VERIFIED.
- **Next:** Implement only the combined synthetic adversarial test layer, run exact-commit CI, then append one knowledge claim and complete governance/checklist/handoff/footer readback.
