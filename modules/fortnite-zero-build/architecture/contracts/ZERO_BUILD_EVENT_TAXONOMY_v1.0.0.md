# Fortnite Zero Build — Event Taxonomy and Layered Audit

**Contract ID:** FTNZB-ZERO-BUILD-EVENT-TAXONOMY  
**Version:** 1.0.0  
**Status:** DEFINED_FOR_OFFLINE_ARCHITECTURE; RUNTIME_IMPLEMENTATION_NOT_RUN  
**Checklist:** FTNZB-ARCH-004  
**Evidence class:** DEFINITION + DERIVATION + EXTERNAL  
**Catalog baseline:** `PROVIDER_CATALOG_MIRROR_v1.0.md` (18 feature groups)  
**Normalized envelope:** `NORMALIZED_EVENT_ENVELOPE_v1.0.md` v1.0.0  
**Scope:** Fortnite Battle Royale Zero Build only.

## 1. Decision record: A followed by C

The provider-wide catalog mirror (Approach A) is preserved as a separate, broad source inventory. It is not the normalized event allowlist.

A subsequent layered audit (Approach C) partitions catalog entries into:
1. **Tier 1 — identity and lifecycle:** minimum evidence required to establish the correct game/mode and match lifecycle.
2. **Tier 2 — bounded local-player outcomes:** documented events whose semantics explicitly refer to the local player; sensitive counterpart names are discarded.
3. **Tier 3 — optional context:** retained only as separately justified, non-routable context; not promoted automatically into triggers.
4. **Excluded / unresolved:** identifiers, roster, free text, spatial/tactical data, mode-inapplicable events, and catalog groups whose field semantics are not resolved.

This preserves A's discovery breadth while preventing provider catalog breadth from becoming collection or routing authority.

## 2. Tier 1 — identity and lifecycle

| Source | Exact documented signal | Minimum version | Domain meaning | Rule |
|---|---|---:|---|---|
| Provider metadata | Fortnite game ID `21216` | N/A | Source/game identity | Required provider identity; reject any other game ID. |
| `game_info.build_mode` | `Zero` / `Build` | 298.0 | Build-mode identity | `Zero` positively confirms Zero Build; `Build` positively rejects this module. |
| `match.match_info.mode` | `playlist_nobuildbr_solo`, `playlist_nobuildbr_squad` | 110.0 (documented mode field) | Explicit no-build playlist identity | Exact values may corroborate/establish Zero Build only while present in the current documented allowlist. Any new/changed playlist value is UNKNOWN until source review. Generic `solo`, `duo`, `squad` are not sufficient. |
| `match.matchStart` | event | 110.0 | Match started | Accept as lifecycle event only after Tier 1 Zero Build confirmation. |
| `match.matchEnd` | event | 110.0 | Match ended | Accept as lifecycle event only after Tier 1 Zero Build confirmation. |
| `game_info.phase` | `lobby`, `loading_screen`, `airfield`, `aircraft`, `freefly`, `landed`, `replay` | 110.0 | Match/game phase context | Optional context only; not mode proof and not independently routable. |

**Mode precedence:** if `build_mode` is present, it is authoritative for this contract. `Zero` confirms; `Build` rejects. A playlist value that conflicts with `build_mode` produces UNKNOWN/ABSTAIN and a conflict diagnostic; it does not override the explicit build-mode field. If `build_mode` is absent, only an exact current allowlisted no-build playlist may confirm mode. All other values abstain.

**Freshness:** mode evidence must be present in the current provider lifecycle generation and pass the freshness limit supplied by the lifecycle contract. Stale, prior-generation, or timestamp-uncertain mode evidence cannot authorize a routable event. No new freshness threshold is invented here.

## 3. Tier 2 — bounded local-player outcome candidates

These are semantic candidates, not automatic bridge commands. The module may normalize only the coarse local-player outcome; player names, IDs, and counterpart details are discarded.

| Source feature/event | Documented local-player semantics | Minimum version | Normalized event type | Payload rule |
|---|---|---:|---|---|
| `kill.kill` | Local player killed another player | 110.0.0 | `fortnite_zero_build.player.elimination` | Keep event occurrence and documented total-kills scalar only if separately needed; no counterpart identity. |
| `kill.knockout` | Local player knocked out another player | 110.0.0 | `fortnite_zero_build.player.knockout_dealt` | Discard player name. |
| `kill.hit` | Local player hit an enemy with a weapon | 110.0.0 | `fortnite_zero_build.player.hit` | Discard deprecated `isHeadshot`; never infer headshot. Rate/frequency handling deferred to ARCH-005. |
| `killed.killed` | Local player killed another player; event includes killed-player name | 117.0 | Alias/corroboration for `player.elimination` | Strip name; duplicate correlation/dedup deferred to ARCH-005. |
| `killer.killer` | Local player was killed; event includes killer name | 117.0 | Context alias for `player.death` | Strip name; do not create a second death trigger when `death.death` is present. |
| `revived.revived` | Local player was revived | 110.0 | `fortnite_zero_build.player.revived` | Null/empty payload only. |
| `death.death` | Local player died | 110.0 | `fortnite_zero_build.player.death` | Null payload in Battle Royale; reject Ballistic-specific counter semantics. |
| `death.knockedout` | Local player was knocked out; event includes opponent name | 118.1 | `fortnite_zero_build.player.knocked_out` | Strip opponent name. |

**Explicitly excluded local-player-adjacent events:** `assist` and `match_info.assists` are documented for Ballistic 5v5 only; `death.deaths` is also Ballistic 5v5-specific. They are not Zero Build taxonomy events. `match_info.generic` is ambiguous/aggregate and is not a substitute for the explicit event semantics above. `match_info.emote_start` is a local-player action but is Tier 3 optional context, not a default gameplay trigger.

## 4. Tier 3 — optional, non-routable context

These catalog entries may be considered only under a separately justified task with an explicit data-minimization and policy review. They are not normalized triggers in v1.0.0:

- `game_info.is_ranked`, `server`, `privacy`, `game_title`, `game_type`, `title_mnemonic`.
- `phase.in_vehicle` and phase values beyond the lifecycle context use in Tier 1.
- `rank.rank`, `counters.ping`, `match_info.match_stats`, `match_info.storm_info`, `map.map`.
- `match_info.emote_start` (local-player emote event).
- `team`, `items`, and `me` remain schema-unexpanded in the retrieved source snapshot; no payload may be inferred.
- Any future provider feature/field not explicitly listed in this version.

Tier 3 values must not be sent to the bridge, used to infer hidden opponent state, or automatically promoted into Tier 1/2. A new versioned contract and review are required before any change.

## 5. Excluded from v1.0.0

| Catalog data | Reason |
|---|---|
| `pseudo_match_id`, `sessionID`, `matchID`, `userID`, `ticketID`, `partyID` | Identifiers not needed for the coarse event taxonomy. |
| `roster`, player IDs/names, team IDs, `team_colors` | Player/party identity and roster data; unnecessary for local-player outcome semantics. |
| `message_feed` | Free text can contain player names and match details; not required. |
| `location.location`, `location.bus_line`, `match_info.skirmish` | Spatial/tactical data outside the event taxonomy; not mode proof. |
| `map.creative_map` and Creative map metadata | Creative-mode context is not Zero Build proof and is outside this module's scope. |
| `kill.hit.isHeadshot` | Provider documents this field as deprecated and always false. |
| Unknown `me`, `team`, `items` payload details | Schema unresolved; unknown fields cannot be guessed or normalized. |
| Raw provider payloads and unrecognized keys | Provider warns against raw GEP logging; retain only minimized derived fields and provenance metadata. |

## 6. Normalized envelope mapping

Every accepted Tier 1/2 event maps to the existing normalized event envelope v1.0.0:
- `game_profile = fortnite_zero_build`.
- `mode.status = CONFIRMED`, `mode.value = ZERO_BUILD`, with an observation reference to the current positive mode evidence.
- `source.kind = PROVIDER`, `source.source_id = overwolf-gep-fortnite`; exact provider/adapter versions and feature ID are populated from actual metadata or remain UNKNOWN.
- `observation_ref` and same-generation `lifecycle_ref` are mandatory.
- Event time/uncertainty, confidence/unknown, evidence status, policy disposition, consent, and authorization remain distinct fields/authorities.
- `event_type` uses only the names in Tier 2 or the lifecycle types defined by the envelope's namespace. Payload contains no raw GEP object, player identity, roster, or free text.
- A valid normalized event does not authorize bridge routing or device actuation. Policy, consent, explicit target, authorization, bridge safety, and user controls remain independent gates.

## 7. Unknown, conflict, and abstention matrix

| Condition | Classification | Required behavior |
|---|---|---|
| Game ID missing or not 21216 | UNKNOWN / REJECT | No Zero Build event. |
| `build_mode=Zero`, no contradictory signal | CONFIRMED | Tier 1 may proceed if lifecycle/provenance/freshness checks pass. |
| `build_mode=Build` | NOT_ZERO_BUILD | Reject from this module. |
| `build_mode` conflicts with playlist | UNKNOWN / ABSTAIN | Preserve safe diagnostic provenance; emit no routable event. |
| `build_mode` absent; exact allowlisted no-build playlist present | CONFIRMED, subject to freshness | Tier 1 may proceed; require current source allowlist/version. |
| Generic `solo`, `duo`, `squad`, Creative playlist, unknown/new playlist | UNKNOWN / ABSTAIN | Never infer Zero Build. |
| `title_mnemonic=set_nobuild_playlists` without positive build-mode/playlist evidence | UNKNOWN / ABSTAIN | Mnemonic is not mode proof. |
| Missing, stale, prior-generation, or uncertain mode evidence | UNKNOWN / ABSTAIN | No event may be routed. |
| Provider feature unsupported or feature minimum version unmet | UNSUPPORTED / ABSTAIN | Do not coerce, approximate, or substitute another feature. |
| Unknown event name, unknown field, malformed payload, or schema major version unsupported | UNKNOWN / ABSTAIN | Preserve only safe metadata; no payload interpretation. |
| Event arrives before Zero Build confirmation or after match end | OUT_OF_SCOPE / ABSTAIN | No routable normalized event. |
| Provenance/lifecycle reference missing or generation mismatch | INVALID / REJECT | Fail closed; no routing. |
| Counterpart name/ID or raw message appears in an otherwise accepted event | PRIVACY_REJECT / REDACT | Strip disallowed data; if safe projection cannot be proven, reject the event. |
| Source health is partial, unavailable, or unknown | DEGRADED / ABSTAIN | Apply lifecycle contract; no unsupported assumption of healthy feature delivery. |
| Policy, consent, or authorization is UNKNOWN/DEFERRED | NOT_AUTHORIZED | Event may remain a local design/test candidate; no bridge/device routing. |

## 8. Deterministic acceptance and falsifier specifications

These are contract-level cases for a future offline validator; they have **not** been executed in this task.

1. Game ID 21216 + `build_mode=Zero` + current lifecycle -> mode CONFIRMED.
2. Game ID 21216 + `build_mode=Build` -> NOT_ZERO_BUILD.
3. `build_mode=Zero` + playlist `playlist_nobuildbr_solo` -> CONFIRMED.
4. `build_mode=Build` + no-build playlist -> UNKNOWN/ABSTAIN conflict.
5. Missing `build_mode` + exact current no-build playlist -> CONFIRMED subject to freshness.
6. Missing `build_mode` + generic `solo` -> UNKNOWN/ABSTAIN.
7. Unknown/new playlist string -> UNKNOWN/ABSTAIN.
8. `title_mnemonic=set_nobuild_playlists` alone -> UNKNOWN/ABSTAIN.
9. Stale or prior-generation mode observation -> UNKNOWN/ABSTAIN.
10. Match start before mode confirmation -> no normalized routable event.
11. Match end -> lifecycle closure; later local-player event -> abstain.
12. `kill.kill` -> local elimination event without opponent identity.
13. `killed.killed` -> same coarse elimination semantics; player name removed.
14. `death.death` and `killer.killer` together -> one death meaning; killer name removed; dedup implementation deferred.
15. `death.knockedout` -> local knocked-out event; opponent name removed.
16. `kill.hit` with `isHeadshot` present -> hit event only; no headshot inference.
17. Ballistic-only `assist` or `deaths` -> excluded from Zero Build.
18. `message_feed`, roster, identifiers, location, bus_line, skirmish -> excluded.
19. Unknown feature/event or unexpanded `team`/`items`/`me` payload -> UNKNOWN/ABSTAIN.
20. Unsupported major envelope version or missing provenance/lifecycle reference -> reject.
21. Partial/unavailable provider health -> degraded/abstain according to lifecycle contract.
22. Policy/consent/authorization unknown -> no bridge/device route even when event semantics are valid.

**Falsifiers:** any provider documentation revision changing field meaning/minimum version; a local fixture showing an included event does not refer to the local player; a valid Zero Build session whose mode signals systematically fail this contract; any accepted payload retaining an excluded identifier/free-text/spatial field; or any path that routes without positive mode, same-generation lifecycle, provenance, and independent policy/authorization gates.

## 9. Versioning and change control

- This contract is v1.0.0, a definition for offline architecture only.
- Provider catalog changes require a new catalog mirror and explicit diff review.
- Any event addition/removal, source-field semantic change, mode-evidence change, privacy-scope change, or payload change requires a versioned taxonomy update and deterministic regression cases.
- Unknown fields/events remain rejected or non-routable until reviewed.
- This contract does not define event ordering, deduplication, buffering, runtime subscription, storage, retention enforcement, bridge compatibility, or live permission; those remain separate checklist items.

## 10. Source provenance and evidence boundary

1. Overwolf Developers, **Fortnite — Supported Game Events**: https://dev.overwolf.com/ow-electron/live-game-data-gep/supported-games/fortnite/ — retrieved 2026-12-14; dynamic page.
2. Overwolf Developers, **Real-time Game Events (GEP)**: https://dev.overwolf.com/ow-native/live-game-data-gep/live-game-data-gep-intro/ — retrieved 2026-12-14; discrete events are ephemeral and require a listener; info updates are held in a dictionary.
3. Overwolf Developers, **Electron GEP Overview**: https://dev.overwolf.com/ow-electron/reference/Overwolf-electron-APIs/gep/Overview/ — retrieved 2026-12-14; required features must be registered before their updates/events flow.
4. Existing module source register and prior technical privacy/versioning assessment; see `sources/SOURCE_REGISTER.md` and linked supplement.

**Evidence:** EXTERNAL source descriptions; DEFINITION/DERIVATION for the project taxonomy and privacy audit.  
**VERIFIED:** contract and catalog artifact repository persistence only, after exact readback.  
**NOT_RUN:** offline validator, runtime provider subscription, live client mapping, game/account access, bridge/device behavior, performance, retention enforcement.  
**RIGHTS:** UNKNOWN / DEFERRED per user instruction; no permission or clearance implied.
