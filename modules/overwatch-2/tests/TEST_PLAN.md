# Overwatch 2 Offline Test Plan

**Status:** Plan only; no tests executed in this bootstrap.

## Environment
Use isolated deterministic fixtures and mocks. No game launch, live account, live provider connection, device command, or physical actuation. Keep raw results under `tests/results/`.

## Test layers
1. Schema/unit: valid, missing, unknown, malformed, oversized, null, and version-mismatched fields.
2. Normalization: known field mapping; unknown preservation policy; no semantic inference.
3. Lifecycle: provider absent, unsupported game, delayed registration, partial feature support, subscription failure, game exit, reconnect, shutdown.
4. Reliability: duplicate snapshots, duplicate events, out-of-order events, missing events, stale timestamps, clock skew, bounded queue overflow.
5. Health: feature unavailable/revoked, event-status transitions, degraded mode, user-visible warning.
6. Privacy: no raw payload/BattleTag in logs, redaction, retention bounds, local-only behavior.
7. Safety: no command on unknown/stale source state; bridge rejects missing target, expired/replayed authorization, and unauthorized event mapping.
8. Compatibility: schema versions, provider versions, shared event envelope compatibility.
9. Performance plan: p50/p95 event processing delay, CPU, memory, buffer occupancy; define baselines before measurement.

## Synthetic fixture families
- Match state transitions.
- Game/match metadata.
- Kill/assist/death payload variants.
- Roster changes with synthetic identifiers.
- Missing/unknown fields and provider errors.
- Feature status up/down transitions.
- Duplicate, out-of-order, stale, and late-arriving events.
- Privacy redaction adversarial strings.

## Acceptance gates
- No unapproved data source or policy disposition enters live mode.
- Unknown/unsupported/stale data cannot trigger a bridge intent.
- Deterministic tests retain exact commands, environment, raw outputs, and test counts.
- No raw GEP data or user identifiers in diagnostic output.
- Shared bridge contract tests pass before module integration.
- Live verification remains a separate jointly approved gate.
