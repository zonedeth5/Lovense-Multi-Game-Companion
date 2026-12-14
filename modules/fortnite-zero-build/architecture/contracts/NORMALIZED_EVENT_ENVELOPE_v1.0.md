# Fortnite Zero Build — Normalized Event Envelope

**Contract ID:** FTNZB-NORMALIZED-EVENT-ENVELOPE  
**Version:** 1.0.0  
**Status:** DEFINED_FOR_OFFLINE_ARCHITECTURE; RUNTIME_IMPLEMENTATION_NOT_RUN  
**Checklist:** FTNZB-ARCH-003  
**Evidence class:** DEFINITION + DERIVATION; EXTERNAL research informs versioning rationale  
**Scope:** normalized event interchange records for Fortnite Battle Royale Zero Build only.

## 1. Purpose and boundaries

This contract defines the stable outer record for a normalized domain event. It does not define the complete Zero Build event taxonomy, provider runtime, persistence engine, event ordering/deduplication, buffering, bridge command model, or live-use permission. Those concerns remain separate checklist items.

Four authorities must never be collapsed:

1. **Observation provenance** — immutable facts about the source observation, represented by `RAW_OBSERVATION_PROVENANCE_SCHEMA_v1.0.md`. Corrections are new linked records; provenance is not rewritten.
2. **Normalized event meaning** — the typed, allow-listed domain interpretation described by this contract.
3. **Provider lifecycle** — authoritative provider availability, feature subscription, transport connection, and observation freshness, represented by `PROVIDER_LIFECYCLE_CONTRACT.md`. An event may reference a lifecycle snapshot/generation; it must not duplicate or mutate lifecycle state.
4. **Policy, consent, authorization, and safety** — independent decision authorities. A valid event is not permission to use it, reveal it, route it, or actuate a device.

The event envelope is not itself an event store. No durable event-sourcing, replay, or retention implementation is implied.

## 2. Design invariants

- Every normalized event has a stable unique `event_id`, explicit `event_type`, and explicit `schema_version`.
- `game_profile` is exactly `fortnite_zero_build`. Standard Battle Royale and other Fortnite modes are out of scope.
- A normalized event is emitted only when Zero Build identity is positively established from the applicable source evidence. Ambiguous or unknown mode remains an unclassified observation and produces no routable normalized event.
- Every event links to exactly one immutable `observation_ref`. The referenced provenance record supplies source facts, raw/receive timestamps, uncertainty, and evidence lineage.
- Provider-backed events also carry a `lifecycle_ref` scoped to the same provider, feature, and connection generation. The reference is not a copied lifecycle state. Non-provider sources use `null`; this does not imply a provider connection.
- Event time is an estimate with explicit basis and uncertainty. It never overwrites source event time or monotonic receive time in provenance.
- Confidence may be unknown. Unknown is not zero, false, or a negative event.
- Payload contains only normalized, allow-listed domain fields. It never embeds raw provider payloads, credentials, player identifiers, rosters, message-feed text, or unrelated personal data.
- Policy disposition, consent, authorization, explicit target, command safety, and bridge acceptance are external gates. The envelope may reference their records but cannot grant or infer them.
- Events and source observations are immutable after creation. A correction is a new event with a new ID and a link to the event it corrects; it does not mutate the earlier record.
- Unknown or unsupported semantics fail closed: preserve the record/reference for diagnosis where safe, but abstain from downstream interpretation or routing.

## 3. Canonical envelope

The following is the logical v1.0.0 shape. It is a contract illustration, not an executable JSON Schema or runtime implementation.

```json
{
  "schema_version": "1.0.0",
  "event_id": "evt_<unique-id>",
  "event_type": "fortnite_zero_build.<domain>.<event>",
  "game_profile": "fortnite_zero_build",
  "mode": {
    "status": "CONFIRMED",
    "value": "ZERO_BUILD",
    "evidence_ref": "obs_<observation-id>"
  },
  "source": {
    "kind": "PROVIDER",
    "source_id": "overwolf-gep-fortnite",
    "adapter_version": "UNKNOWN",
    "provider_version": "UNKNOWN",
    "feature_id": "UNKNOWN"
  },
  "observation_ref": "obs_<observation-id>",
  "lifecycle_ref": {
    "lifecycle_record_id": "life_<record-id>",
    "connection_generation": 4
  },
  "event_time": {
    "status": "ESTIMATED",
    "estimated_at": "2026-12-14T15:30:00Z",
    "uncertainty_ms": 250,
    "basis": "SOURCE_TIMESTAMP"
  },
  "confidence": {
    "status": "KNOWN",
    "value": 0.97,
    "method_ref": "mapper:<version>"
  },
  "payload_schema_ref": "ftnz://events/<event-type>/1.0.0",
  "payload": {},
  "evidence": {
    "status": "VERIFIED",
    "ref": "obs_<observation-id>"
  },
  "policy": {
    "disposition": "UNKNOWN",
    "assessment_ref": null
  },
  "consent_ref": null,
  "authorization_ref": null,
  "correction_of": null,
  "extensions": {}
}
```

The identifiers above are illustrative placeholders, not observed records. The example does not establish current provider health, runtime versions, event availability, or live permission.

## 4. Field contract

| Field | Requirement | Meaning and constraints |
|---|---|---|
| `schema_version` | Required | Semantic version of this envelope contract; v1.0.0 for this definition. |
| `event_id` | Required | Unique immutable ID for this normalized event. Generation strategy and deduplication semantics are deferred to FTNZB-ARCH-005. |
| `event_type` | Required | Stable namespaced type, syntax `fortnite_zero_build.<domain>.<event>`. Exact taxonomy is FTNZB-ARCH-004; this contract does not predeclare event names. |
| `game_profile` | Required | Literal `fortnite_zero_build`; reject other profiles. |
| `mode` | Required | Must be `CONFIRMED / ZERO_BUILD` with evidence reference for routable events. Unknown/ambiguous mode remains observation-only and abstains. |
| `source.kind` | Required | One of `PROVIDER`, `MANUAL_USER_INPUT`, `OFFLINE_MEDIA`, `SYNTHETIC_FIXTURE`. |
| `source.source_id` | Required | Stable identifier for the source definition, not a player/account identifier. |
| `source.adapter_version` | Required | Exact adapter build/version or `UNKNOWN`; never substitute provider version. |
| `source.provider_version` | Required for provider source | Provider runtime/version or `UNKNOWN`; non-provider sources use `NOT_APPLICABLE`. |
| `source.feature_id` | Required for provider source | Exact feature identifier or `UNKNOWN`; non-provider sources use `NOT_APPLICABLE`. |
| `observation_ref` | Required | Stable reference to the immutable provenance record for this event's source observation. |
| `lifecycle_ref` | Conditional | Required for provider-backed events and must identify the same current connection generation/feature scope. `null` for manual/offline/synthetic sources. Does not copy lifecycle state. |
| `event_time.status` | Required | `ESTIMATED` or `UNKNOWN`. |
| `event_time.estimated_at` | Conditional | UTC timestamp when status is `ESTIMATED`; otherwise `null`. |
| `event_time.uncertainty_ms` | Conditional | Non-negative uncertainty bound when estimated; otherwise `null`. Unknown uncertainty must remain unknown, not zero. |
| `event_time.basis` | Required | `SOURCE_TIMESTAMP`, `OBSERVATION_DERIVATION`, `MANUAL_ENTRY`, or `UNKNOWN`. Exact source/receive clocks remain in provenance. |
| `confidence.status` | Required | `KNOWN` or `UNKNOWN`. |
| `confidence.value` | Conditional | Finite number in [0,1] only when status is `KNOWN`; otherwise `null`. It is not policy permission or probability of downstream safety. |
| `confidence.method_ref` | Required when known | Versioned mapper/calibration method reference; `null` when unknown. |
| `payload_schema_ref` | Required | Stable schema identifier for the event-specific normalized payload. |
| `payload` | Required | Object containing only event-type allow-listed normalized fields; no raw source payload. |
| `evidence.status` | Required | `VERIFIED`, `USER_REPORTED`, `INFERRED`, `NOT_RUN`, or `BLOCKED`; source class is not upgraded by normalization. |
| `evidence.ref` | Required | Stable reference to observation/provenance and any supporting evidence record. Missing reference means no routable event. |
| `policy.disposition` | Required | Current separately assessed disposition, default `UNKNOWN`; it is not authorization. |
| `policy.assessment_ref` | Required, nullable | Reference to the independently maintained source/output policy assessment; `null` means no assessment reference. |
| `consent_ref` | Required, nullable | External user-consent record reference; no embedded self-grant. |
| `authorization_ref` | Required, nullable | External authorization record reference; command-specific authorization remains separate. |
| `correction_of` | Required, nullable | Prior event ID corrected by this new event. Original event remains unchanged. Reason codes and correction policy require a later contract if needed. |
| `extensions` | Required | Namespaced, non-authoritative extension object. Unknown extensions may be preserved opaquely but must not affect event routing or permission. |

### 4.1 Source-kind and lifecycle rules

- `PROVIDER`: provider version, feature ID, observation provenance, and matching lifecycle generation must be known enough to validate the source contract. Missing/unknown current-generation lifecycle evidence means abstain.
- `MANUAL_USER_INPUT`: source identity and provenance are still required. Manual input does not bypass consent, authorization, policy, or safety gates.
- `OFFLINE_MEDIA`: source must have an explicit authorized capture/reference and provenance record. No assumption of publisher permission or live compatibility is made.
- `SYNTHETIC_FIXTURE`: label remains synthetic through all derived records; it cannot become empirical through normalization.
- Provider lifecycle fields are never synthesized from event presence. An event arrival does not itself prove current health, subscription, or permission.

## 5. Versioning and compatibility

Use semantic versioning for the envelope contract:

- **MAJOR:** breaking field meaning, required-field, enum, identity, or compatibility change. A new major version is a separate accepted contract; consumers that do not support it must preserve opaque evidence where safe and abstain.
- **MINOR:** backward-compatible optional metadata or namespaced extension additions that do not change existing field meaning or downstream safety semantics. Consumers may ignore unknown optional extensions but must not infer their meaning.
- **PATCH:** clarification/documentation correction with no wire-shape or semantic change.

Additional rules:

1. Every event carries its own `schema_version`; consumers do not infer a version from deployment date or adapter build.
2. A new incompatible event meaning receives a new major schema version and/or a separately versioned event type; never silently reinterpret an existing event type.
3. Historical event/provenance records are not rewritten in place. A corrected interpretation is a new linked record. Any future upcaster or migration is a separate, explicitly versioned transformation that preserves the source record and records its own lineage.
4. Unknown major versions, unknown event types, unknown payload schemas, and invalid required fields are opaque/abstain outcomes. Do not default unknown values to a known event or silently coerce them.
5. Unknown root-level fields in v1.0.0 are validation failures unless they are inside the namespaced `extensions` object. Unknown extensions are preserved opaquely and ignored semantically.
6. Consumers must validate both envelope schema and event-specific payload schema before exposing the event to downstream mapping.
7. Compatibility does not imply semantic equivalence between Fortnite modes, provider versions, or source classes.

## 6. Normalization and non-goals

The mapper converts an observation into a normalized event only after source identity, mode, payload allow-list, evidence linkage, and applicable lifecycle checks pass. It must not invent a missing event, treat missing delivery as a negative event, or infer hidden opponent/tactical state.

This contract deliberately does not define:

- the Zero Build event taxonomy and event-specific payloads (FTNZB-ARCH-004);
- event ordering, sequence numbers, duplicate suppression, stale-event policy, buffering, replay, and concurrency (FTNZB-ARCH-005);
- shared bridge adapter compatibility or command-intent translation (FTNZB-ARCH-006);
- numeric freshness thresholds, retry/backoff, or provider runtime behavior;
- UI, persistent storage, retention enforcement, or deletion behavior;
- publisher policy clearance, consent, authorization, explicit target, intensity/duration/cooldown, or device safety;
- any live-game/account/network/provider/bridge/device operation.

## 7. Deterministic acceptance and falsifier cases

These are contract-level acceptance specifications, not executed tests.

| ID | Input/condition | Required result |
|---|---|---|
| NEE-01 | Valid v1.0.0 envelope; confirmed Zero Build mode; valid provenance and required references | Accept as normalized event, subject to independent gates. |
| NEE-02 | `game_profile` is another game or Fortnite mode | Reject for this module; no cross-mode interpretation. |
| NEE-03 | Mode is missing, ambiguous, or UNKNOWN | Keep source observation as unclassified; do not emit a routable normalized event. |
| NEE-04 | Provider event lacks matching lifecycle reference/current generation | Abstain; do not infer lifecycle state from event arrival. |
| NEE-05 | Manual/offline/synthetic source has `lifecycle_ref=null` and valid provenance | Accept source-kind shape; retain its evidence class and independent gates. |
| NEE-06 | Source adapter version differs from provider runtime version | Preserve both independently; never collapse or substitute. |
| NEE-07 | Source event time, monotonic receive time, or uncertainty is unknown | Preserve in provenance; event-time status is UNKNOWN where no defensible estimate exists. |
| NEE-08 | Confidence is UNKNOWN | Accept only as explicitly unknown if event semantics remain sufficiently typed; no zero/false substitution. |
| NEE-09 | Confidence is NaN, infinite, or outside [0,1] | Reject as malformed. |
| NEE-10 | Unknown major schema version | Preserve opaque reference/record where safe; no semantic interpretation or routing. |
| NEE-11 | Unknown event type or payload schema | Preserve opaque; abstain; do not map to a nearest known event. |
| NEE-12 | Unknown root-level field in v1.0.0 | Reject/quarantine; no silent drop. Namespaced extensions may be preserved but not interpreted. |
| NEE-13 | Payload includes raw provider payload, player ID, roster, credential, message-feed text, or unrelated personal data | Reject and record privacy violation without copying sensitive content into logs. |
| NEE-14 | Evidence reference missing or status is BLOCKED/NOT_RUN for a required source assertion | No routable event; preserve explicit evidence status. |
| NEE-15 | Policy disposition UNKNOWN/DEFERRED or authorization/consent absent/denied | Event may remain a non-actionable normalized record only where its source use is otherwise permitted; downstream use is blocked. |
| NEE-16 | A correction is required | Create a new event ID linked by `correction_of`; prior event remains unchanged. |
| NEE-17 | Same source observation is mapped twice | Do not define deduplication here; FTNZB-ARCH-005 must specify idempotency/dedup behavior before implementation. |
| NEE-18 | Payload semantics change incompatibly | Require major version/new event type and explicit compatibility handling; no silent reinterpretation. |
| NEE-19 | Synthetic fixture produces an event | Evidence remains SIMULATION/SYNTHETIC; never relabel as empirical. |
| NEE-20 | Provider health is DEGRADED/UNKNOWN or observation stale/expired | Provider lifecycle contract governs; default fail-closed abstention applies regardless of envelope validity. |

Acceptance requires a future offline validator/fixture suite to execute these cases or a justified subset with explicit deferred children. This document alone is not synthetic verification.

## 8. Research-derived adaptation and limits

FTNZB-LIT-001 records the complete full-text intake for Overeem et al. (2021). The study supports the general relevance of explicit event schemas and versioned evolution while reporting liabilities such as application-logic complexity and transformation costs. Its qualitative sample concerns event-sourced business systems, not real-time game-provider envelopes. Therefore the project adaptation is limited to explicit schema/type versioning, immutable historical records, and opaque abstention for unsupported versions/types. Event sourcing, replay, upcasting, or persistent storage are not adopted by this contract.

## 9. Provenance and related contracts

- Raw observation provenance: `RAW_OBSERVATION_PROVENANCE_SCHEMA_v1.0.md`, v1.0.0.
- Provider lifecycle: `PROVIDER_LIFECYCLE_CONTRACT.md`, v1.0.0.
- Technical privacy/versioning/retention assessment: `sources/FTNZB-SRC-003-TECHNICAL-PRIVACY-VERSIONING-RETENTION-2026-12-13.md`.
- Full-text research intake: `sources/FTNZB-LIT-001-EVENT-SCHEMA-EVOLUTION-2026-12-14.md`.
- Shared bridge and command-safety contracts remain authoritative for all downstream command admission and device behavior.

## 10. Explicit evidence and implementation status

- Contract definition: DEFINED_FOR_OFFLINE_ARCHITECTURE.
- External research: full-text EXTERNAL intake complete; its domain limits are retained.
- Project-specific adaptation: DERIVATION / PROPOSED; no empirical transfer claim.
- Schema validator and NEE-01..20 execution: NOT_RUN.
- Runtime mapper, provider integration, persistence, retention enforcement, and deletion tests: NOT_RUN.
- Current provider version, feature health, local client mapping, and live event delivery: UNKNOWN / NOT_VERIFIED.
- Rights/policy clearance and live-use permission: UNKNOWN / DEFERRED per user instruction.
- Bridge, account, game, network, and device operation: NOT_RUN; no device actuation.

