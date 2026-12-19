# Fortnite Zero Build — Raw Observation Provenance Schema

**Contract ID:** FTNZB-RAW-OBSERVATION-PROVENANCE  
**Version:** 1.0.0  
**Status:** DEFINED_FOR_OFFLINE_ARCHITECTURE; RUNTIME_IMPLEMENTATION_NOT_RUN  
**Checklist:** FTNZB-ARCH-002  
**Evidence class:** DEFINITION + DERIVATION  
**Scope:** metadata-only provenance for a single provider observation in the isolated Fortnite Zero Build module.

## 1. Decision and invariants

Use a nested `provenance` object on each observation record. Keep four concerns separate:

1. `provenance`: immutable source and ingestion facts about this observation.
2. `event`: optional, separately versioned normalized meaning; never source provenance.
3. `lifecycle_ref`: reference to authoritative provider lifecycle state/generation; this schema does not duplicate lifecycle state.
4. `handling`: retention and policy disposition; independent decisions, not source facts.

The provenance object is immutable after observation creation. A correction is a new record with a new `observation_id` and a `supersedes_observation_id` link. The original remains intact. A correction does not silently rewrite the event, lifecycle state, or policy decision.

Unknown values are explicit. Unknown or unsupported schema/version metadata is preserved but cannot be treated as valid/eligible for downstream interpretation. No fallback silently upgrades unknown to known.

## 2. Record shape

Illustrative logical envelope (synthetic values only):

```json
{
  "observation_id": "obs_01JQ7K2M9N4R8T6V3W5X0Y2ZAB",
  "provenance": {
    "schema_id": "ftnzb.raw-observation-provenance",
    "schema_version": "1.0.0",
    "provider": {
      "provider_id": "overwolf-gep",
      "game_id": "21216",
      "feature_id": "game_info",
      "provider_version": "UNKNOWN",
      "provider_schema_version": "UNKNOWN"
    },
    "adapter": {
      "adapter_id": "ftnz-observation-adapter",
      "adapter_version": "0.1.0",
      "adapter_schema_version": "1.0.0"
    },
    "connection": { "generation": 7 },
    "source_time": {
      "status": "UNKNOWN",
      "value": null,
      "uncertainty_ms": null
    },
    "received_time": {
      "clock_id": "process-session-opaque-01",
      "monotonic_ns": 918273645001,
      "wall_time_utc": "2026-12-14T12:00:00Z"
    },
    "evidence": { "status": "NOT_RUN", "reference": null },
    "lineage": {
      "supersedes_observation_id": null,
      "correction_reason_code": null
    }
  },
  "lifecycle_ref": {
    "contract_id": "FTNZB-PROVIDER-LIFECYCLE",
    "contract_version": "1.0.0",
    "connection_generation": 7
  },
  "event": null,
  "handling": {
    "retention_class": "SESSION_ONLY",
    "retention_policy_ref": "FTNZB-RETENTION-POLICY-UNKNOWN",
    "policy_disposition": "UNKNOWN"
  }
}
```

This example is schema illustration only; it is not a provider capture, test result, or evidence of a live connection. Do not persist raw provider payloads alongside this record.

## 3. Field definitions and constraints

### 3.1 Observation identity
- `observation_id`: required opaque stable identifier. It must not encode a player, account, session, or other personal identifier.
- `provenance.schema_id` and `schema_version`: required exact schema identity and semantic version.
- Corrections use a new `observation_id`; `lineage.supersedes_observation_id` points to the prior record. A first observation has null lineage fields.

### 3.2 Provider and adapter identity
- `provider_id`, `game_id`, and `feature_id`: required source-scope identifiers.
- `provider_version` and `provider_schema_version`: distinct source-side version facts. If not established, use literal `UNKNOWN`; never infer them from the adapter.
- `adapter_id`, `adapter_version`, and `adapter_schema_version`: required implementation identity, separate from provider versions.
- Unknown provider version preserves the observation but prevents version-specific interpretation that depends on the missing value.

### 3.3 Connection generation
- `connection.generation`: required non-negative integer copied from the current lifecycle generation at ingestion.
- `lifecycle_ref.connection_generation` must equal `provenance.connection.generation`.
- A mismatch, absent generation, or callback from an older generation is ineligible for normalized interpretation. Preserve it only as rejected/diagnostic evidence.

### 3.4 Time domains
- `source_time.status`: `KNOWN` or `UNKNOWN`.
- When `KNOWN`, `value` is an RFC 3339 UTC timestamp and `uncertainty_ms` is finite and non-negative. When `UNKNOWN`, both are null.
- `received_time.clock_id` identifies the monotonic clock domain/session; it is opaque and non-personal.
- `received_time.monotonic_ns` is a non-negative integer captured at ingestion. It is comparable only within the same clock domain. Never compare across `clock_id` values or process restarts.
- `received_time.wall_time_utc` is optional diagnostic context, not a substitute for monotonic ordering or source event time.
- Never synthesize source time from receive time or infer zero uncertainty from a missing value.

### 3.5 Evidence and lineage
- `evidence.status` is one of `VERIFIED`, `INFERRED`, `NOT_RUN`, `BLOCKED`, or `UNKNOWN`.
- `evidence.reference` is a non-sensitive stable artifact/reference identifier or null. It must not contain credentials, raw payloads, player identifiers, or private account data.
- Missing evidence is represented as `status: UNKNOWN` and `reference: null`; it is never silently upgraded.
- `correction_reason_code` is a controlled non-free-text code. Free-text narratives, if ever needed, belong in a separately access-controlled audit record.

### 3.6 Handling, lifecycle, and event boundaries
- `lifecycle_ref` identifies the lifecycle contract/version and generation only. Current health, subscription, connection, and freshness remain owned by the lifecycle contract.
- `event` is null until a separate normalized-event contract accepts and interprets the observation. This schema does not define event semantics.
- `handling.retention_class`, `retention_policy_ref`, and `policy_disposition` are required. Policy disposition is one of `ALLOWED`, `DENIED`, `REVIEW_REQUIRED`, or `UNKNOWN`. Unknown policy means no downstream use.
- Default retention class is `SESSION_ONLY` until an approved retention policy says otherwise. A provenance record is not permission to retain raw content.
- Raw provider payload, credentials/tokens, player identifiers, roster data, unrelated personal data, and unredacted free-text provider messages are prohibited in every field.

## 4. Normative acceptance rules

A record is structurally acceptable only when required metadata exists and constraints hold. Structural acceptance does not imply interpretability or eligibility.

1. Provenance and normalized event are distinct nested objects.
2. Provider/source versions and adapter/schema versions are separate.
3. Source time and monotonic receive time are separate domains; uncertainty is explicit.
4. Connection generation is required and matches the lifecycle reference.
5. Evidence status and reference are explicit; unknown is first-class.
6. Raw payload, credentials, player identifiers, roster data, and unrelated personal data are excluded.
7. Unknown future enum values or unsupported schema versions are preserved as opaque metadata but fail closed for interpretation.
8. Retention and policy disposition are explicit and independent of provenance and lifecycle.
9. Corrections append a linked record; prior records are immutable.
10. Monotonic time is compared only within the same clock ID.

## 5. Deterministic acceptance and falsifier cases

| ID | Input/condition | Expected result | Falsifies the design if |
|---|---|---|---|
| P01 | Complete metadata-only record with matching generation | Structurally accepted; interpretation still requires lifecycle/policy gates | Missing required field is accepted |
| P02 | Provider version UNKNOWN; adapter version known | Preserve; provider-version-dependent interpretation unsupported | Adapter version is copied into provider version |
| P03 | Source time UNKNOWN; monotonic receive time present | Preserve; source ordering unknown; receive order only within clock ID | Receive time substitutes for source time |
| P04 | Known source time with uncertainty 250 ms | Preserve time and uncertainty separately | Uncertainty is discarded or assumed zero |
| P05 | Lifecycle generation differs from provenance generation | Reject current interpretation; retain diagnostic provenance | Mismatched record is treated as current |
| P06 | Same monotonic value but different clock IDs | Treat as incomparable | Cross-clock ordering is asserted |
| P07 | Evidence UNKNOWN and reference null | Preserve explicit unknown; downstream eligibility fails closed | Missing evidence defaults to VERIFIED |
| P08 | Unknown future policy enum | Preserve token; resolve decision to UNKNOWN; fail closed | Unknown policy is treated as ALLOWED |
| P09 | Unsupported provenance schema major version | Preserve opaque metadata; do not parse as v1.0 semantics | Unsupported version is silently coerced |
| P10 | Raw payload, token, player ID, or roster field present | Reject/redact before persistence; retain only non-sensitive rejection code | Sensitive content is stored |
| P11 | Correction references existing observation | Append new ID with supersedes link; original unchanged | Original record is mutated in place |
| P12 | SESSION_ONLY retention and UNKNOWN policy | No persistence beyond approved session boundary; no downstream use | Unknown policy/retention is treated as approval |
| P13 | Event object absent/null | Provenance remains valid without normalized meaning | Provenance requires invented event semantics |
| P14 | Duplicate observation ID | Reject collision; do not overwrite prior record | Existing record is replaced |
| P15 | Negative/non-integer monotonic time or generation | Reject structural record; preserve safe rejection code only | Invalid numeric value is accepted |

These are design acceptance cases; they have not been executed against an implementation. Test status is NOT_RUN.

## 6. Compatibility and migration boundary

- This is a new versioned artifact; lifecycle contract v1.0.0 and protected module governance prose remain unchanged.
- Existing lifecycle fields remain authoritative for lifecycle state. This schema captures immutable per-observation provenance only.
- The later normalized event envelope (FTNZB-ARCH-003) may reference `observation_id` and consume `provenance`; it must not duplicate or reinterpret source facts.
- Future field changes require a successor schema version and explicit migration rules. Existing v1.0 records are never reinterpreted in place.
- No runtime code, provider access, game/account access, bridge call, device operation, or live validation is included.

## 7. Evidence and unresolved work

- Definition: nested metadata-only provenance envelope; immutable correction lineage; explicit time-domain and version separation.
- Derivation: separation reduces semantic coupling and avoids a sidecar lookup per observation; no runtime performance benefit is measured.
- External dependency: provider version/time fields may be unavailable; represent as UNKNOWN.
- NOT_RUN: schema validator, deterministic fixture execution, runtime storage/retention behavior, provider adapter integration, and live verification.
- BLOCKED/DEFERRED: policy clearance and rights review remain UNKNOWN/DEFERRED under existing user instruction.
