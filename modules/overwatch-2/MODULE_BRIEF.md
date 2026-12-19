# Overwatch 2 Module Brief

**Module ID:** MOD-OW2  
**Product:** Local Multi-Game Lovense Companion  
**Priority:** First active game profile  
**Status:** Initial scope definition; source/policy and implementation gates open.

## Objective
Create a modular Overwatch 2 event provider that translates permitted, supported observations into a stable normalized event contract and connects to the companion only through the shared Lovense bridge boundary.

## User-facing outcome
A user can select/enable the Overwatch 2 profile, see source availability and data-health state, choose permitted event-to-companion mappings, review/disable mappings, and retain explicit control over any device action. No automatic activation or unapproved command path.

## In scope
- Source/provider inventory and feature availability.
- Raw observation schema and provenance.
- Normalized event schema and mappings.
- Lifecycle, health, error, retry, ordering, deduplication, shutdown.
- User-configurable event mappings and clear unavailable/unknown states.
- Shared bridge adapter integration after core contract readiness.
- Offline fixtures, deterministic tests, privacy and policy dossier.
- Documentation, packaging, diagnostics, maintenance.

## Out of scope
- Fortnite implementation (separate later module).
- Any game other than Overwatch 2.
- Autonomous live game/account operation or device actuation.
- Game process memory, injection/hooking, protected file modification, traffic interception, anti-cheat interaction, private APIs, or bypass.
- Tactical/competitive intelligence such as enemy positions, health, ability state, or ultimate readiness.

## Source status
Overwolf's official page is titled "Overwatch" and lists GEP feature groups including game_info, match_info, kill, assist, death, and roster. The exact Overwatch 2 product identity and current per-feature status are not yet confirmed. GEP event status is dynamic and can be disabled or become unavailable. Blizzard's EULA and Overwatch statements create a significant policy gate for third-party software that facilitates gameplay or supplies competitive advantage. This brief does not make a legal determination.

## Architecture principle
Provider adapters emit immutable raw observation records. A separate normalizer maps only explicitly understood fields to versioned domain events. Application interpretations remain a third layer. Modules never own device transport.

## Initial acceptance
- Dated source register and per-source risk dossier.
- Versioned schemas and lifecycle contract.
- Feature matrix with supported/unknown/unavailable status.
- Synthetic test plan and fixtures.
- Privacy-safe diagnostics and failure handling.
- Shared bridge contract integration plan.
- Full bootstrap readback and handoff.
