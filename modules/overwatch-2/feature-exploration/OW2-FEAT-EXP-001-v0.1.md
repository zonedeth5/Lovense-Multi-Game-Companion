# OW2 Feature Exploration Register v0.1

**Status:** DESIGN_ONLY / NOT APPROVED FOR IMPLEMENTATION  
**Task claim:** CLAIM-OW2-FEAT-EXP-001-R2-C96-T5  
**Scope:** Overwatch 2 only. Synthetic reasoning and design; no game/client/provider/private-data/device access.

## 1. Decision boundary

This register separates (A) how observations enter the system, (B) how candidate temporal intervals are grouped, and (C) whether an event label is true. A temporal grouper may estimate boundaries for eligible observations; it cannot establish source authenticity, semantic truth, or policy authorization. Only records admitted by the existing provenance/source-group/semantic-state gates may be considered. Unknown, ambiguous, unreviewed, stale, or unsupported observations abstain; they are not converted into positive events.

## 2. Observation-path candidates

| ID | Path | Input / output | Advantages | Main failure modes and uncertainty | Privacy / policy disposition |
|---|---|---|---|---|---|
| OBS-A | Authorized local recording or image sequence (passive) | User-selected local media plus frame timestamps -> frame observations | Reproducible; supports frame-level boundary review; no live-client coupling | Missing/dropped frames, variable frame rate, timestamp drift, capture gaps, replay/duplicate leakage; visual cues may be ambiguous | OFFLINE_ONLY; media rights and provenance must be reviewed; never ingest hidden game state |
| OBS-B | Explicit user event marker (active/user-directed) | User marks event type and approximate start/end against a local timeline -> reviewed interval | Directly records user intent; useful for annotation and boundary correction | Recall bias, reaction delay, coarse boundaries, inconsistent annotators; marker is not independent truth | DESIGN_CANDIDATE; no automatic game input or device actuation; user-authored labels still require review |
| OBS-C | Documented provider event/context, if separately authorized | Explicitly documented and permitted self-event/context fields -> source-attributed observation | Potentially lower temporal ambiguity for documented lifecycle/self-event fields | Feature availability/health, client identity, version drift, event delay, undocumented semantics; exact policy/authorization unresolved | LIVE_DISABLED / REVIEW_REQUIRED; no provider connection or output enabled by this register |
| OBS-D (rejected) | Hidden/tactical opponent state, memory inspection, traffic interception, injection, or anti-cheat-adjacent collection | Not accepted | No legitimate benefit can override the module boundary | High policy, privacy, integrity and safety risk | REJECTED; excluded from implementation and evaluation |

## 3. Temporal grouping candidates

All methods operate on an ordered stream of already admitted observations and preserve source-group identity. They emit candidate intervals, not semantic truth. A candidate interval is represented as half-open [onset, offset), with onset <= offset; zero-duration intervals are rejected unless a future schema explicitly defines point events. Frame indices and timestamps are not interchangeable. Millisecond boundaries require a verified timebase or explicit frame-rate mapping; otherwise retain frame-index boundaries and abstain from ms conversion.

| ID | Method | Deterministic rule | Strengths | Failure modes / knobs | Disposition |
|---|---|---|---|---|---|
| TEMP-A | Fixed-gap connected components | Sort by (source_group_id, timebase, timestamp/frame_index, stable record_id); join adjacent eligible observations when nonnegative gap <= fixed G; split on larger gap or identity/timebase change | Simple, auditable, O(n log n) sort + O(n) scan; stable for fixed input and G | G is dataset-dependent; bridges separate events when too large; fragments events when too small; cannot infer missing onset/offset evidence | Baseline candidate; synthetic-first |
| TEMP-B | Sliding-window density / event-count threshold | For each ordered source stream, emit candidate when at least K eligible observations occur in window W; merge overlapping windows under fixed deterministic rule | Can suppress isolated detections and tolerate sparse gaps | K/W create delay and density bias; overlapping windows may duplicate events; sensitivity to sampling rate and missing frames | Compare as alternative; no default selected |
| TEMP-C | Tracklet/state-machine with hysteresis | Per stable track/entity key: INACTIVE -> CANDIDATE after start evidence; ACTIVE after confirmation; end only after end evidence or timeout; retain explicit OCCLUDED/UNKNOWN state | Models persistence and short occlusions; explicit state transitions; can reduce boundary flicker | Requires stable track identity and calibrated start/end evidence; track switches, occlusion and timeout may merge/split events; state-machine assumptions can encode false semantics | Candidate only when stable, non-sensitive track identity is available; no hidden opponent tracking |
| TEMP-D (rejected as sole grouper) | Fixed-duration bucketing | Assign each observation to a wall-clock/frame bucket | Cheap and easy to parallelize | Arbitrary bucket edges split events; boundary shifts with origin; co-occurring events collapse; not event-aware | May be used for summaries, not canonical event grouping |

## 4. Shared invariants and edge-case rules

1. Partition before grouping by verified source_group_id and a single explicit timebase/clock identity. Never join across source groups, assets, exports with unverified lineage, or incompatible clocks.
2. Sort with a stable total order: (time value, source_group_id, record_id). Exact ties remain deterministic; do not rely on input order.
3. Reject negative timestamps, invalid temporal references, missing identity, non-finite numeric values, and contradictory onset/offset pairs. Preserve an issue record; do not silently repair.
4. Duplicate observations are not automatically independent evidence. Exact duplicate record IDs fail; exact same-time same-content observations should be flagged/deduplicated only under a documented identity rule, not by arbitrary list order.
5. Missing frames and occlusion create uncertainty intervals, not fabricated observations. Unknown/ambiguous labels remain abstentions.
6. Boundary uncertainty is propagated. If source uncertainty is u and frame/time mapping uncertainty is v, do not report a sharper boundary than the supported uncertainty; combination rule remains unselected pending a defined statistical model.
7. Candidate groups retain member record IDs, source-group ID, method/version/parameters, onset/offset basis, uncertainty, abstention/review status, and parent lineage.
8. The grouper does not alter source labels, upgrade provenance, or turn candidates into confirmed semantic events.

## 5. Synthetic acceptance matrix

The first implementation candidate must pass deterministic fixtures for:

- Same ordered input produces byte-identical JSON output across repeated runs.
- Permuting input order does not change grouped output after stable sorting.
- Gap exactly G joins; gap G+epsilon splits (boundary convention explicit).
- Different source groups or clock IDs never join, even with zero temporal gap.
- Negative, missing, non-finite, or invalid temporal values fail closed with stable diagnostics.
- Duplicate IDs and exact duplicate observations are diagnosed without double-counting evidence.
- Missing-frame gaps remain visible; no synthetic observations are inserted.
- Unknown/ambiguous/unreviewed/rejected labels remain abstentions and cannot become positive event ground truth.
- Equal timestamps resolve deterministically; zero-duration and reversed intervals follow explicit validation.
- A single long gap cannot bridge two otherwise distinct groups; event output preserves source-group lineage.
- Candidate methods report their parameters and version so outputs can be reproduced.
- Input permutation, duplicate insertion, clock mismatch, source-group mutation, and boundary perturbation are adversarial tests.

## 6. Evaluation plan (not executed)

Compare TEMP-A/B/C on matched synthetic fixtures first, then only on separately rights-cleared and reviewed data. Report event precision/recall/F1, temporal IoU, onset and offset absolute error, false events per minute, duplicate-event rate, abstention coverage/risk, boundary uncertainty, and per-source-group adverse tails. Preserve raw outputs, parameter settings, fixture hashes, and baselines. Split by entire capture/session/source group; use expanding-window walk-forward and a sealed chronological holdout. Never tune thresholds on the sealed holdout. No numerical performance claim is made here.

## 7. Selection status and falsifiers

- **No winner selected.** TEMP-A is the simplest baseline candidate, not an accepted algorithm.
- TEMP-A is falsified as adequate if it materially over-merges distinct synthetic events or fragments one known event under the declared fixture boundary rules.
- TEMP-B is falsified as a useful alternative if its window threshold creates unbounded event delay or systematic boundary bias on controlled fixtures.
- TEMP-C is falsified if state transitions are not deterministic, track identity changes silently merge events, or occlusion is treated as positive evidence.
- Any method is rejected if it crosses source-group/timebase boundaries, upgrades unknown labels, loses lineage, or is non-deterministic under input permutation.

## 8. Evidence and open assumptions

- Evidence class: DEFINITION + DERIVATION + SIMULATION_DESIGN; no test execution in this register.
- No official provider event timing semantics or live availability are asserted.
- No frame-rate, event onset/offset ground truth, annotation agreement, or source clock calibration is assumed.
- Runtime, memory, latency, throughput and annotation burden are NOT_MEASURED.
- Policy and rights: REVIEW_REQUIRED / LIVE_DISABLED.
- This document is a design comparison only; implementation requires a separate bounded task claim and synthetic tests.
