# Overwatch 2 Module Compatibility

## Current support statement
No runtime compatibility is currently verified. The official Overwolf page inspected is labelled "Overwatch" and lists GEP feature groups, but this module has not yet confirmed the exact game ID, Overwatch 2 client mapping, provider version, or production status.

## Compatibility dimensions
- Game identity and version.
- Overwolf client/API family and version.
- GEP provider build/version.
- Game ID and manifest declaration.
- Per-feature status and schema.
- Module schema version.
- Shared bridge contract version.
- OS/runtime and permissions.

## Rules
- Unknown compatibility is UNKNOWN, not compatible.
- Per-feature status can differ from overall game status.
- Provider/API version changes require contract tests and migration notes.
- A game patch may make events unavailable or unreliable; show degraded state and disable affected mappings.
- Do not use a game ID copied from a different title/version without official confirmation.

## Matrix
| Component | Required version | Observed | Status |
|---|---|---|---|
| Overwatch 2 client | exact current build | NOT_CHECKED | UNKNOWN |
| Overwolf game identity | exact game ID | NOT_CHECKED | UNKNOWN |
| GEP provider | pinned version | NOT_CHECKED | UNKNOWN |
| Event features | per-feature status | NOT_QUERIED | NOT_RUN |
| Shared bridge contract | project contract version | current repository contract pending integration | BLOCKED |
