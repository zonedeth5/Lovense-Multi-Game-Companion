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


## Disposition — Run 2 / Global Cycle 96 / Turn 6

- **Status:** IMPLEMENTED_AND_SYNTHETICALLY_CHECKED; pair-level acceptance remains OPEN.
- **Artifacts:** `modules/overwatch-2/tools/dataset-audit/temporal_grouping.py`; `tests/test_temporal_grouping.py`; workflow compile list updated.
- **Contract:** frame_index-only coordinate; partition by source_group_id + timebase + source_clock + normalized_label; join adjacent observations when frame delta <= max_gap_frames; half-open observed-support interval [first_frame, last_frame+1); deterministic record ordering and group IDs; preserve member uncertainty/evidence/parent lineage; abstain for unreviewed/unknown or unsupported timestamp/mixed coordinates; no ms conversion or semantic truth inference.
- **TDD:** first CI run 49463255497 failed one intended partition test because the test helper reused a SHA-256 asset digest across two source groups; this correctly triggered the upstream leakage validator. Test fixture corrected to use SHA-256(record_id) and rerun passed.
- **CI:** run 49463393004 / job 152265797762 SUCCESS; 85/85 repository tests PASS; explicit py_compile includes temporal_grouping.py and tests/*.py. Exact tested code/test commits: temporal tool d1eeda2e6e779a8a4f20bb2cd7785d6eca06302d; test fixture correction 60ebd3af2bd971dffaeda2a0e0f9336508fd41df; CI compile-list commit 8ca4b513cbd3526fbabf136c9fa9e66d81d7cbcf.
- **Evidence class:** DEFINITION + DERIVATION + SIMULATION; all tests synthetic. No empirical event-boundary accuracy, real-data behavior, Windows execution, performance or live integration established.
- **Limits:** frame-index-only v0.1; timestamp_ms-only observations abstain; source clocks/timebases must already be correctly attributed; no calibration or frame-rate conversion; intervals are observed-support envelopes, not inferred ground-truth onset/offset.
- **Next:** evaluate TEMP-A adversarial coverage and compare TEMP-B/C only after review; then pair-level integration and metrics.
