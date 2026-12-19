# OW2 Video Ingestion — Formal Definitions Register v0.1

**Task:** TASK-OW2-VIDEO-INGEST-001  
**Module:** Overwatch 2 video ingestion  
**Branch:** community-development  
**Created:** 2026-12-18  
**Status:** DESIGN REGISTER / PROVISIONAL / NOT IMPLEMENTED  
**Purpose:** Preserve formal definitions, variables, invariants, candidate patterns, and unresolved semantics for later synthesis, flattening, schema design, and testing.

## 1. Governance and epistemic rules

This register is a durable reference database, not an implementation contract unless a later version explicitly promotes selected entries into a normative schema.

1. Entries are append-only. Corrections create a superseding entry; do not silently rewrite historical definitions.
2. Every entry has a stable ID, type, formal statement, scope, assumptions, provenance, status, falsifier or acceptance condition, and dependencies where applicable.
3. Preserve the distinction between:
   - **DEFINITION:** stipulated meaning or notation.
   - **INVARIANT:** property that must hold for every conforming state.
   - **VARIABLE:** named quantity with domain and unit.
   - **PATTERN:** recurring relationship or candidate regularity; not automatically causal.
   - **DERIVATION:** consequence of definitions and stated assumptions.
   - **OBSERVATION:** directly recorded source or execution evidence.
   - **HYPOTHESIS:** testable proposition not yet established.
   - **DECISION:** selected policy or design choice; not evidence of truth.
4. Evidence labels and uncertainty are not collapsed into one confidence score.
5. Mathematical derivation does not establish implementation correctness, empirical validity, or predictive usefulness.
6. Synthetic fixtures validate specified logic only; they do not establish real-video behavior.
7. No media acquisition, playback, or training permission is implied by an entry in this register. The immutable pipeline charter v0.1 remains controlling for rights and acquisition gates.
8. When definitions are later flattened into a canonical schema, preserve source IDs and versioned migration links.

## 2. Status vocabulary

| Status | Meaning |
|---|---|
| PROPOSED | Suggested definition or rule awaiting review. |
| DERIVED | Follows from stated definitions and assumptions; not necessarily tested. |
| PROVISIONAL | Suitable for design use, but unresolved assumptions or edge cases remain. |
| OBSERVED | Directly supported by recorded evidence; evidence reference required. |
| SYNTHETICALLY_TESTED | Tested against named synthetic fixtures; scope limited to those fixtures. |
| EMPIRICALLY_VALIDATED | Supported by authorized real-data evaluation with a documented method and limitations. |
| NORMATIVE | Explicitly adopted into a versioned contract/schema. |
| DEPRECATED | Retained for history but superseded; replacement ID required. |
| UNRESOLVED | Competing definitions or insufficient evidence remain. |

## 3. Core definitions

### DEF-TIME-001 — Source presentation time

- **Type:** DEFINITION
- **Statement:** A source presentation timestamp is an integer PTS interpreted only with its declared rational stream timebase and stream identity.
- **Representation:** `t = PTS × time_base`, where `PTS ∈ ℤ` and `time_base = p/q`, with `p,q ∈ ℤ`, `p > 0`, `q > 0`.
- **Constraints:** Preserve signed PTS. Do not silently convert through floating point or substitute DTS for presentation order.
- **Status:** PROVISIONAL.
- **Provenance:** Stage 9 Step 2 ordinal-ownership design.
- **Dependencies:** DEF-FRAME-001; VAR-TIME-001.

### DEF-FRAME-001 — Timestamp-map-scoped frame identity

- **Type:** DEFINITION
- **Statement:** Within a pinned timestamp-map revision, a decoded frame is identified by `(timestamp_map_revision, stream_index, decoder_output_index)`. A separate contiguous zero-based `frame_ordinal` is assigned to eligible frames in the accepted presentation sequence.
- **Constraints:** Decoder output order, packet submission order, and DTS are distinct concepts. Do not emit hash-based frame IDs until canonical ID preimage serialization is frozen.
- **Status:** PROVISIONAL.
- **Provenance:** Stage 9 Step 2 P0-02 proposal.
- **Dependencies:** DEF-TIME-001; DEF-MAP-001; INV-OWN-001.

### DEF-MAP-001 — Timestamp-map revision

- **Type:** DEFINITION
- **Statement:** An immutable mapping revision scoped to the exact source reference/content identity, video stream, pinned decoder/toolchain fingerprint, presentation-order policy, timestamp interpretation, and eligibility/quarantine rules.
- **Status:** PROVISIONAL.
- **Provenance:** Stage 9 Step 2 P0-02 proposal.
- **Dependencies:** DEF-FRAME-001.

### DEF-CHUNK-001 — Primary chunk ownership interval

- **Type:** DEFINITION
- **Statement:** A primary chunk owns a half-open interval of eligible frame ordinals `[start_ordinal, end_ordinal)` within exactly one timestamp-map segment.
- **Constraints:** Context/overlap references do not create additional primary ownership. Time-range descriptions must map to ordinal ownership.
- **Status:** PROVISIONAL.
- **Provenance:** Stage 9 Step 2 P0-02 proposal.
- **Dependencies:** DEF-FRAME-001; INV-OWN-001; INV-GROUP-001.

### DEF-MEAS-001 — Typed measurement

- **Type:** DEFINITION
- **Statement:** An in-scope numeric measurement is a discriminated value with either a VALUE state or an UNAVAILABLE state.
- **VALUE variant:** typed non-null value, canonical unit, origin, evidence reference, and method reference. Estimated values additionally require uncertainty and estimator revision.
- **UNAVAILABLE variant:** closed-vocabulary reason; value absent. A valid measured zero is VALUE with numeric value zero, never a missing sentinel.
- **Status:** PROVISIONAL.
- **Provenance:** Stage 9 Step 3 P0-03 proposal.
- **Dependencies:** DEF-MEAS-002; INV-MEAS-001.

### DEF-MEAS-002 — Measurement origin

- **Type:** DEFINITION
- **Allowed values:** `SOURCE_REPORTED`, `MEASURED`, `DERIVED`, `ESTIMATED`.
- **Meaning:** Source supplied; directly instrumented; deterministically calculated from referenced inputs; or estimated by a model/estimator respectively.
- **Status:** PROVISIONAL.
- **Provenance:** Stage 9 Step 3 P0-03 proposal.

### DEF-MEAS-003 — Unavailable reason vocabulary

- **Type:** DEFINITION
- **Closed values:** `NOT_REQUESTED`, `NOT_ATTEMPTED`, `NOT_REPORTED_BY_SOURCE`, `SOURCE_EXPLICIT_UNKNOWN`, `NOT_APPLICABLE`, `UNSUPPORTED`, `REDACTED`, `MEASUREMENT_FAILED`, `INVALID_SOURCE_VALUE`, `INCOMPLETE_COVERAGE`, `ZERO_DENOMINATOR`, `INSUFFICIENT_SAMPLES`, `DEPENDENCY_UNAVAILABLE`.
- **Constraint:** Adding a reason requires a versioned amendment; free-form strings are not canonical reasons.
- **Status:** PROVISIONAL.
- **Provenance:** Stage 9 Step 3 P0-03 proposal.

### DEF-EVENT-001 — Event evidence envelope

- **Type:** DEFINITION
- **Statement:** Represent a candidate event as `E_i = (t_i, [l_i,u_i], q_i, s_i, b_i)`.
- **Fields:** `t_i) nominal/anchor time when available; `[l_i,u_i]) admissible timestamp interval; `q_i) event-confidence value or typed state; `s_i) evidence/source reference; `b_i) event-boundary or annotation provenance.
- **Constraint:** Event confidence and timestamp uncertainty are separate dimensions. Missing or ambiguous values remain explicitly typed, not imputed silently.
- **Status:** PROVISIONAL; formal field types and interval endpoint semantics still require schema-level review.
- **Provenance:** Prior video-ingestion timing notes retrieved 2026-12-18.

### DEF-TIME-002 — Pairwise event-time difference interval

- **Type:** DERIVATION
- **Statement:** If event A occurs within `[l_A,u_A]` and event B within `[l_B,u_B]`, then the interval for `B-A` is `Δ(A→B) = [l_B-u_A, u_B-l_A]`.
- **Assumption:** Both event intervals are expressed in the same time coordinate system and units.
- **Status:** DERIVED / PROVISIONAL.
- **Falsifier:** A counterexample under ordinary interval arithmetic with the stated assumptions.

### DEF-TIME-003 — Engagement envelope

- **Type:** DEFINITION / DERIVATION
- **Statement:** Given a declared anchor interval `[l_0,u_0]) and a set of event intervals `[l_i,u_i]`, define the outer engagement envelope as `[min_i(l_i-u_0), max_i(u_i-l_0)]`.
- **Constraint:** This is an outer temporal envelope relative to the anchor, not proof that all events belong to one fight or one causal episode.
- **Status:** PROVISIONAL.
- **Open issue:** Event inclusion/episode membership requires an independent rule; do not merge fights based only on temporal overlap.

## 4. Variables and measurement registry

| ID | Symbol / field | Domain | Unit / interpretation | Status |
|---|---|---|---|---|
| VAR-TIME-001 | `PTS` | signed integer | stream ticks | PROVISIONAL |
| VAR-TIME-002 | `time_base` | positive rational `p/q` | seconds per tick | PROVISIONAL |
| VAR-FRAME-001 | `decoder_output_index` | nonnegative integer | decoder presentation output position | PROVISIONAL |
| VAR-FRAME-002 | `frame_ordinal` | contiguous nonnegative integer | eligible-frame ownership index | PROVISIONAL |
| VAR-MAP-001 | `timestamp_map_revision` | immutable revision identifier | map identity | PROVISIONAL |
| VAR-CHUNK-001 | `start_ordinal` | nonnegative integer | inclusive start | PROVISIONAL |
| VAR-CHUNK-002 | `end_ordinal` | integer, greater than start | exclusive end | PROVISIONAL |
| VAR-CHUNK-003 | `target_duration` | positive duration | planning target, not ownership authority | PROPOSED |
| VAR-CHUNK-004 | `actual_duration` | nonnegative measured duration | seconds | PROPOSED |
| VAR-CHUNK-005 | `target_overrun` | nonnegative duration or ratio | actual minus target under declared definition | PROPOSED |
| VAR-MEAS-001 | `measurement.value` | metric-specific typed scalar/tuple | canonical metric unit | PROVISIONAL |
| VAR-MEAS-002 | `measurement.state` | VALUE / UNAVAILABLE | availability discriminator | PROVISIONAL |
| VAR-MEAS-003 | `measurement.origin` | closed enum | source/measured/derived/estimated | PROVISIONAL |
| VAR-VIDEO-001 | `source_video_id` | platform-scoped identifier | source identity; not proof of rights | PROPOSED |
| VAR-VIDEO-002 | `source_content_hash` | digest or unavailable state | byte identity where authorized bytes exist | PROPOSED |
| VAR-VIDEO-003 | `rights_disposition` | controlled state | acquisition/use authorization record | REQUIRED GATE; schema unresolved |
| VAR-PROC-001 | `processing_wall_time` | nonnegative measurement | seconds | PROPOSED |
| VAR-PROC-002 | `processed_media_seconds` | nonnegative measurement | seconds of source media processed | PROPOSED |
| VAR-PROC-003 | `throughput` | derived measurement | media-seconds / wall-second | PROPOSED; undefined if denominator unavailable/zero |
| VAR-ANN-001 | `annotation_confidence` | typed numeric/state | confidence under declared method; not timestamp precision | PROPOSED |
| VAR-ANN-002 | `timestamp_uncertainty` | nonnegative duration or interval | temporal uncertainty | PROPOSED |
| VAR-ANN-003 | `evidence_status` | OBSERVED / INFERRED / AMBIGUOUS / MISSING / UNDEFINED / ORDER_UNRESOLVED | epistemic/availability state | PROVISIONAL |

## 5. Invariants

### INV-OWN-001 — Exactly-one primary ownership

For each timestamp-map segment with eligible ordinal domain `D_s=[a_s,b_s)), primary chunk intervals `I_{s,1},...,I_{s,k}` must be pairwise disjoint and their union must equal `D_s`.

Equivalent checks:
- Pairwise disjointness: `I_{s,i} ∩ I_{s,j} = ∅` for `i ≠ j`.
- Exact coverage: `⋃ I_{s,i} = D_s`.
- Count reconciliation: `Σ(end_i-start_i) = b_s-a_s`.
- **Status:** DERIVED / PROVISIONAL.
- **Provenance:** Stage 9 Step 2.
- **Acceptance:** Synthetic ownership validator proves every eligible ordinal has exactly one primary owner, or is explicitly quarantined before ordinal assignment.

### INV-GROUP-001 — Equal-PTS group integrity

Every equal-PTS group is wholly contained in exactly one primary chunk interval by default; no primary boundary may split the group.
- **Status:** PROVISIONAL design invariant.
- **Trade-off:** A group larger than the target may create an oversized chunk; correctness takes priority over target duration.
- **Acceptance:** Synthetic repeated-PTS and oversized-group fixtures.

### INV-MAP-001 — Decoded-frame classification completeness

For a completed timestamp map, `N_decoded = N_eligible + N_quarantined`, with every decoded output classified exactly once. If classification is incomplete, the map cannot be marked complete.
- **Status:** DERIVED / PROVISIONAL.
- **Acceptance:** Synthetic map fixtures including missing PTS and discontinuities.

### INV-MEAS-001 — Null is not zero

An unavailable measurement has no numeric value and must carry a reason. A measured zero is represented as a VALUE state with value zero.
- **Status:** PROVISIONAL.
- **Acceptance:** Validator rejects null-as-zero, mixed variants, missing reasons, and contradictory value/status combinations.

### INV-MEAS-002 — Derived metric dependency closure

If a derived metric requires one or more unavailable inputs, the derived metric is UNAVAILABLE with reason DEPENDENCY_UNAVAILABLE and references to those dependencies. A zero denominator yields ZERO_DENOMINATOR, not zero, infinity, NaN, or epsilon substitution.
- **Status:** PROVISIONAL.
- **Acceptance:** Synthetic dependency and zero-denominator cases.

### INV-PROV-001 — Provenance for every value

Every VALUE measurement must identify the evidence/input and method revision sufficient to reconstruct how the value was obtained. A digest proves byte/record binding only, not truth, authority, rights, or permission.
- **Status:** PROVISIONAL.
- **Acceptance:** Schema/validator and audit fixtures.

### INV-EPI-001 — Evidence-state preservation

Preserve `OBSERVED`, `INFERRED`, `AMBIGUOUS`, `MISSING`, `UNDEFINED`, and `ORDER_UNRESOLVED` as distinct states. Do not coerce unknown or conflicting observations into a single best guess.
- **Status:** PROVISIONAL.
- **Provenance:** Prior ingestion-state rules retrieved 2026-12-18.

### INV-TIME-001 — Timestamp-coordinate consistency

Any arithmetic between event/frame times must use a common, explicitly declared time coordinate and unit. Retain source integer PTS and rational timebase; conversion and rounding policy must be explicit and versioned.
- **Status:** PROVISIONAL.
- **Acceptance:** Rational-timebase and signed-PTS synthetic fixtures.

### INV-CTX-001 — Context references do not own frames

Overlap/context windows may reference frames owned by another chunk but cannot create a second primary owner or inflate exact-coverage counts.
- **Status:** PROVISIONAL.
- **Acceptance:** Overlap-boundary synthetic fixture.

### INV-RIGHTS-001 — Acquisition authority gate

No media bytes enter the processing store unless the acquisition method and intended purpose are authorized and recorded, with source/owner authority basis, restrictions, retention, and review status. Public visibility or possession of a URL is insufficient.
- **Status:** NORMATIVE USER-DIRECTED GOVERNANCE RULE via pipeline charter v0.1.
- **Provenance:** PIPELINE_CHANGE_CONTROL_CHARTER_v0.1.md, section 4.

### INV-CHANGE-001 — Immutable pipeline change control

Canonical pipeline changes require isolated candidate development, reproducible evidence, adversarial review, applicable claim/adaptation promotion, a strict majority of registered loops after evidence certification, reviewed minimal-diff merge, migration/rollback notes, and post-merge verification.
- **Status:** NORMATIVE USER-DIRECTED GOVERNANCE RULE via pipeline charter v0.1.
- **Provenance:** PIPELINE_CHANGE_CONTROL_CHARTER_v0.1.md, sections 2–3.

## 6. Candidate patterns — not yet established

### PAT-SEG-001 — Event-aware windows may improve useful telemetry density

- **Pattern statement:** Event-aware segmentation may retain more useful annotated gameplay per unit of processing time than fixed windows.
- **Candidate metric:** `useful_annotated_media_seconds / processing_wall_seconds`.
- **Controls:** Same source videos, decoder/toolchain, resolution, sampling policy, annotation rubric, and resource limits.
- **Falsifier:** Fixed windows equal or exceed event-aware windows on predeclared quality-adjusted throughput without unacceptable loss of event recall or timestamp accuracy.
- **Status:** HYPOTHESIS / NOT TESTED.

### PAT-STRAT-001 — Hero/rank stratification may improve evaluation reliability

- **Pattern statement:** Stratifying samples by hero, rank, mode, patch, and map may reveal distribution shift hidden by aggregate scores.
- **Test:** Report per-stratum and aggregate metrics on group-disjoint held-out data.
- **Falsifier:** Stratification does not materially change interpretation, uncertainty, or detected failure rates under the declared evaluation.
- **Status:** HYPOTHESIS / NOT TESTED.

### PAT-TIME-001 — Temporal response intervals can represent timing without false precision

- **Pattern statement:** Representing events with admissible time intervals and pairwise difference intervals avoids false point precision when timestamps are uncertain.
- **Test:** Compare interval annotations across independent annotators and source timestamp precision.
- **Falsifier:** Interval representation adds no measurable reliability or produces misleadingly wide intervals under the declared annotation protocol.
- **Status:** DERIVED representation proposal; empirical usefulness NOT TESTED.

### PAT-SUPPORT-001 — Support action sequences may be compared through relative temporal features

- **Pattern statement:** Candidate support behaviors can be studied using intervals among threat onset, ally damage/health change, healing response, cooldown use, positioning change, and disengagement.
- **Constraint:** These are candidate observable variables, not causal labels. Do not infer intent or optimality from sequence alone.
- **Status:** HYPOTHESIS / NOT TESTED.
- **Dependencies:** DEF-EVENT-001; DEF-TIME-002; INV-EPI-001.

## 7. Open definitions and unresolved decisions

1. Normative v0.2 JSON/schema field types, numeric ranges, enums, conditional requirements, and unknown-field policy (P0-01).
2. Canonical ID preimage grammar and cross-language golden vectors (P1-05); hash-derived IDs remain NOT_COMPUTED until frozen.
3. Exact discontinuity segmentation and segment identity rules.
4. Decoder presentation-order stability/conformance and pinned toolchain identity.
5. Timestamp interval endpoint inclusivity and event-anchor semantics.
6. Formal event membership/fight segmentation; temporal proximity alone is insufficient.
7. Annotation rubric, confidence calibration, inter-annotator agreement, and timestamp uncertainty measurement.
8. Exact metric definitions for useful annotated seconds, event recall, telemetry density, throughput, and processing cost.
9. Target duration/overlap policy and resource-aware chunk sizing; remain experimental parameters, not invariants.
10. Platform/filesystem-specific crash consistency and publication/recovery semantics (P0-04).
11. Whether a compact telemetry-availability summary is derived from per-field measurement envelopes; it must not become independently authoritative.

## 8. Source register

| Source ID | Artifact | Role |
|---|---|---|
| SRC-CHARTER-001 | `modules/overwatch-2/video-ingestion/PIPELINE_CHANGE_CONTROL_CHARTER_v0.1.md` | User-directed immutable governance and rights boundary |
| SRC-STAGE9-001 | `modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE9-STEP1-P0-DEPENDENCY-ORDER-2026-12-17.md` | P0 dependency ordering |
| SRC-STAGE9-002 | `modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE9-STEP2-P0-02-ORDINAL-OWNERSHIP-2026-12-18.md` | Frame/ordinal ownership proposal |
| SRC-STAGE9-003 | `modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE9-STEP3-P0-03-TYPED-NULL-MEASUREMENTS-2026-12-18.md` | Typed measurement/null semantics |
| SRC-CATALOG-001 | `modules/overwatch-2/research/OVERWATCH_VIDEO_INGESTION_CANDIDATES_2026-12-18.md` | Candidate source URLs and metadata provenance; not gameplay truth |

## 9. Change log

- **v0.1 (2026-12-18):** Initial register created. Captures prior timestamp, event-envelope, frame ownership, typed-measurement, provenance, rights, and change-control definitions; adds variable registry, invariant IDs, candidate patterns, and unresolved decisions. No implementation or empirical validation is claimed.


## 10. Additive amendment A1 — match-format comparability — 2026-12-18

### DEF-CONTEXT-001 — Match-format context

- **Type:** DEFINITION.
- **Statement:** `match_format` identifies the ruleset/player-count format under which a gameplay sample was recorded. Canonical initial values are `5V5`, `6V6`, `OTHER`, and `UNKNOWN`.
- **Scope:** This field is distinct from queue/mode (for example, Competitive Role Queue or Quick Play), map, hero, patch, and season.
- **Evidence rule:** Prefer an explicit source statement or directly observable ruleset evidence. Do not infer format solely from upload date, creator, or video title unless the title explicitly identifies the format; otherwise retain `UNKNOWN`.
- **Status:** PROVISIONAL.
- **Provenance:** OWV-108 is explicitly described as 6v6 ranked Moira gameplay; this exposes a comparability dimension that must not be collapsed into hero or rank labels.

### INV-STRAT-002 — Match-format comparability

- **Type:** INVARIANT.
- **Statement:** Aggregate comparisons of gameplay metrics must not silently pool samples from different `match_format` values. Compare within format strata by default. Cross-format pooling requires a predeclared analysis method that explicitly models or normalizes format effects and reports per-format results alongside the aggregate.
- **Falsifier:** A purported cross-format comparison whose source records lack match-format labels or whose analysis omits format handling violates this invariant.
- **Status:** PROVISIONAL analysis-governance invariant.
- **Dependencies:** DEF-CONTEXT-001; INV-STRAT-001.
- **Provenance:** Additive consequence of the 6v6 Moira candidate and the existing hero/rank/mode/patch stratification pattern.

### Variable registry amendment

| ID | Symbol / field | Domain | Unit / interpretation | Status |
|---|---|---|---|---|
| VAR-CONTEXT-001 | `match_format` | `5V5` / `6V6` / `OTHER` / `UNKNOWN` | Ruleset/player-count format; separate from queue/mode | PROVISIONAL |

### Amendment status

- **Claim count:** 2 (one definition; one invariant).
- **Implementation:** NOT_CHECKED.
- **Synthetic validation:** NOT_CHECKED.
- **Empirical validation:** NOT_CHECKED.
- **Change policy:** Additive only; prior v0.1 entries remain unchanged.


## 11. Additive amendment A2 — source artifact modality and playback evidence — 2026-12-18

### DEF-SOURCE-002 — Source artifact type

- **Type:** DEFINITION.
- **Statement:** `source_artifact_type` identifies what the catalog entry directly links to, independently of the underlying match or media content. Canonical values: `YOUTUBE_VIDEO`, `REPLAY_HOSTED_VOD_PAGE`, `REPLAY_CODE_ONLY`, `OTHER`, and `UNKNOWN`.
- **Scope:** This field describes the linked artifact, not playback accessibility, downloadable media availability, rights, or completeness of match coverage.
- **Evidence rule:** Classify from the linked page's observed host and content. A replay page that presents a VOD embed is `REPLAY_HOSTED_VOD_PAGE` even when no standalone media file was acquired. A replay code without a media page is `REPLAY_CODE_ONLY`.
- **Status:** PROVISIONAL.
- **Provenance:** The catalog now includes YouTube videos and OWReplays-hosted VOD pages. Treating both as generic video URLs would hide a meaningful acquisition and evidence distinction.

### INV-SOURCE-001 — Source modality is not playback verification

- **Type:** INVARIANT.
- **Statement:** A catalog entry's `source_artifact_type` must not be used as a proxy for media acquisition, successful playback, complete match coverage, annotation, or rights clearance. Those are separate evidence states and must be recorded independently.
- **Falsifier:** Any workflow that marks a record playback-verified, downloaded, fully annotated, or rights-cleared solely because its linked page is classified as `YOUTUBE_VIDEO` or `REPLAY_HOSTED_VOD_PAGE` violates this invariant.
- **Status:** PROVISIONAL.
- **Dependencies:** DEF-SOURCE-002; DEF-MEAS-001; INV-PROV-001; INV-RIGHTS-001.
- **Provenance:** Derived from the difference between indexed OWReplays VOD-page metadata and direct media acquisition/playback evidence in OWV-111–OWV-114.

### Variable registry amendment

| ID | Symbol / field | Domain | Unit / interpretation | Status |
|---|---|---|---|---|
| VAR-SOURCE-001 | `source_artifact_type` | `YOUTUBE_VIDEO` / `REPLAY_HOSTED_VOD_PAGE` / `REPLAY_CODE_ONLY` / `OTHER` / `UNKNOWN` | Type of linked catalog artifact, not media availability or rights | PROVISIONAL |

### Amendment status

- **Claim count:** 2 (one definition; one invariant).
- **Implementation:** NOT_CHECKED.
- **Synthetic validation:** NOT_CHECKED.
- **Empirical validation:** NOT_CHECKED.
- **Change policy:** Additive only; prior definitions and amendments remain unchanged.


## 12. Additive amendment A3 — arXiv-derived evidence coverage and memory-bounded temporal training — 2026-12-18

### ARXIV-CLAIM-001 — Audit decoded-frame coverage of every required event

- **Type:** PAPER CLAIM / SYSTEM ADAPTATION.
- **Paper:** Pengyiang Liu et al., *TRACE: Temporal Retrieval with Anchored and Convergent Evidence for Long-Horizon Video Understanding*, arXiv:2608.22516 (2026-08-23), https://arxiv.org/abs/2608.22516.
- **Paper-reported claim:** The authors argue that a long-video answer is evidence-supported only when decoded frames cover every event on which the answer depends. Their VES-Bench contains 600 temporal-ordering/event-counting questions over 348 public videos, with jointly necessary evidence intervals. Under the paper's same-backbone audit, TRACE reached 50.7% correct answers with at least two decoded frames inside every evidence interval at 98.7 frames/question; uniform decoding at 128 frames reached 40.2%. These are the paper's benchmark results, not results on Overwatch footage.
- **System adaptation:** For each annotated Overwatch training target or evaluation question, record its required evidence intervals and audit the decoded frames against every interval. This applies to support events such as threat onset, ally damage/critical state, healing response, Protection Suzu, Swift Step, Fade, ultimate use, elimination, and disengagement. Do not infer that an event is absent merely because the sampling plan failed to cover its interval.
- **Formalization:** Let J_i=[a_i,b_i) be required evidence interval i on a pinned source timestamp map; let F be the set of eligible decoded frames; let t_f be each frame's presentation time in the same coordinate. Define c_i = |{f in F : t_f in J_i}|. For a predeclared minimum k_min, define g_i = 1[c_i >= k_min]. Joint evidence coverage is C_joint = min_i(g_i) when the required interval set is non-empty. A weighted diagnostic may be reported as C_weighted = (sum_i w_i g_i)/(sum_i w_i) for declared nonnegative weights with positive sum, but it does not replace C_joint.
- **Uncertainty rule:** If a frame timestamp is represented by an admissible interval rather than a point, count it as definitely inside J_i only when its entire admissible interval is contained in J_i. Boundary-crossing frames are candidate/ambiguous evidence and must not silently satisfy the strict count.
- **Important distinction:** The paper's two-frame audit threshold is an experimental benchmark setting, not a universal Overwatch requirement. k_min remains a declared evaluation parameter and must be selected for the target event and model.
- **Status:** PROVISIONAL adaptation; paper claim externally reported; Overwatch usefulness NOT_TESTED.
- **Falsifier / acceptance:** On authorized, independently annotated clips, compare uniform and candidate sampling at matched decode budgets. Report per-event coverage, C_joint, event-detection/temporal-localization performance, frame cost, and failure strata. Reject any sampler that improves aggregate scores while silently leaving required intervals uncovered.
- **Dependencies:** DEF-TIME-001; DEF-MAP-001; DEF-EVENT-001; DEF-MEAS-001; INV-EPI-001; INV-SOURCE-001.

### INV-COVER-001 — Required-event evidence coverage cannot be inferred from sample budget

- **Type:** INVARIANT.
- **Statement:** A sample or prediction may be marked evidence-covered only when every declared required evidence interval meets its predeclared k_min under the declared timestamp-membership rule. Total decoded-frame count, nominal sampling rate, or successful decoding elsewhere in the video cannot substitute for per-interval coverage.
- **Failure handling:** An uncovered required interval is INCOMPLETE_COVERAGE; an interval with unresolved timestamp membership remains AMBIGUOUS. Neither state is a negative event label.
- **Status:** PROVISIONAL.
- **Falsifier:** A record marked fully covered despite at least one required interval having fewer than k_min qualifying frames violates the invariant.
- **Dependencies:** ARXIV-CLAIM-001; DEF-MEAS-003; INV-MAP-001; INV-EPI-001.

### ARXIV-CLAIM-002 — Separate execution chunking from semantic segmentation

- **Type:** PAPER CLAIM / SYSTEM ADAPTATION.
- **Paper:** Chen-Lin Zhang et al., *TimeLoc: A Unified End-to-End Framework for Precise Timestamp Localization in Long Videos*, arXiv:2503.06526 (2025-03-09), https://arxiv.org/abs/2503.06526.
- **Paper-reported claim:** TimeLoc divides long inputs into temporal chunks for memory-bounded processing, runs chunk-level forward passes, and aggregates outputs into a complete temporal feature sequence. Its temporal gradient-checkpointing approach is reported to enable processing beyond 30,000 frames (the paper describes examples exceeding 36,000 frames), reducing peak memory at additional computation cost. This is a training/model architecture result, not proof that the same method improves our decoder or media-ingestion throughput.
- **System adaptation:** Keep three concepts distinct: (1) primary ownership chunks, which partition eligible source frames; (2) semantic/event intervals, which describe gameplay; and (3) execution microchunks, which bound model-training or feature-extraction memory. Execution microchunks must not redefine event boundaries, source timestamps, or primary ownership. Their outputs must be reassembled in original frame-ordinal order before temporal modeling or evaluation.
- **Formalization:** For an eligible frame-ordinal domain D=[a,b), an execution partition is an ordered family M_1,...,M_r of contiguous, pairwise-disjoint subintervals whose union is exactly D. If phi_j is the feature sequence emitted for M_j, the reassembled sequence is Phi = phi_1 concatenated with phi_2 ... concatenated with phi_r, in ordinal order. Any temporal operation whose receptive field crosses a microchunk boundary must receive the required boundary context or operate on the reassembled sequence; independent chunk processing must not silently erase cross-boundary context.
- **Training-specific qualification:** Gradient checkpointing is relevant only when training a differentiable model. It is not a decoder setting and does not automatically reduce video decode memory or I/O. Gradient equivalence to an uncheckpointed reference is an implementation test, not an assumption.
- **Status:** PROVISIONAL adaptation; paper-reported method; Overwatch pipeline performance NOT_TESTED.
- **Falsifier / acceptance:** On deterministic synthetic sequences, verify exact ordinal coverage, no duplication/drop, and exact output ordering. For a supported training model, compare checkpointed and reference forward outputs/gradients within a predeclared numerical tolerance. On authorized real clips, sweep microchunk size under fixed hardware/model settings and report peak allocated memory, wall time, throughput, and any OOM/failure rate.
- **Dependencies:** DEF-FRAME-001; DEF-CHUNK-001; INV-OWN-001; INV-TIME-001.

### DEF-TRAIN-CHUNK-001 — Execution microchunk

- **Type:** DEFINITION.
- **Statement:** An execution microchunk is a contiguous subinterval of eligible frame ordinals used to bound the memory or batch size of a model operation. It is subordinate to the pinned timestamp map and does not create a new source timeline, semantic event, or primary ownership assignment.
- **Status:** PROVISIONAL.
- **Provenance:** System adaptation of the temporal chunking and feature aggregation described in TimeLoc (arXiv:2503.06526).
- **Dependencies:** DEF-FRAME-001; DEF-CHUNK-001; INV-TRAIN-CHUNK-001.

### INV-TRAIN-CHUNK-001 — Execution partition preserves sequence identity

- **Type:** INVARIANT.
- **Statement:** Execution microchunks must form an exact ordered partition of their declared eligible frame-ordinal domain. Reassembly must preserve every frame's identity and relative order exactly once. If model operations require temporal context across a microchunk boundary, that context must be preserved explicitly or the operation must run after sequence reassembly.
- **Status:** PROVISIONAL.
- **Acceptance:** Synthetic tests for gaps, overlaps, reversed order, duplicated ordinals, and boundary-context loss; training tests compare checkpointed/reference gradients under a declared tolerance.
- **Dependencies:** DEF-TRAIN-CHUNK-001; INV-OWN-001; INV-MAP-001.

### Variable registry amendment

| ID | Symbol / field | Domain | Unit / interpretation | Status |
|---|---|---|---|---|
| VAR-COVER-001 | required_evidence_interval | half-open source-time interval | interval a target/event requires decoded visual evidence | PROVISIONAL |
| VAR-COVER-002 | minimum_frames_per_interval / k_min | positive integer | predeclared strict coverage threshold | PROVISIONAL |
| VAR-COVER-003 | qualifying_decoded_frame_count / c_i | nonnegative integer | qualifying decoded frames inside required interval i | PROVISIONAL |
| VAR-COVER-004 | joint_evidence_coverage / C_joint | 0 / 1 / UNAVAILABLE | all required intervals satisfy k_min; undefined when no required intervals exist | PROVISIONAL |
| VAR-TRAIN-001 | execution_microchunk_frames | positive integer | frames per execution microchunk | PROPOSED |
| VAR-TRAIN-002 | peak_memory_bytes | nonnegative measurement | peak model/device memory during operation | PROPOSED |
| VAR-TRAIN-003 | training_or_feature_wall_time | nonnegative measurement | elapsed time under declared workload | PROPOSED |

### Source register amendment

| Source ID | Artifact | Role |
|---|---|---|
| SRC-ARXIV-001 | Liu et al., *TRACE*, arXiv:2608.22516, https://arxiv.org/abs/2608.22516 | Required-evidence-interval coverage audit and iterative evidence accumulation; external paper claim, not Overwatch validation |
| SRC-ARXIV-002 | Zhang et al., *TimeLoc*, arXiv:2503.06526, https://arxiv.org/abs/2503.06526 | Memory-bounded temporal chunking, ordered feature aggregation, and temporal gradient checkpointing; external paper claim, not decoder-performance evidence |

### Amendment status

- **Claim count:** 2 arXiv paper claims, with two system invariants and one supporting execution-chunk definition.
- **Implementation:** NOT_CHECKED.
- **Synthetic validation:** NOT_CHECKED.
- **Empirical validation on Overwatch media:** NOT_CHECKED.
- **Rights/media acquisition:** NOT_CHECKED; no media acquired.
- **Change policy:** Additive only; prior definitions and amendments remain unchanged.


## 13. Additive amendment A4 — arXiv-derived semantic chunking and keyframe-parallel decode — 2026-12-18

**Scope:** Two new external research claims and bounded adaptations. The prior A3 claims (TRACE evidence coverage and TimeLoc execution microchunking) are preserved unchanged. This amendment does not alter canonical frame ownership, timestamp interpretation, rights gates, or the selected decoder.

### ARXIV-CLAIM-003 — Reusable semantic temporal chunks can serve multiple downstream tasks

- **Type:** PAPER CLAIM / SYSTEM ADAPTATION.
- **Paper:** Etienne Casanova, Sevan Brodjian, and Pietro Perona, *Training-Free Temporal Abstraction for General Video Understanding*, arXiv:2608.27929 (2026-08-28), https://arxiv.org/abs/2608.27929.
- **Paper method:** STITCH embeds short adjacent video windows with a frozen video-text encoder, L2-normalizes the embeddings, detects change points in the embedding trajectory using cosine-kernel change-point detection, and reuses the resulting query-independent chunks for event-boundary detection, text-based moment retrieval, and frame selection. The paper reports 0.5–2 second windows depending on task, typically four sampled frames per window, and beta(T) = 2 Var(s) log(T), where s is successive-window cosine similarity. Short chunks may be merged when local semantic consistency improves without exceeding a maximum duration.
- **Reported results:** 83.9 average F1 on Kinetics-GEBD and 44.8 on TAPOS. In an eight-frame VLM selection setting, the paper reports gains over uniform sampling of +8.5 on MLVU, +2.8 on LongVideoBench, and +3.0 on VideoMME. These are paper-reported results on non-Overwatch benchmarks.
- **Limitations reported by the paper:** Frozen embeddings can miss subtle transitions; nuisance motion can cause over-segmentation; one temporal scale cannot capture all levels of event structure. The method is less competitive on fine procedural sub-action boundaries than on broader event boundaries.
- **System adaptation:** Evaluate a semantic-boundary sidecar over the existing timestamp map. Its proposals may guide Moira/Kiriko event review, retrieval, and later frame selection. Semantic chunks are analysis annotations only; they must not replace the authoritative timestamp map, primary ordinal ownership, or exact-coverage accounting. They may overlap or nest and therefore do not create new frame owners.
- **Overwatch constraint:** A semantic change is not automatically a teamfight boundary, heal, cooldown, elimination, ultimate, or causal transition. Sub-second gameplay events may be blurred by the paper's usual window lengths. Window duration, sampled frames per window, penalty, and minimum/maximum segment length remain experimental parameters.
- **Candidate mathematics:** For contiguous sampled windows W_k, encode normalized embeddings z_k and compute s_k = z_k^T z_(k+1). A candidate partition P minimizes the sum of within-segment cosine-kernel costs C_cos(Z_I) plus beta(T) times the number of segments, subject to declared minimum segment length and maximum duration. beta(T) = 2 Var(s) log(T) is a paper-reproduction setting, not a tuned Overwatch constant. Map every proposed boundary back through the immutable timestamp-map revision and retain a support interval reflecting the source windows; do not convert a window-level change point into a falsely precise event timestamp.
- **Evaluation:** Compare fixed windows, STITCH-style semantic boundaries, and no semantic segmentation on the same authorized videos, decoder/toolchain, frame budget, and annotation rubric. Measure one-to-one boundary precision/recall/F1 at predeclared tolerance epsilon; per-class recall for independently annotated support events; fragmentation rate; useful annotated media seconds per processing wall-second; and boundary-support interval width. Stratify by hero, rank, map, patch, mode, match format, and source type. Split by video/replay identity, not adjacent windows, to prevent leakage.
- **Falsifier:** The semantic sidecar fails to improve predeclared boundary/event recall or useful review yield over fixed windows, or its apparent gain is offset by unacceptable fragmentation, interval width, or missed short-duration support events.
- **Status:** HYPOTHESIS / NOT TESTED for Overwatch. Paper results are EXTERNAL evidence only.
- **Dependencies:** DEF-MAP-001; DEF-CHUNK-001; DEF-EVENT-001; DEF-TIME-002; INV-OWN-001; INV-TIME-001; INV-EPI-001; PAT-SEG-001.

### ARXIV-CLAIM-004 — Keyframe-aligned parallel decoding and producer/consumer overlap can reduce loading latency

- **Type:** PAPER CLAIM / SYSTEM ADAPTATION.
- **Paper:** Benjamin Schneider, Dongfu Jiang, Chao Du, Tianyu Pang, and Wenhu Chen, *QuickVideo: Real-Time Long Video Understanding with System Algorithm Co-Design*, arXiv:2505.16175v2 (2025-05-31), https://arxiv.org/abs/2505.16175.
- **Paper method:** QuickCodec partitions a compressed video stream into approximately equal intervals beginning and ending at keyframes, decodes those intervals concurrently, and writes selected frames into shared output storage. The combined system overlaps CPU decoding with grouped GPU prefill; it schedules more keyframe-aligned intervals than workers and prioritizes earlier intervals so the consumer can start before the entire video is decoded. The paper notes that inter-frame dependencies make arbitrary-frame parallel decoding unsuitable.
- **Reported results:** The paper reports 2–3x loading speed over compared libraries for its tested hour-long H.264 1080p source sampled at 1 FPS with resizing. Its 30-minute VideoLLM inference example falls from 69.7 to 20.0 seconds with combined decoding/prefill overlap. These results depend on its codec, hardware, sampling, model, and workload and are not Overwatch ingestion performance estimates.
- **Important non-adoption:** QuickVideo estimates frame index by normalizing PTS over the minimum/maximum PTS range. Do not adopt this as our canonical frame identity. It may misrepresent VFR streams, discontinuities, repeated PTS, or incomplete timestamp maps. Our source PTS/rational-timebase map and ordinal assignment remain authoritative.
- **System adaptation:** Benchmark keyframe-aligned decode shards below the existing timestamp map. A worker may seek to a preceding keyframe and decode forward; each output must then be assigned by the authoritative map to exactly one eligible ordinal or explicitly quarantined. Pre-roll frames are measured as decode overhead and do not gain primary ownership. A shard boundary must not split an equal-PTS group; adjust to a valid group boundary when required.
- **Producer/consumer adaptation:** Evaluate bounded frame batches from decode workers into downstream validation, resizing, feature extraction, or annotation preparation. Use a bounded queue and record backpressure; do not introduce a GPU/VLM prefill stage unless a later objective requires it.
- **Candidate timing model:** Let T_dec and T_cons be total decode and consumer work; let t_dec,first be time to the first consumable batch, t_cons,last the time for the final consumer batch, and Delta setup/scheduling overhead. The sequential baseline is T_seq = T_dec + T_cons. The paper's overlap model is T_pipe = max(T_dec + t_cons,last, T_cons + t_dec,first + Delta). Actual measured wall time remains authoritative. Define speedup = T_seq / T_pipe only when both are positive and available; define overlap_saved = T_seq - T_pipe and retain negative values when overhead makes overlap slower.
- **Load-balance diagnostics:** For c workers with shard decode times d_j, record max_j(d_j), mean_j(d_j), and imbalance ratio max_j(d_j) / mean_j(d_j) when the mean is positive. Also record shard count, worker count, keyframe interval distribution, pre-roll frames, seeks per worker, queue wait, worker idle time, peak resident memory, bytes read, eligible/quarantined frames, and media-seconds per wall-second.
- **Evaluation:** Compare serial reference decoding, Decord batched retrieval, and a keyframe-sharded candidate under the same authorized source bytes, decode settings, frame sampling, hardware, and resource cap. Keep PyAV as the timestamp/order reference. First run synthetic cases for keyframe boundaries, B-frame presentation ordering, repeated PTS, VFR, discontinuities, empty intervals, worker failure, and retry. Then run authorized real-video comparisons. Require exact ordinal coverage, no duplicate primary owners, deterministic mapping, and timestamp/content checks before evaluating speed.
- **Falsifier:** Sharding fails to improve end-to-end throughput under fixed resource limits, or any gain introduces missing/duplicated eligible frames, presentation-order changes, timestamp-map disagreement, unbounded queue growth, or unacceptable memory use.
- **Status:** HYPOTHESIS / NOT TESTED for Overwatch. Paper results are EXTERNAL evidence only.
- **Dependencies:** DEF-TIME-001; DEF-FRAME-001; DEF-MAP-001; DEF-CHUNK-001; INV-OWN-001; INV-GROUP-001; INV-MAP-001; INV-TIME-001; INV-CTX-001.

### Variable registry amendment

| ID | Symbol / field | Domain | Unit / interpretation | Status |
|---|---|---|---|---|
| VAR-SEM-001 | semantic_embedding | normalized fixed-dimensional vector or UNAVAILABLE | Window representation; encoder revision required | PROPOSED |
| VAR-SEM-002 | semantic_similarity | real value in [-1,1] or UNAVAILABLE | Adjacent-window cosine similarity | PROPOSED |
| VAR-SEM-003 | semantic_boundary_support | bounded timestamp-map interval | Support for a proposed boundary; not an exact event time | PROPOSED |
| VAR-SEM-004 | semantic_partition_revision | immutable identifier | Encoder, sampling, CPD, penalty, and post-processing configuration | PROPOSED |
| VAR-DECODE-001 | decode_shard_id | stable per-run identifier | Keyframe-aligned decode task | PROPOSED |
| VAR-DECODE-002 | decode_preroll_frames | nonnegative integer | Frames decoded before the shard's primary interval | PROPOSED |
| VAR-DECODE-003 | decode_worker_count | positive integer | Concurrent decode workers | PROPOSED |
| VAR-DECODE-004 | decode_shard_count | positive integer | Scheduled keyframe-aligned intervals | PROPOSED |
| VAR-DECODE-005 | consumer_queue_wait | nonnegative duration or UNAVAILABLE | Batch wait for downstream consumption | PROPOSED |
| VAR-DECODE-006 | pipeline_startup_latency | nonnegative duration or UNAVAILABLE | Time until first consumable batch | PROPOSED |
| VAR-DECODE-007 | pipeline_drain_latency | nonnegative duration or UNAVAILABLE | Final completion after last producer output | PROPOSED |
| VAR-DECODE-008 | decode_load_imbalance | nonnegative ratio or UNAVAILABLE | Maximum shard time divided by mean shard time | PROPOSED |

### Source register amendment

| Source ID | Artifact | Role |
|---|---|---|
| SRC-ARXIV-003 | Casanova et al., *Training-Free Temporal Abstraction for General Video Understanding*, arXiv:2608.27929, https://arxiv.org/abs/2608.27929 | Reusable semantic change-point chunks for event boundaries, retrieval, and frame selection; external claim, not Overwatch validation |
| SRC-ARXIV-004 | Schneider et al., *QuickVideo*, arXiv:2505.16175v2, https://arxiv.org/abs/2505.16175 | Keyframe-aligned parallel decoding and overlapped producer/consumer processing; external claim, not our decoder benchmark |

### Amendment status

- **Claim count:** 2 new arXiv claims.
- **Canonical definitions/invariants changed:** NO.
- **Pipeline implementation or configuration changed:** NO.
- **Decoder selected or replaced:** NO.
- **Semantic model selected or trained:** NO.
- **Synthetic tests:** NOT_RUN.
- **Authorized real-video benchmark:** NOT_RUN.
- **Empirical Overwatch validity:** NOT_ESTABLISHED.
- **Rights/media acquisition:** Unchanged; no media acquired.
- **Promotion gate:** Reproduce method details where feasible; test synthetic boundary/ordering/ownership cases; benchmark against fixed-window and serial/Decord/PyAV baselines on the same authorized corpus; preserve raw per-video results and uncertainty; adversarial review before canonical change.
- **Change policy:** Additive only; previous definitions and amendments A1–A3 remain unchanged.


## 14. Additive amendment A5 — canonical ID preimage grammar and deterministic serialization — 2026-12-18

**Scope:** Stage 9 Step 6 of TASK-OW2-VIDEO-INGEST-001. This amendment defines a proposed content-addressed identity profile only. It does not implement IDs, select a storage/publication platform, change primary ownership, or close P0-04. Amendments A1–A4 and all earlier definitions remain unchanged.

### DEF-ID-001 — Typed canonical ID preimage

- **Type:** DEFINITION.
- **Statement:** A typed canonical ID preimage is a closed, versioned projection of the identity-bearing fields for one record type. It excludes the record's own ID and non-identity operational metadata. The preimage is encoded under the OW2-CID-CBOR-1 profile and hashed with SHA-256.
- **Envelope:** The preimage is one CBOR map containing exactly: domain = org.lovense.ow2.video-ingest.id; id_profile = OW2-CID-CBOR-1; entity_type = one closed entity-type value; schema_version = positive integer; identity = the entity-type-specific identity map.
- **ID text grammar:** sha256: followed by exactly 64 lowercase hexadecimal characters. The full 256-bit digest is retained; truncation is prohibited.
- **Formula:** ID = "sha256:" || lowercase_hex(SHA-256(CBOR_core_deterministic(preimage))).
- **Status:** PROPOSED DESIGN DECISION; cross-language conformance NOT_TESTED.

### DEF-ID-002 — Source reference identity is distinct from content identity

- **Type:** DEFINITION.
- **Statement:** A source_reference identity is derived from a source-platform-specific canonical artifact identity, not from arbitrary URL spelling, title, uploader display name, creator reputation, publication metadata, or media bytes. A media content digest, when authorized bytes exist, identifies exact bytes independently of the source reference.
- **Examples:** A YouTube source identity uses the platform namespace plus canonical video ID. A replay-hosted page uses the host namespace plus canonical page identity. A replay code requires the replay platform and sufficient source context under a versioned adapter. Unsupported/ambiguous identity forms remain NOT_COMPUTED.
- **Status:** PROPOSED.

### DEF-ID-003 — Revision identity binds immutable parent and transform lineage

- **Type:** DEFINITION.
- **Statement:** Derived revision IDs include the exact parent revision IDs and all identity-bearing transform/profile inputs needed to reproduce the derived artifact. A parent revision change produces a new child revision ID. Child IDs never retroactively alter or replace parent identity.
- **Entity projections:**
  1. source_reference: platform, artifact_type, canonical_identity_profile, canonical_identity.
  2. media_content: SHA-256 of exact authorized media bytes; source reference remains a separate link.
  3. timestamp_map_revision: source_reference_id, media_content_sha256, stream_selector, decoder/toolchain fingerprint, presentation-order policy, normalized rational timebase, frame_table_digest, eligibility/quarantine policy version.
  4. chunk_plan_revision: timestamp_map_revision_id, chunk algorithm ID/version, exact parameters, primary ownership policy, equal-PTS policy, and digest of the ordered planned ownership ranges.
  5. chunk_ownership: chunk_plan_revision_id, segment identity, start_ordinal, end_ordinal_exclusive. Primary ownership is the half-open interval [start_ordinal, end_ordinal_exclusive); context reads are not included as ownership.
  6. job: chunk_ownership_id, operation type, processor build fingerprint, configuration digest, and expected output schema version. The deterministic job key is stable across retries.
  7. attempt: job_id, execution_id, and monotonically increasing attempt ordinal. Each retry is a distinct immutable attempt.
  8. result_revision: attempt_id, output content digests, validator revision, and result state.
  9. annotation_sidecar_revision: source_reference_id, timestamp_map_revision_id, annotation schema version, adjudication revision, and ordered/sorted evidence references under the declared sequence/set semantics.
- **Status:** PROPOSED.

### INV-ID-001 — Deterministic encoding and typed domain separation

- **Type:** INVARIANT.
- **Statement:** Identical typed identity projections under the same profile MUST produce identical preimage bytes and ID strings across conforming implementations. Distinct entity types MUST be domain-separated by the fixed domain and entity_type fields. An implementation must reject malformed or non-conforming encodings rather than silently normalize ambiguous structures.
- **Status:** PROPOSED; acceptance requires cross-language golden vectors and adversarial parser tests.

### INV-ID-002 — Unknown identity cannot be hashed into a fabricated ID

- **Type:** INVARIANT.
- **Statement:** If any required identity field is unknown, ambiguous, unavailable, or unsupported by its source-specific canonicalization profile, the ID state is NOT_COMPUTED. Do not encode unknown as null, empty string, zero, a placeholder, or an arbitrary default.
- **Status:** PROPOSED.

### INV-ID-003 — Operational telemetry is not stable artifact identity

- **Type:** INVARIANT.
- **Statement:** Created/ingest timestamps, run/cycle/turn, worker instance, host fingerprint, local path, cache location, queue wait, metrics, retry count, and display metadata are excluded from stable source/content/timestamp-map/chunk-plan identity unless a future entity-specific profile explicitly makes a field identity-bearing. Attempt identity alone includes execution_id and attempt ordinal.
- **Status:** PROPOSED.

### DEF-ID-004 — OW2-CID-CBOR-1 deterministic CBOR subset

- **Type:** DEFINITION.
- **Decision:** Select RFC 8949 Section 4.2.1 Core Deterministic Encoding Requirements as the serialization basis, not RFC 8949 Section 4.2.3 length-first ordering. The profile is a deliberately restricted subset:
  - CBOR maps use text-string keys only; duplicate keys are invalid.
  - Map keys are ordered by bytewise lexicographic order of their deterministic encoded key bytes.
  - Definite-length arrays, maps, byte strings and text strings only.
  - Preferred shortest integer and length encodings.
  - Identity integers are signed 64-bit values; rational values are two integers [numerator, denominator], with denominator > 0 and gcd(|numerator|, denominator) = 1.
  - Allowed values are maps, arrays, byte strings, valid UTF-8 text restricted to ASCII for identity strings, and signed 64-bit integers.
  - Floats, NaN, infinities, null, undefined, CBOR tags, indefinite-length items, duplicate map keys, mixed-type map keys, and integers outside the declared range are rejected.
  - Sequence arrays preserve order. Set-like arrays are sorted by deterministic encoded item bytes and duplicate items are rejected.
  - All required identity fields must be present. No implicit defaults or null substitutions are permitted.
- **Status:** PROPOSED DESIGN DECISION; library interoperability NOT_TESTED.

### DEF-ID-005 — Canonical ID preimage and exclusion rules

- **Type:** DEFINITION.
- **Statement:** The canonical preimage is the identity projection, not the full operational record. The record_id field is never included in its own preimage. Source titles, descriptions, uploader/creator display names, view counts, retrieval time, local path, host/run/worker identifiers, resource measurements and mutable annotations are excluded from source_reference identity. Metadata snapshots and annotation sidecars receive separate revision identities when their own identity profile is defined.
- **Status:** PROPOSED.

### Variable registry amendment

| ID | Symbol / field | Domain | Unit / interpretation | Status |
|---|---|---|---|---|
| VAR-ID-001 | id_profile | closed enum | OW2-CID-CBOR-1 | PROPOSED |
| VAR-ID-002 | canonical_preimage_bytes | byte string | RFC 8949 §4.2.1 deterministic CBOR bytes | PROPOSED |
| VAR-ID-003 | preimage_sha256 | 32-byte digest | SHA-256 of canonical preimage bytes | PROPOSED |
| VAR-ID-004 | canonical_source_identity | source-profile-specific map/byte string | Canonical identity independent of URL spelling and descriptive metadata | PROPOSED |
| VAR-ID-005 | frame_table_digest | 32-byte digest | Digest of ordered timestamp-map frame-table content | PROPOSED |
| VAR-ID-006 | chunk_plan_digest | 32-byte digest | Digest of ordered chunk ownership plan ranges | PROPOSED |
| VAR-ID-007 | execution_id | opaque ASCII identifier | Stable within one execution; distinguishes immutable attempts | PROPOSED |

### Reference vector — design fixture only

- Logical identity envelope: domain org.lovense.ow2.video-ingest.id; entity_type source_reference; id_profile OW2-CID-CBOR-1; schema_version 1; identity = {platform: youtube, artifact_type: YOUTUBE_VIDEO, canonical_id: dQw4w9WgXcQ}.
- Deterministic CBOR bytes (hex): a566646f6d61696e781f6f72672e6c6f76656e73652e6f77322e766964656f2d696e676573742e6964686964656e74697479a368706c6174666f726d67796f75747562656c63616e6f6e6963616c5f69646b64517734773957675863516d61727469666163745f747970656d594f55545542455f564944454f6a69645f70726f66696c65694f57322d4349442d316b656e746974795f7479706570736f757263655f7265666572656e63656e736368656d615f76657273696f6e01
- Byte length: 187.
- SHA-256: b44f0161e99c24bb57b7fa5952c2f1de120a8aed57aedd29ca9b1c8ca845f07c.
- Resulting ID text: sha256:b44f0161e99c24bb57b7fa5952c2f1de120a8aed57aedd29ca9b1c8ca845f07c.
- This vector was produced by one local reference-encoding calculation. It is not a cross-language conformance result, test-suite result, or implementation certification.

### Amendment status

- **Serialization decision:** RFC 8949 §4.2.1 core deterministic CBOR subset selected at design level.
- **Alternative rejected for this profile:** RFC 8785 JCS. JCS requires JSON numbers to fit IEEE-754 binary64 or be represented as strings; exact PTS/ordinal integer representation would require additional string conventions. JCS also preserves Unicode strings as-is. CBOR is selected for native bounded integer/byte-string representation, not a claim of faster runtime.
- **Canonical preimage grammar:** DRAFTED.
- **Cross-language golden vectors:** NOT_RUN.
- **Duplicate-key/malformed-input rejection tests:** NOT_RUN.
- **Library/version selection:** NOT_SELECTED.
- **Production IDs emitted under this profile:** NONE.
- **P0-04 platform durability:** unchanged and separate.
- **Canonical pipeline implementation/configuration:** unchanged.
- **Change policy:** Additive only; all prior definitions and amendments preserved.


## 15. Additive amendment A6 — P0-01 normative schema and validator contract draft — 2026-12-18

**Scope:** TASK-OW2-VIDEO-INGEST-001, Stage 9 Step 7. This amendment records a draft machine-readable schema and semantic-validator contract. It does not make the candidate schema canonical, implement a validator, certify cross-language IDs, select a publication platform, or change media/rights gates. Amendments A1–A5 remain unchanged.

### DEF-SCHEMA-001 — Candidate manifest schema profile

- **Type:** DEFINITION.
- **Statement:** Candidate schema profile `org.lovense.ow2.video-ingest / 0.2.0` is represented by `modules/overwatch-2/video-ingestion/OW2_VIDEO_INGEST_MANIFEST_SCHEMA_DRAFT_0.2.0.schema.json`.
- **Record types:** SourceReference, TimestampMapRevision, ChunkPlanRevision, ChunkOwnership, Job, Attempt, ValidationResult, PublicationRevision, AnnotationSidecarRevision.
- **Structural mechanism:** JSON Schema draft 2020-12; closed top-level record fields; shared record envelope; explicit typed measurement VALUE/UNAVAILABLE union; rational pair definition; ID string or explicit NOT_COMPUTED state.
- **Status:** DRAFT / NOT_CANONICAL / NOT_ENGINE_VALIDATED.

### DEF-VALIDATOR-001 — Deterministic semantic validator

- **Type:** DEFINITION.
- **Statement:** The validator is a pure, side-effect-free, version-pinned function over immutable records. It never repairs input, performs network/media access, silently normalizes ambiguity, or emits derived IDs. It returns a ValidationResult with deterministic diagnostics.
- **Phase order:** envelope/schema; identity/lineage; timestamp map; chunk ownership; measurements; annotation sidecar; jobs/attempts; publication; completeness.
- **Diagnostic order:** phase order, source-record input order, JSON Pointer path bytewise lexicographic order, then stable error code.
- **Diagnostic minimum:** code, path, expected constraint, redacted observed type/class, and implicated revision ID when available.
- **Status:** DRAFT CONTRACT / NOT IMPLEMENTED / NOT TESTED.

### INV-VALIDATOR-001 — No silent repair or evidence promotion

- **Type:** INVARIANT.
- **Statement:** Invalid, unknown, ambiguous, incomplete, or unavailable inputs remain explicit. The validator MUST reject or return a typed deferred/undefined disposition; it MUST NOT repair timestamps, synthesize IDs, convert unavailable metrics to zero, infer missing ownership, promote ambiguous labels, or make unverified publication visible.
- **Status:** PROPOSED; requires adversarial executable tests.

### INV-VALIDATOR-002 — Structural and semantic validation are separate

- **Type:** INVARIANT.
- **Statement:** JSON Schema validation checks record shape and local constraints only. Cross-record lineage, uniqueness, equal-PTS grouping, ordinal union, attempt immutability, metric dependency propagation, and publication visibility require semantic validation.
- **Status:** PROPOSED.

### VAR-SCHEMA-001 — Schema and vector versions

| Variable | Value | Status |
|---|---|---|
| candidate schema | 0.2.0 | DRAFT |
| JSON Schema dialect | 2020-12 | SELECTED FOR DRAFT |
| vector set | OW2-P0-01-CONFORMANCE-0.2.0 | SPECIFIED |
| vector count | 36 | MACHINE_READABLE_DESCRIPTORS |
| validator implementation | NOT_RUN | NOT_IMPLEMENTED |
| schema-engine validation | NOT_RUN | NOT_TESTED |
| executable fixture payloads/generators | NOT_CREATED | OPEN |
| cross-language CBOR conformance | NOT_RUN | OPEN |
| P0-04 publication durability | NOT_SELECTED | SEPARATE OPEN DEPENDENCY |

### References and acceptance boundary

- Schema draft blob: `e7c1b61705f60ffdcb3a3aa52e114cdbb46f8fe5`.
- Conformance vector blob: `8e31a4d38de6ea2148ccb36bb2b404239c2123d3`.
- Stage 9 Step 7 report blob: `83658025f952526a245f1b59b95e0c6c02169417`.
- The 36 descriptors map P01-01..P01-36. They are not executed tests or complete fixture payloads.
- JSON Schema format assertion, frame-state conditional rules, rational gcd reduction, cross-record uniqueness/coverage, source-specific canonicalization, immutable attempt/result lineage, and publication commit semantics remain semantic-validator requirements.
- OW2-CID-CBOR-1 IDs remain NOT_COMPUTED pending cross-language golden vectors and malformed-input conformance.
- OW2-BLK-006 remains ACTIVE; no media acquisition, annotation truth, training, empirical transfer, production or live use is authorized by this draft.


## 16. Additive amendment A7 — parallel P0-01 schema candidate reconciliation — 2026-12-18

- **Scope:** Static comparison of two independently authored P0-01 schema/vector candidates on `community-development`; neither is canonical.
- **Candidate A:** `OW2_VIDEO_INGEST_MANIFEST_SCHEMA_DRAFT_0.2.0.schema.json` blob `e7c1b61705f60ffdcb3a3aa52e114cdbb46f8fe5`; vectors blob `8e31a4d38de6ea2148ccb36bb2b404239c2123d3`; Stage 9 Step 7 report blob `83658025f952526a245f1b59b95e0c6c02169417`.
- **Candidate B:** `OW2-VIDEO-INGEST-SCHEMA-v0.2.json` blob `bda214f60636f81d4b7c193ab1007d55677ace4a`; vectors blob `ef80f5755bb782d716e8b20739570acdcbebbf64`; report blob `51b32e7d4d046c399b674990a5dafcd4ee017b6f`.
- **Reconciliation report:** `modules/overwatch-2/video-ingestion/OW2-VIDEO-INGEST-P0-01-PARALLEL-CANDIDATE-RECONCILIATION-2026-12-18.md`; blob `e953d18a499a5a98e0a4de2fdee8a57d9a68741c`.
- **Definition:** Both candidates preserve P01-01..P01-36 exactly once and remain DRAFT / NOT_CANONICAL / NOT_TESTED. Candidate A has nine record types and richer ACCEPT_AS_UNDEFINED / ACCEPT_AS_ORDER_UNRESOLVED / DEFER_PUBLICATION dispositions. Candidate B has eleven record types, typed parent references, reason-coded NOT_COMPUTED identity, and a separate frame-row schema.
- **Adversarial findings:** Candidate A still needs required parent refs/creation time, typed parent refs, MediaObjectRevision and WorkerObservation, Job idempotency key, frame-state conditionals, DTS/packet/keyframe fields, nested-object closure, estimated-metric conditionals, complete annotation clock/evidence/adjudication fields, split P01-26 subcases, and an independent expected-frame oracle. Candidate B still needs a unified version convention, typed unavailable intervals, a versioned metric registry, schema conditionals, authority null semantics, and pinned frame-row validation.
- **Decision:** Preserve both candidates; do not overwrite or promote either. A successor must merge their strengths, address the listed gaps, retain all original vector IDs, and remain design-only until schema-engine/semantic-validator conformance is executed.
- **Evidence:** STATIC_REPOSITORY_REVIEW + DERIVATION. No tests, schema engine, compile, CI, benchmark, media, playback, annotation, training or external literature.
- **Status:** PARALLEL_DRAFTS_PRESERVED; CANONICAL_SELECTION_DEFERRED; P0-04 OPEN; OW2-BLK-006 ACTIVE; rights UNKNOWN/DEFERRED.
- **Falsifier/review trigger:** A successor schema that still omits a Step 4 record/field or accepts one of the 36 prohibited cases requires further amendment. Independent validators disagreeing on a vector blocks promotion.


## 17. Additive amendment A8 — P0-01 reconciled successor schema 0.3.0 — 2026-12-18

**Scope:** Static reconciliation of the preserved Candidate A and Candidate B schema/vector packets. Neither source candidate is changed or promoted. The successor remains DRAFT / NOT_CANONICAL / NOT_TESTED.

### DEF-SCHEMA-002 — Reconciled successor manifest profile
- **Statement:** The successor structural profile is `org.lovense.ow2.video-ingest / 0.3.0`, represented by `modules/overwatch-2/video-ingestion/OW2_VIDEO_INGEST_MANIFEST_SCHEMA_DRAFT_0.3.0.schema.json`.
- **Version convention:** semantic string `0.3.0`; Candidate B's integer `2` remains confined to its preserved input.
- **Record types:** SourceReference, MediaObjectRevision, TimestampMapRevision, ChunkPlanRevision, ChunkOwnership, Job, Attempt, WorkerObservation, ValidationResult, PublicationRevision, AnnotationSidecarRevision.
- **Status:** DRAFT / NOT_CANONICAL / NOT_ENGINE_VALIDATED.

### DEF-SCHEMA-003 — Versioned typed metric registry
- **Statement:** Worker metric names are closed by `OW2-VIDEO-METRIC-REGISTRY-v1.0.0`, represented by `OW2_VIDEO_METRIC_REGISTRY_v1.0.0.json`.
- **Coverage:** 25 metric names, units, value kinds, domains, definitions, origin classes, unavailable-reason vocabulary and derived dependency declarations.
- **Missingness:** VALUE(0) is a measured/derived zero; UNAVAILABLE carries a closed reason. ZERO_DENOMINATOR and DEPENDENCY_UNAVAILABLE remain explicit; no epsilon substitution.
- **Status:** DRAFT / NOT_CANONICAL / NOT_TESTED.

### INV-SCHEMA-003 — Typed parent and identity lineage
- Parent references are typed by relation, record type and identity state; exact immutable resolution and type/relation compatibility remain semantic checks.
- SourceReference is the only root record with zero parents. Other record types require at least one parent.
- NOT_COMPUTED identity requires a reason code. Computed OW2-CID-CBOR-1 IDs remain gated on cross-language conformance.

### INV-SCHEMA-004 — Frame, metric and annotation conditional state
- Frame rows distinguish decoder output index, packet index, DTS, PTS, keyframe, presentation segment, equal-PTS group, eligibility, eligible ordinal and quarantine reason. Structural conditionals enforce ELIGIBLE/QUARANTINED combinations; ordering, uniqueness, contiguous ordinals and equal-PTS integrity remain semantic.
- ESTIMATED metrics require estimator revision and typed uncertainty; non-estimated metrics reject estimate-only fields.
- Annotation nominal/uncertainty intervals use PRESENT/UNAVAILABLE unions. OBSERVED and INFERRED labels have separate evidence/method requirements; ambiguous/missing/undefined/unresolved states retain abstention reasons.
- P01-26 is retained with two independent subcases: unknown schema version and duplicate serialized map key.

### INV-SCHEMA-005 — Independent decoder oracle
P01-01 and P01-02 now specify independent expected frame count, presentation PTS sequence and (for B-frame ordering) packet-index sequence. These are fixture specifications, not generated media or decoder test results. Color range, pixel format, crop and rotation remain separate comparison dimensions.

### References and status
- Candidate A schema/vector/report and Candidate B schema/vector/report remain preserved; see amendment A7.
- Successor schema blob: `7cd561692356e630d0e6c8ac2abfa0049124a735`.
- Metric registry blob: `36ace79207674f2161db775785b70068cc798e14`.
- Successor vector packet blob: `f228eced3680887ca715f88234c5d8697ce1f9d2`.
- Successor report: `modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE9-STEP7-P0-01-SUCCESSOR-SCHEMA-0.3.0-2026-12-18.md`.
- Exact GitHub fetchback and JSON syntax parse: PASS for schema (`7cd561692356e630d0e6c8ac2abfa0049124a735`), metric registry (`36ace79207674f2161db775785b70068cc798e14`), and vectors (`f228eced3680887ca715f88234c5d8697ce1f9d2`). JSON Schema engine, semantic validator, executable fixtures and 36 vectors: NOT_RUN.
- P0-04 remains OPEN; OW2-BLK-006 remains ACTIVE; rights UNKNOWN/DEFERRED.
- No media bytes, playback, annotation, training, benchmark, compile, CI, production or live activity.
- Evidence: STATIC_REPOSITORY_REVIEW + DEFINITION + DERIVATION.
- **Falsifier/review trigger:** Any Draft 2020-12 engine rejection, missing/duplicate P01 identifier, schema/registry disagreement, unrepresented Step 4 invariant, or disagreement between independent validators requires another versioned amendment.


## 18. Additive amendment A9 — Stage 9 Step 7 second adversarial review of schema 0.3.0 — 2026-12-19

**Scope:** Static review of the reconciled P0-01 schema 0.3.0, metric registry v1.0.0 and all 36 vector descriptors. No schema, registry or vector artifact was changed or promoted.

### Review status

- **Schema dialect:** Draft 2020-12 declared; 11 closed record branches. `prefixItems` and `unevaluatedProperties` are appropriate Draft 2020-12 constructs. Engine/metaschema validation NOT_RUN.
- **Cross-artifact integrity:** 25 metric names and unavailable reasons match exactly; metric-registry revision matches; all 36 P01 IDs are unique; P01-26a/b are distinct subcases; P01-01/P01-02 have independent oracle specifications.
- **Findings:** F01 default `format` is annotation, not guaranteed assertion; F02 signed-int64 numeric bounds are outside exact int64 limits; F03 four derived-metric dependency symbols lack typed definitions; F04 authority status and allowed operations are not coupled; F05 uncertainty kinds are incomplete; F06 frame quarantine reason can contradict PTS state; F07 frame-row schema resource ID is not declared by the reviewed resource; F08 TimestampMapRevision can omit its decoded media-object reference; F09 publication state is not coupled to marker/durability fields; F10 semantic-validator rules need explicit contracts and stable codes; F11 MISSING/UNDEFINED annotation evidence minima require semantic clarification.
- **Report:** `research/OW2-VIDEO-INGEST-STAGE9-STEP7-ADVERSARIAL-REVIEW-0.3.0-2026-12-19.md`; report blob `af9300b7c7b98794e805106f08540d8883579573`.
- **Disposition:** DRAFT_0.3.0_REMEDIATION_REQUIRED; NOT_CANONICAL; JSON_SCHEMA_ENGINE_NOT_RUN; SEMANTIC_VALIDATOR_NOT_IMPLEMENTED; VECTORS_NOT_EXECUTED. P0-01 is not closed.
- **Claims:** OW2-KNOW-049 (EXTERNAL + DERIVATION) and OW2-KNOW-050 (OBSERVATION + DERIVATION); both unpromoted. Proposed adaptations ADAPT-OW2-048/049.
- **Safety:** OW2-BLK-006 remains ACTIVE; rights UNKNOWN/DEFERRED; no media bytes, playback, annotation, training, empirical transfer, production or live operation.
- **Falsifier/review trigger:** A pinned Draft 2020-12 engine/metaschema run, exact semantic validator, executable vectors, or a new versioned schema that resolves the listed findings requires a fresh exact-revision review.
