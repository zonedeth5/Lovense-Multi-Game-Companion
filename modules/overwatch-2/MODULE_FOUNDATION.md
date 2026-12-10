# Overwatch 2 Module Foundation

**Version:** 1.0  
**Status:** Protected module baseline  
**Authority:** Inherits STATE_CONSTITUTION.md v1.2 and foundational agent instructions v1.0.  
**Source:** community-development; created during first-time bootstrap on 2026-12-10.

## Identity and scope
MOD-OW2 is the first active game profile in Local Multi-Game Lovense Companion. It covers Overwatch 2 only. Fortnite Battle Royale Zero Build is a separate second module. Findings do not transfer across games without explicit comparison.

## Inherited invariants
- Lovense app bridge is the sole device transport boundary.
- Explicit user authorization, explicit target, fail-closed defaults.
- No autonomous live-game/account tests or device actuation.
- Offline-first, siloed development.
- No process-memory inspection, injection, game-file modification, traffic interception, anti-cheat interference, or unsupported bypass.
- Raw observations remain separate from normalized events and application interpretations.
- Policy risk is a hard gate, not a weighted performance score.

## Module-specific constraints
- Overwolf GEP is a candidate source only. Do not assume exact Overwatch 2 identity, event availability, or production access.
- Never log raw GEP data or BattleTags; use synthetic/redacted diagnostics.
- Do not expose or infer enemy position, health, ability usage, ultimate readiness, or tactical advantage.
- Keep unsupported, unavailable, ambiguous, or stale source states explicit; never silently substitute synthetic or inferred values.
- Any live use remains disabled until exact feature/output review and a separately approved joint test.

## Protected interface principles
Provider lifecycle and event envelopes should align with shared project contracts. Game-specific semantics remain in the Overwatch adapter/mapping. This foundation may be changed only by explicit user-approved successor version with migration map.
