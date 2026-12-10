# Overwatch 2 Module Threat Model

## Assets
- User consent and control state.
- Lovense bridge authorization and target state.
- Game event data, BattleTag/roster identifiers, match metadata.
- Local configuration, source status, diagnostic records.
- Integrity of normalized events and event-to-command mappings.

## Threats and controls
- **Unauthorized device command:** module cannot own transport; shared core requires explicit target and exact-action grant; fail closed.
- **Stale/duplicate/out-of-order event:** timestamp uncertainty, source sequence if available, idempotent dedupe, bounded buffer, stale rejection.
- **False or inferred event:** preserve source/raw separation; unknown fields remain unknown; no invented confidence.
- **Privacy leakage:** no raw GEP payload/BattleTag logging; minimize roster fields; local-only bounded storage and retention.
- **Provider outage or revoked feature:** per-feature health state; disable affected mappings; no silent fallback.
- **Policy violation/competitive advantage:** no tactical intelligence; live use disabled pending source/output review.
- **Malicious or malformed payload:** strict schema validation, size bounds, no dynamic command execution.
- **Configuration drift:** versioned schema, compatibility checks, explicit migration and rollback.

## Out of scope
No live-game process instrumentation, injection, protected file modification, network interception, anti-cheat interaction, account automation, or concealment.
