# CLAIM-OW2-PAIR-001-D-R2-C96-T6

- **Task:** OW2-PAIR-001.d — deterministic temporal grouping baseline, bounded to verified frame-index observations.
- **Run/cycle/turn:** Run 2 / Global Cycle 96 / Turn 6.
- **Claimant:** ChatGPT inline continuation; manual, not scheduled Worker03.
- **Scope:** one tool folder, `modules/overwatch-2/tools/dataset-audit/`; implement TEMP-A fixed-gap grouping with explicit unit, partition, onset/offset, abstention and lineage semantics; synthetic tests only.
- **Preconditions:** existing .a provenance and .c semantic-state validators; OW2-FEAT-EXP-001 design register. No task queue claim write yet; queue update has previously failed and remains a governance limitation.
- **Acceptance:** reject malformed documents/parameters; only REVIEWED_CONFIRMED, provenance-verified, temporal-eligible observations enter groups; partition by source_group_id, timebase, source_clock and normalized_label; frame_index only, nonnegative integer; deterministic sort; join when frame delta <= max_gap_frames; half-open observed-support interval [first_frame, last_frame+1); retain record IDs, member uncertainty and evidence lineage; never infer milliseconds or semantic truth; CLI requires --offline and --synthetic-only; adversarial synthetic tests cover permutation, partition leakage, gap boundary, abstentions, invalid input and duplicates.
- **Evidence policy:** DEFINITION / DERIVATION / SIMULATION allowed, separately classified; no synthetic-to-empirical promotion.
- **Safety:** no game/client/provider/account/network/process access, private data, bridge, device, training, production integration or live validation.
- **Status:** CLAIMED; synthetic-only implementation slice.
