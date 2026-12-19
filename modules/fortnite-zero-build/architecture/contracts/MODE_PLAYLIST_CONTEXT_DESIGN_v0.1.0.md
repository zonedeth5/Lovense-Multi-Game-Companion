# Fortnite Zero Build — Minimal Mode and Context Contract Design

**Design ID:** FTNZB-MODE-PLAYLIST-CONTEXT-DESIGN  
**Design version:** 0.1.0  
**Date:** 2026-12-14  
**Status:** POC_IMPLEMENTED; SYNTHETIC_TESTED; RUNTIME_NOT_IMPLEMENTED  
**Parent checklist:** FTNZB-FEAT-002  
**Design evidence:** DEFINITION + DERIVATION + EXTERNAL  
**Scope:** Read-only, minimal context projection for Fortnite Battle Royale Zero Build.

## 1. Intent

Define the smallest source-backed context projection that can identify Zero Build mode and optionally describe coarse phase and ranked status. The purpose is to prevent descriptive provider fields from becoming accidental mode authority, while avoiding unnecessary map, player, roster, spatial, or raw-payload collection.

The user selected **Approach 1 — strict minimal context** on 2026-12-14 and subsequently changed the workflow to prototype-first development using synthetic tests, simulations, and code checks with flexible user intervention. This document remains the source contract for the offline POC; it is not runtime authorization.

## 2. Goals and non-goals

### Goals
- Use `game_info.build_mode` as the primary mode discriminator.
- Permit only the two exact no-build playlist strings already allowlisted by ARCH-004 as fallback when `build_mode` is absent.
- Represent optional phase and ranked status as context-only metadata.
- Preserve unknown, stale, malformed, and conflicting states without guessing.
- Reuse existing lifecycle/provenance references rather than copying their state or timestamps.
- Keep the projection non-routable and independent of policy, consent, authorization, target, bridge, and device authority.
- Define deterministic offline tests before implementation.

### Non-goals
- No map name, map identifier, map version, game type, title mnemonic, or game title.
- No Creative-map metadata, player/party/session identifiers, roster, free text, location, bus-line, storm, skirmish, or tactical/spatial fields.
- No provider subscription, polling, network call, game/account operation, or runtime collection in this design task.
- No event creation, trigger, command, target, authorization, bridge request, or device actuation.
- No new freshness threshold or second lifecycle/provenance authority.

## 3. Approaches considered

1. **Strict minimal context — SELECTED BY USER.** Primary build-mode signal, exact reviewed playlist fallback, optional phase/ranked metadata, no map fields. This minimizes false inference and collection scope.
2. **Richer descriptive context — NOT SELECTED.** Add map label, game type, title mnemonic, and game title as display-only strings. This offers more descriptive detail but adds mutable, Creative-oriented, potentially stale fields without establishing Zero Build BR map availability.
3. **Provider-catalog expansion — REJECTED FOR THIS FEATURE.** Collect broad provider metadata and later filter it. This reverses data minimization, increases privacy/schema burden, and creates pressure to interpret fields without established semantics.

## 4. Proposed logical projection

This is the logical projection shape implemented by the offline POC. It is not a production wire schema or runtime integration.

```json
{
  "mode_status": "CONFIRMED_ZERO_BUILD | REJECTED_BUILD_MODE | UNKNOWN",
  "diagnostic": "CONFLICTING_SIGNALS | ... | null",
  "mode_evidence_kind": "BUILD_MODE | ALLOWLISTED_PLAYLIST | NONE",
  "playlist_class": "ZERO_BUILD_SOLO | ZERO_BUILD_SQUAD | UNKNOWN",
  "phase": "LOBBY | LOADING_SCREEN | AIRFIELD | AIRCRAFT | FREEFLY | LANDED | REPLAY | UNKNOWN",
  "ranked": true
}
```

For an absent or invalid ranked value, `ranked` is represented as an explicit unknown/null state rather than false. The example's `ranked: true` is illustrative only. The projection carries no raw provider values, identifiers, timestamps, generation counters, or copied lifecycle/provenance fields. The consuming record references existing observation/lifecycle authorities.

## 5. Source mapping and precedence

| Provider field | Accepted source values | Projection rule |
|---|---|---|
| `game_info.build_mode` | Exact `Zero` or `Build`; provider docs list since GEP 298.0 | Primary discriminator. `Zero` confirms; `Build` rejects unless contradicted by an exact allowlisted no-build playlist, which yields `mode_status=UNKNOWN` and `diagnostic=CONFLICTING_SIGNALS` (ABSTAIN). |
| `match.match_info.mode` | Exact `playlist_nobuildbr_solo`, `playlist_nobuildbr_squad`; field documented since GEP 110.0 | Fallback only when build mode is absent. Map exact values to stable project classes. Generic `solo`, `duo`, `squad`, unknown/new values, and unreviewed strings never confirm Zero Build. |
| `game_info.phase` | `lobby`, `loading_screen`, `airfield`, `aircraft`, `freefly`, `landed`, `replay` | Optional enum only; unknown/malformed values become UNKNOWN. Never mode proof or an independently routable event. |
| `game_info.is_ranked` | Boolean | Optional Boolean; missing or malformed becomes UNKNOWN. Never mode proof or a trigger. |

Additional rules:
- Require the existing provider identity and lifecycle admission checks; do not duplicate the provider game ID in this context projection.
- If current-generation `build_mode` is present and exact, it is primary. An exact no-build playlist contradicting `Build` yields `mode_status=UNKNOWN` plus `diagnostic=CONFLICTING_SIGNALS`; no separate CONFLICT mode state is introduced. A generic or unknown playlist does not override explicit build mode.
- If `build_mode` is absent, only the exact current ARCH-004 allowlist can confirm Zero Build.
- If both signals are absent, stale, malformed, prior-generation, or timestamp-uncertain, return UNKNOWN/ABSTAIN.
- If `build_mode=Zero` and the playlist is generic or unrecognized, mode remains confirmed by build mode; playlist class remains UNKNOWN. No raw unknown string is retained.
- Playlist allowlist updates require official-source re-review and a versioned ARCH-004 change; no automatic seasonal refresh.

## 6. Authority and privacy boundaries

- **Mode authority:** ARCH-004 remains the sole Zero Build identity authority. This context design does not introduce a parallel classifier.
- **Lifecycle authority:** provider connection, feature subscription, health, generation, and freshness remain owned by the provider lifecycle and session/match lifecycle contracts. This projection references, but does not copy or mutate, those states.
- **Provenance authority:** source/receive timestamps, uncertainty, source versions, and evidence lineage remain in the existing observation provenance record. Do not duplicate them here.
- **Policy and action authority:** policy disposition, consent, authorization, explicit target, command safety, scheduler, bridge, and device behavior remain independent gates.
- **Privacy:** no provider/account/session IDs, player or party data, roster, free text, location, bus-line, storm, skirmish, raw payload, or map metadata is included.
- **Non-routability:** context cannot create a normalized gameplay event, command, trigger, target, authorization, or bridge request.

## 7. Failure and abstention behavior

| Input condition | Result |
|---|---|
| Exact current-generation `build_mode=Zero` | CONFIRMED_ZERO_BUILD |
| Exact current-generation `build_mode=Build`, no contradictory no-build playlist | REJECTED_BUILD_MODE |
| `build_mode=Build` plus exact allowlisted no-build playlist | `mode_status=UNKNOWN`, `diagnostic=CONFLICTING_SIGNALS`; abstain |
| Missing build mode plus exact current allowlisted no-build playlist | CONFIRMED_ZERO_BUILD |
| Missing build mode plus generic team-size playlist | UNKNOWN |
| Unknown/new playlist value without build mode | UNKNOWN |
| Missing, stale, prior-generation, malformed, or uncertain mode evidence | UNKNOWN |
| Phase/ranked missing or malformed | Only that optional field is UNKNOWN; do not alter mode result |
| Unknown fields or unexpected payload shape | Ignore only if safe schema validation proves they are not required; otherwise reject/abstain; never persist raw payload |

No confidence score, majority vote, mnemonic inference, title inference, map inference, or coordinate inference is permitted.

## 8. Offline acceptance plan (not executed)

1. Exact `build_mode=Zero` confirms Zero Build.
2. Exact `build_mode=Build` rejects the module when no contradictory no-build playlist exists.
3. `Build` plus exact no-build playlist produces CONFLICT/ABSTAIN.
4. Missing build mode plus each exact allowlisted playlist confirms Zero Build and maps to its stable class.
5. Missing build mode plus generic `solo`, `duo`, or `squad` remains UNKNOWN.
6. Unknown/new playlist values remain UNKNOWN and are not copied into output.
7. Explicit `Zero` plus generic/unknown playlist remains confirmed by build mode; playlist class remains UNKNOWN.
8. Stale, prior-generation, timestamp-uncertain, and malformed mode evidence abstains.
9. Phase maps only exact documented values; all other values become UNKNOWN.
10. Ranked accepts Boolean true/false; absent/malformed is UNKNOWN, not false.
11. Optional phase/ranked changes cannot alter mode classification.
12. Map, Creative-map, identifiers, roster, free text, location, bus-line, storm, skirmish, and raw payload do not appear in the projection.
13. No event, command, target, authorization, bridge request, or device action is produced by any context case.
14. Projection references existing provenance/lifecycle records and does not create duplicate generation, timestamp, freshness, or lifecycle state.

**POC execution record:** the separate `poc/mode-playlist-context/` implementation was exercised with 18 deterministic synthetic unit tests; 18/18 passed in the local Python test run. The tests cover exact primary/fallback signals, conflict abstention, unknown and malformed values, strict game identity, required explicit lifecycle/freshness admission flags (no implicit fresh/current defaults), phase/ranked isolation, and projection minimization. The complete acceptance plan above is not yet fully covered by this POC suite; event-envelope integration, schema validation, and all downstream non-routability gates remain NOT_RUN.

## 9. Versioning and change control

- Proposed design version: 0.1.0; no runtime schema version is assigned by this document.
- Any field addition, removal, source-value expansion, authority change, privacy-scope change, or abstention change requires a versioned contract update, source review, and deterministic regression cases.
- Unknown provider fields and playlist values remain excluded until reviewed.
- This document does not amend ARCH-003, ARCH-004, provider lifecycle, provenance, or normalized event-envelope contracts.

## 10. External research and limitations

**Overeem, M.; Spoor, M.; Jansen, S.; Brinkkemper, S.** “An Empirical Characterization of Event Sourced Systems and Their Schema Evolution — Lessons from Industry,” arXiv:2104.01146, full text inspected 2026-12-14 (20 pages). The paper reports 22 interviews with 25 engineers and discussion of 19 systems; it describes schema-evolution tactics for event-sourced systems and identifies privacy as an engineering challenge. The arXiv full text states that the preprint was accepted for publication in the Journal of Systems and Software “In Practice”; final issue/DOI metadata was not independently confirmed in this intake.

**Use boundary:** the paper concerns persisted event-sourced systems, not a transient provider context projection. It supports only the general caution that schema evolution and privacy deserve explicit design treatment. Its event-store, append-only, projection, or schema-migration tactics are not transferred into this feature. It does not establish Fortnite/Overwolf field semantics, policy permission, or runtime behavior.

## 11. Prototype status and remaining boundaries

The user has authorized broad offline/synthetic implementation without requiring approval for each reversible engineering choice. The POC therefore implements the minimal projection and records conflict as `UNKNOWN` with a separate diagnostic, consistent with ARCH-004.

- Implemented: pure context projection, exact mode/playlist allowlists, phase normalization, nullable ranked state, lifecycle/freshness admission flags, and conflict diagnostics.
- Synthetic test status: 18/18 unit tests passed in the local Python run; Python bytecode compilation passed; a deterministic exhaustive cross-product simulation checked 86,240 input combinations and all asserted mode, conflict, lifecycle-admission, and projection-shape invariants passed. Exact repository readback was verified for the three POC files.
- Not implemented: provider subscription/collection, live runtime adapter, UI, production schema integration, event creation, bridge integration, device behavior, and policy/rights clearance.
- No test or context projection creates events, commands, targets, authorization, bridge requests, or device actions.
- Rights remain UNKNOWN / DEFERRED. Synthetic success is not live compatibility, permission, or final module acceptance.

The user remains the final acceptance authority for the completed module. Continue implementing reversible offline components and ask only when a material scope, policy, external-side-effect, or safety decision requires it.

## 12. Provenance

- Prior official source inventory: `sources/FTNZB-FEAT-002-CONTEXT-FIELD-INVENTORY-2026-12-14.md`.
- Primary mode authority: `architecture/contracts/ZERO_BUILD_EVENT_TAXONOMY_v1.0.0.md` (ARCH-004).
- Normalized event authority: `architecture/contracts/NORMALIZED_EVENT_ENVELOPE_v1.0.md` (ARCH-003).
- Official provider source: Overwolf Developers, “Fortnite — Supported Game Events,” https://dev.overwolf.com/ow-electron/live-game-data-gep/supported-games/fortnite/ (retrieved 2026-12-14; dynamic page).
- Official lifecycle source: Overwolf Developers, “Overview — Electron APIs / GEP,” https://dev.overwolf.com/ow-electron/reference/Overwolf-electron-APIs/gep/Overview/ (retrieved 2026-12-14).
- Research source: https://arxiv.org/abs/2104.01146 (full-text PDF inspected 2026-12-14).
- Offline POC: `poc/mode-playlist-context/README.md`, `context_projection.py`, and `test_context_projection.py`.
