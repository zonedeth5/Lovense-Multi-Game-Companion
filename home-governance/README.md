# Home Governance

**Status:** additive governance home; this folder does not supersede protected project foundations.

## Authority order
1. STATE_CONSTITUTION.md and docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md remain authoritative.
2. Module-specific primary governance and agent instructions remain binding within their modules.
3. This folder is the user-facing index for confirmed requirements, local execution entrypoints, and persistence-state pointers.
4. A conflict is resolved in favor of the higher-authority source; record the conflict rather than silently rewriting either source.

## Contents
- USER_VERIFIED_REQUIREMENTS.md — requirements explicitly confirmed by the user, with confirmation source and scope.
- powershell/ — one offline launcher per OW2 focus-pair checklist item, plus a batch runner and shared helper.
- ../YAML_PERSISTENCE_STATE_FOOTER.yaml — the single canonical current-state footer.
- ../YAML_PERSISTENCE_STATE_HISTORY.yaml — ordered prior state records with unique archive IDs and preserved original keys; not current state.

## Execution safety
All supplied scripts are local/offline only. They must use synthetic fixtures, never launch a game, inspect a game process, access a game account, contact a game/provider runtime, call the Lovense bridge, or actuate a device. Missing implementations return BLOCKED rather than attempting a substitute operation. The batch runner records each result and continues to the next item so the user can review all blockers together.

## Maintenance
Update the requirements register only for direct user confirmations or clearly cited existing user-approved repository rules. Keep proposed interpretations in a separate section. Update the canonical root footer only when the project state changes, then verify its exact contents. Append historical records to the history archive only when retaining a completed state snapshot; do not add history keys to the current-state footer or recreate a mirrored copy.
