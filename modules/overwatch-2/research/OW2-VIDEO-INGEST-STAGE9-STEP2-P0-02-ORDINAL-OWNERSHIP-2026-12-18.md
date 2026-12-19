# Stage 9 — Step 2: P0-02 ordinal ownership semantics

**Run / global cycle / module cycle / turn:** Run 7 / Global Cycle 184 / Overwatch Module Cycle 183 / Turn 1  
**Task:** TASK-OW2-VIDEO-INGEST-001  
**Pointer:** OW2-PTR-TASK-OW2-VIDEO-INGEST-001  
**Stage:** 9 of 9 — synthesis and v0.2 amendment/acceptance plan  
**Scope:** Define the ordinal ownership semantic primitive only. This report does not define P0-03 typed-null semantics, write the normative P0-01 schema/validator, select a platform for P0-04, implement code, access media, or change the canonical pipeline.

## 1. Inputs and constraints

- Stage 4 first-batch algorithm blob: `417f0fb5ac75d02576d8dfb17ad5d1f622f9ec09`.
- Stage 7 candidate schema v0.1 blob: `eef7bbdb03de4b8833a7069f6f1e181ff5acbd7c`.
- Stage 8 adversarial review blob: `557b52d0759317879e47b150142b5963efe0191`.
- Stage 9 Step 1 dependency-order report blob: `57a7ba14ff305a7313ca882d86205583811af8d3`.
- Immutable pipeline charter v0.1 blob: `db4c688086d2a922f9dab21986301d21eda52924`.
- Prior claim OW2-KNOW-035 establishes the PTS collision problem but does not fully define decoder ordering, discontinuity segments, quarantined frames, or terminal ordinal boundaries.

Binding constraints: virtual time-based chunks; integer signed PTS and rational timebase retained; decoder identity/version pinned; equal-PTS groups intact by default; exact one-owner coverage; no media-byte acquisition while OW2-BLK-006 remains active; deterministic IDs unavailable until canonical ID preimage grammar is frozen.

## 2. Approaches compared

1. **PTS-only half-open intervals.** Rejected as the ownership authority: multiple frames can share one PTS, so a timestamp interval alone cannot distinguish frame identity or prove exactly-one ownership.
2. **PTS plus arbitrary per-frame tie-break splitting.** Technically capable of assigning every frame, but permits a time-based chunk boundary to split frames with the same presentation timestamp. Retained as a possible future policy only if a concrete downstream requirement justifies it and a new version explicitly selects it.
3. **Map-scoped presentation ordinals with indivisible equal-PTS groups.** Selected as the conservative default. It makes frame ownership discrete and auditable while preserving equal-time frames as one temporal unit. It can produce a chunk longer/larger than its target when a single PTS group is large; correctness takes priority over target size.

## 3. Proposed semantic definitions

### 3.1 Timestamp-map revision and frame identity

A timestamp map is immutable and revision-scoped to the exact source reference/content identity, video stream, pinned decoder/toolchain fingerprint, presentation-order policy, timestamp interpretation, and eligibility/quarantine rules.

Within one map revision:

- Each decoded output frame receives a monotonically increasing `decoder_output_index` in the pinned decoder's **presentation output order**. Packet/decode submission order and DTS are retained as separate metadata; they do not replace presentation order.
- A frame's logical identity is the tuple `(timestamp_map_revision, stream_index, decoder_output_index)`. Do not emit a hash-based frame ID until the canonical ID preimage grammar and byte encoding are frozen.
- `frame_ordinal` is a contiguous, zero-based integer assigned only to eligible frames in the map's accepted presentation sequence. It is scoped to that map revision and is not portable across map revisions.
- PTS remains a signed integer attribute. The rational stream timebase remains authoritative for conversion. DTS is diagnostic/decode metadata, not the chunk-ownership coordinate.

If the decoder cannot provide a stable presentation output order under its pinned fingerprint, the map is incomplete and ownership certification is unavailable; do not invent an order.

### 3.2 Presentation segments and equal-PTS groups

Partition the decoder output sequence into monotonically nondecreasing PTS segments:

- Start a new `presentation_segment_ordinal` at the beginning of the stream, at an explicit decoder/source discontinuity, or when a present PTS is lower than the preceding eligible frame's PTS.
- Do not sort frames to hide a non-monotonic sequence. Preserve decoder output order and mark the segment boundary.
- A missing-PTS frame is retained in the timestamp map as quarantined, receives no eligible `frame_ordinal`, and carries an explicit reason. It must not be assigned to a time-based chunk by guessing its timestamp.
- Negative PTS is valid and remains signed; it does not by itself cause quarantine or a segment split.
- A large positive PTS gap is recorded as a gap. It does not create a new segment absent an explicit discontinuity signal.
- Within a segment, consecutive eligible frames with the same PTS form one indivisible equal-PTS group. Group identity is the logical tuple `(timestamp_map_revision, stream_index, presentation_segment_ordinal, PTS)`; a segment-local group ordinal may be stored for efficient indexing. Equal PTS values in different segments are distinct groups.

The decoder's output index is the deterministic tie order inside a group. This is only stable relative to the pinned decoder/toolchain and map revision.

### 3.3 Chunk ownership

The primary ownership coordinate is the eligible frame ordinal, not PTS.

For chunk (C_i), define its primary owned ordinal interval as:

`C_i = [start_ordinal_i, end_ordinal_exclusive_i)`

Rules:

1. Both bounds are integer boundaries in the same timestamp-map revision and video stream.
2. A chunk belongs to exactly one presentation segment; no chunk crosses a segment boundary.
3. Each boundary must fall between equal-PTS groups. A group is never split across chunks.
4. Adjacent chunks within a segment meet exactly: `end_ordinal_exclusive_i = start_ordinal_(i+1)`.
5. If a group alone exceeds the target duration/frame count, keep the group intact and record target overrun. Do not split it to satisfy a target.
6. PTS start/end values are descriptive projections of the owned ordinal range. They are not authoritative ownership keys. A PTS end at the segment boundary is represented by an explicit boundary kind, never by `max_pts + 1`.
7. Context/overlap frames are referenced separately as context-only. They do not change primary ownership and must not be counted as owned by a second chunk.

### 3.4 Terminal ordinal semantics

Let (N) be the number of eligible frames in the complete timestamp map. The valid ordinal boundary domain is the integer set ([0,N]). The terminal boundary is the one-past-last ordinal (N), not a timestamp arithmetic sentinel.

For each presentation segment (s), define its ordinal domain as ([s_{start},s_{end})). Its segment-terminal boundary is the exclusive integer (s_{end}). The final segment's terminal boundary is also the map-domain terminal (N).

The v0.2 contract should distinguish boundary kinds explicitly, for example:

- `ORDINAL_BOUNDARY`: an ordinary integer boundary between groups;
- `SEGMENT_END`: the one-past-last ordinal of a non-final segment;
- `DOMAIN_END`: the one-past-last eligible ordinal (N).

This is a proposed semantic enum, not an edit to the v0.1 schema. The current boolean `domain_end_sentinel` alone cannot distinguish a non-final segment end from the final map end.

### 3.5 Quarantine and incomplete maps

Quarantined frames retain their decoder output index and reason (at minimum missing PTS, decoder-order ambiguity, invalid stream metadata, or decode error), but have no eligible ordinal and no primary chunk owner. They are reported separately from missing-owned-frame counts.

A timestamp map marked incomplete cannot certify complete chunk coverage. Do not silently drop quarantined frames from the denominator: report eligible, quarantined, and total decoded counts separately.

## 4. Mathematical invariants

For each presentation segment (s), let its eligible ordinal domain be (D_s=[a_s,b_s)), and let its primary chunk intervals be (I_{s,1},ldots,I_{s,k}).

**Disjointness**

`I_{s,i} \cap I_{s,j} = \varnothing` for all (i\ne j).

**Exact coverage**

`\bigcup_{i=1}^{k} I_{s,i} = D_s`.

**Count reconciliation**

`\sum_{i=1}^{k}(end_i-start_i)=b_s-a_s`.

**Group integrity**

For every equal-PTS group (G), there exists exactly one chunk interval containing all ordinals in (G); no interval boundary lies strictly inside (G).

**Map-wide accounting**

`N_decoded = N_eligible + N_quarantined`, assuming every decoded output is classified exactly once. If classification is incomplete, the map cannot be marked complete.

These invariants imply exactly one primary owner for each eligible ordinal. They do not imply that a decoder's presentation order is correct or stable; that is a separate pinned-toolchain conformance requirement.

## 5. Synthetic acceptance fixtures to add later

No tests were executed in this turn. The normative validator/test task should include:

1. Three or more consecutive frames with identical PTS: one group; no legal boundary inside it.
2. B-frame packet/decode ordering differing from decoder presentation output: ordinals follow decoder output order; DTS remains separate.
3. Missing PTS between eligible frames: missing frame quarantined; eligible ordinals remain contiguous.
4. Negative monotonic PTS values: accepted and ordered without unsigned conversion.
5. PTS decrease: new segment; no chunk crosses the segment boundary; no frame is reordered to conceal the decrease.
6. Equal PTS repeated after a segment break: distinct segment-scoped groups.
7. Large positive timestamp gap without discontinuity evidence: gap preserved; no inferred split.
8. Equal-PTS group larger than target: one intact oversized chunk with explicit target-overrun telemetry.
9. Context overlap: context references do not create duplicate primary ownership.
10. Terminal segment/map boundary: exclusive ordinal (N) accepted; `max_pts + 1` is rejected as an ownership sentinel.
11. Incomplete map: exact-coverage result remains unavailable, not PASS.
12. Duplicate/missing ordinal or overlapping/gapped chunk intervals: validator rejects.

Required property checks: identical pinned inputs and policy yield the same ordered map; eligible ordinal intervals form an exact disjoint partition; every equal-PTS group is contained by one interval; quarantined frames have no eligible ordinal; context-only references do not alter the primary partition.

## 6. Open assumptions, limits, and falsifiers

- **Assumption:** the pinned decoder's output sequence is its stable presentation order. This must be checked against an independent synthetic oracle; it is not established here.
- **Assumption:** a PTS decrease is sufficient to start a new segment for this conservative virtual-chunk contract. If the selected decoder exposes a stronger discontinuity signal, v0.2 must define precedence explicitly.
- **Alternative retained:** an explicitly versioned secondary tie-breaker could split equal-PTS groups. It is not the default because it weakens temporal group integrity.
- **Falsifiers:** any eligible frame receives zero or multiple ordinals; same pinned map inputs yield different ordinal order; a chunk boundary splits an equal-PTS group; an interval crosses a segment boundary; the interval union differs from the eligible domain; or a quarantined frame receives a primary owner.
- **Limit:** this is DERIVATION + STATIC_REVIEW. It is not empirical decoder evidence, executable conformance, a selected decoder, a selected platform, a rights decision, or production readiness.

## 7. Disposition and next dependency

**P0-02 SEMANTICS PROPOSED / STATICALLY DERIVED / NOT TESTED / NOT IMPLEMENTED.** Preserve Stage 7 v0.1 unchanged. Feed this definition into P0-01 only after P0-03 is separately defined. Do not start P0-03 in this turn.

No source code, tests, dependencies, CI, benchmark, platform probe, media bytes, live game/provider/account/network, bridge, or device were accessed. OW2-BLK-006 remains ACTIVE; rights remain UNKNOWN / DEFERRED; 50 GB remains a planning ceiling only.

**Next bounded action:** Run 7 / Global Cycle 185 / Overwatch Module Cycle 184 / Turn 1 — define P0-03 typed nullable-measurement semantics only; no normative schema, implementation, media access, or platform durability work.
