# FTNZB-PAIR-001.b — Epic / Overwolf lifecycle and context crosswalk

**Run / cycle / turn:** Run 2 / Global Cycle 95 / Turn 2  
**Focus pair:** Session/match lifecycle + mode/playlist/context projection  
**Evidence class:** EXTERNAL + DEFINITION + DERIVATION  
**Scope:** Fortnite Zero Build offline architecture only. No live provider/game/account/bridge/device operation.

## Purpose

Compare Epic's documented Fortnite game-state/phase vocabulary with the existing Overwolf Fortnite GEP field/event contract. This is a semantic crosswalk, not an assertion that the products expose equivalent runtime fields. Provider-specific meaning remains authoritative for the Overwolf adapter.

## Crosswalk

| Concept | Epic documentation | Overwolf Fortnite GEP contract | Status | Adapter rule |
|---|---|---|---|---|
| Broad gameplay state | Epic Fortnite documentation describes game states as a broader category; the indexed official page exposes a distinct state vocabulary. The inspected material is UEFN/island documentation. | The inspected GEP inventory exposes provider health, subscription, connection, game_info.phase, and match events; no equivalent broad gameplay-state field was established. | UNKNOWN | Do not map Epic game-state values to GEP connection/health state or to match lifecycle. |
| Gameplay phase | Epic documents phase as a subset of game states, with pre-game, warm-up, and gameplay examples. | GEP exposes game_info.phase with its own documented values: lobby, loading_screen, airfield, aircraft, freefly, landed, replay. | PARTIAL | Both are phase-like concepts, but the vocabularies and product scopes differ. Preserve the GEP enum; do not translate Epic labels or assume one-to-one equivalence. |
| Match start/end | The inspected Epic state/phase pages do not establish an external GEP event mapping or delivery guarantee. | GEP documents discrete matchStart and matchEnd events (minimum version recorded in the source register). Discrete events require an active listener and are not reconstructed from persistent game-info snapshots. | VERIFIED for GEP event existence; UNKNOWN for Epic equivalence | Only a valid current-generation GEP lifecycle event may open/close the local match epoch. Epic state/phase documentation cannot synthesize a missing event. |
| Zero Build mode | Epic UEFN game-mode/settings documentation is not evidence that a BR external-provider field has the same semantics. | game_info.build_mode accepts exact Zero / Build; exact match.match_info.mode values playlist_nobuildbr_solo and playlist_nobuildbr_squad are reviewed fallback signals. | VERIFIED for provider field contract; UNKNOWN for cross-product equivalence | Keep ARCH-004 as sole mode authority. No Epic enum or generic solo/duo/squad mapping. |
| Playlist identity | No inspected Epic UEFN playlist field was established as equivalent to the provider's BR playlist string. | Exact allowlisted no-build playlist strings may be fallback mode evidence; generic team-size values are not sufficient. | UNKNOWN for crosswalk; VERIFIED for exact GEP allowlist | Preserve exact provider values and versioned allowlist. Unknown/new values abstain. |
| Match identity | The inspected Epic state/phase pages do not define the local companion's match epoch identity. | Provider identifiers such as sessionID, matchID, and pseudo_match_id are not adopted as local lifecycle identity. The local model creates match_epoch_id only after a qualifying matchStart. | VERIFIED as project contract; UNKNOWN as external identity equivalence | Use locally generated match epoch bound to provider connection generation. Do not infer continuity across reconnect or restart. |
| Context metadata | Epic phase/state material is descriptive documentation, not permission to route events or trigger output. | Phase and ranked metadata are optional context only; neither opens/closes an epoch nor proves Zero Build mode. | VERIFIED as project contract | Context is returned only when the authoritative lifecycle model is eligible and generation + epoch both match. |

## Authority boundaries

1. **Epic documentation:** authoritative only for the documented Fortnite/UEFN concepts and scope stated by Epic.
2. **Overwolf GEP documentation and source register:** authoritative for the documented GEP field names, values, minimum versions, and event behavior; current local runtime support and live health remain separate unknowns.
3. **Provider lifecycle contract:** owns provider connection generation, feature subscription, health, and freshness.
4. **Session/match lifecycle model:** owns local match epoch creation, active/ended/ambiguous state, and observation eligibility.
5. **ARCH-004 / context projection:** owns strict Zero Build classification and optional context values; it cannot create lifecycle events or command authority.
6. **Core safety/authorization:** retains all command, target, bridge, and device authority. This turn adds no route to those capabilities.

## Consequences for implementation

- Keep Epic UEFN state/phase enums out of the Overwolf adapter unless a future authoritative source proves an exact mapping.
- Treat game_info.phase as context, not a match lifecycle event.
- Treat matchStart / matchEnd as lifecycle inputs only after current provider-generation, feature, health, freshness, provenance, mode, and schema gates.
- Bind every context projection to both the lifecycle model's current provider generation and active local match epoch.
- On missing, stale, malformed, conflicting, prior-generation, or orphaned context, abstain and return no context.
- Preserve provider-specific fields and semantics; do not create a shared cross-game enum from superficially similar labels.

## Sources already inventoried in the repository

- Epic Fortnite game states: https://dev.epicgames.com/documentation/fortnite/game-states
- Epic Fortnite game phase: https://dev.epicgames.com/documentation/en-us/fortnite/game-phase
- Overwolf Fortnite supported game events: https://dev.overwolf.com/ow-electron/live-game-data-gep/supported-games/fortnite/
- Overwolf GEP event/info behavior: https://dev.overwolf.com/ow-native/live-game-data-gep/live-game-data-gep-intro/
- Project source register: modules/fortnite-zero-build/sources/SOURCE_REGISTER.md
- Project context design: architecture/contracts/MODE_PLAYLIST_CONTEXT_DESIGN_v0.1.0.md
- Project lifecycle contract: architecture/contracts/SESSION_MATCH_LIFECYCLE_CONTRACT_v0.1.0.md

## Verification boundary

- Repository source contracts inspected: VERIFIED by GitHub fetch.
- Crosswalk authored: DEFINITION / DERIVATION; exact fetch-back required.
- Local adapter code/test: synthetic/offline only.
- Epic-to-GEP semantic equivalence: NOT_ESTABLISHED.
- Current local GEP version, per-feature health, retail-client mapping, live event delivery: NOT_RUN / UNKNOWN.
- Rights/live-use permission: UNKNOWN / DEFERRED.
