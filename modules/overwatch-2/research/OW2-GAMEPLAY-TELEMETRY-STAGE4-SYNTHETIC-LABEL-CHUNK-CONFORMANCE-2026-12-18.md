# OW2 Gameplay Telemetry — Stage 4 Synthetic Label/Chunk Conformance Specification

- **Task:** TASK-OW2-GAMEPLAY-TELEMETRY-001
- **Stage:** 4 of 9 — technical verification specification
- **Status:** DESIGN_ONLY / SYNTHETIC_VECTORS_SPECIFIED / NOT_EXECUTED
- **Branch:** community-development
- **Evidence class:** DEFINITION + DERIVATION + STATIC_REPOSITORY_REVIEW
- **Safety:** synthetic metadata and timestamps only; no audiovisual bytes, playback, real annotation, model inference, training, Colab, live game, provider, account, bridge, device or actuation.

## 1. Purpose and ownership

This specification makes the gameplay-label work testable against the variables already present in the Overwatch repository. It does not introduce a second chunker.

- **TASK-OW2-VIDEO-INGEST-001 owns:** source eligibility, source revisions, media-byte admission, decoding, timestamp maps, frame ordinals, presentation segments, primary chunk planning/ownership, storage, jobs, retries and processing-resource telemetry.
- **TASK-OW2-GAMEPLAY-TELEMETRY-001 owns:** semantic event taxonomy, actor/target/hero/role labels, point-vs-interval semantics, event confidence, onset/offset uncertainty, event relationships, review selection, adjudication state and downstream evaluation.
- The telemetry layer consumes immutable source, timestamp-map, frame and chunk references. It may score candidate chunk configurations for label completeness, but may not create, mutate or reassign primary chunk ownership.
- A gameplay event may span multiple chunks and must retain one event identity. A chunk is not an event.

## 2. Repository-variable crosswalk

| Existing project variable | Synthetic conformance use | Required invariant |
|---|---|---|
| Video ID / canonical source reference / source revision | Identifies the synthetic video and exact source revision | Labels never join by display title or path alone |
| Creator, video, match/source-group identity | Leakage grouping and holdout isolation | Related POVs or uploads from one match/source group cannot cross train/test |
| Publication/upload date and year | Enforce the gameplay-telemetry 2026-upload scope | Pre-2026 uploads are excluded from this task's candidate sampling |
| Patch/version | Historical balance and event-definition stratum | No cross-patch aggregation without an explicit compatibility rule |
| Map and mode | Spatial/context stratum | Do not compare timing envelopes across incompatible contexts without stratification |
| Rank, when explicitly available | Skill/rank stratum | Unknown rank stays UNKNOWN; do not infer it from play quality |
| Composition / fight context | Context for engage, threat, response and outcome | Preserve as context; do not turn composition into an observed event |
| Role and hero | Sampling and label semantics | Prioritize Support; overrepresent Moira and Kiriko at the sampling layer |
| Event family/class | Dive initiation, ally threat, support response, defensive action, elimination, space change and conversion | Class identity remains separate from event identity and actor/target identity |
| `t_position_ready` | Earliest usable role position/angle with cover and exit route | Must be observed or explicitly inferred; otherwise UNKNOWN |
| `t_tank_commit` | First observable tank commitment to engage/contest space | Do not substitute inferred intent for visible action |
| `t_support_response` | First relevant support utility/healing/damage response | Preserve support hero and ability identity when observable |
| `t_enemy_response` | First opposing resource/pressure response | Missing visibility remains UNKNOWN |
| `t_space_change` | First observed gain/loss/abandonment of relevant space | A kill alone does not prove space changed |
| `t_conversion` | First observed advantage, disengage or lost-fight conversion | Outcome label carries confidence and temporal window |
| Proposal tuple `P_j=(v_j,c_j,[s_j,e_j],p_j,a_j,z_j,R_j)` | Candidate event interval, class, scores and evidence | Model scores are proposals, not ground truth |
| Class probability `p_j`, actionness `a_j`, center/point score `z_j` | Separate model evidence channels | Never collapse them into one untraceable confidence |
| Entropy `H_j`, margin ambiguity `M_j`, disagreement `D_j` | Review-priority components | Unavailable values remain unavailable, not zero |
| Onset `S_j=[s_j^-,s_j^+]`, offset `E_j=[e_j^-,e_j^+]` | Independent boundary uncertainty | Preserve both intervals and their clock identity |
| Source PTS, rational timebase, presentation segment, frame ordinal | Evidence-to-chunk mapping | Exact source-clock lineage; no rounded-seconds identity |
| Chunk duration sweep `{5,10,20,40,80}s` | Baseline candidate configurations | Experimental grid only; no selected optimum |

**Sampling constraint:** the telemetry task's healer-first and 2026-upload filter are applied before model/review ranking. Moira/Kiriko overrepresentation is a coverage policy, not an artificial increase in model confidence. The repository's catalog includes older and metadata-only records; those are not silently eligible for this 2026-only telemetry sample. Catalog chapters are navigation metadata, not frame-level event timestamps.

## 3. Canonical synthetic source packet

All values below are fabricated fixtures. They do not describe an actual match, video, player or event.

```yaml
fixture_id: SYN-OW2-GT-2026-001
source:
  video_id: SYN-VIDEO-001
  source_revision: SYN-SOURCE-REV-001
  creator_group_id: SYN-CREATOR-GROUP-01
  match_group_id: SYN-MATCH-GROUP-01
  publication_date: 2026-10-17
  upload_year: 2026
  patch_id: SYN-PATCH-A
  map_id: SYN-MAP-KR
  mode_id: SYN-MODE-HYBRID
  rank: SYN-RANK-MASTERS
  composition_id: SYN-COMP-01
  source_authority: SYNTHETIC_FIXTURE_ONLY
player_context:
  role: SUPPORT
  hero: KIRIKO
  actor_id: SYN-ACTOR-SUPPORT-01
clock:
  stream_index: 0
  timebase_num: 1
  timebase_den: 1000
  units: source_pts_ticks
  presentation_segment_id: SYN-SEGMENT-01
  pts_origin: 0
  frame_ordinal_origin: 0
  frame_rate: UNKNOWN
  frame_pts_index: SYNTHETIC_ORDINAL_MAP
```

The fixture's exact timebase is 1/1000 seconds per tick. Frame ordinals and PTS are independently assigned synthetic values. This fixture does not claim a real decoder's output ordering or frame rate.

## 4. Event and timing fixture

The primary synthetic engagement sequence is:

| Variable | Nominal PTS | Uncertainty interval (PTS) | Semantics |
|---|---:|---:|---|
| `t_position_ready` | 4200 | [4180, 4220] | Support has a usable angle/cover/exit route |
| `t_tank_commit` | 4800 | [4790, 4810] | Tank visibly commits to engage |
| `t_support_response` | 5120 | [5100, 5140] | Kiriko's first relevant response |
| `t_enemy_response` | 5400 | [5380, 5420] | Opposing response becomes observable |
| `t_space_change` | 5900 | [5860, 5940] | Relevant space is gained/lost/abandoned |
| `t_conversion` | 7000 | [6960, 7040] | Fight converts to advantage/disengage/loss |

For events A and B on this same validated clock:

[
Delta t_{A\to B}=t_B-t_A,\qquad
I_{\Delta}=[l_B-u_A,\ u_B-l_A].
]

Expected nominal derived intervals:

| Derived variable | Formula | Expected nominal value |
|---|---|---:|
| `Δt_position_commit` | `t_tank_commit - t_position_ready` | 600 ms |
| `Δt_support` | `t_support_response - t_tank_commit` | 320 ms |
| `Δt_enemy` | `t_enemy_response - t_tank_commit` | 600 ms |
| `Δt_space` | `t_space_change - t_tank_commit` | 1100 ms |
| `Δt_conversion` | `t_conversion - t_tank_commit` | 2200 ms |

These are arithmetic fixture expectations only, not recommended response windows or causal effects. The uncertainty interval is computed independently for each pair. Do not compare different clocks/timebases, clamp negative intervals, or substitute zero for missing endpoints.

## 5. Synthetic chunk plan and event lineage

For a deliberately simple 20-second synthetic source-clock range, compare the existing duration sweep as **virtual** candidate manifests:

| Candidate | Virtual ownership ranges (PTS) | Purpose |
|---|---|---|
| 5 s | [0,5000), [5000,10000), [10000,15000), [15000,20000) | Fine-grained baseline |
| 10 s | [0,10000), [10000,20000) | Medium baseline |
| 20 s | [0,20000) | Single-range baseline |
| 40 s | [0,20000) | Source shorter than requested duration; one terminal range |
| 80 s | [0,20000) | Source shorter than requested duration; one terminal range |

These PTS ranges are schematic. A real chunk manifest must use the ingestion contract's map-scoped frame ordinals, presentation segments, equal-PTS group rules, quarantined-frame handling and terminal-boundary semantics. No physical clip is created.

In the 5-second candidate, the tank-dive interval [4700,5600) crosses the 5000 PTS boundary. It remains one semantic event ID with evidence references in both adjacent ownership chunks. The support response [5100,5350) belongs to the second chunk's primary interval. Context overlap may expose neighboring frames to a reviewer but cannot assign a frame a second primary owner.

Track separately:
- event-boundary crossing count;
- event identity fragmentation/duplication count;
- event evidence completeness across the union of referenced chunks;
- missing evidence/context loss;
- primary-frame ownership violations;
- event density and event-family mix per candidate chunk;
- reviewer context-loading and review minutes.

A boundary-crossing event is **not automatically truncated**. It is complete when its immutable event interval and evidence references span the necessary adjacent chunk ownership ranges. Count truncation only when required event evidence/context is actually unavailable or clipped by the selected review window.

## 6. Deterministic conformance vectors

All cases use synthetic records and expected outputs. These are specification vectors, not executed tests.

| ID | Input / perturbation | Expected result | Failure caught |
|---|---|---|---|
| GT4-01 Point semantics | Kiriko response point at PTS 5120 tagged `SALIENT_POINT` | Store point and semantics; do not infer event onset/offset or a duration | Point silently converted to interval boundary |
| GT4-02 Occurrence point | Same PTS tagged `EVENT_OCCURRENCE_POINT` | Assert occurrence evidence at that instant only; interval remains unknown unless separately annotated | Occurrence point mistaken for full event extent |
| GT4-03 Explicit interval | Support-response interval [5100,5350), with separate onset/offset bounds | Preserve interval and uncertainty separately from any point annotation | Loss of distinction between interval and point |
| GT4-04 Bounded response timing | Tank commit [4790,4810], support response [5100,5140] | `Δt_support` interval = [290,350] ms | Incorrect uncertainty propagation |
| GT4-05 Ordering unresolved | Tank commit [4790,4810], support event [4798,4822] | `Δt_support` interval = [-12,32] ms; state `ORDER_UNRESOLVED` | Forced ordering when interval spans zero |
| GT4-06 Missing endpoint | `t_enemy_response` absent | `Δt_enemy` = `UNDEFINED` with missing reason; no zero imputation | Missing treated as zero |
| GT4-07 Negative lead | Proactive support response occurs before tank commit on same clock | Preserve negative `Δt_support`; do not clamp to zero | Loss of pre-emptive support behavior |
| GT4-08 Incompatible clocks | Tank and support timestamps use different unmapped timebases | No subtraction; `UNDEFINED` / incompatible-clock reason | Arithmetic across incompatible clocks |
| GT4-09 Overlapping event identities | Tank dive, ally threat and support response overlap in time and have high temporal IoU | Preserve three event IDs and their actor/target/class; relationships are explicit references only | IoU-only event merge |
| GT4-10 Cross-chunk event | One dive event spans [4700,5600) across [0,5000) and [5000,10000) | One event ID; references to both chunks; one primary owner per frame | Duplicate event IDs or lost cross-boundary evidence |
| GT4-11 Equal-PTS group | Two presentation frames share PTS at a proposed split | Keep group indivisible under ingestion ownership rules; downstream event references use the actual ordinal map | Splitting equal-PTS group or inventing ordering |
| GT4-12 Quarantined/missing PTS | A frame has no valid presentation PTS | It remains quarantined/unmapped; no fabricated event-time position | Unknown timestamp coerced into source clock |
| GT4-13 High event density | Several distinct tank, threat, defensive, support and elimination events overlap in one team fight | Report event density and identity/coverage metrics; do not merge by density or overlap | Dense team fight collapsed into one label |
| GT4-14 Low event density | Position-ready and tank-commit events separated by a long quiet interval | Retain the full timing interval and event context; candidate chunk comparison reports unused context separately | Quiet context discarded by event-only cropping |
| GT4-15 Healer stratification | 2026 synthetic source strata include Support/Kiriko and Support/Moira, plus non-support controls | Moira/Kiriko receive declared oversampling at sampling layer; per-role/hero denominators remain visible | Healer priority hidden in model confidence or omitted from coverage |
| GT4-16 Source eligibility | Same fixture metadata but publication year changed to 2025 | Excluded from this telemetry task's 2026-upload sample; metadata can remain catalogued | Historical candidate silently admitted |
| GT4-17 Patch/context stratification | Same nominal response interval under different patch/map/mode/composition strata | Keep separate strata; aggregate only under a declared compatibility plan | Confounded cross-context comparison |
| GT4-18 Leakage group | Two synthetic POV videos share creator/match/source-group identity but differ in video ID | They remain in one split group and cannot straddle train/test | Same-match leakage |
| GT4-19 Model signal separation | `p_j`, `a_j`, `z_j`, entropy, margin and boundary uncertainty disagree | Preserve each signal and its model/version; no single field overwrites another | Confidence-channel collapse |
| GT4-20 Cold-start review | No validated baseline/calibration exists | Use random/equidistant stratified seed review; do not enable uncertainty-prioritized selection | Active-learning cold-start feedback loop |
| GT4-21 Matched review budget | Candidate review policies have equal human-review budget B | Compare event F1, temporal IoU, onset/offset error, coverage and reviewer minutes; retain randomized audit sample | Comparing policies at unequal effort or biased sample |
| GT4-22 Chunk sweep | Same source/map revision evaluated at 5/10/20/40/80-second virtual ranges | Report metrics per duration and strata; no winner without predeclared quality/resource gates | Declaring arbitrary duration optimal |

## 7. Variable-driven chunk evaluation — no premature scalar score

For each candidate chunk configuration (d\in\{5,10,20,40,80\}\) seconds, evaluate the same immutable source/timestamp map and preserve this metric vector:

[
V_d=(C_d,T_d,F_d,O_d,B_d,R_d,S_d)
]

where:
- (C_d): event evidence coverage by class and event ID;
- (T_d): true event-context truncation/loss rate (not merely boundary crossings);
- (F_d): event identity fragmentation/duplication rate;
- (O_d): primary frame ownership violations;
- (B_d): boundary-context adequacy under onset/offset uncertainty;
- (R_d): reviewer context-loading and annotation minutes;
- (S_d): coverage across 2026 source, creator/match group, patch, map, mode, rank, role and hero strata.

Do not collapse this vector into a weighted scalar until the user-approved quality constraints, review budget and weights are predeclared. The existing proposal-review score (Q_j) and reviewer-cost proxy (Q_j/c_j^{review}) may prioritize candidates only as a declared heuristic. They do not choose the chunker or establish expected quality gain without a validated pilot.

Report both overall and per-stratum metrics. The Moira/Kiriko sampling preference must not conceal regressions in other role/event strata. Preserve an independently randomized audit sample to measure selection bias.

## 8. Required evaluation baselines and gates

1. Fixed-duration virtual PTS ranges at 5, 10, 20, 40 and 80 seconds.
2. Event-centered **review context** windows that reference, but do not mutate, ingestion-owned chunks.
3. Adaptive **candidate evaluation** conditioned on event density, event duration, boundary uncertainty, role/hero coverage and resource/reviewer budget. This is a candidate policy, not an adopted chunker.
4. Cold-start random/equidistant sampling stratified by source group, event family, role and hero.
5. Uncertainty/boundary-prioritized review only after a baseline model passes predeclared warm-start, calibration, coverage and non-regression gates.
6. Creator/video/match/source-group holdouts; no split by adjacent clips from the same match as if independent.
7. Event-level precision/recall/F1, temporal IoU, onset/offset error and interval coverage, false events/minute, calibration/abstention, event merge/split errors, accepted labels/reviewer-minute and context-loading cost.

Thresholds, minimum class counts, score weights, context durations and preferred chunk size remain NOT_SET. They require eligible data and predeclared evaluation criteria.

## 9. Acceptance and falsification

The synthetic specification is ready for later implementation only when each vector is converted to an executable fixture with:
- exact input records and source/timestamp-map/chunk revisions;
- explicit expected output and failure code;
- invariant checked and owning layer;
- deterministic fixture seed or literal fixed input;
- raw test output and exact code/test blob identities after execution.

The design is falsified or must be revised if:
- a point label is converted into an onset/offset without explicit interval evidence;
- event IDs are merged solely due to temporal overlap/IoU;
- an event crossing a chunk boundary is duplicated or loses required frame evidence;
- a frame acquires multiple primary chunk owners;
- a missing/incompatible timestamp is imputed or compared as if valid;
- a negative timing interval is clamped to zero;
- 2026/healer sampling policy is hidden in confidence scores;
- related creator/video/match groups leak across train/test;
- model-selected review has no independent randomized audit sample.

## 10. Current verification state

- Repository variable mapping: STATIC_REPOSITORY_REVIEW — PASS for the fields enumerated above.
- Synthetic vector specification: DESIGN_COMPLETE_WITH_LIMITS; no execution.
- Tests / compile / CI / benchmark: NOT_RUN.
- Model inference / training / Colab: NOT_RUN.
- Media bytes / playback / human annotation / adjudication: NOT_RUN.
- Real-data event accuracy / chunk optimum / throughput: NOT_ESTABLISHED.
- Claims: no new external or empirical claims ingested; existing OW2-KNOW-043..046 and ADAPT-OW2-037..040 are referenced, not duplicated.
- Shared process memory: NO_NEW_MEMORY_CHANGE; the design is task-specific and does not alter a cross-loop invariant.
- OW2-BLK-006: ACTIVE; rights UNKNOWN/DEFERRED.
