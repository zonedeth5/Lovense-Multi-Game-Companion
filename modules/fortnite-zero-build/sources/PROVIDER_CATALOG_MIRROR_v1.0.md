# Fortnite GEP — Provider-Wide Catalog Mirror

**Artifact ID:** FTNZB-GEP-CATALOG-MIRROR-001  
**Version:** 1.0.0  
**Status:** DOCUMENTED_CATALOG_INVENTORY; NOT_AN_ALLOWLIST  
**Scope:** Fortnite GEP game ID 21216; documentation mirror only.  
**Retrieved:** 2026-12-14  
**Evidence class:** EXTERNAL  
**Companion audit:** `ZERO_BUILD_EVENT_TAXONOMY_v1.0.0.md`

## 1. Purpose and non-authority

This artifact mirrors the provider's documented feature catalog before applying the separate Zero Build eligibility/privacy audit. Catalog presence does not authorize collection, persistence, normalization, routing, bridge use, or device output. No provider subscription or runtime request was made.

The current Overwolf Fortnite supported-game page is dynamic and exposes no immutable revision in the retrieved page. This inventory is therefore a dated snapshot, not a guarantee of future provider behavior. Exact fields not exposed in the retrieved documentation are marked `SCHEMA_UNEXPANDED`; they are not inferred.

## 2. Provider feature catalog

The retrieved page lists **18 feature groups**:

| # | Feature group | Documented fields/events visible in retrieved page | Notes / uncertainty |
|---:|---|---|---|
| 1 | `gep_internal` | Local and public GEP version information | Provider metadata; version value not observed locally. |
| 2 | `game_info` | `server`, `privacy`, `game_title`, `game_type`, `title_mnemonic`, `is_ranked`, `build_mode` | `is_ranked` and `build_mode` listed since GEP 298.0. Build mode values include `Zero` and `Build`. |
| 3 | `kill` | Info: `match_info.kills`; events: `kill`, `knockout`, `hit` | Events describe local-player actions. `hit.isHeadshot` is deprecated and always false. Events listed since GEP 110.0.0. |
| 4 | `killed` | Event: `killed` with killed-player name | Documented as fired when local player kills another player; event listed since GEP 117.0. |
| 5 | `killer` | Event: `killer` with killer name | Documented as fired when local player is killed; event listed since GEP 117.0. |
| 6 | `revived` | Event: `revived` | Local player was revived; since GEP 110.0. |
| 7 | `death` | Info: `match_info.deaths`; events: `death`, `knockedout` | `deaths` counter is documented for Ballistic 5v5 only. `death` is local-player death; `knockedout` includes the name of the player who knocked the local player out. `death` since 110.0; `knockedout` since 118.1. |
| 8 | `assist` | Info: `match_info.assists`; event: `assist` | Documented as Ballistic 5v5 only; not a Zero Build event candidate. Since GEP 269.0. |
| 9 | `match` | Info: `match_info.mode`; events: `matchStart`, `matchEnd` | Examples include generic team sizes, rotating playlist values, and two no-build examples. Lifecycle events since GEP 110.0. |
| 10 | `match_info` | `pseudo_match_id`, `sessionID`, `matchID`, `userID`, `ticketID`, `partyID`, `skirmish`, `match_stats`, `storm_info`, `roster`, `team_colors`; events `generic`, `message_feed`, `emote_start` | Contains identifiers, roster/player data, spatial/combat context, free text, and aggregate events. Documented minimums include pseudo_match_id 130.2; sessionID/matchID/userID/ticketID/partyID 132.0; skirmish 195.0; roster 190.0; match_stats 258.0; storm_info 299.0; team_colors 311.0; generic 153.0; message_feed 258.0; emote_start 280.0. |
| 11 | `rank` | `match_info.rank` | Player rank at end of match; since GEP 110.0. |
| 12 | `me` | Feature group listed; detailed field/event schema not fully exposed in retrieved page extract | `SCHEMA_UNEXPANDED`; no field inferred. |
| 13 | `phase` | `game_info.phase`, `game_info.in_vehicle` | Phase examples: lobby, loading_screen, airfield, aircraft, freefly, landed, replay. `in_vehicle` since GEP 276.0; phase since 110.0. |
| 14 | `location` | `game_info.location`, `game_info.bus_line` | Location is a coordinate/grid position; bus-line direction/angle. Location since 114.1; bus_line since 301.0. |
| 15 | `team` | Feature group listed; detailed field/event schema not fully exposed in retrieved page extract | `SCHEMA_UNEXPANDED`; no field inferred. |
| 16 | `items` | Feature group listed; item-related information is referenced in examples, but a complete field contract was not resolved from the retrieved page | `SCHEMA_UNEXPANDED`; do not infer an item schema from examples. |
| 17 | `counters` | `performance.ping` | Local-player latency; since GEP 195.0. |
| 18 | `map` | `match_info.map`, `match_info.creative_map` | Creative map metadata may include map ID/title/version; creative-map data is not Zero Build identity proof. |

## 3. Mode and lifecycle source facts

- Provider game identity: Fortnite GEP game ID `21216`.
- `game_info.build_mode`: documented values `Zero` and `Build`, listed since GEP 298.0.
- `match.match_info.mode`: page examples include `playlist_nobuildbr_solo` and `playlist_nobuildbr_squad`, as well as generic `solo`, `duo`, `squad`, and other playlist examples. Playlist strings are patch/season-sensitive and the page is dynamic.
- `matchStart` / `matchEnd`: documented match lifecycle events, since GEP 110.0.
- Game events are ephemeral and require an active listener; game-info updates are held in a queryable provider dictionary. This is a provider lifecycle fact, not proof that a current local runtime is available.

## 4. Catalog completeness and known gaps

- The 18 feature-group names above are the complete list exposed in the retrieved page at retrieval time.
- This mirror records only field/event details that were visible and attributable in the retrieved page. `me`, `team`, and `items` remain schema-unexpanded; other nested structures may also have fields not enumerated here.
- No current local GEP runtime version, per-feature health, subscription success, event delivery, or Fortnite client mapping was observed.
- No raw GEP payload was captured, stored, or logged.
- Provider documentation changes must be re-audited before expanding the normalized taxonomy. New/unknown feature groups or fields remain non-routable by default.

## 5. Source provenance

1. Overwolf Developers, **Fortnite — Supported Game Events**: https://dev.overwolf.com/ow-electron/live-game-data-gep/supported-games/fortnite/ — retrieved 2026-12-14. Dynamic page; no immutable revision exposed.
2. Overwolf Developers, **Real-time Game Events (GEP)**: https://dev.overwolf.com/ow-native/live-game-data-gep/live-game-data-gep-intro/ — retrieved 2026-12-14. Distinguishes ephemeral events from persistent info updates and requires a listener for discrete events.
3. Overwolf Developers, **Electron GEP Overview**: https://dev.overwolf.com/ow-electron/reference/Overwolf-electron-APIs/gep/Overview/ — retrieved 2026-12-14. Feature registration and event/info update interface context.

## 6. Evidence boundary

**VERIFIED:** this dated catalog document was authored from the retrieved official documentation and exact repository readback will be recorded in the handoff.  
**EXTERNAL:** field and event descriptions originate from Overwolf documentation.  
**NOT_RUN:** runtime feature registration, provider subscription, payload capture, local-client mapping, live event delivery, performance, bridge, and device checks.  
**UNKNOWN / DEFERRED:** live-use rights/policy clearance, per user instruction. This document does not imply permission.
