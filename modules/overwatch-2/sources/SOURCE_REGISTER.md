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
| OW2-SRC-007 | Overwolf, "Game events status health", https://dev.overwolf.com/ow-native/live-game-data-gep/game-events-status-health/ | Current feature availability/health monitoring. | EXTERNAL | Endpoint not queried in this bootstrap; current status NOT_RUN. |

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
