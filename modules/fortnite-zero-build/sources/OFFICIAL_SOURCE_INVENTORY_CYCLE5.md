# Fortnite Zero Build — Official Source Inventory (Cycle 5)

**Task:** FTNZB-SRC-001  
**Run / cycle / turn:** Run 1 / Global Cycle 54 / Fortnite Module Cycle 5 / Turn 1  
**Scope:** Fortnite Battle Royale Zero Build; official Epic and Overwolf sources only  
**Retrieval date:** 2026-12-10  
**Evidence class:** EXTERNAL (documented claims); no live/provider/client validation  
**Status:** Inventory complete for the bounded documentation task; policy and runtime questions remain open.

## 1. Source inventory

| ID | Publisher / source | URL | Version / date | Relevant content | Scope and limitations |
|---|---|---|---|---|---|
| SRC-FTNZB-001 | Overwolf Developers — Fortnite supported-game GEP page | https://dev.overwolf.com/ow-electron/live-game-data-gep/supported-games/fortnite/ | Dynamic documentation; no page revision/version date exposed; accessed 2026-12-10. Field minimum: `game_info.build_mode` since GEP 298.0. | Lists Fortnite feature groups; examples use gameId 21216; documents `game_info.build_mode` values `Zero` and `Build`; shows `match.match_info.mode` examples including `playlist_nobuildbr_solo` and `playlist_nobuildbr_squad`. | Documents provider field semantics/examples, not current production availability, runtime version, field freshness, retail-client mapping, Epic approval, or haptic compatibility. Mode values can rotate/change with patches and seasons; Creative event data is described as not fully reliable. |
| SRC-FTNZB-002 | Overwolf Developers — GEP overview / live game data | https://dev.overwolf.com/ow-native/live-game-data-gep/live-game-data-gep-intro/ | Dynamic documentation; accessed 2026-12-10. | Distinguishes discrete game events from persistent game-info updates; discrete events are not stored and require an active listener; GEP Electron support is rolled out per game; not all games are necessarily in PROD; developer may need DevRel transition to PROD. | General provider lifecycle/deployment guidance, not a Fortnite-specific current PROD assertion or a local client test. |
| SRC-FTNZB-003 | Overwolf Developers — Verifying events for your app | https://dev.overwolf.com/ow-electron/live-game-data-gep/verifying-events-for-your-app/ | Dynamic documentation; accessed 2026-12-10. | Defines health 0=unsupported, 1=green, 2=yellow/partial, 3=red/unavailable; documents all-games and per-game production status endpoints; warns status updates may lag real-time status by approximately 10 minutes. | Health sample JSON is illustrative. A live endpoint response would be a time-bound observation, not a durable guarantee. No endpoint measurement was made for this inventory task. |
| SRC-FTNZB-004 | Epic Games Support — Will I be banned if I use third-party software with Fortnite? | https://www.epicgames.com/help/c-35915197/c-37330187/a15028164?lang=en-US | Current support article; accessed 2026-12-10. | Epic Support says it cannot determine or disclose whether a specific third-party program can lead to a Fortnite ban; third-party software is not officially supported and is used at the user's risk. | Does not decide this application's exact read-only GEP-to-external-haptic use. It is not an approval or a categorical ban finding. |
| SRC-FTNZB-005 | Epic Games — Terms of Service | https://legal.epicgames.com/epicgames/tos?lang=en-US | Last updated and effective 2026-09-10; accessed 2026-12-10. | Section 4 prohibits cheats, tampering/modifying/disabling/disrupting/circumventing Gameplay Integrity Tools or Licensed Products, and bot software/services automating use of Licensed Products. | Public text does not expressly classify this proposed read-only observation plus external haptic output. No legal conclusion or permission is inferred. The exact application and its behavior require authoritative clarification before live use. |
| SRC-FTNZB-006 | Overwolf — Developer Terms and Conditions | https://legal.overwolf.com/docs/overwolf/developers/developer-terms/ | Last updated 2026-11-15; accessed 2026-12-10. | Terms govern use of Overwolf Platform/API; section 4.1.12 restricts undocumented Platform API access absent prior written permission. Sections 2.5–2.6 impose a monetization requirement on applications submitted for distribution on the Overwolf Platform, effective 2026-11-01, with a transition rule for previously distributed apps. | Platform API/distribution terms are relevant if the project uses those services or distributes through Overwolf. The monetization condition is conditional on Overwolf-platform distribution; it is not a requirement for a private/offline prototype by itself. Does not establish Epic permission. |
| SRC-FTNZB-007 | Overwolf GitHub — GEP supported game IDs type definition | https://github.com/overwolf/ow-electron-packages-types/blob/main/gep-supported-games.d.ts | Mutable repository branch; no pinned commit recorded in this task; accessed 2026-12-10. | Existing source register records the enum identity Fortnite=21216. | A mutable branch must be pinned to a commit before implementation relies on it. This inventory does not fetch or verify a new commit. |
| SRC-FTNZB-008 | Overwolf GitHub — Fortnite GEP sample-app manifest | https://github.com/overwolf/events-sample-apps/blob/master/fortnite-sample-app/manifest.json | Mutable repository branch; no pinned commit recorded in this task; accessed 2026-12-10. | Existing source register records the sample manifest target game ID 21216. | Sample-app configuration corroborates intended provider identity, not runtime health, production availability, current client mapping, or policy permission. Mutable branch must be pinned before implementation use. |

## 2. Source identity and deployment are separate facts

- **Documented provider identity:** Fortnite GEP game ID 21216 is recorded in the existing source register and corroborated there by Overwolf's official type definition and sample-app manifest.
- **Documented Zero Build signals:** the official Fortnite page documents `game_info.build_mode` with `Zero` / `Build` examples (GEP 298.0+) and explicit no-build playlist examples in `match.match_info.mode`. Generic `solo`, `duo`, and `squad` are not sufficient to distinguish Build from Zero Build.
- **Provider deployment:** GEP's general documentation describes per-game DEV/PROD rollout. The Fortnite supported-game page alone does not establish the currently active environment for a specific installed client.
- **Provider health:** the documented health endpoint is a separate, time-sensitive signal and may lag. This inventory did not query it.
- **Local runtime mapping:** NOT_VERIFIED. No local discovery, game launch, provider subscription, or event capture was performed.
- **Policy:** Epic's support and Terms do not provide an explicit answer for this exact read-only GEP-to-external-haptic use. Disposition remains UNKNOWN/BLOCKED pending authoritative written clarification.
- **Overwolf distribution:** Overwolf platform terms, including distribution and monetization provisions, are conditional on the project using/distributing through that platform. No Overwolf store submission or distribution is claimed.

## 3. Decision-use boundaries

| Proposed use | Current disposition | Reason |
|---|---|---|
| Read and cite public documentation; build offline synthetic fixtures | ALLOWED FOR RESEARCH / OFFLINE DEVELOPMENT | No live game/provider/account interaction. |
| Implement only documented field contracts in isolated mocks | ALLOWED FOR OFFLINE DEVELOPMENT | Must preserve source version, unknown handling, and mock/live separation. |
| Assume current Fortnite GEP production health from supported-game listing or example JSON | PROHIBITED INFERENCE | Documentation and sample payload do not establish current health. |
| Subscribe to live Fortnite GEP or discover local retail-client mapping | NOT_RUN / NOT_AUTHORIZED | Requires a separate explicit user-approved test. |
| Route live GEP observations to external haptic/device output | UNKNOWN / BLOCKED | No authoritative Epic clarification for this exact use; no live approval. |
| Access undocumented Overwolf APIs or protected game interfaces | EXCLUDED | Overwolf terms restrict undocumented Platform API access; project governance excludes protected-process access and bypasses. |
| Submit/distribute an app through Overwolf | NOT_IN_SCOPE / NOT_ASSESSED | Would trigger additional platform review, terms, privacy/disclosure, and applicable monetization requirements. |

## 4. Open questions and falsifiers

1. **Current environment and health:** only a timestamped authoritative status response plus separately authorized local discovery can establish a bounded current observation. A green status alone does not prove client mapping or event correctness.
2. **Runtime version and field support:** a local provider version/feature report would be required; documentation minimum versions are not proof of installed version.
3. **Zero Build mode correctness:** the classifier must reject missing, stale, conflicting, generic, or unknown values. A future counterexample in which a documented positive signal occurs outside the intended Zero Build context would invalidate the current mapping assumption and require revision.
4. **Publisher permission:** only authoritative written clarification addressing the exact source, read-only observation, derived event, and external haptic output can resolve the current policy blocker.
5. **Overwolf terms applicability:** confirm whether any eventual build actually uses the Overwolf Platform/API or is submitted/distributed through Overwolf before applying platform-specific developer and monetization obligations.

## 5. Work not performed

- No live endpoint query or current provider-health measurement.
- No local Fortnite, Overwolf, or account discovery.
- No game launch, event subscription, raw event capture, bridge interaction, or device actuation.
- No policy inquiry sent to Epic or Overwolf.
- No legal opinion.
- No runtime, latency, resource, or reliability benchmark.
- No test/CI run.

## 6. References to existing source register

This file supplements, and does not replace, `sources/SOURCE_REGISTER.md`. Existing source identity, Zero Build classifier contract, and earlier policy review remain preserved there. Source URLs and current policy dispositions should be reconciled additively; original claims and historical entries must not be deleted.
