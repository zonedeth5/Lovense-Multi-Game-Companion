# Overwatch 2 Feature and Workflow Inventory

**Module:** MOD-OW2  
**Run / global cycle / module cycle / turn:** 1 / 58 / 46 / 1  
**Status:** COMPLETE_FOR_SCOPE_INVENTORY_ONLY; MODULE_NOT_COMPLETE  
**Evidence:** DEFINITION + EXTERNAL; no implementation or live validation is implied.

## 1. Scope and evidence boundary

This inventory defines the intended user-facing workflow and the candidate feature surface for the Overwatch 2 module. It is not a statement that the current Overwatch 2 retail client is supported by the inspected GEP build, that any feature is currently healthy, or that Blizzard authorizes the proposed source-to-output behavior.

The source register currently records Overwolf's canonical GEP enum value `Overwatch = 10844`, distinct from Public Test Region ID `21438`. The inspected supported-game page is labelled “Overwatch”; exact mapping to the current Overwatch 2 retail client remains UNKNOWN. The page inspected for detailed field/event examples is in Overwolf's Native documentation namespace, while the canonical ID evidence comes from Electron type definitions and sample manifest. These must not be collapsed into one verified Electron runtime contract.

GEP distinguishes discrete events from persistent game-info updates. Events are not stored and require listeners; info updates are queryable state. Required features must be registered, and late registration can cause missed or unreliable data. Production rollout and per-feature health are independent from documentation. See source register OW2-SRC-001..010.

## 2. Supported user workflows

| ID | Workflow | Intended user outcome | Current disposition |
|---|---|---|---|
| WF-01 | Provider readiness and source status | See whether the configured provider/source is available, unavailable, stale, or unknown. | DESIGN_ONLY; live status NOT_RETRIEVED |
| WF-02 | Game/session lifecycle | Distinguish game detection, loading, match start, match end, game exit, and unknown transitions. | CANDIDATE; runtime mapping UNKNOWN |
| WF-03 | Mode and queue context | Display or select a user profile from documented mode/type/queue metadata without guessing missing values. | CANDIDATE; live use disabled |
| WF-04 | Map and match context | Show context such as map and match outcome where documented and permitted. | CANDIDATE; IDs minimized |
| WF-05 | Round lifecycle | Distinguish round start/end and round outcome where the source contract explicitly supports them. | CANDIDATE; mode-specific fields require validation |
| WF-06 | User's own elimination cue | Allow offline configuration of a cue for a confirmed self-event, only if source and policy gates later pass. | REVIEW_REQUIRED; LIVE_DISABLED |
| WF-07 | User's own death cue | Allow offline configuration of a cue for a confirmed self-death event, only if source and policy gates later pass. | REVIEW_REQUIRED; LIVE_DISABLED |
| WF-08 | User's own assist cue | Allow offline configuration of a cue for a confirmed self-assist event, only if source and policy gates later pass. | REVIEW_REQUIRED; LIVE_DISABLED |
| WF-09 | Manual user-directed cue | Let the user trigger a local test/manual cue without reading game data or automating gameplay. | OFFLINE_DESIGN_CANDIDATE; policy review still required before gameplay use |
| WF-10 | User mapping and controls | Configure mappings, intensity/duration limits at the application layer, enable/disable, and emergency stop through the shared bridge boundary. | DESIGN_ONLY; bridge contract dependency |
| WF-11 | Degraded-mode behavior | Abstain when source health, identity, required fields, timestamps, or mode are unknown or conflicting. | REQUIRED DESIGN INVARIANT |
| WF-12 | Privacy and data controls | Minimize identifiers, avoid raw GEP/BattleTag logs, bound retention, and expose data handling. | REQUIRED DESIGN INVARIANT |
| WF-13 | Offline replay and diagnostics | Reproduce synthetic event sequences and inspect redacted diagnostics without a live game/account/provider. | OFFLINE_ALLOWED; fixture suite not yet built |
| WF-14 | Setup and compatibility | Explain supported provider/client versions, missing capabilities, installation, rollback, and troubleshooting. | DOCUMENTATION_REQUIRED |

## 3. Feature inventory

| ID | Feature | Candidate source / contract | Risk and disposition |
|---|---|---|---|
| OW2-F01 | Provider/game identity | Overwolf GEP game ID 10844 | Identity enum VERIFIED; exact OW2 retail mapping UNKNOWN |
| OW2-F02 | Provider version and health | GEP internal version/status | Current local version and PROD health NOT_RUN |
| OW2-F03 | Game detection and exit | GEP lifecycle | Candidate only; no client/runtime test |
| OW2-F04 | Game/session state | `game_info.game_state` examples | Candidate; source/runtime and policy gates |
| OW2-F05 | Game mode/type | `game_info.game_mode`, `match_info.game_type` | Context only; unknown values must remain unknown |
| OW2-F06 | Queue type | `match_info.game_queue_type` | Context only; not a gameplay recommendation |
| OW2-F07 | Map metadata | `match_info.map` | Context only; incomplete/unknown values possible |
| OW2-F08 | Match identity/outcome | `pseudo_match_id`, `match_id`, `match_outcome` | Minimize identifiers; IDs are not required for basic cues |
| OW2-F09 | Match/round lifecycle | `match_start`, `match_end`, `round_start`, `round_end` | Candidate; mode-specific support must be checked |
| OW2-F10 | Local elimination count/event | `kill.eliminations`, `elimination` | REVIEW_REQUIRED; do not infer actor if source does not prove it |
| OW2-F11 | Local death count/event | `death.deaths`, `death` | REVIEW_REQUIRED; LIVE_DISABLED |
| OW2-F12 | Local assist count/event | `assist.assists`, `assist` | REVIEW_REQUIRED; LIVE_DISABLED |
| OW2-F13 | Local respawn/revive | `respawn`, `revive` | Candidate; confirm exact source semantics before mapping |
| OW2-F14 | Source status/degraded states | Provider health and event availability | Required; unknown/unavailable must fail closed |
| OW2-F15 | User mapping and manual test | Local app controls + shared bridge contract | Design only; no module-owned device transport |
| OW2-F16 | Synthetic fixture/replay | Versioned offline event schema | OFFLINE_ALLOWED; not yet implemented |

The detailed feature names and examples above are documented by the inspected Overwolf “Overwatch” page. Because that page is in the Native documentation namespace and the Electron ID evidence does not prove current retail-client compatibility, this table is a candidate inventory—not a verified current Electron feature matrix.

## 4. Explicit exclusions

- Enemy position, health, ability use, Ultimate readiness, hidden state, tactical recommendations, or derived enemy-state predictions.
- Roster names, BattleTags, account identifiers, or opponent-specific data in live-facing features.
- Game automation, input simulation, aim/target assistance, process memory access, injection, hooks, traffic interception/manipulation, anti-cheat interaction, undocumented endpoints, or bypasses.
- Direct device transport or module-owned device safety logic; all device communication remains behind the shared Lovense bridge.
- Automatic activation or any live game/account/provider/device test by the agent.
- Claims that Overwolf documentation, game ID 10844, a provider sample, or successful offline fixtures prove current Overwatch 2 retail support or publisher permission.

## 5. Acceptance criteria for this inventory

1. Each workflow has a stable ID, user outcome, and current disposition.
2. Each candidate feature is traceable to a documented source field/event or explicitly marked local/offline design.
3. Technical identity, runtime availability, publisher policy, user consent, and bridge capability remain separate gates.
4. Unknown, missing, stale, conflicting, or unsupported values cause abstention/degraded status rather than inference.
5. Exclusions are explicit and cannot be reintroduced through generic shared abstractions.
6. The inventory does not claim implementation, tests, runtime support, or user acceptance.

## 6. Dependencies and next work

- `TASK-CORE-001-D` and `TASK-CORE-002`: shared command scheduler and bridge adapter contract.
- `TASK-OW2-SRC-002`: current production GEP status and exact Overwatch 2 retail-client mapping; currently BLOCKED.
- `TASK-OW2-POLICY-003`: written publisher response; BLOCKED pending user submission/response.
- `TASK-OW2-ARCH-001`: reconcile the module event envelope/lifecycle with the shared core contract.
- `TASK-OW2-TEST-001`: deterministic synthetic fixtures after the contract dependency is met.

**Module status remains NOT_COMPLETE.** This artifact completes only OW2-OUT-001 scope inventory.
