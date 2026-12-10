# Integration Consolidation Plan
Version: 1.0
Status: Proposed implementation plan
Project: Lovense-Multi-Game-Companion
Target branch: community-development
Authority: Additive project plan; does not amend the State Constitution or authorize device actuation.
Date: 2026-12-10

## 1. Executive decision

Build one locally controlled, modular companion by combining proven patterns and selectively reused code from candidate projects. Do not wholesale replace the existing repository until a source-level compatibility and license audit demonstrates that replacement is safer and cheaper than selective adoption.

The existing project remains authoritative for product scope, device transport, safety, module contracts, privacy, and game-integration restrictions.

Primary decisions:
- Keep the Lovense phone-LAN application bridge as the only device-control transport.
- Keep one shared, versioned Lovense adapter and one central command-policy boundary.
- Adopt useful modular-host patterns from OpenPets, but do not assume its Electron/TypeScript application should replace the current host.
- Evaluate LovensePy as the primary reference or reusable implementation for documented Lovense LAN behavior. Its repository states Apache-2.0; verify the exact source revision and license file before copying.
- Evaluate the Lovense simulator as a development-only test fixture after source, license, and fidelity review.
- Use game-event, configuration, scoring, and profile ideas from other projects only after source and license review.
- Shelf ULT-4-ME. Keep it as a future passive-observation research candidate, not an active dependency or current Overwatch feature.
- Explore a custom Android companion as a separate optional client for configuration, consent, status, and local event display. It must not bypass the phone-LAN bridge or independently control toys.
- Never treat a third-party repository's behavior or a game's tolerance as proof of Terms of Service compliance.

## 2. Scope and exclusions

### In scope
- Desktop companion host and module lifecycle.
- Versioned module/event contracts.
- Lovense LAN discovery, read-only status, command construction, transport, and error handling.
- Centralized device authorization and safety policy.
- Game modules using permitted, user-consented data sources.
- Optional Android companion for user-facing control, configuration, and status.
- Local simulation, deterministic tests, diagnostics, and packaging.
- Importing or adapting upstream code where licenses permit, with provenance retained.

### Out of scope unless separately approved
- Lovense cloud/server APIs, Socket API, BLE-direct control, remote tunnels, and alternate toy transports.
- Any direct module-to-device communication.
- Game memory inspection, process injection, DLL hooks, packet interception, private endpoint scraping, anti-cheat interaction, or evasion.
- Automated gameplay inputs or actions.
- Overlays or information displays that provide an in-game advantage.
- Automatic stimulation or command replay after reconnect.
- ULT-4-ME integration in the active Overwatch module.
- A wholesale host rewrite before the compatibility audit.

## 3. Candidate project disposition

### 3.1 OpenPets — modular host patterns (ADAPT / EVALUATE)
Repository: https://github.com/OpenPetsHQ/openpets
License indicated by repository metadata: MIT. Verify the exact pinned revision and LICENSE before reuse.

Potential value:
- Plugin manifest and lifecycle model.
- Permission declarations and host-mediated capabilities.
- Host-owned side effects rather than plugins directly controlling privileged resources.
- Plugin test harness and validation approach.
- Package boundaries, settings, UI descriptors, and release validation.

Adoption strategy:
- First extract architectural requirements and patterns, not the whole application.
- Compare Electron/TypeScript runtime, IPC, plugin sandbox, package system, and test harness against the current project stack.
- If compatible, adapt the manifest, lifecycle, capability declaration, and host-mediated UI patterns.
- Implement the Lovense adapter as a privileged host service. Modules request narrowly scoped operations through a versioned contract; they never receive raw device-network access.
- Do not let a plugin's permissions expand the core permission model.

Do not:
- Import OpenPets as the full desktop shell before a migration decision.
- Assume a sandboxed plugin can directly access the phone LAN endpoint.
- Copy code without preserving license notices and provenance.

### 3.2 LovensePy — device API reference / possible adapter reuse (ADAPT / EVALUATE)
Repository: https://github.com/koval01/lovensepy
License indicated by repository: Apache-2.0. Verify the exact revision, LICENSE, notices, and dependency licenses before copying.

Potential value:
- LAN client structure and transport abstraction.
- Typed command/action model.
- Synchronous and asynchronous client patterns.
- Device discovery and response parsing.
- Command coverage and examples.
- Tests, error mapping, timeout behavior, and documentation.
- HTTPS certificate handling that can be studied rather than bypassed.

Adoption strategy:
- Treat official Lovense documentation as the protocol authority; LovensePy is implementation evidence, not the specification.
- Audit LAN-only code paths and dependencies. Exclude cloud, Socket API, BLE, MQTT, tunnels, and service-panel paths from this product.
- Compare endpoint, ports, HTTPS behavior, certificate verification, request schema, and response handling with this project's phone-LAN setup.
- Do not copy defaults blindly. Examples and defaults may target different Lovense products, ports, or connection modes.
- Prefer isolated, well-tested command models and parsing routines over adopting the entire service.
- Keep the existing Java HTTPS client until a measured language/runtime decision supports replacing or wrapping it.
- Preserve normal TLS validation. Never use trust-all certificates or silently fall back to HTTP.
- Any library command that permits omitted toy IDs or broad/all-toy targeting must be wrapped by our explicit-target policy.

### 3.3 Lovense simulator — test fixture (EVALUATE)
Repository: https://github.com/itsnocny/lovense-simulator

Potential value:
- Virtual toy responses.
- Command logging.
- Deterministic error and timeout cases.
- Testing UI and modules without physical devices.

Adoption strategy:
- Audit source quality, license, protocol coverage, and maintenance first.
- If suitable, pin it as a development-only dependency.
- Add project-specific cases for malformed responses, TLS failures, stale device state, duplicate requests, queue saturation, cooldown, emergency Stop, and reconnect.
- Simulator success is simulation evidence only; it does not prove phone interoperability or physical actuation.

### 3.4 ULT-4-ME — shelved passive-mode candidate (DEFER)
Repository: https://github.com/Pancake-dot-png/Ult-4-Me

The repository describes an external Windows screen-capture/computer-vision application with 50+ Overwatch detections, scoring, and haptic output through Intiface Central. Its README states that it does not modify game files or inject code. Those statements do not establish that its operation is permitted by Blizzard's current policies.

Disposition:
- No active dependency, fork, import, or Overwatch runtime integration in this phase.
- Retain the repository as a future source of research into passive screen observation, event classification, scoring, and confidence handling.
- Do not assume screen capture plus computer vision is automatically ToS-safe.
- Do not expose event detections to the player during live competitive play unless Blizzard's applicable rules clearly permit the exact behavior or written authorization is obtained.
- A later offline-only research mode may be evaluated against recorded footage or user-created test material, with no live-game feedback or device actuation.
- Before any live mode is reconsidered, conduct a current written-policy review and, where ambiguity remains, seek explicit written guidance from the game publisher.
- Any future implementation must emit normalized events into our own event contract and use our own central Lovense bridge; it must not retain Intiface as a second toy-control path.

### 3.5 TIGHC / Engine and Companion Launcher — pattern references (DEFER / SELECTIVE REVIEW)
Potential value:
- Game profiles, event mappings, configurable output, modular game adapters, and separation of game-specific logic from device control.

Disposition:
- Use as architecture and feature references only until source-level review.
- Verify exact license compatibility before copying.
- Exclude dependencies on Intiface, game-process hooks, unsupported game telemetry, or alternate device transports.
- Retain independent provenance for competing implementations rather than merging similar code without evidence.

## 4. Target architecture

The desired architecture is:

    Desktop UI / optional Android companion
                 |
          Local authenticated app API
                 |
        Application services / session
                 |
       Versioned module and event contracts
                 |
      Game adapters / permitted event sources
                 |
       Normalization + confidence metadata
                 |
        Policy and consent enforcement
                 |
       Queue / deduplication / cooldown
                 |
       Single Lovense LAN adapter service
                 |
        Lovense Remote on phone LAN
                 |
             Lovense toys

The Android companion is a client of the application host, not a second device bridge. It may present settings, connection status, user consent prompts, safe-stop controls, and diagnostics. It must not silently gain device-control authority.

### Core host responsibilities
- Own application lifecycle, configuration, module registry, permission checks, logging, and updates.
- Expose a versioned local API to desktop UI, approved modules, and optional Android client.
- Authenticate local clients; bind narrowly, minimize exposed interfaces, and avoid public/Internet listeners.
- Enforce module isolation and capability boundaries.
- Own all side effects and all device command decisions.
- Store settings locally with minimal retention and redact credentials and identifiers from logs.

### Module responsibilities
- Declare module ID, version, compatible contract versions, permissions, data sources, and supported events.
- Consume only documented or explicitly approved sources.
- Normalize source observations into project event envelopes.
- Attach source, timestamp, confidence, provenance, and limitations.
- Never call Lovense endpoints or change safety configuration.
- Fail closed if permissions or data-source validity are uncertain.

### Lovense bridge responsibilities
- Remain the only path to the Lovense phone application.
- Use the configured phone LAN address and documented local endpoint parameters.
- Support read-only discovery/status separately from actuation.
- Validate TLS and endpoint identity.
- Validate request and response schemas.
- Require explicit target IDs for actuation.
- Return structured outcomes that distinguish transport acceptance, API response, and unknown physical outcome.
- Never replay actuation automatically after reconnect.

## 5. Documented-behavior implementation policy

Implement documented capabilities as the intended contract when official documentation supports them. Runtime verification is a separate status.

Every connection or capability record must have:
- support_status: documented / undocumented / prohibited / unknown.
- implementation_status: planned / implemented / blocked / removed.
- verification_status: not_tested / unit_tested / simulator_tested / endpoint_tested / physical_tested.
- source URL, source revision or retrieval date, and exact documented scope.
- known assumptions, unsupported parameters, and failure behavior.

Do not convert documented into verified. A connection may be implemented according to documentation while its live endpoint remains untested.

For the current phone-LAN HTTPS client, retain HTTPS as the implementation target per the existing project decision. The precise phone address, port, certificate behavior, and GetToys response remain runtime assumptions until tested. No HTTP fallback or TLS bypass is permitted.

## 6. Safety, consent, and device command policy

All game, music, and experimental modules must use the same central policy.

Minimum controls:
- Device discovery is read-only and separately permissioned.
- Explicit user consent is required before every actuation command.
- Explicit toy IDs are mandatory; omitted IDs and all-toy commands are rejected.
- Default intensity 3; maximum intensity 5.
- Finite duration only; initial command duration 2–3 seconds.
- Cooldown of at least 2 seconds.
- Duplicate suppression and bounded queue (maximum 32).
- Emergency Stop receives highest priority.
- No indefinite commands, no unbounded patterns, and no blind batches.
- No automatic command replay after disconnect or uncertain state.
- Reconnection returns to read-only status until the user reauthorizes.
- If TLS, targeting, command state, or policy is uncertain, fail closed.
- API acknowledgement is not proof of physical actuation.

Any change to these limits requires explicit user approval and a written safety rationale.

## 7. Game-platform compliance gate

The project constitution already prohibits process-memory inspection, injection, traffic interception, anti-cheat interference, and unsupported bypasses. This plan strengthens the release gate.

For each game module, maintain a dated compliance dossier containing:
1. Official EULA, Terms of Use, Code of Conduct, API rules, and third-party software guidance.
2. Exact data source and collection mechanism.
3. Whether the source is officially exposed, user-provided, or externally observed.
4. Whether the feature changes gameplay, automates actions, reveals otherwise unavailable information, or creates a competitive advantage.
5. Whether any overlay, alert, haptic cue, or event score could influence live gameplay.
6. Written publisher clarification when policy interpretation is ambiguous.
7. A conservative enable/disable decision and review date.

### Overwatch-specific precaution

Blizzard's EULA prohibits unauthorized third-party software used in connection with the platform that changes or facilitates gameplay, including unauthorized data mining and automated control. Blizzard's Overwatch anti-cheat communication has also described unauthorized software that reads and processes game information to provide exploitive information as prohibited.

Therefore:
- Do not assume an external process, screen capture, or lack of injection makes a feature safe.
- Do not implement ULT-4-ME-style live event detection, live scoring, haptic cues, or overlays in Overwatch during this phase.
- A passive observation label is not a compliance exemption.
- Keep Overwatch module scope limited to clearly permitted user-controlled functions until the exact proposed data source and output have passed the compliance dossier gate.
- If the rules remain ambiguous, leave the feature disabled rather than treating silence as permission.

This is a risk-control policy, not a legal opinion or a guarantee against account enforcement.

## 8. Optional custom Android companion

Purpose: provide a native phone interface without adding another device transport.

### Initial feature scope
- Pair with the desktop host over the user's private LAN.
- Display connection status and read-only toy status relayed by the host.
- Manage user preferences and module enable/disable settings.
- Present explicit per-command consent prompts where supported by the host workflow.
- Provide an always-visible emergency Stop action routed to the host's central policy.
- Show diagnostics and safe error messages.
- Offer a local event timeline only for approved data sources.
- Work without cloud accounts or remote tunnels.

### Security requirements
- Pairing must require an explicit local approval step.
- Use authenticated, encrypted local communication where feasible.
- Avoid exposing the host API to the public Internet.
- Use least-privilege Android permissions.
- Do not request Accessibility Service, VPN, notification access, screen capture, or background monitoring unless a separately approved feature requires it and the user explicitly enables it.
- Do not use Android accessibility or screen-reading features to extract protected game state.
- Do not assume the Android companion can directly reach Lovense Remote's local endpoint. The desktop/host bridge remains authoritative unless official documentation and device testing establish a supported same-device route.
- If the companion runs on the same phone as Lovense Remote, test process isolation, local routing, lifecycle, and permission behavior before choosing an implementation.

### Later optional capabilities
Screen capture, OCR, or computer vision may be considered only for a separately reviewed, policy-permitted use case. For Overwatch live play, keep these disabled absent clear permission or written authorization. Offline footage analysis may be evaluated separately and must not silently become a live-game feature.

## 9. Licensing and provenance rules

Before importing any code:
- Pin the exact upstream repository URL, commit SHA, and retrieval date.
- Read the complete LICENSE and relevant NOTICE files.
- Record SPDX identifier and obligations.
- Review transitive dependency licenses and any bundled assets/models.
- Preserve copyright, attribution, and license notices.
- Identify modified files and document local changes.
- Keep an upstream-to-local provenance map.
- Prefer narrow vendoring or clean-room reimplementation of documented behavior when license compatibility or dependency burden is unclear.
- Do not copy code from a repository whose license is missing, ambiguous, incompatible, or not verified.
- Reassess license obligations before distributing binaries or source.

Initial license status:
- OpenPets: repository metadata indicates MIT; exact revision/license audit pending.
- LovensePy: repository states Apache-2.0; exact revision/license and dependency audit pending.
- Lovense simulator: license audit pending.
- ULT-4-ME: license audit pending; no code reuse authorized by this plan.
- TIGHC / Engine and Companion Launcher: exact license and source audit pending.

## 10. Implementation roadmap and gates

### Phase 0 — Preserve and inspect
- Fetch current branch state and governing docs.
- Create a source inventory and candidate register.
- Pin candidate commits and record repository metadata.
- Read upstream architecture, license, dependency manifests, tests, and security model.
- Compare candidates with the current Java client and project module contracts.

Exit gate: source and license audit complete; no project foundation selected by popularity alone.

### Phase 1 — Consolidate contracts
- Define versioned module manifest.
- Define normalized event envelope with provenance and confidence.
- Define permission/capability model.
- Define host-to-module API and error taxonomy.
- Define bridge API for read-only status and separately authorized actuation.
- Add compatibility and migration rules.

Exit gate: contract tests pass; modules cannot bypass bridge or policy.

### Phase 2 — Stabilize Lovense LAN bridge
- Compare current Java client against official docs and LovensePy LAN-only implementation.
- Retain or replace Java transport based on compatibility and maintainability evidence.
- Implement typed commands and response parsing.
- Add strict target, range, finite-duration, consent, cooldown, queue, deduplication, and Stop policy.
- Add simulator-backed tests where possible.
- Test read-only HTTPS discovery before any physical actuation.

Exit gate: unit and simulator tests pass; endpoint test is separately reported; no TLS bypass.

### Phase 3 — Host and plugin foundation
- Reuse OpenPets patterns selectively: manifest, lifecycle, permissions, host-owned side effects, and test harness.
- Decide whether to retain the current host stack or adopt Electron/TypeScript only after a written migration comparison.
- Create module scaffolding and developer documentation.
- Add module installation, version compatibility, disable/recovery, and diagnostic surfaces.

Exit gate: one sample module can be installed, disabled, isolated, and tested without direct network/device privileges.

### Phase 4 — Core modules
- Complete one module at a time, starting with the constitution's priority order: Overwatch 2 only for permitted sources; then Deadlock; then Fortnite; League of Legends remains lowest priority.
- For each game, first complete a source and ToS dossier.
- Implement only permitted, user-consented sources.
- Keep game-specific scoring and event interpretation inside the module; keep all device decisions in core.
- Test offline fixtures and module behavior before any live integration.

Exit gate: per-module compliance dossier, tests, failure handling, and explicit user enablement.

### Phase 5 — Android companion MVP
- Build pairing, host status, configuration, module enable/disable, consent prompts, and emergency Stop.
- Keep all device communication on the host bridge.
- Add minimal permissions and local-only networking.
- Test app lifecycle, reconnect, authentication, and stale state.

Exit gate: Android client cannot send commands except through the host's policy path.

### Phase 6 — Optional observation research
- Revisit ULT-4-ME only after core stability and a fresh license/compliance review.
- Study event taxonomy, confidence handling, scoring decay, and passive capture design.
- Start with offline recorded footage or synthetic fixtures.
- Do not enable live Overwatch detection or haptic output without a clear policy basis or written publisher authorization.

Exit gate: documented compliance basis, source provenance, privacy controls, and independent user approval.

### Phase 7 — Release and maintenance
- Build signed/reproducible packages where practical.
- Publish module compatibility matrix and supported-connection matrix.
- Maintain upstream pins, license notices, security advisories, and migration notes.
- Run regression suite on every adapter/contract change.
- Keep a rollback path and preserve previous artifacts.

Exit gate: documented installation, recovery, permissions, privacy, and safety behavior.

## 11. Verification matrix

Every capability must be reported at the strongest level actually achieved:
- Static/source audit: source and license inspected.
- Unit tested: deterministic component tests passed.
- Contract tested: module/host schema and compatibility tests passed.
- Simulator tested: virtual device or recorded fixture passed.
- Endpoint tested: documented remote endpoint returned expected response.
- Physical tested: explicitly approved bounded device action observed.

These levels are not interchangeable. Simulator results do not establish endpoint behavior; endpoint acknowledgements do not establish physical actuation; source claims do not establish publisher permission.

## 12. First implementation tasks

1. Fetch and preserve current branch head and governing docs.
2. Create a pinned candidate register for OpenPets, LovensePy, simulator, ULT-4-ME, TIGHC/Engine, and Companion Launcher.
3. Audit OpenPets source architecture and MIT obligations.
4. Audit LovensePy LAN-only source, Apache-2.0 obligations, TLS verification, endpoint construction, command targeting, and tests.
5. Audit simulator source and license.
6. Compare OpenPets host patterns with current repository structure; issue a retain/adapt/replace decision record.
7. Only then import the first isolated component.

No bulk clone, wholesale replacement, or device-actuation change is authorized merely by this plan.

## 13. External references

Project repositories:
- OpenPets: https://github.com/OpenPetsHQ/openpets
- LovensePy: https://github.com/koval01/lovensepy
- Lovense simulator: https://github.com/itsnocny/lovense-simulator
- ULT-4-ME: https://github.com/Pancake-dot-png/Ult-4-Me
- TIGHC/Engine: https://github.com/TIGHC/Engine
- Companion Launcher: https://github.com/rages4calm/companion-launcher

Official/platform references:
- Lovense Standard API: https://developer.lovense.com/docs/standard-solutions/standard-api
- Blizzard End User License Agreement: https://www.blizzard.com/en-us/legal/08b946df-660a-40e4-a072-1fbde65173b1/blizzard-end-user-license-agreement
- Blizzard Overwatch Defense Matrix article: https://overwatch.blizzard.com/en-us/news/24173281/
- Blizzard Overwatch unauthorized third-party software discussion: https://us.forums.blizzard.com/en/overwatch/en/overwatch/t/unauthorized-third-party-software/213220

## 14. Current status

- Plan authored as a proposed, additive project artifact.
- No upstream source has been cloned or copied by this plan.
- No runtime code or device behavior changed.
- ULT-4-ME explicitly shelved.
- Android companion remains an optional design track.
- Candidate source/license audits remain pending.
- Current Java HTTPS transport remains the existing implementation target; live HTTPS behavior remains unverified.


---

# Addendum A — Multi-Approach Feature Portfolio and ToS Risk Classification

Version: 1.1
Status: Proposed design-philosophy extension
Authority: Adds feature classification and parallel-prototype policy. It does not amend STATE_CONSTITUTION.md, remove its prohibitions, authorize live-game process interference, or authorize device actuation.
Date: 2026-12-10

## A1. Design philosophy: breadth-first, evidence-gated selection

The project will maintain multiple independent approaches to the same user-visible capability rather than selecting one implementation prematurely.

For each capability (for example, detecting incoming damage), create a capability record and a set of candidate implementations. Candidate approaches may differ in data source, algorithm, runtime, platform, latency, reliability, privacy footprint, and ToS risk.

Workflow:
1. Define the user-visible capability independently of any one technical method.
2. Enumerate materially different approaches.
3. Assign each approach a technical-source classification and a separate per-game risk classification.
4. Build safe offline prototypes and simulations in parallel where practical.
5. Evaluate accuracy, false positives/negatives, latency, resource use, reliability, privacy, accessibility, and maintenance burden.
6. Review the exact game policy and data-source permissions for each candidate.
7. Select, restrict, or reject each candidate independently.
8. Keep rejected and deferred candidates in the evidence register with reasons; do not erase their history.

A prototype is not automatically a product feature. Technical success is not compliance. A passive data source is not automatically low risk.

## A2. Two-axis classification

Every feature and module must carry two independent labels:
- technical_class: how it obtains or produces information.
- tos_risk_class: its assessed risk for a named game, platform, policy version, and intended use.

A third status records whether the feature may be built, tested, enabled, or distributed.

### Technical classes

| Class | Definition | Example |
|---|---|---|
| DIRECT_DOCUMENTED | Uses an officially documented, permitted interface | Published game API or supported plugin SDK |
| USER_DIRECTED | Requires explicit user action or user-supplied event | Manual event button |
| PASSIVE_EXTERNAL_AUDIO | Classifies externally available audio without interacting with the game process | Audio classifier for damage sounds |
| PASSIVE_EXTERNAL_VISUAL | Classifies pixels from an explicitly authorized display capture path | Screen-based damage-event classifier |
| PASSIVE_PERIPHERAL | Uses permitted external device or controller telemetry | Supported controller events |
| LOCAL_APP_INSTRUMENTATION | Observes our own application's internal state or calls | Lovense bridge request/response tracing |
| LOCAL_SIMULATION | Emulates a documented interface or device in an isolated test environment | Mock Lovense LAN endpoint |
| OFFLINE_ARTIFACT_ANALYSIS | Analyzes authorized recordings, dumps, logs, or fixtures offline | Replay video analysis |
| HYBRID | Combines two or more independently identified sources | Audio plus visual classifier |
| RESTRICTED_INTERNAL_RESEARCH | Research involving internals of an owned or controlled test target | Memory-layout experiments against our own test process |
| PROHIBITED_LIVE_INTERFERENCE | Unauthorized live-game process access, traffic interception, anti-cheat interaction, or service impersonation | Live game memory scraping or spoofing a protected game's local service |

Technical classes describe method, not permission. PASSIVE_EXTERNAL_AUDIO can still create a competitive advantage or violate a game's rules depending on the information detected and how the output is used.

### ToS risk classes

Risk is assessed separately for every game and exact feature behavior. These are internal engineering categories, not legal determinations or guarantees against account action.

| Class | Label | Meaning | Default disposition |
|---|---|---|---|
| R0 | Documented / expressly permitted | Exact source and use are clearly supported by official documentation or written permission | Eligible for implementation, subject to normal review |
| R1 | Low apparent policy risk | External or user-directed method with no evident gameplay manipulation or privileged information; review still required | Prototype and review; enable only after game-specific approval |
| R2 | Ambiguous / context-dependent | Policy language, competitive impact, source permission, or intended use is unclear | Offline prototype only; disabled in live use pending clarification |
| R3 | High risk / likely restricted | Could provide unfair advantage, extract protected information, automate play, or conflict with third-party software rules | Isolated fixtures only; no live-game integration |
| R4 | Prohibited / bypass-oriented | Explicitly disallowed by applicable rules or designed to evade, conceal, or interfere with platform protections | Reject for live product use; retain only a high-level risk record |

Every risk label must record:
- named game and platform;
- policy/document version, URL, and retrieval date;
- exact feature behavior and output;
- data source and collection method;
- whether it runs during live play, menus, replay, or offline analysis;
- whether output is visible, audible, or haptic during play;
- competitive-advantage assessment;
- evidence and unresolved interpretation;
- reviewer, review date, decision, and conditions.

No global label such as "ToS compliant" may be applied to an entire module without examining individual features and configurations.

### Implementation disposition

Each candidate also receives one lifecycle state:
- BUILD_ALLOWED
- OFFLINE_ONLY
- REVIEW_REQUIRED
- LIVE_DISABLED
- REJECTED_LIVE
- APPROVED_LIMITED
- APPROVED_LIVE

A module can contain features with different risk classes and dispositions. Its effective live permission is the most restrictive applicable feature and configuration, not an average score.

## A3. Parallel implementations for the same capability

For each semantic capability, define a shared event contract and implement multiple source adapters that can be evaluated independently.

Example capability: INCOMING_DAMAGE.

Candidate approaches:
1. USER_DIRECTED: user presses a configurable event button.
2. DIRECT_DOCUMENTED: consume an official game-provided event or telemetry interface, if one exists and permits this use.
3. PASSIVE_EXTERNAL_AUDIO: classify externally captured sound effects; begin with recorded clips and synthetic audio.
4. PASSIVE_EXTERNAL_VISUAL: classify permitted screen captures; begin with offline footage and synthetic frames.
5. PASSIVE_PERIPHERAL: use documented peripheral telemetry only if it actually provides relevant information.
6. HYBRID: combine independent audio and visual classifiers and compare confidence and calibration.
7. LOCAL_SIMULATION: inject generated events into the module contract without a game or physical device.

Apply the same pattern to kills, assists, low health, objective events, cooldown availability, round transitions, and other capabilities. A source suitable for one event may be unsuitable for another.

### Common event envelope

All adapters should emit a normalized event independent of source:
- event_id
- event_type
- source_adapter
- source_class
- game_id
- game_mode
- observed_at
- event_time_estimate
- confidence
- evidence_reference
- source_permissions
- tos_risk_class
- live_use_disposition
- schema_version

Keep raw observations separate from normalized events. Store only the minimum raw material needed for evaluation, with explicit consent, retention limits, and redaction. Do not present model confidence as a calibrated probability until calibration has been measured on representative data.

## A4. Boundary for API emulation, instrumentation, interception, and memory research

These concepts must not be collapsed into one bucket.

### Allowed development/testing patterns
- Mock or emulate the Lovense API for our own client in an isolated test process.
- Record and inspect requests made by our own Lovense adapter.
- Intercept calls inside our own application or test harness to validate schemas, ordering, timeouts, and error handling.
- Use synthetic processes, deliberately vulnerable toy applications, or our own test binaries to learn memory-inspection concepts offline.
- Analyze authorized logs, crash dumps, recordings, and fixtures.
- Use simulator endpoints to test module behavior without a live game or physical device.

### Not a live-game implementation path
- Reading or scraping protected game memory to infer events.
- Injecting into, hooking, or modifying a protected game process.
- Intercepting or manipulating live game traffic or anti-cheat communications.
- Impersonating a game's local service or spoofing protected API responses to influence the game or bypass its checks.
- Concealing a tool, evading detection, or bypassing enforcement.
- Using private, undocumented endpoints to obtain gameplay information where doing so violates platform rules.

For high-risk concepts, preserve a conceptual record and build generic offline educational/test harnesses against owned targets. Do not turn them into operational live-game adapters. A fake Lovense endpoint used to test our own bridge is a local simulator; a fake game service used to deceive a protected live client is not equivalent.

## A5. ToS evidence and review method

For each target title:
1. Retrieve current official EULA, ToS, code of conduct, third-party software rules, API documentation, and anti-cheat guidance.
2. Record exact clauses relevant to data access, overlays, automation, screen capture, audio capture, external analysis, and competitive advantage.
3. Classify the exact proposed feature and output, not just its input method.
4. Distinguish policy text from our interpretation.
5. Record counterarguments and unresolved ambiguity.
6. When unclear, seek publisher clarification or keep live use disabled.
7. Re-review when the game, policy, feature, or data source changes.

Evidence labels:
- OFFICIAL_POLICY: primary policy text or publisher statement.
- OFFICIAL_API: documented supported interface.
- OBSERVATION: measured behavior of an external tool or application.
- INFERENCE: interpretation of policy or observed behavior.
- SIMULATION: result from synthetic or mocked inputs.
- EMPIRICAL: measured result in an authorized environment.
- UNRESOLVED: missing evidence or ambiguous scope.

A repository README saying "safe", "undetected", "passive", or "does not inject" is not official publisher permission.

## A6. Comparative evaluation scorecard

Compare safe candidate approaches on:
- event precision and recall;
- false-positive and false-negative rates;
- calibration and confidence quality;
- end-to-end latency and jitter;
- robustness across maps, modes, audio mixes, display settings, and accessibility settings;
- CPU, GPU, memory, and battery use;
- data minimization and privacy;
- failure containment and graceful disable;
- reproducibility and test coverage;
- portability and maintenance burden;
- licensing and dependency risk;
- ToS risk class and strength of supporting evidence.

Do not combine ToS class into a weighted average that can be offset by high technical performance. ToS disposition is a gate, not a performance metric.

## A7. Revised development sequence

1. Define capability/event semantics before selecting an implementation.
2. Create a candidate matrix containing multiple technical approaches.
3. Build synthetic data generators and local simulators first.
4. Implement user-directed and documented interfaces where available.
5. Build audio and visual classifiers first against offline recordings and synthetic fixtures.
6. Audit each game-specific live source and output against current official policy before enabling it.
7. Keep restricted internal research isolated to owned test targets.
8. Evaluate candidates with the common scorecard.
9. Enable only the exact feature/configuration that passed its per-game review.
10. Preserve disabled alternatives and their evidence for later reassessment.

## A8. Relationship to the State Constitution

This addendum changes feature development from early single-path selection to a breadth-first portfolio of independently classified candidates.

It does not silently repeal or override STATE_CONSTITUTION.md. The current constitution's prohibitions on game process-memory inspection, code injection, traffic interception, anti-cheat interference, and unsupported bypasses remain in force for live-game integrations. This addendum permits isolated simulations, instrumentation of our own software, offline artifact analysis, and controlled research against owned test targets.

Any proposed change to core governance must be separately documented with rationale, impact analysis, migration/compatibility plan, and safety/regression tests. It must not weaken the platform-compliance boundary described here.

## A9. Current classification examples

| Candidate | Technical class | Initial risk | Initial disposition |
|---|---|---|---|
| Manual incoming-damage button | USER_DIRECTED | R0 or R1, title/use dependent | BUILD_ALLOWED |
| Official permitted game event API | DIRECT_DOCUMENTED | R0 when exact use is documented | BUILD_ALLOWED |
| External audio classifier on recorded clips | PASSIVE_EXTERNAL_AUDIO | R1 to R2, title/use dependent | OFFLINE_ONLY pending review |
| Screen classifier on offline footage | OFFLINE_ARTIFACT_ANALYSIS | R1 to R2, title/use dependent | OFFLINE_ONLY |
| Live screen/audio haptic feedback in competitive Overwatch | HYBRID or passive class | R2 to R3 until publisher policy is clear | LIVE_DISABLED |
| Mock Lovense LAN API for our client | LOCAL_SIMULATION | Not a game ToS issue; normal software security review applies | BUILD_ALLOWED |
| Request tracing inside our own Lovense adapter | LOCAL_APP_INSTRUMENTATION | Not a game ToS issue; privacy review applies | BUILD_ALLOWED |
| Offline memory experiment on an owned test process | RESTRICTED_INTERNAL_RESEARCH | Not a game ToS issue when isolated and authorized | OFFLINE_ONLY |
| Live protected-game memory scraping or traffic interception | PROHIBITED_LIVE_INTERFERENCE | R4 | REJECTED_LIVE |
| Spoofing a protected game's local service to influence live behavior | PROHIBITED_LIVE_INTERFERENCE | R4 | REJECTED_LIVE |

These are starting classifications, not final determinations for every game or feature. Each real module requires its own evidence-backed dossier.

## A10. Updated current status

- Multi-approach portfolio design adopted as the proposed development philosophy.
- Technical-source and per-game ToS-risk classifications defined.
- Common event envelope and comparative evaluation scorecard specified.
- Audio and visual event recognition promoted as parallel offline-first candidates.
- Local API emulation and instrumentation distinguished from live-game spoofing/interception.
- Internal memory research limited to owned test targets and offline artifacts.
- ULT-4-ME remains shelved; its ideas may be evaluated as offline candidates after source/license review.
- Existing State Constitution remains authoritative; no live-game process-interference permission is created by this addendum.
- No runtime code, game adapter, or device-control behavior changed by this documentation update.
