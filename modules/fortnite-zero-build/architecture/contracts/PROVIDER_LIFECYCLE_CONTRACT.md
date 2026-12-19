# Fortnite Zero Build — Provider Lifecycle and Health Contract

**Contract ID:** FTNZB-PROVIDER-LIFECYCLE  
**Version:** 1.0.0 (proposed module contract; additive; not a governance amendment)  
**Status:** DEFINED_FOR_OFFLINE_ARCHITECTURE; IMPLEMENTATION_NOT_RUN  
**Checklist:** FTNZB-ARCH-001  
**Evidence class:** DEFINITION, with EXTERNAL provider-health semantics  
**Scope:** Fortnite Battle Royale Zero Build provider boundary only.

## 1. Purpose and non-goals

Define provider lifecycle state without collapsing distinct facts into one status. The contract separates:

1. provider-reported availability;
2. feature subscription/registration;
3. transport connection; and
4. freshness of the latest received observation.

The four dimensions are independent state variables. A consumer may derive a fail-closed readiness predicate from their conjunction, but must not persist or expose that predicate as a replacement for the underlying facts.

This contract does not implement a live Overwolf connection, discover a local game client, call a provider endpoint, operate an account, invoke the Lovense bridge, or actuate a device. It does not establish publisher permission. Rights status remains UNKNOWN and review DEFERRED for this internal POC.

## 2. State vector and scope keys

A lifecycle record is scoped to the tuple:

`(provider_id, game_id, feature_id, provider_version, connection_generation)`

Provider availability is recorded at the narrowest documented health scope available (provider/game/feature). Subscription is per feature. Connection is per provider session. Observation freshness is per observation stream or feature.

### 2.1 Provider availability

| Normalized state | Meaning |
|---|---|
| `AVAILABLE` | Latest valid provider health report says the relevant feature is healthy/green and the report is within its configured health-report freshness limit. |
| `DEGRADED` | Latest valid report says partial/yellow availability. This is not equivalent to healthy. |
| `UNAVAILABLE` | Latest valid report says red/unavailable. |
| `UNSUPPORTED` | Latest valid report says the feature is unsupported. |
| `UNKNOWN` | No valid report, unrecognized code, invalid scope, missing timestamp, or health report too old to trust. |

Preserve the provider-native health code and raw documented meaning as provenance. The current Overwolf documentation records: 0 unsupported, 1 green, 2 yellow/partial, 3 red/unavailable. Do not infer a current health value from documentation examples. The provider status may lag actual runtime state.

Availability does not assert that the client is connected, a feature is subscribed, or observations are fresh.

### 2.2 Feature subscription

| State | Meaning |
|---|---|
| `SUBSCRIBED` | A positive acknowledgement confirms registration for this exact feature in the current connection generation. |
| `UNSUBSCRIBED` | Registration is explicitly absent or was explicitly rejected/removed for this feature. |
| `SUBSCRIBING` | Registration request is in progress; no positive acknowledgement yet. |
| `UNKNOWN` | No trustworthy current-generation registration result exists. |

A successful connection does not imply subscription. A prior generation's acknowledgement does not prove current-generation subscription. Do not infer registration from receiving unrelated features.

### 2.3 Transport connection

| State | Meaning |
|---|---|
| `CONNECTED` | Provider transport/session handshake is confirmed for the current generation. |
| `CONNECTING` | Connection establishment is in progress. |
| `DISCONNECTED` | The current connection is explicitly closed or lost. |
| `UNKNOWN` | No trustworthy connection observation exists. |

Connection status says nothing by itself about provider health, feature registration, observation freshness, publisher permission, user consent, or device availability.

### 2.4 Observation freshness

| State | Meaning |
|---|---|
| `FRESH` | The latest received observation is within the configured fresh-age threshold. |
| `STALE` | The observation is older than the fresh threshold but not older than the configured expiry threshold. |
| `EXPIRED` | The observation is older than the configured expiry threshold. |
| `UNKNOWN` | No observation exists, timestamp/clock validation failed, or age cannot be computed safely. |

Compute age from a monotonic receive-time captured at ingestion, not from an untrusted provider wall clock alone. Preserve provider event time and uncertainty separately for event ordering. Threshold values are configuration owned by a later reliability/acceptance task; this contract deliberately does not invent numeric TTLs.

No event is not evidence of provider failure: for a discrete-event stream with no prior observation, freshness is `UNKNOWN`. An old last observation can become `STALE` or `EXPIRED` without changing provider availability or connection state.

## 3. Orthogonality and derived readiness

The canonical state is a four-dimensional tuple:

`(provider_availability, feature_subscription, transport_connection, observation_freshness)`

Do not create a single mutable `HEALTHY`, `ONLINE`, `READY`, or `CONNECTED_AND_HEALTHY` enum that overwrites these dimensions. If a UI later needs a summary, it must be a derived, non-authoritative view with access to the four original values and their timestamps.

For an observation to be considered by a future downstream mapper, the conservative default predicate is:

- provider availability = `AVAILABLE`;
- feature subscription = `SUBSCRIBED` for the exact feature and current generation;
- transport connection = `CONNECTED` for the current generation;
- observation freshness = `FRESH`;
- game/profile/mode identity and event schema are valid; and
- separate policy, consent, explicit-target, authorization, and safety gates independently permit the downstream action.

Any `UNKNOWN`, `DEGRADED`, `UNAVAILABLE`, `UNSUPPORTED`, `UNSUBSCRIBED`, `CONNECTING`, `DISCONNECTED`, `STALE`, or `EXPIRED` value causes abstention under this default. No health dimension can override a failed authorization or policy gate. This predicate is a definition, not a claim that live output is currently permitted.

## 4. Transition rules

Transitions update only the dimension for which evidence was received, except for the explicit invalidation rules below.

| Trigger/evidence | Dimension update | Required non-update |
|---|---|---|
| Valid provider health report | Update availability and retain raw code, scope, source, and report time | Do not alter connection, subscription, or event freshness |
| Health report becomes too old | Availability becomes `UNKNOWN` | Do not infer disconnection or unsubscription |
| Connection attempt begins | Connection → `CONNECTING` | Do not claim subscription or freshness |
| Current-generation handshake succeeds | Connection → `CONNECTED`; increment/confirm generation | Subscription remains `UNKNOWN` until separately acknowledged |
| Connection is lost/closed | Connection → `DISCONNECTED`; invalidate current-generation subscription knowledge to `UNKNOWN` | Do not mark provider unavailable or erase prior observation timestamps |
| Feature registration begins | Exact feature subscription → `SUBSCRIBING` | Do not treat request submission as acknowledgement |
| Positive current-generation registration acknowledgement | Exact feature subscription → `SUBSCRIBED` | Do not change provider availability or freshness |
| Explicit registration rejection/removal | Exact feature subscription → `UNSUBSCRIBED` | Do not infer provider-wide unavailability |
| Valid observation received | Update observation receive-time and freshness → `FRESH` | Do not change health or subscription without separate evidence |
| Observation ages past configured thresholds | Freshness → `STALE`, then `EXPIRED` | Do not infer provider failure or disconnect |
| Timestamp missing/invalid or monotonic clock unavailable | Freshness → `UNKNOWN` | Do not substitute wall-clock guesses |

### 4.1 Reconnect invariant

A reconnect creates a new connection generation. On generation change:

1. set connection to `CONNECTING` until a current-generation handshake succeeds;
2. set feature subscription to `UNKNOWN` until each required feature is positively re-registered;
3. retain prior observations only as historical records; their freshness continues to age and is never reset by reconnect;
4. ignore callbacks tagged with an older connection generation;
5. re-observe provider health; do not carry an old health report forward after its trust/freshness limit; and
6. do not clear unrelated safety, authorization, uncertainty, or emergency-stop state.

A successful reconnect is not a successful resubscription, fresh observation, or authorization.

## 5. Provenance and record requirements

Each state update records, where available:

- provider ID, game ID, feature ID, provider version, contract/schema version;
- connection generation;
- dimension and old/new value;
- evidence source and exact source/API version;
- provider event/report timestamp and local monotonic receive timestamp;
- timestamp uncertainty and freshness/health age limit applied;
- result/acknowledgement class and error category;
- evidence reference and evidence status (`VERIFIED`, `INFERRED`, `NOT_RUN`, or `BLOCKED`).

Do not store raw proprietary provider payloads, credentials, player identifiers, roster data, or unrelated personal data in lifecycle telemetry. Retain compact state transitions and redacted diagnostic codes only. Retention duration and numeric freshness thresholds remain configuration decisions for their respective checklist items.

## 6. Failure and abstention behavior

- Missing, malformed, out-of-scope, or unrecognized health data → availability `UNKNOWN`.
- Health report beyond configured trust age → availability `UNKNOWN`.
- Missing current-generation registration acknowledgement → subscription `UNKNOWN`, not `SUBSCRIBED`.
- Connection loss → `DISCONNECTED`; current-generation subscription knowledge invalidated to `UNKNOWN`.
- Old-generation callback → discard from current state; retain only a redacted diagnostic if needed.
- Missing/invalid receive timestamp or clock failure → freshness `UNKNOWN`.
- Conflicting reports with no authoritative ordering → affected dimension `UNKNOWN`.
- Any non-ready dimension or separate policy/consent/authorization failure → abstain; no retry loop, bridge call, or device action is defined by this contract.

## 7. Deterministic acceptance cases

These are normative cases for a future offline implementation test. They are test specifications, not executed test results.

| ID | Input sequence | Expected four-dimensional result / behavior |
|---|---|---|
| PLC-01 | Health code 1, current connection handshake, feature ack, observation inside fresh threshold | `AVAILABLE / SUBSCRIBED / CONNECTED / FRESH`; readiness predicate true only if separate gates also pass |
| PLC-02 | Health code 2 with all other dimensions positive | `DEGRADED / SUBSCRIBED / CONNECTED / FRESH`; abstain |
| PLC-03 | Health code 3 while transport remains connected | `UNAVAILABLE / … / CONNECTED / …`; do not rewrite connection |
| PLC-04 | Health code 0 | `UNSUPPORTED`; do not infer disconnected |
| PLC-05 | Connection succeeds but no feature acknowledgement | `… / UNKNOWN / CONNECTED / …`; abstain |
| PLC-06 | Feature acknowledgement belongs to prior generation | Current-generation subscription remains `UNKNOWN`; ignore stale acknowledgement |
| PLC-07 | Connection lost after successful subscription | `DISCONNECTED`; subscription becomes `UNKNOWN`; provider availability remains evidence-derived |
| PLC-08 | Reconnect succeeds, no new subscription acknowledgement | `CONNECTED` with subscription `UNKNOWN`; no readiness |
| PLC-09 | Reconnect succeeds but last observation is beyond expiry | Freshness remains/recomputes to `EXPIRED`; reconnect does not refresh it |
| PLC-10 | No observation has ever arrived | Freshness `UNKNOWN`; absence alone does not imply provider unavailable |
| PLC-11 | Observation crosses fresh threshold then expiry threshold | Freshness transitions `FRESH → STALE → EXPIRED`; other dimensions unchanged |
| PLC-12 | Health report ages beyond health trust limit while connection stays open | Availability `UNKNOWN`; connection remains `CONNECTED` |
| PLC-13 | Unknown health code or malformed timestamp | Affected dimension `UNKNOWN`; abstain |
| PLC-14 | Old-generation event arrives after reconnect | Event discarded from current generation; no freshness reset |
| PLC-15 | All four dimensions positive but policy/consent/authorization gate denies | No downstream action; lifecycle state is not permission |

## 8. Versioning and compatibility

Contract identifier is `FTNZB-PROVIDER-LIFECYCLE`; this document starts at `1.0.0`. Additive optional metadata may use a minor version; changed state meanings, transition semantics, or readiness requirements require a major version and migration note. Unknown future enum values must be preserved as raw provenance and normalized to `UNKNOWN` for decisions. Consumers must fail closed rather than silently reinterpret an unknown value.

## 9. Explicit boundaries and unresolved work

- Official source semantics: external documentation describes per-game/per-feature health states and subscription/event lifecycles. It does not establish current Fortnite provider health or local retail-client mapping.
- Runtime implementation and offline transition tests: `NOT_RUN`; tracked by subsequent architecture/reliability/test checklist items.
- Health-report trust age, event freshness thresholds, retry/backoff, startup/shutdown orchestration, and UI representation: intentionally not numerically or behaviorally implemented here.
- Publisher rights/policy status: `UNKNOWN`; review `DEFERRED` per user instruction. This does not block this offline contract definition and does not authorize live use.
- Lovense bridge, command authorization, targeting, intensity, duration, cooldown, queue, duplicate suppression, and emergency-stop contracts are unchanged and remain external hard gates.

## 10. Source provenance

1. Overwolf, **Fortnite — Supported Game Events**: https://dev.overwolf.com/ow-electron/live-game-data-gep/supported-games/fortnite/ — source register retrieval date 2026-12-10; dynamic documentation; game ID 21216; mode fields and feature availability caveats.
2. Overwolf, **Real-time Game Events (GEP)**: https://dev.overwolf.com/ow-native/live-game-data-gep/live-game-data-gep-intro/ — source register retrieval date 2026-12-10; event versus persistent game-info lifecycle and registration behavior.
3. Overwolf, **Verifying Game Events Statuses**: https://dev.overwolf.com/ow-native/live-game-data-gep/verifying-events-for-your-app/ — source register retrieval date 2026-12-10; provider/per-feature health codes and delayed status caveat.
4. Module source register: `modules/fortnite-zero-build/sources/SOURCE_REGISTER.md`, blob `5eac0f9fec8b4516af55365ac6899b0ddd445c65`; retrieved from `community-development` for this task.

No claim is made that these dynamic documents were re-retrieved from their websites during this turn. Their prior source-register provenance is retained.
