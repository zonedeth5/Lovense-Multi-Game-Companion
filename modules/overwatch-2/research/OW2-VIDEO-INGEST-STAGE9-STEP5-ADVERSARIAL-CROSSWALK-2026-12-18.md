# OW2 Video Ingestion — Stage 9 Step 5: Adversarial Crosswalk of Stage 8 Findings Against P0-01

**Task:** TASK-OW2-VIDEO-INGEST-001  
**Pointer:** OW2-PTR-TASK-OW2-VIDEO-INGEST-001  
**Run / global cycle / module cycle / turn:** Run 7 / Global Cycle 189 / Overwatch Module Cycle 188 / Turn 1  
**Stage:** 9 of 9 — v0.2 synthesis and acceptance plan  
**Step:** 5 — adversarial crosswalk  
**Branch:** community-development  
**Evidence:** DERIVATION + STATIC_REPOSITORY_REVIEW + USER_REPORTED_SYNTHETIC_TRANSCRIPT  
**Disposition:** CROSSWALK_COMPLETE_WITH_OPEN_P0_AND_P1; NOT_READY_FOR_IMPLEMENTATION; NOT_TESTED; NO_MEDIA_BYTES

## 1. Bounded objective

Challenge the Stage 9 Step 4 P0-01 normative requirements against every Stage 8 P0/P1 finding, with emphasis on (a) canonical identity and serialization, (b) ordinal ownership and pathological timestamps, and (c) typed measurements and partial coverage. Check that the ingestion/annotation boundary remains coherent with the canonical temporal-envelope mathematics.

This is a static review only. It does not implement a schema/validator, choose a serialization profile, select a target filesystem, execute tests, access media, or alter the canonical pipeline.

## 2. Exact inputs

- Stage 8 adversarial review: blob `557b52d0759317879e47b150142b5963efe0191e`.
- Stage 9 Step 4 P0-01 requirements: blob `37648220babdeae63007ac3e17402d23acfab762`.
- Stage 9 Step 2 P0-02 ordinal semantics: blob `887221a887fed83517669f101a72dfba9d1dc409`.
- Stage 9 Step 3 P0-03 typed measurements: blob `1083ca0d82c73aec6dd11c8269a4bcd038c239a3`.
- Stage 7 v0.1 candidate schema: blob `eef7bbdb03de4b8833a7069f6f1e181ff5acbd7c`.
- Canonical video catalog and temporal-envelope mathematics: `modules/overwatch-2/research/OVERWATCH_VIDEO_INGESTION_CANDIDATES_2026-12-18.md`, blob `e246e4aea8e3b41ba9741242b45ac0f674df992e`.
- User-provided BUILD-006K transcript, already bounded in Stage 4: one 2-second CFR synthetic clip only.

## 3. Stage 8 P0 crosswalk

| Stage 8 finding | Stage 4 coverage | Adversarial result | Disposition |
|---|---|---|---|
| P0-01 — no normative validator-enforceable schema | Defines record families, structural/semantic/canonical layers, validator phases, issue codes, and conformance requirements | Still a requirements document, not an actual schema, complete per-field registry, closed enum/range table, or executable validator. Two independent validators have not been built or compared. | PARTIALLY_ADDRESSED_DESIGN_ONLY; remains blocking before implementation |
| P0-02 — repeated PTS and terminal ownership ambiguous | Explicit map-scoped ordinals, presentation segments, indivisible equal-PTS groups, half-open ordinal intervals, typed terminal boundaries, quarantine, exact disjoint coverage | Semantics are much more precise, but decoder output-order stability, equal-PTS edge behavior, and segment classification have not been executed against an independent oracle. | SEMANTICS_SPECIFIED; CONFORMANCE_NOT_TESTED |
| P0-03 — null/reason ambiguity | Field-local VALUE/UNAVAILABLE union, closed reasons, rational pairing, dependency propagation | Design closes the detached-map ambiguity, but every metric still needs a complete field-specific type/unit/range/dependency registry and actual validator enforcement. | SEMANTICS_SPECIFIED; CONFORMANCE_NOT_TESTED |
| P0-04 — platform publication/crash durability | Stage 4 keeps publication profile unresolved and requires uncommitted outputs remain invisible | No target OS/filesystem, quota implementation, flush/rename/directory-durability sequence, recovery state machine, or fault injection is supplied. | OPEN; blocking |

**P0 conclusion:** Stage 4 is a valid requirements synthesis, not P0 closure. None of the four Stage 8 P0 findings can be marked technically resolved. P0-02/P0-03 have design-level semantics; P0-01 remains not yet instantiated as a normative machine schema; P0-04 remains an external platform dependency.

## 4. Stage 8 P1 crosswalk

| Finding | Stage 4 coverage | Remaining adversarial gap | Disposition |
|---|---|---|---|
| P1-01 metric denominators/timing scopes | Separates source time from processing time; requires formula/input lineage and clock identity | Does not define exact start/stop events for queue/setup/seek/decode/flush/attempt/batch wall time; does not define eligible source-duration numerator over gaps, discontinuities, quarantined frames, or terminal-frame duration | OPEN |
| P1-02 retry/rework aggregation | Append-only Job/Attempt/WorkerObservation records and retry lineage | No exact denominator pair for unique chunks retried vs attempts retried; failed partial work/rework aggregation and terminal chunk outcome are not fully specified | PARTIAL |
| P1-03 p95 sample sufficiency | Requires sample and estimator provenance in general | Does not set selection-grade sample-size/stopping rules or prevent p95 claims from undersized independent samples | OPEN |
| P1-04 allocated storage accounting | Requires typed resource metrics and quota/publication separation | Does not define physical allocated bytes for hardlinks/reflinks/sparse extents/dedup/snapshots/open-unlinked files/metadata/reserve | OPEN |
| P1-05 canonical ID preimage grammar | Explicitly keeps IDs NOT_COMPUTED until profile and grammar are frozen | No final encoding, field ordering, text normalization, optional/null encoding, parent inclusion, hash, or cross-language golden vectors | OPEN; no content-addressed IDs |
| P1-06 independent decoder oracle | Requires pinned decoder fingerprint and conformance vectors | P0-01 still treats the decoder's presentation output as an assumption; no independent expected-frame oracle or pixel/timestamp equivalence contract is implemented | PARTIAL |
| P1-07 physical segmentation/keyframe confounds | Keeps virtual ordinal/PTS ownership primary; physical segments are not selected | No actual GOP/keyframe fixture, remux/stream-copy flag, timestamp rebasing, boundary-frame inclusion, or extra decode/duplicate-byte comparison | OPEN |
| P1-08 quota full write path | Requires quota scope/mechanism before hard-cap claim | Does not enumerate/enforce all temp/cache/log/staging/failed-attempt paths or concurrent quota reservations | OPEN |
| P1-09 telemetry sampling/aggregation | Per-metric origin/unit/provenance and sample references required | No provider, process-tree scope, monotonic sample timestamps, sampling interval, aggregation method, missing-sample count, or per-worker/shared-memory reconciliation | OPEN |

**P1 conclusion:** Stage 4 makes the open items visible but does not close them. No performance comparison, quantile selection, storage-capacity claim, decoder winner, or physical-segmentation winner is supported.

## 5. P2 crosswalk

- **P2-01 declared vs observed metadata:** PARTIAL. Stage 4 distinguishes metadata/source observations in record families, but the normative field registry must explicitly pair declared and observed duration/FPS/frame count. Nominal FPS must never be used as the VFR clock.
- **P2-02 acquisition chunking scope:** OPEN. Temporal frame/chunk ownership is in scope; byte-range acquisition/download chunking must remain explicitly separate and out of the temporal E1/E2 experiments.
- **P2-03 cache and concurrency controls:** OPEN. Cold/warm cache reset, OS/device/application cache, thermal/power state, background load, randomized order, and cooldown are not yet operationally specified.
- **P2-04 synthetic fixture strata:** PARTIAL. Stage 4 lists edge cases, but the complete fixture registry still needs codec/container, CFR/VFR, GOP/keyframe interval, resolution, audio presence, duration, timestamp pathology, and filesystem-allocation strata with expected output maps.
- **P2-05 host fingerprint separation:** PARTIAL. Stage 4 stores provenance/toolchain fingerprints, but the canonical identity profile must explicitly exclude volatile host identity from content/map IDs unless it changes the semantic transformation. Environment identity remains in measurement provenance.

## 6. Deep adversarial review: ownership and timestamps

### 6.1 Constant-frame-rate agreement is not a chunk-ownership proof

The user-provided BUILD-006K transcript establishes only that one generated 320×180, 10-fps, 20-frame, 2-second CFR fixture was encoded/probed and decoded by PyAV and Decord, with timestamp starts agreeing to a maximum absolute difference of approximately 4.77e-8 seconds. It is useful baseline evidence for basic executable compatibility.

It does not exercise:
- VFR frame durations and irregular PTS spacing;
- B-frame decode order versus presentation output order;
- repeated/equal PTS groups;
- missing PTS quarantine;
- negative PTS;
- PTS decreases/discontinuities;
- equal-PTS group boundaries;
- exact ordinal coverage, overlap, or terminal boundary ownership;
- random seek and decode-from-keyframe equivalence.

Therefore the transcript cannot be promoted to evidence for the chunking invariants. The next synthetic correctness suite must use an independently specified expected frame map and compare each decoder's ordered outputs against that oracle. Timestamp tolerance alone is insufficient.

### 6.2 PTS decrease is not automatically a fully identified discontinuity

P0-02 proposes a new segment when PTS decreases or an explicit discontinuity occurs. This is a conservative detectable rule, but a PTS decrease alone does not explain whether the cause is a stream discontinuity, edit-list behavior, malformed input, timestamp wrap/reset, or decoder-specific presentation behavior.

Required future contract:
- retain raw packet PTS/DTS, decoder output index, stream timebase, and available discontinuity/side-data indicators;
- preserve decoder output order;
- classify the reason for a segment transition;
- if the cause cannot be determined, use an explicit UNKNOWN/UNCLASSIFIED transition reason and prevent claims that the source semantics were understood;
- never sort or silently normalize timestamps to manufacture monotonicity.

This is a specification gap to carry forward, not a reason to weaken ordinal ownership.

### 6.3 Equal-PTS group ownership

The selected rule remains: a group is scoped by timestamp-map revision, stream, presentation segment, and signed PTS; all its eligible frames must belong to one chunk. The chunk boundary is between groups, not at an arbitrary frame ordinal inside the group. If a group exceeds the requested chunk target, the target is overrun, not a correctness exception.

A validator must test group membership and ordinal partition independently. Merely checking the number of decoded frames or comparing the first timestamp is insufficient.

### 6.4 Terminal ownership

The exact terminal boundary is the one-past-last eligible ordinal N. It is not a PTS arithmetic sentinel. A final chunk may have no next PTS, but it still has a finite ordinal end. Non-final segment end and final map end remain distinct boundary kinds.

## 7. Deep adversarial review: measurement semantics

1. A measured zero must remain VALUE(0); missing/unsupported/not-attempted must be UNAVAILABLE with its own reason.
2. A partial count cannot be promoted to a complete count. Completeness is tied to the explicit expected frame/chunk/job manifest.
3. A derived ratio must identify exact operands, formula revision, and denominator. Zero denominator and unavailable dependencies remain different failure reasons.
4. A rational timebase is a pair, not two independently nullable scalar metrics. Denominator must be positive; PTS remains signed.
5. Resource peaks without sampling interval/process scope are not comparable across workers or hosts. P1-09 remains open.
6. Three repetitions are screening only. A p95 based on three observations is the maximum order statistic and cannot support a selection-grade tail claim. P1-03 remains open until the sampling unit, sample size, stopping rule, and uncertainty method are declared.
7. Units and metric origin are part of the measurement meaning. A byte count, duration, or throughput value without canonical unit and provenance is not safely aggregable.

## 8. Math-reference boundary: event-time uncertainty vs chunk ownership

The catalog math section represents event time as (E_i=(t_i,[l_i,u_i],q_i,s_i,b_i)), and for compatible clocks the interval from A to B is ([l_B-u_A,;u_B-l_A]). If that interval straddles zero, event order is ORDER_UNRESOLVED. Missing endpoints, ambiguous event identity, incompatible clocks, or unbounded uncertainty produce UNDEFINED. The envelope is observed temporal spread, not an optimal or causal response window.

This mathematics is retained for downstream event/label analysis. It does not define chunk ownership:
- **Ingestion ownership:** exact map-scoped frame ordinals and half-open chunk ranges.
- **Event timing:** source PTS/timebase mapped to a declared event clock with uncertainty.
- **Annotation truth:** OBSERVED/INFERRED/AMBIGUOUS/MISSING/UNDEFINED/ORDER_UNRESOLVED and evidence references.
- **Processing time:** worker/commit timestamps, kept separate from source event time.

A chunk boundary is not an event boundary. One event may reference frames in adjacent chunks; deduplication must preserve one event identity and all relevant evidence references. Video chapter markers and description timestamps are navigation metadata, not verified gameplay-event timestamps. They cannot be promoted to frame-level ground truth.

## 9. Two derived claims

### OW2-KNOW-041 — CFR timestamp agreement does not certify VFR or ordinal chunk ownership
- **Claim:** Agreement between two decoders on a short CFR synthetic clip is a narrow compatibility observation; it does not establish VFR timestamp correctness, B-frame presentation order, repeated-PTS group integrity, discontinuity classification, or exact ordinal chunk coverage.
- **Evidence class:** DERIVATION + USER_REPORTED_OBSERVATION + STATIC_REVIEW.
- **Provenance:** User-provided BUILD-006K transcript; Stage 4 P0-01 report blob 37648220babdeae63007ac3e17402d23acfab762; Stage 8 E9 requirements blob 557b52d0759317879e47b150142b5963efe0191e; P0-02 semantics blob 887221a887fed83517669f101a72dfba9d1dc409.
- **Assumptions:** The reported fixture was generated as a 20-frame CFR source and the captured command output is accurate.
- **Uncertainty/alternative:** The observed timestamp agreement is real only for the supplied fixture and tool versions; it may not generalize to other codecs, VFR, or timestamp pathologies.
- **Falsifier:** A broader, independently specified synthetic suite covering VFR, B-frames, repeated/missing/negative/non-monotonic PTS and exact ordinal ownership could establish those specific properties for pinned decoder revisions.
- **Status:** DERIVED; NOT_TESTED beyond the user-reported CFR fixture; UNPROMOTED.

### OW2-KNOW-042 — Event labels require frame evidence and clock uncertainty; chapters are not event ground truth
- **Claim:** A video chapter marker or creator description can guide navigation and candidate selection but cannot establish a frame-level gameplay event timestamp. An event label must retain immutable frame/source/timebase lineage, observed-versus-inferred status, and timestamp uncertainty; cross-chunk events retain one event identity with multiple evidence references.
- **Evidence class:** DERIVATION + STATIC_REPOSITORY_REVIEW.
- **Provenance:** Catalog blob e246e4aea8e3b41ba9741242b45ac0f674df992e, including temporal-envelope definition and repeated warnings that chapter markers are not in-match event timestamps; Stage 4 P0-01 annotation-sidecar requirements blob 37648220babdeae63007ac3e17402d23acfab762.
- **Assumptions:** Event timestamps are derived from source media evidence or an explicitly identified annotation process, not from chapter metadata alone.
- **Uncertainty/alternative:** Chapter markers may be useful weak priors or search hints, but only after independent frame-level review; they are not positive labels by themselves.
- **Falsifier:** An authoritative source contract could define a particular chapter field as exact event-time ground truth; absent that, treat it as navigation metadata.
- **Status:** DERIVED; STATIC_ONLY; NOT_PROMOTED.

## 10. Implementation readiness and next dependency

**Stage 5 result:** CROSSWALK_COMPLETE_WITH_OPEN_P0_AND_P1. Stage 4 requirements cover important semantics but do not close the P0s as technical acceptance. The implementation gate remains closed.

Before any implementation:
- freeze the canonical ID preimage/encoding grammar or keep every dependent ID NOT_COMPUTED;
- decide and verify the P0-04 OS/filesystem/quota/publication profile;
- define the remaining P1 timing, retry/rework, sample sufficiency, allocation, decoder-oracle, physical-segmentation, full-write-path quota, and telemetry-sampling contracts;
- turn the P0-01 requirement list into a concrete normative schema plus semantic validator and conformance vectors;
- keep annotation sidecars separate from chunk ownership and preserve the catalog temporal-envelope math for downstream event relationships.

No code, schema, validator, tests, compile, CI, benchmark, platform probe, fork, vote, merge, media bytes, training, or canonical pipeline changes occurred. OW2-BLK-006 remains ACTIVE; rights remain UNKNOWN/DEFERRED; 50 GB remains a planning ceiling, not a measured capacity.

**Next bounded action:** Stage 9 Step 6 — define the canonical ID preimage grammar and deterministic serialization decision only, leaving P0-04 platform durability for a separate turn. No implementation or media access.
