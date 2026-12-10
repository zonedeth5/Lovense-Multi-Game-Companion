# Overwatch 2 Event Envelope — Draft v0.1

**Status:** Design draft; not yet a shared/core contract and not implemented.

## Required envelope
| Field | Type | Meaning |
|---|---|---|
| schema_version | string | Version of normalized event schema |
| event_id | string | Stable module-generated identifier; deterministic only if source identity permits |
| event_type | string | Namespaced semantic event type |
| source_adapter | string | Provider adapter identifier |
| source_class | enum | DIRECT_DOCUMENTED, USER_DIRECTED, OFFLINE_ARTIFACT_ANALYSIS, LOCAL_SIMULATION, etc. |
| game_id | string | Canonical game profile identifier: overwatch_2 |
| game_mode | string/null | Known mode or unknown |
| observed_at | timestamp | Local receipt time, not asserted game event time |
| event_time_estimate | timestamp/null | Source-provided event time only when documented |
| sequence | integer/null | Source sequence if supplied; never synthesized as provider truth |
| confidence | number/null | Omit/null unless meaning and calibration are established |
| evidence_reference | string | Local provenance pointer, not raw payload in logs |
| source_health | enum | HEALTHY, DEGRADED, UNAVAILABLE, UNKNOWN |
| tos_risk_class | enum | R0–R4 with per-feature evidence |
| live_use_disposition | enum | OFFLINE_ONLY, REVIEW_REQUIRED, LIVE_DISABLED, etc. |
| payload | typed object | Minimal event-specific fields |

## Raw observation separation
Raw observations are immutable source records with source identity, receipt timestamp, schema/provider version, and controlled evidence location. Normalized events are derived records with explicit mapping version. Application interpretations are separate and must cite the normalized event IDs and transformation version.

Do not store raw GEP payloads in diagnostic logs. Do not expose BattleTags or roster identifiers unless strictly necessary and specifically approved.

## Candidate event types
- session.state_changed
- match.started / match.ended
- round.outcome
- match.context_updated
- combat.kill / combat.assist / combat.death

Candidate names do not assert availability or permission. Unknown provider events remain unnormalized until reviewed.

## Reliability semantics
- Duplicate information snapshots must be idempotent.
- Event ordering is partial unless source sequence/time semantics establish otherwise.
- Unknown event time remains unknown.
- Missing features produce explicit unavailable status.
- No normalized event may trigger a bridge action without independent user mapping, source-policy gate, and core authorization.

## Compatibility
This draft must be compared with the shared bridge/event contract before promotion. Fortnite Zero Build should reuse common envelope/lifecycle fields only where semantic equivalence is demonstrated; mode-specific mapping remains separate.
