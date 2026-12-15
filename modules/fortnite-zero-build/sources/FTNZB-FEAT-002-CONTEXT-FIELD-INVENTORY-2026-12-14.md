# Fortnite Zero Build — Mode, Playlist, and Map Context Field Inventory

**Record:** FTNZB-FEAT-002.a  
**Run / global cycle / turn:** Run 2 / Global Cycle 91 / Turn 1  
**Date:** 2026-12-14  
**Status:** COMPLETE_FOR_SOURCE_INVENTORY; FEATURE IMPLEMENTATION NOT_RUN  
**Scope:** Documented Fortnite Battle Royale Zero Build GEP context fields only  
**Evidence classes:** EXTERNAL (official provider documentation), OBSERVATION (repository source mirror), DERIVATION (field authority and privacy boundaries)  
**Rights:** UNKNOWN / DEFERRED per user instruction; no permission or clearance inferred

## 1. Purpose and boundary

This note inventories source-documented context fields that could describe a Fortnite Zero Build session, playlist, phase, or map. It does not implement collection, infer missing context, establish current runtime support, or authorize any event-to-command mapping.

The authoritative source for provider field names and documented semantics is the current Overwolf Electron Fortnite supported-game page. Its content is dynamic and exposes no immutable revision. The project mirror is a dated snapshot, not a guarantee of future behavior.

**Provider identity:** Fortnite GEP game ID `21216`. This is source identity, not proof of local client mapping or current provider availability.

## 2. Mode identity — authoritative fields

| Field | Documented values / minimum | Authority | Rule |
|---|---|---|---|
| `game_info.build_mode` | `Zero`, `Build`; listed since GEP 298.0 | PRIMARY mode discriminator | `Zero` positively confirms Zero Build; `Build` rejects this module. If present, it takes precedence over playlist hints. Conflicts with a playlist value produce UNKNOWN/ABSTAIN and a diagnostic. |
| `match.match_info.mode` | Examples include `playlist_nobuildbr_solo`, `playlist_nobuildbr_squad`, generic `solo`, `duo`, `squad`, and many rotating playlist strings; documented since GEP 110.0 | SECONDARY, exact allowlist only | Only the currently reviewed exact no-build playlist values may establish Zero Build when `build_mode` is absent. Generic team-size values never distinguish Build from Zero Build. New, changed, stale, or unrecognized strings remain UNKNOWN. |

The existing Zero Build event taxonomy v1.0.0 records the two exact no-build playlist examples as the current fallback allowlist. The provider warns that playlists rotate with seasons and patches; the allowlist must be reviewed against the current official page before any update. A mnemonic or display label is not a substitute for the exact authoritative mode field.

## 3. Optional descriptive context — non-authoritative

| Field | Official documentation example / semantics | Proposed treatment | Limitation |
|---|---|---|---|
| `game_info.game_type` | Example: `Creative` | Context-only descriptor; never mode proof | Example values are not a complete enum. Creative must not be conflated with Zero Build Battle Royale. |
| `game_info.title_mnemonic` | Example: `set_nobuild_playlists` | Context-only diagnostic hint | A mnemonic is not authoritative mode evidence; no inference from its text. |
| `game_info.game_title` | Example title string | Optional display/context only if a future user-visible requirement justifies it | User-facing title may be mutable, localized, or refer to Creative content. Never use for mode identity. |
| `game_info.is_ranked` | Boolean; listed since GEP 298.0 | Optional ranked/unranked context only | Does not prove Zero Build; no ranked feature behavior is defined here. |
| `game_info.phase` | `lobby`, `loading_screen`, `airfield`, `aircraft`, `freefly`, `landed`, `replay`; listed since GEP 110.0 | Optional coarse lifecycle context | Phase is not mode proof, match identity, or routable event. Use only when fresh and tied to the current provider generation. |
| `match_info.map` via `map` feature | “Name of the current played map”; example `Creative_NoApollo_Terrain`; no minimum version exposed in the current page extract | Candidate context-only string, nullable | Current docs' example is Creative. Availability/meaning for Zero Build Battle Royale is not established by an observed payload; do not assume a value exists or identifies the BR island. |
| `match_info.creative_map` via `map` feature | Creative-map metadata may include `map_id`, `title`, and `version` | EXCLUDE from Zero Build Battle Royale context | Explicitly Creative-oriented metadata. Never use Creative island IDs/titles as BR map identity or mode evidence. |

No current BR island identifier, authoritative BR map version, or stable map-name enumeration was found in the inspected official GEP page. The source contract does not establish that the generic map field is populated for the Zero Build Battle Royale playlist.

## 4. Excluded context and privacy boundary

The provider catalog is broader than this feature. The following are not part of the proposed Zero Build context record:

- `match_info.sessionID`, `matchID`, `pseudo_match_id`, `userID`, `ticketID`, `partyID`: identifiers; do not copy into context metadata.
- `match_info.roster`, `team.nicknames`, `game_info.party_players`, `game_info.player_rank`: player/party-linked information outside the minimal context requirement.
- `location.location`, `location.bus_line`, `match_info.storm_info`, `match_info.skirmish`: spatial/tactical data; excluded from this context feature. The provider explicitly says bus-line information is disabled in tournament mode in compliance with Fortnite ToS.
- `match_info.message_feed`, generic events, emote data, and free text: not map/mode context; raw text is not copied.
- `creative_map`: Creative-only metadata; not a Zero Build BR map identity.
- Any unknown field, undocumented endpoint, replay parser, or external playlist database: no inference or collection is authorized by this inventory.

The feature does not need coordinates, player identities, party/session IDs, roster, combat/spatial state, or raw provider payloads to report a coarse mode/playlist/map context.

## 5. Proposed minimal normalized context shape

This is a design sketch only; it is not an approved runtime schema or implementation.

- `mode_status`: `CONFIRMED_ZERO_BUILD`, `REJECTED_BUILD_MODE`, `UNKNOWN`, or `CONFLICT`.
- `mode_evidence_kind`: `BUILD_MODE`, `ALLOWLISTED_PLAYLIST`, or `NONE`.
- `playlist_class`: a stable project-owned class derived only from an exact reviewed source value (for example `ZERO_BUILD_SOLO` or `ZERO_BUILD_SQUAD`); otherwise `UNKNOWN`.
- `phase`: allowlisted coarse phase or `UNKNOWN`.
- `ranked`: `true`, `false`, or `UNKNOWN`; absent/unsupported values remain unknown.
- `map_label`: optional untrusted source string, bounded and treated as display-only; do not use for classification, routing, or matching until BR-specific support is established.
- `source_generation`, source timestamp/freshness, and provenance reference: references to existing provenance/lifecycle authorities, not duplicated state.

All fields remain non-routable context. They do not create an event, authorization, target, command, or bridge request.

## 6. Fail-closed and freshness rules

1. Require game ID 21216 and the existing lifecycle/provenance checks.
2. If current-generation `build_mode` is present, accept only exact `Zero` or `Build`; malformed values are UNKNOWN.
3. If `build_mode` is absent, accept only an exact currently reviewed no-build playlist allowlist value; generic `solo`, `duo`, `squad`, mnemonic/title text, `game_type`, map label, or phase cannot establish Zero Build.
4. If explicit build mode and playlist disagree, return CONFLICT/ABSTAIN; do not resolve by confidence or majority vote.
5. Stale, prior-generation, timestamp-uncertain, malformed, or missing required identity evidence yields UNKNOWN/ABSTAIN.
6. Unknown/new playlist strings and changed provider field semantics require source re-review and a versioned allowlist update.
7. Map/phase/ranked values remain optional, context-only, and must not make an otherwise unconfirmed mode appear confirmed.
8. Do not persist raw provider payloads or identifiers. Do not infer a map from coordinates, title mnemonic, Creative metadata, replay parsing, or external datasets.

## 7. Source provenance

**S1 — Official provider schema:** Overwolf Developers, “Fortnite — Supported Game Events,” https://dev.overwolf.com/ow-electron/live-game-data-gep/supported-games/fortnite/ — retrieved 2026-12-14. Dynamic page; no immutable page revision exposed. Used for the 18 feature groups, `game_info` fields and examples, `match.match_info.mode` examples and rotation caveat, `phase`, `location`, and `map`/Creative map descriptions.

**S2 — Official API lifecycle:** Overwolf Developers, “Overview — Electron APIs / GEP,” https://dev.overwolf.com/ow-electron/reference/Overwolf-electron-APIs/gep/Overview/ — retrieved 2026-12-14. Used only for feature registration and the distinction between discrete game events and persistent info updates; no runtime subscription was made.

**S3 — Project source mirror:** `sources/PROVIDER_CATALOG_MIRROR_v1.0.md`, v1.0.0, Git blob `436416bc8418c0f452ef942f7284789b06b740fc`; retrieved 2026-12-14. A dated inventory derived from S1/S2, not an independent authority.

**S4 — Existing Zero Build taxonomy:** `architecture/contracts/ZERO_BUILD_EVENT_TAXONOMY_v1.0.0.md`, Git blob `720b688ca1b4607775a518a3170ccf962eda6f52`. Existing mode precedence and exact playlist allowlist were reused, not broadened.

**Literature pass:** A bounded arXiv search for Fortnite playlist/map/context metadata did not identify a relevant full-text paper capable of establishing provider field semantics. Returned papers addressed unrelated computer-vision/game contexts. No paper intake or external research claim was added; official provider documentation is the controlling source for this API-field inventory.

## 8. Acceptance and limitations

| Criterion | Result |
|---|---|
| Official current Electron Fortnite page retrieved and cited | PASS |
| Official Electron GEP overview retrieved and cited | PASS |
| Exact documented field names and values recorded | PASS |
| Mode identity separated from descriptive context | PASS |
| Dynamic playlist and version limitations retained | PASS |
| Creative-only and sensitive/spatial fields excluded | PASS |
| Unknown/stale/conflicting values fail closed | PASS |
| Exact source provenance and retrieval date | PASS |
| Relevant full-text arXiv paper identified | NOT_FOUND_IN_BOUNDED_SEARCH; not applicable to provider field semantics |
| Runtime/provider subscription/payload validation | NOT_RUN |
| Current BR map value availability | UNKNOWN / NOT_VERIFIED |
| Feature implementation and tests | NOT_RUN |
| Rights/policy clearance | UNKNOWN / DEFERRED |

**Disposition:** FTNZB-FEAT-002.a is complete for source inventory and field-authority analysis only. Parent FTNZB-FEAT-002 remains open. A separate design approval and later implementation/test slices are required before any context collection or user-visible behavior is added.
