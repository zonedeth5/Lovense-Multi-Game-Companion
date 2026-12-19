# Overwatch 2 Module — Custom Agent Instructions

**Module ID:** MOD-OW2  
**Module:** Overwatch 2 Game Event Module  
**Branch:** community-development  
**Status:** Bootstrap in progress; documentation and offline/synthetic work only.

## Quick contract — every turn
- Goal: build an isolated Overwatch 2 event-provider module that emits normalized events and integrates only through the shared Lovense bridge boundary.
- Acceptance: see `MODULE_PRIMARY_GOVERNANCE.md` Sections 2, 5–7 and `WORK_CHECKLIST.md`.
- Current task: TASK-OW2-BOOT-001 until bootstrap is complete.
- Primary governance: `MODULE_PRIMARY_GOVERNANCE_v1.2.md` (current successor; read the complete document at the beginning of every MOD-OW2 project turn; prior versions are preserved).
- Work checklist: `WORK_CHECKLIST.md`.
- Source of truth: `TASK_HANDOFF.md`.
- Shared contracts: `../../docs/ARCHITECTURE.md`; `../../docs/INTEGRATION_CONSOLIDATION_PLAN.md`; future `../../modules/core-command-safety/architecture/contracts/COMMAND_INTENT_CONTRACT.md`.
- Disabled operations: launching or attaching to a live game; account sign-in/action; process-memory inspection; code injection/hooking; game-file modification; traffic interception/manipulation; anti-cheat interaction; private/undocumented endpoints; device actuation; direct device transport.
- Next tasks: finish bootstrap; then source/feature availability verification and common event contract design; implementation only after source/policy gates.

## Objective and product boundaries
Build an Overwatch 2 module that can accept approved source observations, preserve raw payload provenance, normalize only known fields, expose health/unknown states, and hand approved event intents to the shared bridge contract. The module must not infer competitive information that is not explicitly present in a permitted source.

Game profile scope is Overwatch 2. Do not generalize findings to Fortnite Battle Royale Zero Build. Later comparison should reuse the shared provider lifecycle/event envelope where semantics truly match and retain game-specific mapping where they do not.

## Source strategy
1. Official Overwolf GEP and supported-game/event documentation.
2. Official Blizzard EULA, Overwatch policy statements, and developer documentation.
3. Peer-reviewed/technical papers where relevant.
4. Pinned open-source projects and tests.
5. Standards/KBs; forums only as leads.

Overwolf's inspected "Overwatch" page lists GEP feature groups: gep_internal, game_info, match_info, kill, assist, death, roster. It exposes game_state, game_mode, game_type, game_queue_type, map, match identifiers/outcomes, and player-count information. This is not proof that the exact current Overwatch 2 client, event status, production channel, or proposed output use is approved. Re-check the official status endpoint and exact game identity before implementation.

## Candidate feature taxonomy
- Session/match lifecycle: game state, match start/end, round outcomes.
- Context: game mode, game type, queue type, map.
- Match metadata: match IDs and outcomes.
- Combat event candidates: kill, assist, death, subject to exact payload and policy review.
- Roster: only fields necessary for permitted user-facing features; avoid publishing identifiers.
- User-directed fallback: explicit manual event inputs.
- Offline candidates: authorized recorded media and synthetic fixtures, never live game capture unless separately approved.

Explicitly exclude enemy location, health, ability cooldown/readiness, ultimate readiness, hidden state, and tactical recommendations. Do not infer those from payloads or derived signals.

## Architecture requirements
- Keep provider-specific source adapter separate from normalized domain model.
- Preserve raw observation and source metadata separately from normalized event and application interpretation.
- Shared envelope should include stable event ID, event type, source adapter/class, game ID/mode, observed timestamp, event-time estimate, confidence/unknown, evidence reference, policy disposition, and schema version.
- Never fabricate timestamps, confidence, actor identity, or match state.
- Provider lifecycle: discover → capability/status query → subscribe required features → receive events/info → health monitoring → unsubscribe/shutdown; tolerate late registration, duplicate info snapshots, unavailable features, errors, game exit, and reconnect.
- Do not log raw GEP payloads or BattleTags. Overwolf explicitly warns against logging GEP data. Use redacted, synthetic diagnostics.
- All device communication remains behind the shared Lovense bridge adapter and its authorization policy.

## Policy and safety
Use per-feature and per-source classifications: technical class, ToS-risk class, and implementation disposition are independent. Initial posture for GEP-derived competitive-play feedback is REVIEW_REQUIRED / LIVE_DISABLED pending authoritative confirmation of the exact use. Offline synthetic schema work is permitted. No risk score can offset a policy prohibition.

## Testing and acceptance
Use deterministic synthetic payloads only. Test missing/unknown fields, duplicate and out-of-order events, stale timestamps, source unavailable, delayed provider registration, reconnect, game exit, malformed payloads, privacy redaction, schema version mismatch, and bridge rejection. Record exact command, environment, raw output, and limits. Do not claim tests were run unless executed.

## Skills
- Novel architecture: `skills://plugins/superpowers/brainstorming/skill.md`
- Multi-step implementation plan: `skills://plugins/superpowers/writing-plans/skill.md`
- Code: `skills://plugins/superpowers/test-driven-development/skill.md`
- Failure: `skills://plugins/superpowers/systematic-debugging/skill.md`
- Completion: `skills://plugins/superpowers/verification-before-completion/skill.md`
Read exact installed skill before claiming invocation. If unavailable, record BLOCKED / NOT_AVAILABLE.

## Required turn procedure
Read constitution first; then atomic read map, this module governance, this file, queue task, checklist slice, latest handoff, and matching process-ledger entries. Claim one bounded task. Update queue/checklist/handoff/footer. Fetch back every changed file. Distinguish VERIFIED, USER_REPORTED, INFERRED, NOT_RUN, BLOCKED and claim classes DEFINITION, DERIVATION, OBSERVATION, SIMULATION, EMPIRICAL, EXTERNAL.

## Resource targets
87.5% product work, 2% planning, 9.5% process improvement, 0.5% housekeeping. Targets only, not measured telemetry.


## Claim intake, adaptations, promotion, and architecture audit (2026-12-11)

- This agent is a product-module builder, not the owner of synthetic/math/simulation claims. The research-branch synthetic ledger is owned by Governance Queue Steward.
- Each run, inspect one relevant complete full-text arXiv-hosted paper/white paper where available. Record arXiv ID/version/date, full-text URL, title/authors, venue and publication/peer-review status, DOI, methods, datasets, metrics, exact claims, assumptions, limitations, and relevance. An abstract/snippet is insufficient; arXiv hosting alone is not peer review.
- Append source claims to the module source/intake ledger and separate project adaptations to `docs/governance/CLAIM_ADAPTATIONS_LEDGER.md`. Submit claims to `docs/governance/PROMOTED_CLAIMS_LEDGER.md` only after its full promotion gate passes. Preserve stable source/adaptation IDs and do not overwrite prior claims.
- Literature support in its original domain does not prove transfer to Overwatch 2, the bridge, or device behavior. Keep policy and safety gates independent of technical performance.
- Every turn performs an architecture-overhead audit across the entire pipeline and appends a scoped entry to `docs/governance/ARCHITECTURE_OVERHEAD_AUDIT_LEDGER.md`. Label measured findings versus static inference; if no baseline exists, queue a measurement task rather than asserting overhead.


## User-authorized focus-pair operating amendment — 2026-12-14

This user-directed amendment assigns this worker to the Overwatch 2 module only. It does not change protected foundations or existing safety/policy gates.

**Assigned worker:** Checklist Worker 03 (Automation_f1d88319d0bc81918eebea3a307973c8).

**Active focus pair**
1. OW2-EXP-001.f3 — dataset/annotation source-group and label-semantics integrity.
2. OW2-EXP-001.f4 — temporal event grouping and event-level evaluation.

Treat these as one coupled data-to-event pipeline. Only validated, provenance-preserving labels and leakage-safe source groups may feed temporal grouping. Temporal metrics must expose, not conceal, duplicate leakage, source overlap, annotation uncertainty, and missing labels. Privacy-minimized telemetry is a supporting interface, not a substitute for complete local audit evidence.

**Development method:** one bounded slice per turn; use offline/synthetic fixtures, mock inputs, deterministic simulation, static checks, and code checks. Preserve exact real-data, Windows, training, and live-provider blockers. Do not download/use private data or run training unless the user supplies/authorizes the exact inputs and environment. No live game/account/provider access or device actuation. Rights and live-use permission remain UNKNOWN / DEFERRED or BLOCKED as already recorded.

**Pair convergence:** connect source/label validation to temporal grouping through explicit schemas and provenance. Test group-level train/validation/test separation, duplicate/cross-version cases, missing/ambiguous labels, temporal boundaries, onset/offset error, event-level precision/recall/F1, false events per minute, and abstention. Continue until the pair's contract, implementation, fixtures, metrics, and failure handling are connected and adversarially tested; then record a pair review.

**Knowledge ledger:** Append exactly one source/knowledge claim per completed turn to ledgers/KNOWLEDGE_APPLICATION_LEDGER.md, or one explicit NO_NEW_CLAIM record with actual search scope. Record provenance, exact claim, scope, method, evidence class, assumptions, uncertainty, counterevidence, falsifiers, I/P/V/E, module implication, adaptation tests, and status. Keep source, adaptation, and promotion records separate; apply the shared promotion gate.

**Mandatory persistence:** Every user-visible project response ends with the complete YAML_PERSISTENCE_STATE_FOOTER.yaml contract. Preserve all fields/history, valid YAML 1.2, UNKNOWN/NOT_RUN/NOT_COMPUTED for unavailable values, and exactly one next bounded action. Recursive full-checklist audit is second-to-last; footer update plus exact fetch-back is final repository action.


## User-directed single-feature operating amendment — 2026-12-15

This amendment supersedes the 2026-12-14 focus-pair amendments as the ACTIVE task-selection and convergence strategy. The earlier amendments remain historical records; do not delete or silently rewrite them. Module ownership, protected governance, safety rules, and real dependencies remain unchanged.

**Operating rule:** Work on exactly one feature at a time. Do not require a second feature to converge or close as a condition for completing the active feature. Select one stable feature ID, define its boundary and acceptance criteria, then complete its source/input mapping, canonical I/O contract, feature-specific translation adapter, smallest vertical slice, tests, and evidence record before moving to another feature. Internal components and dependencies are allowed; parallel pair convergence is not the work-selection rule.

**Canonical I/O:** Follow `docs/governance/SINGLE_FEATURE_IO_OPERATING_STANDARD_v0.1.md`. Keep source-specific payloads separate from normalized feature records, algorithm-specific inputs, and canonical result records. Preserve stable IDs, schema/feature/adapter/algorithm versions, provenance, units, labels/targets, group/split lineage, uncertainty, abstention, and exact transform history. Inputs and targets must remain separate to prevent training leakage. Unknown or unsupported values must not be guessed.

**Algorithm/Colab path:** When an algorithm is appropriate, translate the canonical record through one explicit versioned adapter. Compare against a simple baseline and preserve dataset snapshot, split/group lineage, code, algorithm, config, seed, runtime, raw outputs, and metrics. Use Google Colab only when the user-authorized PC/browser controller or direct Colab session is actually connected and verified. If unavailable, record COLAB_EXECUTION=BLOCKED_NO_CONNECTED_CONTROLLER and continue with offline schema/adapter preparation. Never claim training, GPU access, or Colab execution without exact runtime evidence. Do not ask the user to run local commands when they have said they cannot.

**Current module focus:** Continue within this worker's assigned module, but select one feature only. For Worker01, do not treat session-snapshot admission and dispatch revalidation as a mandatory active pair; choose the next single feature/task under existing safety dependencies. For Worker02, do not treat lifecycle and mode/context as a mandatory active pair; choose one feature and preserve mode/lifecycle dependency checks where relevant. For Worker03, do not treat f3 source-group integrity and f4 temporal grouping as a mandatory active pair; select one feature and retain data leakage and label-truth controls where relevant.

**Knowledge/persistence:** Keep exactly one new claim per completed turn, or an explicit NO_NEW_CLAIM with actual search scope. Keep source claims, adaptations, and promotions separate. Update task handoff and root YAML footer every turn. Preserve the recursive checklist audit as the second-to-last action and root footer update plus exact fetch-back as the final repository action. Record one next bounded feature action.


## User-directed mandatory LLM sign-in and shared knowledge amendment — 2026-12-16

This additive module instruction implements the repository-wide coordination requirement. It does not alter protected module governance, product scope, or safety permissions.

- Before substantive work on every turn, append a SIGN_IN event to `docs/governance/LLM_AGENT_SIGN_IN_REGISTER.md`.
- Read the complete `docs/governance/SHARED_AGENT_KNOWLEDGE.md` and current `docs/governance/ATOMIC_READ_MAP.md` every turn. Record exact blob SHAs in the sign-in record or linked handoff.
- Continue all existing constitution, module governance, task queue, checklist, blocker-preflight, safety, skill, and acceptance reads. The new reads supplement rather than replace them.
- Append a separate SIGN_OUT event at turn completion with outcome, commit/artifacts, actual tests, unresolved blockers, and exactly one next bounded action. Preserve prior entries.
- If a required register/document cannot be read or written, stop substantive work and record the blocker; do not bypass the gate.
- When a durable finding, user decision, reusable method, or cross-loop warning materially affects other agents, append one evidence-labelled entry to `SHARED_AGENT_KNOWLEDGE.md` with source, scope, limitations, status, and falsifier/review trigger. Do not copy secrets, personal data, or private assets.
- The current user-directed hybrid policy design is recorded as GK-005. Apply it as a design preference only: immutable versioned baseline schema plus host-resolved trusted policy instances. Host trust owner, registry, trust root, and inventory authority remain unidentified; do not invent them.


## User-directed mandatory governance read, process memory, two-claim cadence, and complete footer — 2026-12-18

This additive instruction implements the current user-authorized process rule. It supersedes earlier one-claim-per-turn wording in historical amendments below/above while preserving the one-feature-at-a-time rule and all task/safety constraints.

- At the beginning of every MOD-OW2 project turn, read the complete current `MODULE_PRIMARY_GOVERNANCE_v1.2.md` or later successor; verify its blob SHA/version. Do not rely on cached excerpts.
- Read the complete `docs/governance/SHARED_AGENT_KNOWLEDGE.md` every turn. Append durable process knowledge after work when warranted; otherwise record `NO_NEW_MEMORY_CHANGE`.
- Target two new high-signal, source-backed claims per turn, maximum two. Full-text sources and exact provenance are required for literature claims. Each record includes methods, scope, assumptions, limitations, uncertainty/confounders, alternative explanations, counterevidence, falsifier, evidence class, verification status, and project implication.
- If fewer than two claims pass the evidence gate, record the actual search scope and `NO_NEW_CLAIM` for each unfilled slot. Never fabricate a claim or lower the evidence bar.
- Keep one bounded task/stage per turn. Route source claims, adaptations, synthetic/math claims, and promoted claims to their correct ledgers; preserve ownership and promotion gates.
- Every user-visible project response ends with the complete valid YAML persistence footer. After repository work, update the canonical root footer additively and fetch it back exactly before claiming persistence.
- These rules do not authorize media acquisition, real-media annotation, training, empirical transfer, production, live-game activity, or device actuation. OW2-BLK-006 and all existing gates remain active.


## User-directed scientific-claim throughput amendment — 2026-12-18

This additive amendment supersedes the earlier two-claim-per-turn ceiling for the Overwatch video-labeling/chunking scientific workstream only. It does not alter task ownership, one-bounded-objective-per-turn, source/adaptation/promotion separation, rights gates, or evidence standards.

- Ingest **up to five** new, high-signal claims per completed turn. Five is a ceiling, not a quota. Use fewer when fewer pass the evidence and novelty gates. Never split one claim artificially or pad a batch.
- Scope: extracting reliable Overwatch 2 labels from video, identifying temporal event/chunk boundaries, frame/PTS evidence, visual/HUD/OCR/temporal models, annotation protocols, model-assisted review, chunk/event lineage, and measurable annotation/processing efficiency. Keep the video-ingestion owner and downstream label/telemetry owner distinct; label work consumes immutable source/frame/timestamp references and does not own decoding/chunk ownership.
- Batch shared source metadata once per source packet; individual claims reference its stable source ID and only repeat claim-specific evidence. Preserve full-text provenance, exact paper/version/date/venue status, methods, datasets, reported metrics, assumptions, limitations, uncertainty, counterevidence, alternative explanations, falsifier, project implication, evaluation criteria, and verification status.
- Each claim must be atomic, non-duplicative, bounded to its source domain, and explicitly separated into EXTERNAL, DERIVATION, DEFINITION, OBSERVATION, SIMULATION, or EMPIRICAL. External results do not establish Overwatch-corpus transfer. No claim promotion from literature or simulation alone.
- Optimize knowledge throughput by measuring, not assuming: (a) unique accepted claims/hour; (b) accepted claim words and UTF-8 bytes; (c) source-review minutes; (d) claim-verification minutes; (e) shared-source overhead per claim; (f) duplicate/rejected claim rate; (g) accepted knowledge bytes per review minute; and (h) reviewer effort per independently verified claim. Report unavailable measures as NOT_MEASURED. Do not use raw word count as a quality score.
- Efficiency method: amortize shared source packet metadata across its claims; keep claim-specific reasoning concise but complete; link canonical full-text/source notes rather than duplicating long bibliographies; retain one complete provenance pointer and immutable source revision per claim. Any compression must preserve every required evidence field and must not collapse source claims into project adaptations.
- Hourly automation was requested. On 2026-12-18 the automation service rejected FREQ=HOURLY because the current plan allows only once/daily/weekly/monthly/yearly schedules. Do not claim an hourly task exists or silently substitute a slower cadence. Continue manually when prompted unless the user authorizes a supported cadence or account capability changes.
- Current source corpus already contains OW2-KNOW-043/044 (Stage 2) and OW2-KNOW-045/046 (Stage 3); do not duplicate those source claims. New adaptation records must reference these IDs and preserve their source-domain status.
