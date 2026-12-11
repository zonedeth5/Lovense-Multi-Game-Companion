# Overwatch 2 Source Register

**Module:** MOD-OW2  
**Retrieved:** 2026-12-10  
**Policy:** Official primary sources first; event availability and publisher permission are separate gates.

| ID | Source | Exact use | Evidence class | Status / limitation |
|---|---|---|---|---|
| OW2-SRC-001 | Overwolf, "Overwatch Game events", https://dev.overwolf.com/ow-native/live-game-data-gep/supported-games/overwatch/ | Documents GEP feature groups: gep_internal, game_info, match_info, kill, assist, death, roster; detailed game/match info fields. | EXTERNAL | Retrieved 2026-12-10. Page title says "Overwatch", not explicitly "Overwatch 2". Exact product/game ID mapping and current availability not confirmed. |
| OW2-SRC-002 | Overwolf, "Real-time Game Events (GEP)", https://dev.overwolf.com/ow-native/live-game-data-gep/various-external-api-for-games-stats/ | Describes real-time events vs persistent info updates, required feature registration, listeners, event-status endpoints, and availability changes. | EXTERNAL | Retrieved 2026-12-10. Events are not stored; late registration can cause missing data; features can be temporarily unavailable. |
| OW2-SRC-003 | Overwolf, "overwolf.games.events API", https://dev.overwolf.com/ow-native/reference/games/events/ | API methods, callbacks, event listeners, payload shapes, and feature subscription semantics. | EXTERNAL | Retrieved 2026-12-10. Exact runtime/provider versions must be pinned before implementation. |
| OW2-SRC-004 | Blizzard, "End User License Agreement", https://www.blizzard.com/en-us/legal/08b946df-660a-40e4-a072-1fbde65173b1/blizzard-end-user-license-agreement | Prohibitions on unauthorized cheats/bots/hacks, gameplay-facilitating software, data mining, and unauthorized connections. | EXTERNAL | Retrieved 2026-12-10. Legal/policy interpretation is not made here; exact use needs review. |
| OW2-SRC-005 | Blizzard Overwatch forum, "Unauthorized Third-party Software", https://us.forums.blizzard.com/en/overwatch/en/overwatch/t/unauthorized-third-party-software/213220 | Publisher representative states competitive-integrity concern for third-party apps supplying enemy position, health, ability use, or ultimate readiness. | EXTERNAL | Dated 2018-09-19; useful specific warning, but older than current game build. Treat as supporting policy evidence, not current standalone authorization. |
| OW2-SRC-006 | Blizzard, "Defense Matrix — Keeping Overwatch 2 Fair and Fun", https://overwatch.blizzard.com/en-us/news/24173281/ | Current-era Overwatch 2 anti-cheat/third-party software context; discusses unapproved peripherals/software and third-party software reading and processing game information for advantage. | EXTERNAL | Retrieved 2026-12-10. Exact scope for this companion's user-configured haptics remains unresolved. |
| OW2-SRC-007 | Overwolf, "Game events status health", https://dev.overwolf.com/ow-native/live-game-data-gep/game-events-status-health/ | Current feature availability/health monitoring. | EXTERNAL | Endpoint documented; exact production status query for ID 10844 attempted 2026-12-11 but retrieval failed in available web channel. Current feature status NOT_RUN. |
| OW2-SRC-008 | Overwolf, `ow-electron-packages-types/gep-supported-games.d.ts`, https://github.com/overwolf/ow-electron-packages-types/blob/main/gep-supported-games.d.ts | Canonical GEP supported-game enum; defines `Overwatch = 10844`. | EXTERNAL | Fetched from official Overwolf GitHub repository; blob `40c0d9ff95a6937b1a9f8c6ee2752e608fb8c1ff`; retrieved 2026-12-11. Does not explicitly say Overwatch 2 retail-client mapping. |
| OW2-SRC-009 | Overwolf, `ow-electron-packages-types/game-list.d.ts`, https://github.com/overwolf/ow-electron-packages-types/blob/main/game-list.d.ts | Cross-checks Overwolf game ID and distinguishes Overwatch from Overwatch Public Test Region. | EXTERNAL | Defines `Overwatch = 10844` and `OverwatchPublicTestRegion = 21438`; blob `c1d8414b4dbe6446659a42e7ad10659f41e30faf`; retrieved 2026-12-11. |
| OW2-SRC-010 | Overwolf, `events-sample-apps/overwatch-events-sample-app/manifest.json`, https://github.com/overwolf/events-sample-apps/blob/d9b94954289a7d629502675a70d63f12bcc8e912/overwatch-events-sample-app/manifest.json | Official consumer sample requests GEP and launch events for game ID 10844. | EXTERNAL | Pinned commit `d9b94954289a7d629502675a70d63f12bcc8e912`; blob `43183b20d9edd91af3fd41bf6a035f94b02ee89c`; retrieved 2026-12-11. Sample proves Overwolf's intended ID usage, not current event uptime or exact Overwatch 2 retail-client compatibility. |

| OW2-SRC-011 | Blizzard, "Blizzard End User License Agreement", https://www.blizzard.com/en-us/legal/bfbbb648-bcc6-4b78-a5c7-e2fe20c135df/blizzard-end-user-license-agreement | Current accessible EULA clauses on cheating/gameplay facilitation, bots, hacks, data mining, third-party UI discretion, and unauthorized connections. | EXTERNAL | Retrieved 2026-12-10. Accessible extract does not expose a clear effective/revision date; recheck before live-use decisions. The third-party-UI exception does not identify Overwolf or this companion. |
| OW2-SRC-012 | Blizzard Entertainment, "Defense Matrix – Keeping Overwatch 2 Fair and Fun for Every Player", https://overwatch.blizzard.com/en-us/news/24173281/ | Overwatch 2-specific explanation of third-party software that reads/processes game information and provides automation or exploitive information for advantage. | EXTERNAL | Retrieved 2026-12-10. The article addresses cheating/advantage and does not expressly decide non-competitive haptic feedback. |
| OW2-SRC-013 | Tom Powers / Blizzard, "Unauthorized Third-party Software", https://us.forums.blizzard.com/en/overwatch/en/overwatch/t/unauthorized-third-party-software/213220 | Overwatch-specific examples: enemy position, enemy health, enemy ability use, and Ultimate readiness as competitive-integrity violations. | EXTERNAL | Published 2018-09-19. Older policy statement; supporting context only, not standalone authorization for or prohibition of this companion's exact use. |

## Findings and open questions
1. Overwolf publicly documents an Overwatch GEP surface with match, kill, assist, death, and roster feature groups.
2. Overwolf says GEP events are real-time and not stored; info updates are queryable state. Subscription timing matters.
3. Feature availability can change due to game updates, publisher requests, or data reliability issues. A source adapter must expose degraded/unavailable states.
4. Blizzard's policy language creates a hard review gate for any third-party software that facilitates gameplay or supplies competitive advantage. Do not infer that a passive or external source is automatically permitted.
5. No claim is made that GEP currently provides the exact desired Overwatch 2 data or that Lovense haptic outputs are authorized.

## Next source work
- Confirm the Overwolf supported-game identifier and current Overwatch 2 GEP feature status from official endpoints.
- Review all event payload fields actually needed; minimize roster and account identifiers.
- Obtain authoritative policy clarity for any proposed live haptic mapping before enabling it.
- Keep all tests synthetic until the joint verification gate is separately approved.


## Cycle 43 source identity update

- Verified official Overwolf GEP canonical ID: `Overwatch = 10844` (OW2-SRC-008; OW2-SRC-009).
- Official Overwolf consumer sample also requests ID `10844` for GEP and launch events (OW2-SRC-010).
- `OverwatchPublicTestRegion = 21438` is a distinct identifier; do not substitute it for the main Overwatch GEP ID.
- Exact mapping from canonical Overwatch ID 10844 to the current Overwatch 2 retail client remains UNKNOWN; sources use the label "Overwatch" without an explicit retail-client/version statement.
- The documented production status endpoint for 10844 could not be read through the available retrieval channel. Current state and per-feature states remain NOT_RUN; the sample health JSON in docs is not evidence of present status.

## Full-text literature intake — 2026-12-11

| ID | Source | Exact use | Evidence class | Status / limitation |
|---|---|---|---|---|
| OW2-SRC-014 | Granados, Canare, Vangsness (2024), “Level-Up! Comparing accessibility features based on gameplay performance,” *Journal of Accessibility and Design for All*, 14(2), 1–15. https://doi.org/10.17411/jacces.v14i2.400 | Full-text external evidence on visual/haptic accessibility cue conditions, workload, measured performance, and subjective efficacy in a custom 3D TPS. | EXTERNAL | Full text inspected 2026-12-11; accepted 2024-02-19, published 2024-11-11. Study: 39 hearing + 4 hard-of-hearing participants. Not Overwatch 2, not GEP/Lovense, and not evidence of Blizzard authorization or competitive-play safety. CC BY-NC 4.0 stated in article. Detailed note: sources/OW2-LIT-001_LEVEL_UP_ACCESSIBILITY.md. |

The article's results are relevant only as an external accessibility-design source. Its small hard-of-hearing subgroup and simple custom TPS constrain generalization. Do not import its reported numerical effects as Overwatch acceptance thresholds.

| OW2-SRC-015 | Overwolf Electron, “Overwatch Game events”, https://dev.overwolf.com/ow-electron/live-game-data-gep/supported-games/overwatch/ | Current Electron-specific supported-game page and documented feature groups, info keys, and events for canonical Overwatch GEP identity. | EXTERNAL | Retrieved 2026-12-11. Lists seven feature groups and GEP version gates. Page label is “Overwatch”; exact current Overwatch 2 retail-client mapping remains UNKNOWN. Current endpoint health was not retrieved. Detailed review: SOURCE_IDENTITY_AND_AVAILABILITY_CYCLE47.md. |


| OW2-SRC-016 | Singh and Ray, “Improving Token-based Object Detection with Video,” arXiv:2506.22562v2 (2025-08-20), published in IEEE Access; https://arxiv.org/abs/2506.22562; DOI 10.1109/ACCESS.2025.3596215 | Full-text external method evidence for variable-length temporal tracklets, absent/occluded states, sliding windows, and temporal fusion; used only to design a matched offline comparison. | EXTERNAL | Full text inspected 2026-12-11. Datasets are ACAD/IPSC/UA-DETRAC, not Overwatch. Authors report no significant and consistent advantage across all experiments and identify compute/batch-size bottlenecks. No local replication or Overwatch transfer claim. Detailed note: sources/OW2-LIT-002_VIDEO_OBJECT_DETECTION.md. |


| OW2-SRC-017 | Blizzard Entertainment, “Overwatch Retail Patch Notes – December 8, 2026,” https://overwatch.blizzard.com/en-us/news/patch-notes/live/2026/12/ | Current retail patch chronology: Season 6: Chasing Shadows, Hudson hero addition, Blizzard World rework, and hero/ability changes. Used to anchor the December 2026 snapshot only. | EXTERNAL | Retrieved 2026-12-11. Patch notes are not screenshots, a complete VFX inventory, or proof that every balance change alters visuals. Other months remain unaudited in EXP-OW2-001. |
