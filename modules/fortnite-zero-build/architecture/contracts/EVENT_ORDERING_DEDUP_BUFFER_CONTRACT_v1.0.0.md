# Fortnite Zero Build — Event Ordering, Deduplication, Timestamp Uncertainty, and Buffering

**Contract ID:** FTNZB-EVENT-ORDERING-DEDUP-BUFFER  
**Version:** 1.0.0  
**Checklist:** FTNZB-ARCH-005  
**Status:** DEFINED_FOR_OFFLINE_ARCHITECTURE; RUNTIME_IMPLEMENTATION_NOT_RUN  
**Scope:** Fortnite Battle Royale Zero Build; normalized events from the approved taxonomy only.  
**Evidence:** DEFINITION + DERIVATION + EXTERNAL  
**Dependencies:** provider lifecycle v1.0.0; raw observation provenance v1.0.0; normalized event envelope v1.0.0; Zero Build taxonomy v1.0.0.

## 1. Purpose and hard boundary

This contract defines how the module represents ordering, duplicate identity, uncertain timestamps, and transient queueing without inventing source guarantees. It does not implement a provider adapter, persistent event store, replay engine, bridge queue, device command queue, or live connection.

**Source limitation:** the retrieved Overwolf GEP documentation describes discrete events as ephemeral and listener-delivered. The retrieved Fortnite event examples do not document a source sequence number, unique event ID, source timestamp, watermark, heartbeat, or delivery/exactly-once guarantee. The absence of such a field in the retrieved documentation is not proof that no future provider version could expose one. Any newly documented source guarantee requires a versioned review before use.

The design therefore separates:
1. source occurrence time (when the game/provider says an event occurred);
2. local receive/ingestion time (when this adapter received it);
3. local processing time (when the module handled it); and
4. lifecycle generation (which connection/session epoch owns the observation).

These values are never substituted for one another.

## 2. Canonical ordering model

### 2.1 Ingestion order

- The collector assigns a monotonically increasing, process-local `ingest_ordinal` when it serializes admission of each callback event.
- It preserves the callback delivery order and, where a callback contains an event array, the array order as received.
- The ordinal means **local admission order only**. It is not a provider sequence number and does not prove source occurrence order or causality.
- Ordinals are scoped to one process/collector generation. They reset on process restart and are never compared across collector generations.
- Within a feature stream, the consumer processes admitted observations FIFO by `ingest_ordinal`. A single serialized collector/consumer boundary prevents local parallel processing from reordering that stream.
- Cross-feature callbacks are not assumed to be causally or temporally ordered. A collector ordinal can record which callback was admitted first, but cannot upgrade that fact into source event-time order.

### 2.2 Event-time partial order

When a future provider version supplies a valid source timestamp and a validated source-clock scope:
- Represent the timestamp as an interval `[t - u, t + u]`, where `t` is source time and `u` is the finite, non-negative uncertainty bound.
- Event A is definitely earlier than event B only when A's upper bound is strictly less than B's lower bound, and both timestamps belong to the same validated source-clock domain and compatible source/lifecycle scope.
- Overlapping intervals, equal boundaries, missing uncertainty, unknown clock scope, or incompatible source generations produce `ORDER_UNKNOWN`; preserve a partial order rather than inventing a total order.
- A source timestamp without an uncertainty bound is not treated as zero-uncertainty.
- A timestamp that moves backward is not silently corrected. Preserve source provenance and mark the ordering relation uncertain; do not rewrite the original observation.

### 2.3 Current GEP fallback

For the currently documented Fortnite GEP event contract:
- `source_time.status = UNKNOWN` unless the actual provider payload/version later documents and supplies a valid source timestamp.
- `event_time.status = UNKNOWN`, `estimated_at = null`, `uncertainty_ms = null`, and `basis = UNKNOWN` when source event time is unavailable.
- `received_time.monotonic_ns` plus `received_time.clock_id` establishes local ingestion order only within the same monotonic clock domain and process generation. It is not an event-time estimate.
- `received_time.wall_time_utc` is diagnostic metadata only. Never use it for event ordering, expiry, or lateness decisions.
- Processing time is an internal execution measurement; it is not event time.
- Do not synthesize a watermark, heartbeat, source sequence, or lateness bound from observed arrival patterns.

### 2.4 Lifecycle barriers

- A normalized event must already satisfy the Zero Build mode, provenance, and current lifecycle requirements from ARCH-001 through ARCH-004.
- A local `matchEnd` receipt closes the module's current match epoch for subsequent admissions. Events admitted after that barrier are non-routable until a new `matchStart` and fresh positive Zero Build confirmation establish a new epoch.
- An event that may have occurred before `matchEnd` but arrives after the end barrier cannot be safely reordered without source event time; it abstains rather than being backdated.
- A reconnect increments provider connection generation. Events from an older generation are rejected from current processing regardless of their receive time.
- No ordering rule overrides policy, consent, authorization, safety, or bridge admission.

## 3. Deduplication and event identity

### 3.1 Idempotency identity

- Each immutable source observation has one unique `observation_id` under the provenance schema.
- A normalized `event_id` is derived once from that observation identity (opaque, non-personal, stable); reprocessing the same observation ID is idempotent and must not create a second normalized event.
- A duplicate `observation_id` collision is rejected. It must never overwrite the original observation.
- If a future provider explicitly documents a stable source event ID, it may be used for deduplication only under the scoped key `(provider_id, game_id, feature_id, connection_generation, source_event_id)`, after a versioned schema review.
- The current retrieved Fortnite GEP contract does not document such a stable source event ID.

### 3.2 Conservative duplicate classification

- Do not suppress observations solely because event type, payload, counter value, or receive-time proximity matches another observation.
- Repeated identical `kill.hit` events may be legitimate separate hits. Repeated events with identical minimized payloads remain distinct unless stable source/observation identity proves replay.
- Content/time fingerprints may be used only to flag a `POSSIBLE_DUPLICATE` diagnostic candidate; they cannot authorize deletion, suppression, or merge.
- Preserve every distinct observation identity and its provenance. Corrections use new IDs and `correction_of`/supersession links; prior records remain immutable.

### 3.3 Taxonomy aliases and corroboration

The ARCH-004 taxonomy identifies source aliases for some local-player outcomes:
- `kill.kill` is the primary elimination signal; `killed.killed` is corroborating/alias data.
- `death.death` is the primary death signal; `killer.killer` is corroborating/alias data.

Rules:
- An alias observation is not an independent routable trigger.
- It may be linked as corroboration only when a stable source event identity or explicit, validated same-observation relationship proves the match.
- The current documented source has no such cross-feature identity/timestamp guarantee. Therefore, an uncorrelated alias remains a separate non-routable observation with `CORRELATION_UNKNOWN`; it is not silently merged or counted as a second action.
- `kill.knockout`, `death.knockedout`, and `kill.hit` retain their distinct taxonomy semantics and are not deduplicated against elimination/death by payload similarity.

### 3.4 Delivery guarantee

Provider delivery semantics are `UNKNOWN` unless a future authoritative provider contract states otherwise. Do not claim exactly-once, at-least-once, at-most-once, replay, or retry behavior. Local idempotency protects only repeated processing of the same stable observation identity; it does not prove provider delivery completeness.

## 4. Buffering contract

### 4.1 Structure

- Use a transient in-memory FIFO ingress buffer; maintain per-feature stream ordering and fair admission so one feature cannot consume all configured capacity.
- A serialized collector assigns `ingest_ordinal`; per-feature consumers preserve FIFO order.
- No disk-backed queue, event sourcing, durable replay, hidden raw-payload cache, or automatic retry is introduced by this contract.
- Store only normalized/minimized observation references and bounded metadata in the queue; never enqueue raw GEP payloads, player identifiers, roster, message-feed text, or credentials.
- Buffering does not itself authorize event routing or device actuation.

### 4.2 Required limits — deliberately unconfigured

Before any runtime buffer can be enabled, configuration must supply all of:
- `max_buffered_events` — positive integer;
- `max_buffered_bytes` — positive integer;
- `max_queue_age_ms` — positive finite duration measured with the same monotonic clock domain as receive time;
- per-feature admission/fairness limits; and
- an explicit overload/loss reporting policy.

No numeric values are set in v1.0.0. They require an offline load/latency/memory baseline and user-approved product requirements. Missing or invalid limits mean `BUFFER_NOT_CONFIGURED` and no routable event may pass through a buffer whose bounds are unknown.

### 4.3 Overflow and stale backlog

- Admission is non-blocking. If an event would exceed any configured count/byte limit, or the oldest queued item exceeds `max_queue_age_ms`, enter `GAP_DETECTED` for the affected connection generation and feature.
- On overflow, reject the incoming event, invalidate and clear the affected feature's queued items from routing, and emit a minimized loss marker containing only feature ID, generation, time/clock reference, and dropped-count metadata. Do not log the raw payload.
- While `GAP_DETECTED`, all subsequent feature events remain non-routable. Do not resume merely because the queue becomes empty.
- Recovery requires a new provider connection generation, current positive mode evidence, a new match lifecycle start, healthy/current feature subscription and transport state, and newly configured buffer limits. If any gate is unknown, remain abstained.
- Process restart loses transient queued events; no replay is promised. A new generation and fresh lifecycle/mode confirmation are required before routing.
- Overflow, stale queue, or clock-domain failure must be surfaced as degraded/unknown status, not silently converted to success.

### 4.4 No event-time reorder buffer in v1.0.0

Because current Fortnite GEP documentation does not establish source event timestamps, source sequence numbers, or watermarks, v1.0.0 does not delay events in an attempt to reconstruct event-time order. The FIFO buffer preserves local admission order only. A future source-backed event-time reorder strategy requires a new contract version, measured lateness distribution, explicit watermark/progress guarantee, and a bounded latency/memory tradeoff review.

## 5. Time and state transition matrix

| Input condition | Ordering/time state | Required behavior |
|---|---|---|
| Source timestamp absent | `EVENT_TIME_UNKNOWN` | Keep event time unknown; use monotonic receive time only for ingestion order. |
| Source timestamp present, uncertainty absent/invalid | `EVENT_TIME_UNKNOWN` | Do not assume zero uncertainty; no event-time sort. |
| Source timestamp valid, same validated clock scope, uncertainty intervals disjoint | `EVENT_TIME_ORDERED` | Partial-order relation may be used for non-actionable analysis. |
| Source timestamp intervals overlap | `ORDER_UNKNOWN` | Preserve partial order; no tie-break by wall time. |
| Same monotonic value, different clock IDs or process generations | `RECEIVE_ORDER_INCOMPARABLE` | Do not compare. |
| Same monotonic clock and generation | `INGESTION_ORDER_KNOWN` | Local receive order only, not source event order. |
| Wall clock jumps or is corrected | `WALL_CLOCK_DIAGNOSTIC_ONLY` | Do not reorder or change expiry state from wall clock. |
| Old connection-generation callback | `STALE_GENERATION` | Reject from current processing. |
| Event received after local match-end barrier | `LIFECYCLE_ORDER_UNKNOWN` | Abstain until new confirmed match epoch. |
| Same observation ID processed again | `IDEMPOTENT_REPLAY` | Return prior result; create no second event. |
| Same content, different observation IDs | `POSSIBLE_DUPLICATE` | Preserve both; no content-only suppression. |
| Alias without validated correlation | `CORRELATION_UNKNOWN` | Keep non-routable; no second action. |
| Buffer bounds unset | `BUFFER_NOT_CONFIGURED` | Do not enable runtime routing. |
| Buffer count/bytes/age limit exceeded | `GAP_DETECTED` | Reject, clear affected queued route candidates, record minimized loss marker, latch abstention. |
| Buffer item stale or monotonic clock invalid | `BUFFER_STALE_OR_CLOCK_INVALID` | Reject affected stream and require recovery gates. |
| Queue drains after overflow without new generation/match | `GAP_DETECTED` | Remain non-routable; empty queue alone is not recovery. |

## 6. Deterministic acceptance and falsifier specifications

These are future offline-validator cases, not executed tests.

1. Two callbacks admitted in order A then B receive increasing collector ordinals; this asserts admission order only.
2. Callback B arrives later but has a provably earlier source-time interval; event-time relation records B before A without rewriting ingestion order.
3. Source time is absent; normalized event time remains UNKNOWN.
4. Source time is present but uncertainty is null, negative, NaN, or infinite; reject event-time ordering.
5. Two source-time intervals overlap; relation is ORDER_UNKNOWN.
6. Two monotonic receive values share a clock ID and generation; ingestion order may be compared.
7. Two equal monotonic values have different clock IDs; ordering is incomparable.
8. Two records have the same wall timestamp but different monotonic values; wall time does not affect order.
9. Wall clock moves backward; monotonic ingestion order and expiry remain unchanged.
10. A prior-generation callback arrives after reconnect; reject from current generation.
11. A local matchEnd barrier is admitted before a local-player callback; later callback abstains until a new matchStart and fresh mode evidence.
12. The same observation ID is processed twice; one normalized event identity is returned.
13. A duplicate observation ID with conflicting content is rejected as an identity collision; original is unchanged.
14. Two different observation IDs have identical event type/payload; both are retained as separate observations.
15. Two repeated hit observations have identical payload; neither is suppressed by a content fingerprint.
16. `kill.kill` and `killed.killed` arrive without a shared source ID/time; the alias remains non-routable and is not double-counted.
17. `death.death` and `killer.killer` arrive without a shared source ID/time; the alias remains non-routable and is not double-counted.
18. Buffer count limit reached; new admission triggers GAP_DETECTED and no queued event from that affected stream remains routable.
19. Buffer byte limit reached before event-count limit; same fail-closed overflow behavior.
20. Buffer age limit exceeded under same monotonic clock; stale queue is invalidated.
21. Buffer age cannot be computed because clock ID differs; affected stream abstains.
22. Queue drains after overflow but generation/match recovery gates are absent; GAP_DETECTED remains latched.
23. Required buffer limits are unset or invalid; buffer is not enabled for routing.
24. Process restart invalidates transient queue and local ordinals; no replay or event-time guarantee is claimed.
25. An unsupported future ordering/dedup enum or contract major version is preserved opaquely and abstains.

**Falsifiers:** a current authoritative GEP source proving a documented event sequence/time/delivery guarantee that contradicts this contract; a fixture demonstrating local ordinal is misrepresented as source order; a repeated legitimate event suppressed by the dedup rules; an alias routed twice without correlation proof; any unbounded/disk-backed buffer introduced under v1.0.0; overflow that fails to latch abstention; stale or cross-clock data that passes as fresh/orderable; or any event routed after a missing lifecycle/provenance/policy gate.

## 7. Versioning and change control

- Contract v1.0.0 defines a conservative offline architecture only.
- Any source ordering/timestamp guarantee, new event identity, delivery semantics, watermark, buffer limit, replay policy, deduplication change, or recovery-state change requires explicit source review and a versioned contract update with migration and regression cases.
- Additive optional diagnostics may use a minor version only if they do not change event identity, ordering semantics, or routing eligibility.
- Unknown fields/values and unsupported major versions abstain.
- This contract does not modify ARCH-001 lifecycle authority, ARCH-002 provenance, ARCH-003 envelope, ARCH-004 taxonomy, core bridge queue, or device safety controls.

## 8. Research provenance and adaptation

Full-text intake: `sources/FTNZB-LIT-002-STREAM-ORDERING-2026-12-14.md`, Fragkoulis et al., *The VLDB Journal* 33 (2024), DOI 10.1007/s00778-023-00819-8.

The literature supports separating event/ingestion/processing time and explicitly managing disorder, while documenting buffering latency/state tradeoffs. Project adaptation is limited to conservative partial ordering, explicit UNKNOWN time, bounded transient FIFO buffering, and a no-watermark rule absent source progress evidence. Distributed watermarks, event-time reorder, replay, and exactly-once semantics are not adopted.

## 9. Evidence boundary

- **DEFINITION:** ordering, identity, timestamp, buffering, overflow, and recovery rules.
- **DERIVATION:** conservative partial-order and bounded-buffer design adapted from the survey to the documented GEP source limits.
- **EXTERNAL:** Overwolf GEP documentation and Fragkoulis et al. survey.
- **VERIFIED:** contract, literature note, adaptation, source-register, and handoff repository readbacks only.
- **NOT_RUN:** offline validator/fixtures for this contract; runtime collector, provider subscription, delivery semantics, load/latency/memory measurements, persistence, bridge integration, and live/game/account/device validation.
- **UNKNOWN / DEFERRED:** rights and live-use policy per user instruction; no clearance or permission implied.
