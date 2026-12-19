# Overwatch 2 Module Architecture

## Design boundary
`Provider adapter → raw observation record → normalizer → versioned domain event → user mapping/policy gate → shared bridge adapter`.

No game module communicates directly with Lovense devices or owns device transport.

## Components
1. **Provider lifecycle controller:** source discovery, capability/status check, subscription, event/info listeners, health, error, game exit, retry, shutdown.
2. **Overwolf GEP adapter (candidate):** isolates provider-specific API and payload shape. Not enabled until exact Overwatch 2 identity, current feature availability, and policy disposition are confirmed.
3. **Raw observation store:** bounded, local, consent-scoped; stores only minimum required data. Raw payload logging is prohibited by the current Overwolf GEP warning; use redacted synthetic records for diagnostics.
4. **Normalizer:** maps known source fields to canonical event types; preserves unknown fields only in controlled offline fixtures; no guessed semantics.
5. **Domain event registry:** versioned envelope, event IDs, source attribution, observed/event-time uncertainty, confidence/unknown, policy disposition.
6. **User mapping and authorization:** user-controlled mapping configuration; no auto-activation; explicit target and command authorization remain core-owned.
7. **Shared bridge adapter:** sole route to Lovense app bridge; module cannot bypass core validation.

## Candidate lifecycle
UNINITIALIZED → DISCOVERING → SOURCE_UNAVAILABLE / CAPABILITIES_UNKNOWN / READY → SUBSCRIBING → ACTIVE → DEGRADED → STOPPING → STOPPED. Error and reconnect transitions must be explicit. A provider can be READY while one or more features are unavailable; represent per-feature health rather than a single boolean.

## Event envelope draft (not yet a committed shared contract)
- schema_version
- event_id
- event_type
- source_adapter
- source_class
- game_id
- game_mode
- observed_at
- event_time_estimate (nullable/unknown)
- confidence (nullable; not assumed calibrated)
- evidence_reference
- source_status
- tos_risk_class
- live_use_disposition
- payload (typed, minimal, event-specific)

## Semantic separation
- Raw observation: what the provider emitted, as captured under approved conditions.
- Normalized event: typed representation of explicitly understood fields.
- Application interpretation: a derived product concept or mapping. Must carry derivation provenance and cannot be confused with source fact.

## Reliability invariants
- Events may be lost if listeners are attached late; subscription timing must be visible.
- Duplicate initial info snapshots are possible; handlers must be idempotent.
- Feature availability is dynamic; never retry a permanently unsupported feature indefinitely.
- Unknown or stale source state fails closed for event-to-device mappings.
- Ordering/deduplication must use source sequence if supplied; do not invent a total order from timestamps alone.
- No raw GEP payloads or BattleTags in logs.
