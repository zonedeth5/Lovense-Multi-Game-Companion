# OW2-OUT-002 — Source identity, current availability, and policy gates

**Run / global cycle / module cycle / turn:** 1 / 59 / 47 / 1  
**Date:** 2026-12-11  
**Status:** PARTIAL — DOCUMENTED ELECTRON CONTRACT VERIFIED; LIVE HEALTH NOT RETRIEVED; EXACT RETAIL-CLIENT MAPPING UNKNOWN; LIVE POLICY AUTHORIZATION UNRESOLVED  
**Branch:** `community-development`  
**Evidence classes:** EXTERNAL + DEFINITION. No live runtime observation.

## 1. Source identity

The current official Overwolf Electron supported-game page is explicitly labelled **Overwatch** and is linked from the Electron GEP supported-games navigation. The current Electron type enum defines `Overwatch = 10844`; the general game-list type also distinguishes `OverwatchPublicTestRegion = 21438`. The pinned official Overwolf sample app manifest requests GEP and game-launch events for game ID 10844.

This establishes the canonical Overwolf GEP identity **Overwatch / 10844** and distinguishes the Public Test Region ID. It does **not** explicitly establish that 10844 maps to the user's current Overwatch 2 retail client build. The documentation page uses the game label “Overwatch” and does not state the precise current retail-client executable/version mapping. That mapping remains **UNKNOWN** pending Overwolf confirmation or an explicitly authorized, user-run client identity check.

Sources:
- Electron supported-game page: https://dev.overwolf.com/ow-electron/live-game-data-gep/supported-games/overwatch/
- Electron GEP overview: https://dev.overwolf.com/ow-electron/reference/game-events/
- Type enum: https://github.com/overwolf/ow-electron-packages-types/blob/main/gep-supported-games.d.ts
- General game list: https://github.com/overwolf/ow-electron-packages-types/blob/main/game-list.d.ts
- Pinned official sample manifest: https://github.com/overwolf/events-sample-apps/blob/d9b94954289a7d629502675a70d63f12bcc8e912/overwatch-events-sample-app/manifest.json

## 2. Current Electron-documented surface

The current Electron page lists **seven** feature groups:
`gep_internal`, `game_info`, `match_info`, `kill`, `assist`, `death`, and `roster`.

Documented examples include:
- `gep_internal.version_info`: local/public GEP version info, since GEP 229.0.
- `game_info.game_state` and `game_info.game_mode`, since GEP 229.0.
- `match_info.game_type`, since GEP 252.0; `game_queue_type`, since GEP 256.1.
- `match_info.map`, `pseudo_match_id`, `match_outcome`, `round_outcome`, and `match_id`; the page gives differing introduction versions and caveats. `round_outcome` is documented as Stadium-only.
- Discrete `match_start`, `match_end`, `round_start`, `round_end`, local-player `respawn`, and local-player `revive` events.
- `game_info.battle_tag` is documented. It is not needed for the intended minimal cue contract and must not be collected or logged by default.

This is an official Electron documentation contract, not evidence of local delivery, completeness, production health, or authorization. Do not treat sample payloads as live observations. Keep roster and BattleTag data excluded from the initial module implementation unless a separately reviewed requirement proves necessary.

## 3. Production health retrieval

Official Overwolf guidance documents the per-game endpoint:
`https://game-events-status.overwolf.com/10844_prod.json`

The documented health codes are:
- 0: unsupported
- 1: green
- 2: yellow / partial functionality
- 3: red / unavailable

The provider documentation warns that status updates can lag by approximately ten minutes. A per-game response may include feature-level and key-level states.

**Retrieval attempt on 2026-12-11:** direct open of the exact endpoint returned an internal/inaccessible result in the available web retrieval channel. No HTTP status, JSON body, retrieval timestamp from the endpoint, overall state, feature state, or key state was obtained. Current health therefore remains **NOT_RETRIEVED / NOT_RUN**. The illustrative JSON in Overwolf documentation is not current evidence.

### Safe user-run fallback

Added `poc/gep-status-probe/`:
- `probe.py`: fixed-URL, read-only HTTPS probe for public game ID 10844 health JSON.
- `test_probe.py`: five offline payload-validation tests.
- `README.md`: run instructions and safety boundary.

The probe:
- Uses only the public status endpoint, no credentials/cookies.
- Has an 8-second timeout and 1 MB response cap.
- Preserves the raw parsed JSON and retrieval timestamp in its output.
- Does not inspect processes, launch the game, discover local clients, subscribe to GEP, capture screen/audio, or contact the bridge/device.
- Does not prove local client compatibility or event delivery.

Run on Windows PowerShell:
```powershell
py -3 modules/overwatch-2/poc/gep-status-probe/probe.py --output .\ow2-gep-health.json
```

Run from the probe directory, or adjust the relative path. Preserve the output file unedited if returning it for review.

The five committed parser tests were executed from an exact temporary copy of the newly committed probe and test contents; **5/5 passed**. These are offline schema/validation tests only; the network request was not executed.

## 4. Blizzard policy disposition

Reviewed the current accessible Blizzard EULA and Overwatch 2 Defense Matrix material:
- EULA language prohibits unauthorized cheats that influence/facilitate gameplay for advantage, bots/automated game control, hacks/unauthorized software access or modification, and unauthorized software used in connection with the Platform that changes or facilitates gameplay/functionality. It also addresses unauthorized data mining and leaves allowance for certain third-party UIs to Blizzard's discretion.
- Overwatch 2 Defense Matrix material discusses unapproved peripherals/software and third-party software that reads/processes game information to provide automation or exploitive information for an advantage.
- Blizzard's older Overwatch third-party-software statement gives examples of hidden enemy position, health, ability-use, and Ultimate-readiness information as competitive-integrity violations.

These sources strongly support excluding enemy/tactical information, automation, process access, memory reads, injection, hooks, traffic interception, and any feature that creates an unfair advantage. They do **not** expressly decide whether this exact product's passive, documented GEP source plus user-configured, self-event-only external haptic cues are authorized. The third-party-UI discretion clause is not an authorization for this app or output.

**Disposition:** live game-derived haptics remain **LIVE_DISABLED** pending authoritative written clarification. Manual/offline design can continue without reading game data or actuating a device. The user-submittable Blizzard request exists but has not been sent; no response is available.

Sources:
- https://www.blizzard.com/en-us/legal/bfbbb648-bcc6-4b78-a5c7-e2fe20c135df/blizzard-end-user-license-agreement
- https://overwatch.blizzard.com/en-us/news/24173281/
- https://us.forums.blizzard.com/en/overwatch/en/overwatch/t/unauthorized-third-party-software/213220

## 5. Gate matrix

| Gate | Status | Evidence / next action |
|---|---|---|
| Canonical Overwolf GEP ID | VERIFIED | Official Electron enum and sample; Overwatch = 10844 |
| Separate Public Test Region ID | VERIFIED | General game list; 21438 |
| Current Electron documentation surface | VERIFIED | Seven feature groups and field/event examples documented |
| Exact Overwatch 2 retail-client mapping | UNKNOWN | Obtain explicit Overwolf confirmation or separately authorized user-run client mapping |
| Current production health | NOT_RETRIEVED | User-run probe output required |
| Local GEP version | NOT_RUN | Not inspected; no local client access |
| Actual event delivery | NOT_AUTHORIZED / NOT_RUN | Requires separate explicit authorization and safe test plan |
| Blizzard authorization for exact GEP-to-haptic use | BLOCKED / UNKNOWN | User submission and written answer required |
| Hidden/tactical information | REJECTED | Excluded from scope |
| Device/bridge operation | NOT_RUN | Shared bridge contract and explicit authorization remain required |

## 6. Acceptance and next action

OW2-OUT-002 remains **OPEN**. Its bounded documentation subtask is complete, but live availability and exact retail-client mapping are not verified. Do not mark the parent complete.

Next action: obtain the timestamped public health JSON using the provided probe. Separately, keep exact retail-client mapping and written policy clarification open. No live game/client/provider/bridge/device action is authorized by this artifact.
