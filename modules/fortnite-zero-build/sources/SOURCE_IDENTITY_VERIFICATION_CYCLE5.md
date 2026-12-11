# Fortnite Zero Build — Source Identity and Field Verification (Cycle 5)

**Task:** FTNZB-SRC-002  
**Run / global cycle / module cycle / turn:** Run 1 / 55 / 5 / 2  
**Branch:** community-development  
**Verification date:** 2026-12-10  
**Evidence classes:** EXTERNAL, OBSERVATION (public repository fetch metadata only)  
**Disposition:** DOCUMENTED_IDENTITY_VERIFIED; DOCUMENTED_FIELDS_VERIFIED; CURRENT_PRODUCTION_HEALTH_UNAVAILABLE; LOCAL_RUNTIME_MAPPING_NOT_RUN.

## 1. Identity cross-check

| Evidence | Exact observation | Provenance | Result / limitation |
|---|---|---|---|
| Overwolf Electron Fortnite GEP supported-game page | The page identifies the Fortnite GEP game ID as `21216` in field examples and lists Fortnite-specific supported feature groups. | https://dev.overwolf.com/ow-electron/live-game-data-gep/supported-games/fortnite/ — retrieved 2026-12-10. | DOCUMENTED_IDENTITY_VERIFIED. Documentation identity only. |
| Official Overwolf Electron type enum | `kGepSupportedGameIds.Fortnite = 21216`. | https://github.com/overwolf/ow-electron-packages-types/blob/main/gep-supported-games.d.ts — fetched 2026-12-10; Git blob SHA `40c0d9ff95a6937b1a9f8c6ee2752e608fb8c1ff`. | INDEPENDENT_CODE_REFERENCE_CORROBORATION. Branch `main` is mutable; blob SHA is the retrieved file identity, not a pinned release/commit. |
| Official Overwolf Fortnite sample manifest | `data.game_targeting.game_ids=[21216]`, `game_events=[21216]`, and launch event game_ids=[21216]. | https://github.com/overwolf/events-sample-apps/blob/master/fortnite-sample-app/manifest.json — fetched 2026-12-10; Git blob SHA `22cc5bd9036825405d98b702118b3b88df8855c0`. | SAMPLE_CONFIGURATION_CORROBORATION. Branch `master` is mutable; a sample manifest is not a production health or runtime test. |
| GEP environment lifecycle | Overwolf says Electron GEP support is rolled out per game; not all games are necessarily in PROD; DEV games can be transferred to PROD on request. | https://dev.overwolf.com/ow-electron/live-game-data-gep/live-game-data-gep-intro/ and https://dev.overwolf.com/ow-electron/live-game-data-gep/supported-environment/ — retrieved 2026-12-10. | ENVIRONMENT_DEPENDENT. Supported-game page alone does not prove PROD deployment. |

**Identity conclusion:** the official Overwolf documentation, official type enum, and official sample manifest all identify Fortnite as GEP game ID 21216. This is sufficient to verify the *documented provider identifier*. It does not identify the user's installed retail client, prove a local GEP connection, or establish event delivery.

## 2. Documented feature groups

The current Overwolf Electron Fortnite page lists these 17 feature groups:

`gep_internal`, `game_info`, `kill`, `killed`, `killer`, `revived`, `death`, `assist`, `match`, `match_info`, `rank`, `me`, `phase`, `location`, `team`, `items`, `counters`, `map`.

This is the provider documentation's feature list, not a guarantee that every feature or key is currently healthy or available in PROD. Per-feature health is a separate runtime property. Source: Fortnite supported-game page, Available Features section.

## 3. Field-level contract relevant to Zero Build

| Feature / key | Documented type/meaning | Minimum GEP version shown | Zero Build relevance | Implementation disposition |
|---|---|---:|---|---|
| `game_info.build_mode` | Game-info update; example values `Zero` and `Build`; explicitly described as indicating Build vs No-Build selection. | 298.0 | Primary documented mode discriminator. | Accept only exact documented `Zero` as positive Zero Build evidence and exact `Build` as Build. Missing/unknown/conflicting/stale values -> UNKNOWN/ABSTAIN. |
| `match.match_info.mode` | Match-info update; page examples include `playlist_nobuildbr_solo` and `playlist_nobuildbr_squad`, as well as generic and other playlist values. | 110.0 | Secondary documented playlist discriminator. | Treat only the exact documented no-build examples as positive candidates; not a complete or permanent enum. Generic `solo`, `duo`, `squad` are ambiguous. |
| `match.matchStart`, `match.matchEnd` | Discrete events with null payload; match started/ended. | 110.0 | Match lifecycle boundary, not a mode discriminator. | May reset/close local match context; never infer Zero Build from these events alone. |
| `gep_internal.gep_internal` | Game-info update example includes local/public provider version and update status. | 143.0 | Potential runtime-version observability. | Treat as provider-version metadata if supplied; no local value has been observed. |
| `phase.phase` | Game-info state examples include lobby, loading_screen, airfield, aircraft, freefly, landed, replay. | 110.0 | Context/lifecycle only. | Do not treat phase as a mode discriminator. |
| `kill.kill`, `kill.knockout`, `kill.hit` | Discrete events for local player actions; `hit` example's `isHeadshot` is deprecated and always false. | 110.0 | Not needed for Zero Build classification. | Exclude from minimum profile-detection path; do not rely on deprecated headshot value. |
| `death.death`, `death.knockedout` | Documented death/knockout events. | 110.0 (page table) | Gameplay events, not mode proof. | Separate future event-mapping task; do not use to infer mode. |
| `game_info.game_type`, `game_info.game_title`, `game_info.title_mnemonic`, `game_info.is_ranked` | Context updates; examples include Creative game type and `set_nobuild_playlists` title mnemonic. | 260.0 for first three; 298.0 for is_ranked | Context only; mnemonic/title can be misleading outside a full match classification. | Never sufficient alone for Zero Build classification. |

**Source caveat:** Overwolf explicitly warns that Fortnite playlist values rotate with seasons and patches and that event data is not fully reliable in Creative mode. The page's examples are not a closed enum or a guarantee that each value is active today. Current source page lists additional features and keys beyond this Zero Build-relevant subset; this artifact is not claiming a complete field-by-field transcription of all 17 features.

## 4. Availability verification

### Public production health endpoint

The official documentation specifies the per-game production endpoint pattern:

`https://game-events-status.overwolf.com/[Game ID]_prod.json`

For Fortnite, the documented target is:

`https://game-events-status.overwolf.com/21216_prod.json`

A public retrieval attempt from this research session returned an access/tool error (2026-12-10). No response body, HTTP status code, JSON health state, feature state, or key state was obtained. Therefore:

- Fortnite current production health: UNKNOWN / NOT_RETRIEVED.
- Per-feature/key health: UNKNOWN / NOT_RETRIEVED.
- A documentation example showing game_id 21216 with state 1 is illustrative and is not a current observation.
- The status documentation warns that server status may lag real-time state by approximately 10 minutes.
- A future successful status response must be timestamped and retained as a time-bounded observation, not a durable compatibility claim.

### Local/runtime availability

NOT_RUN / NOT_AUTHORIZED:
- No Overwolf client discovery or process inspection.
- No Fortnite launch or account interaction.
- No local GEP version read.
- No feature registration or event subscription.
- No retail-client identity mapping.
- No event capture or bridge/device output.

A public provider-health endpoint is not a substitute for local runtime verification.

## 5. Source discrepancies and version control

- Use the Overwolf Electron documentation path for the intended Electron application contract. Do not silently mix the older Native page's examples/schema with Electron event shapes.
- The provider page is dynamic and does not expose a fixed release identifier in the retrieved page. Record retrieval date and re-check before implementation.
- The type enum and sample manifest are on mutable Git branches. Blob SHAs above identify the fetched file contents; implementation should pin an immutable commit/tag before depending on those files.
- GEP feature minimum versions are not the same thing as the installed provider version. The local installed version remains UNKNOWN.
- The supported-environments page explains DEV/PROD separation but its rendered content in this retrieval did not expose a machine-readable Fortnite row. Thus Fortnite's current environment assignment remains UNKNOWN.

## 6. Acceptance of this bounded task

| Criterion | Result |
|---|---|
| Provider identifier cross-checked against official docs | PASS |
| Official enum corroborates game ID | PASS |
| Official sample manifest corroborates game ID | PASS |
| Zero Build field names, values, and minimum versions recorded | PASS |
| Match lifecycle event names and version recorded | PASS |
| Provider feature-group list recorded | PASS |
| Current PROD health established | FAIL / NOT_RETRIEVED |
| Per-feature health established | FAIL / NOT_RETRIEVED |
| Local runtime/client mapping established | NOT_RUN |
| Live event delivery established | NOT_RUN |

**Bounded result:** FTNZB-SRC-002 may be marked complete for *documented identity and documented field verification only*. Current production health, per-key availability, local runtime mapping, live event delivery, and publisher permission remain separate open gates. No live test or device operation is authorized by this artifact.
