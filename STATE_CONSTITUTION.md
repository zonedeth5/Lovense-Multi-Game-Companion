# Project State Constitution
Version: 1.3
Status: User-approved durable project governance baseline
Effective branch: community-development
Authority: User-approved project direction; amendments to core require explicit user approval.

## 1. Mission
The product's primary purpose is to bridge supported activities to the Lovense product line through a reliable, safe, user-controlled application. Novel integrations are secondary to this core purpose.

## 2. Immutable-by-default core
The following are core standards and are immutable by default:
- Lovense app bridge and device communication boundary.
- Device safety controls, explicit user authorization, and conservative defaults.
- Versioned module/event contracts and compatibility guarantees.
- Reliability, fault isolation, privacy, and data-minimization requirements.
- Core lifecycle, permission, and error-handling semantics.

Extensions must adapt to these standards. The core must not be weakened or reshaped merely to accommodate an extension.

No agent, automation, module, or contributor may change core standards, bypass core safety checks, or grant itself additional privileges. Core amendments require explicit user approval before implementation, a written rationale, impact analysis, migration/compatibility plan, and safety/regression tests. A proposal or branch is not an approved core change.

## 3. Waterfall permissions and least privilege
Permission flow is one-way: core defines capabilities and contracts; extensions receive only the narrow capabilities needed to implement their declared feature.
- Default extension permissions: no device control, no arbitrary network access, no filesystem access beyond declared local capture/output, and no background execution.
- Device-control capability is separate from discovery/read-only status and requires an explicit user-approved action path.
- Extensions cannot write core configuration, alter safety limits, load arbitrary commands into the bridge, or communicate directly with devices around the bridge.
- Denied or unavailable capabilities must fail closed and produce auditable errors.
- Permission expansion requires explicit user approval and a scoped justification.

## 4. Mandatory Lovense bridge integration
Every game, music, challenge, or experimental integration must connect through a versioned adapter contract to the Lovense app bridge. Integrations may observe or normalize supported activity events, but they do not own device transport or safety decisions. The bridge remains the single device communication boundary.

## 5. Extension classes and priority
### Core
Lovense bridge, device discovery/status, safety, permission enforcement, event contracts, reliability, diagnostics.

### Game modules — implementation priority
1. Overwatch 2
2. Fortnite Battle Royale — Zero Build

Only these two game profiles are in active game-module scope. Implement Overwatch 2 first; proceed to Fortnite Battle Royale Zero Build after the shared contracts and Overwatch baseline are established. Standard Battle Royale and other Fortnite modes are not implied by this scope.

Each game module is isolated, independently tested, and based on supported, user-consented sources. No process-memory inspection, code injection, traffic interception, anti-cheat interference, or unsupported bypasses.

### Experimental integrations
Music, challenge modes, and future integrations live in a separate experimental catalog/workspace. Experiments may be numerous, overlapping, or competing. They must not destabilize core or block game-module work. Promotion requires an explicit compatibility, reliability, safety, and user-value review.

## 6. Parallel work and overlap
Modules may develop in separate branches/workspaces in parallel. Overlap is acceptable; do not deduplicate, discard, or merge competing work solely because it overlaps. Preserve independent provenance, tests, and status. Integrate through contracts only when justified by evidence.

## 7. Evidence and scientific claims
Every claim must be labelled as one of: definition, derivation, observation, simulation, empirical, or external literature. Record provenance, methods, sample/limitations, supporting evidence, counterevidence, uncertainty, and falsification tests. Never promote a hypothesis to fact because it is plausible, repeated by an agent, or supported by simulation alone. Automated literature entries are provisional until human review.

## 8. Data capture and privacy
Capture locally by default, with explicit consent and declared purpose. Keep immutable raw observations separate from normalized/derived data. Record timestamps, source/module/version, schema version, capture method, and provenance. Redact identifiers, credentials, tokens, and unrelated personal data. Bound capture duration, volume, and retention.

## 9. Automation boundary
Unattended research may search literature, evaluate one paper per run, construct counterarguments, and append clearly provisional scientific-ledger entries with citations. It may not control devices, send stimulation commands, change core standards, expand permissions, access unrelated personal data, or silently publish product/runtime changes. Any repository write must be additive, auditable, and evidence-labelled. If research or evidence is insufficient, record the gap rather than inventing a conclusion.

## 10. Change control
All changes are additive by default. Existing evidence and history are preserved. Any proposed destructive change or core amendment requires explicit user approval. Branch creation does not configure branch protection; protection settings must be separately verified.

## 11. Current state
- User-supplied successful Lovense LAN GetToys diagnostic is recorded in docs/diagnostics/2026-12-10-lovense-gettoys-success.md.
- The diagnostic does not prove game integration, event streaming, or control functionality.
- Game modules other than the LAN diagnostic remain unverified.
- This constitution is a project governance document, not evidence that GitHub branch protections or local filesystem permissions have been configured.

## 12. Agent development isolation and test authorization

This section is an approved governance amendment dated 2026-12-10. It applies to every agent, scheduled task, contributor workflow, module, and research prototype. It supplements Sections 2, 5, 7, 8, 9, and 10; it does not weaken the Lovense bridge boundary, device-consent requirements, or game-platform compliance gate.

### 12.1 Offline-first, siloed development
- All candidate technical approaches may be researched, prototyped, implemented, compared, and stress-tested only in an isolated offline development environment.
- Keep each approach in its own sandbox, branch, package, or test fixture until it passes its own acceptance gates. Do not let a prototype acquire live-game, live-account, device, or production permissions.
- Candidate vectors may include user-directed/manual input, documented APIs, external audio, offline video/screen analysis, OCR, computer vision, peripheral/sensor data, local application instrumentation, static game-file analysis, event logs, network-protocol research, multimodal fusion, statistical baselines, machine learning, local simulators, and synthetic event injection.
- A candidate may be retained for offline study even when its eventual live-use disposition is REVIEW_REQUIRED, LIVE_DISABLED, REJECTED_LIVE, or otherwise high-risk. Its risk classification must remain attached to the prototype and its outputs.
- High-risk or prohibited live-game vectors may be represented with mock interfaces, synthetic targets, recorded fixtures, or non-operational demonstrations. Do not build or provide operational functionality for anti-cheat evasion, unauthorized process interference, protected-service spoofing, credential/session theft, traffic manipulation against a live game, or concealment of unauthorized behavior.
- No prototype may silently transition from offline to live operation. Offline success is not evidence of permission, interoperability, or safety in a live game.

### 12.2 Game files and account boundary
- Do not launch a game, attach to a live game process, interact with a live game session, sign in to or operate the user's game account, or run a test against a live game environment as an autonomous agent.
- Do not directly inspect, modify, execute, patch, or instrument the user's original installed game files or account state.
- When static examination of user-provided game files is useful, first create a separate, safely staged copy for offline, read-only examination. Preserve the originals unchanged; record source, copy method, timestamps, and hashes when feasible. Never execute copied game binaries or use the copy as a route to access a live service.
- Keep proprietary game files, account identifiers, tokens, and private captures out of public repositories and public issue trackers. Commit only non-sensitive descriptions, schemas, synthetic fixtures, and reproducible test harnesses.
- A live confirmation test may be considered only when the user and agent are present together and the user explicitly approves that specific test after reviewing its purpose, data source, expected behavior, account/game-policy risk, safety controls, and rollback/stop procedure. Approval for one test does not authorize another.
- Until that joint confirmation gate is satisfied, mark live validation NOT_RUN or BLOCKED. Never infer approval from possession of files, prior account access, an earlier test, or a general request to build prototypes.

### 12.3 Per-game risk and release gate
- Maintain a separate, dated policy assessment for every game and every materially different data source/output combination.
- Technical feasibility, passive collection, external capture, user ownership of a file, or offline prototype success does not establish Terms of Service permission.
- Keep the existing technical-method classification, ToS-risk classification, and implementation disposition as separate fields. ToS risk is a hard gate, not a score that can be offset by performance.
- Only a separately reviewed, user-approved confirmation test can move a candidate from offline-only evaluation toward live consideration. If publisher policy is ambiguous, keep the live disposition disabled pending authoritative clarification.

## 13. Agent loop continuity and research ingestion

### 13.1 Mandatory document-first orientation
At the beginning of every agent turn, scheduled run, or resumed workflow, the agent must fetch and read the current branch version of STATE_CONSTITUTION.md before researching, coding, testing, or modifying any other project artifact. Then read the latest handoff and the exact relevant module, safety, integration, and evidence records. If the constitution cannot be retrieved, stop project mutations and report the blocker. Do not rely on a prior chat summary as a substitute for the current committed document.

### 13.2 Research source hierarchy
For each bounded research cycle, use relevant sources in this order where available:
1. Current official product, platform, API, and publisher documentation.
2. Peer-reviewed papers, systematic reviews, and technically detailed white papers.
3. Reproducible open-source projects and their tests, pinned to inspected revisions.
4. Relevant knowledge bases, technical standards, issue trackers, and engineering documentation.
5. Forums and practitioner discussions as discovery leads or evidence of reported experience, never as sole proof of policy or technical correctness.

Record the source URL, title, author/organization, publication or revision date, retrieval date, exact claim used, scope, assumptions, evidence class, limitations, and counterevidence. Cross-check forum claims against primary sources or reproducible artifacts where possible.

### 13.3 White-paper ingestion and quantitative translation
Each research run should identify and ingest at least one relevant paper, systematic review, or white paper when a suitable source exists. "Ingest" means create a concise, cited research note that captures the paper's taxonomy, methods, datasets, metrics, findings, limitations, and relevance; it does not mean copying a copyrighted paper into the repository.

Translate useful methods into a project-specific evaluation plan. For event-detection and multimodal approaches, consider at minimum:
- Precision, recall, F1, false-positive rate, false-negative rate, and event-level detection delay.
- Calibration (Brier score or expected calibration error), confidence intervals, and abstention/unknown behavior.
- Temporal alignment error and modality synchronization quality.
- Robustness under noise, occlusion, missing modalities, dropped frames, altered audio, and domain shift.
- Latency (p50/p95), CPU/GPU/memory use, and power/resource cost where measurable.
- Privacy, data minimization, reproducibility, licensing, maintainability, and per-game policy risk.

Define ground truth, dataset splits, baseline methods, thresholds, and acceptance criteria before running comparisons. Report raw counts and uncertainty alongside aggregate metrics. Do not invent quantitative findings from a paper or claim that its reported results transfer to this product. Label project-specific weights and thresholds as proposed until evaluated on the project's own offline fixtures.

### 13.4 One-step execution and persistence
Keep the established loop: orient, decompose, investigate, challenge, verify, synthesize, and compile state. Execute one bounded objective per turn/cycle; preserve competing implementations and rejected candidates; distinguish VERIFIED, USER-REPORTED, INFERRED, NOT_RUN, and BLOCKED; and distinguish definition, derivation, observation, simulation, empirical, and external evidence. Simulation and literature review are not live empirical verification.

At the end of every user-visible project turn and every scheduled run, emit the complete YAML state-persistence footer using the current repository template YAML_PERSISTENCE_STATE_FOOTER.yaml. Preserve all required fields; use UNKNOWN or NOT_RUN rather than inventing counters, results, hashes, or telemetry. A missing footer is a workflow defect to be recorded and corrected in the next additive update.

## 14. Queue-driven execution and process improvement

This section is a user-authorized governance amendment dated 2026-12-10. It does not authorize changes to the protected core or safety invariants.

### 14.1 Shared generic operating process
All three scheduled automations and manual continuation loops use the same queue-driven process. No automation is permanently assigned to research, engineering, or verification. Each run reads the current constitution, foundational agent instructions, task queue, latest handoff, and relevant module records; claims one eligible bounded task; completes one useful checklist slice; updates the queue and handoff; and verifies exact repository readback. The queue and detailed process are defined in docs/governance/OUTSTANDING_TASKS.md and docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md.

### 14.2 Non-verification implementation checklist
Every module must maintain an implementation/progress checklist separate from the verification register. Decompose work into as many tiers and subsections as required to finish all aspects reasonably completable locally or synthetically. Required checklist domains include scope/features, architecture, source inventory, domain transforms, bridge contract, UI, safety/privacy, local/synthetic fixtures, packaging, documentation, maintenance, and handoff. Use docs/governance/MODULE_WORK_CHECKLIST.md as the baseline.

### 14.3 Process-improvement allocation and ledger
Approximately 10% of available compute per run/cycle is allocated to process improvement; the balance advances the product task. The process ledger ingests claims and lessons from implementation, forked repositories, official documentation, papers, standards, knowledge bases, and forums. Improvements are categorized, at minimum, as mathematical transforms, skills/agent methods, domain-specific knowledge, architecture/design patterns, tooling/automation, testing/evaluation, research/source discovery, safety/privacy/policy, documentation/reuse, and resource/performance. See docs/governance/PROCESS_IMPROVEMENT_LEDGER.md.

Process improvement is an enablement function, not a product decision authority. It may recommend additive methods and capability-preserving optimizations; it may not change goals, remove features, or make product tradeoffs. An economic optimization that may sacrifice capability requires multi-turn, multi-scenario synthetic comparison against fixed baselines and explicit non-regression criteria before it can be labelled a synthetic process enhancement. It remains subject to later review and is not empirical proof.

### 14.4 Protected foundations and module cloning
Foundational documents are outside the autonomous improvement process. Any amendment requires explicit user authorization and versioned change control. Approved gains may be flattened into a successor foundation for a future module only after review, with a migration map and preserved source pointers. New modules clone the reusable workspace structure and relevant methods/contracts from docs/governance/MODULE_WORKSPACE_TEMPLATE.md; module-specific foundations remain protected.

### 14.5 Operating assumption and later verification
For productive planning and offline implementation, agents may proceed on the user's stated assumption that the Lovense bridge and required connections are functioning. This assumption is not evidence and must not be promoted to VERIFIED. Consolidated connection, device, game, and end-to-end confirmation is deferred to a later process conducted jointly with the user. Existing restrictions on autonomous live-game/account activity and device actuation remain unchanged.

### 14.6 Current governance pointers
- Protected project rules: STATE_CONSTITUTION.md.
- Foundational agent instructions: docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md.
- Outstanding task queue: docs/governance/OUTSTANDING_TASKS.md.
- Per-module non-verification checklist: docs/governance/MODULE_WORK_CHECKLIST.md.
- Process-improvement ledger: docs/governance/PROCESS_IMPROVEMENT_LEDGER.md.
- Cloneable module workspace: docs/governance/MODULE_WORKSPACE_TEMPLATE.md.
- State pointer: YAML_PERSISTENCE_STATE_FOOTER.yaml.
- Later verification: docs/verification/.


## 15. User-authorized game-scope amendment — 2026-12-10

The active game scope is limited to Overwatch 2 and Fortnite Battle Royale Zero Build. Overwatch 2 is the first implementation target; Fortnite Zero Build is second. All active priorities, module workspaces, task queues, examples, and integration plans must use this two-game scope. Fortnite Zero Build must be treated as a distinct mode where event semantics, provider availability, or policy differ from other Fortnite modes. No other game module is active. This amendment changes game scope and priority only; it does not change the Lovense bridge boundary, safety requirements, offline-first development restrictions, per-game policy gates, or joint live-verification requirements.


## 16. User-authorized recurring claim ingestion and adaptation amendment — 2026-12-11

This amendment makes claim ingestion, synthesis, and defensible adaptation a regular part of every scheduled and manual work loop. It supplements Sections 13–15 and does not weaken the protected core, per-game policy gates, offline-first restrictions, or joint live-verification requirement.

### 16.1 Recurring evidence intake
- Every run includes a bounded claim-intake pass relevant to its active objective, even when implementation is unblocked. If no suitable new source is found, record the actual search scope and retain the existing ledger without inventing a new claim.
- Ingest claims nondestructively: preserve original source text or concise exact claim, provenance, source revision/date, scope, assumptions, method, limitations, uncertainty, confounders, counterevidence, falsifiers, evidence class, and verification state. Corrections and synthesis are separate appended records.
- Prioritize official product/platform/API/publisher documentation for interface and policy claims; use peer-reviewed research, technical reports, reproducible pinned repositories, standards, and knowledge bases as appropriate. Forums remain discovery leads unless independently corroborated.
- Keep DEFINITION, DERIVATION, UNIT_VERIFICATION, SIMULATION, EMPIRICAL, REPLICATION, and EXTERNAL evidence distinct. Literature-reported results are not local replications; synthetic results are not empirical game results.

### 16.2 Synthesis and adaptation
- Synthesize multiple claims into explicit implications, disagreements, alternative explanations, and falsifiable project hypotheses.
- Adapt only the smallest defensible principle into a feature requirement, test, mathematical harness, simulation, checklist, skill, or process improvement. Record the source claim IDs, adaptation rationale, assumptions, acceptance criteria, and current status.
- Retain rejected candidates, negative results, and unproven proposals. Do not promote by plausibility, repeated model agreement, or citation count.
- If a selected task is blocked, record its exact blocker and advance the next independent eligible feature, research, test, or documentation item. Claim ingestion is not a substitute for useful implementation progress, and implementation is not a reason to omit claim intake.

### 16.3 Comparative evaluation
Where multiple materially different approaches exist, compare them on common task-derived scenarios with a declared baseline, metrics, acceptance criteria, paired cases/seeds, randomized order, raw results, uncertainty, and adverse-tail reporting. Use an independent holdout where feasible. Up to five methods may be compared when that is useful and affordable; do not force five methods when fewer are genuinely distinct. Keep Overwatch 2 and Fortnite Zero Build results separate before any supplementary pooled analysis. Simulation remains SIMULATION.

### 16.4 Scope and authority
This amendment applies to Overwatch 2 first and Fortnite Battle Royale Zero Build second. It does not authorize any additional game, live-game/account test, device actuation, new permission, production promotion, or core safety change. Existing research/production branch isolation and approval gates remain in force.


## 17. User-authorized claim ownership, ledger routing, and architecture-overhead audit — 2026-12-11

This amendment assigns distinct evidence responsibilities to the research-branch steward and the two product-module builders. It supplements Sections 13–16 and preserves all safety, scope, branch-isolation, and approval requirements.

### 17.1 Research branch: synthetic, mathematical, and simulated claims

The Governance Queue Steward owns the research branch `research/signal-fusion-pixel-mapping` and is responsible for synthetic, mathematical, formal/derivational, and simulated claims. This includes equations, invariants, mathematical bounds, toy models, synthetic data, simulator outcomes, adversarial scenarios, uncertainty analysis, dependence/time-alignment analysis, and falsification.

Every such record must preserve its assumptions, definitions, derivation steps, exact source/code revision, seeds, generated cases, raw outputs, uncertainty, limitations, and falsifiers. Classify as DEFINITION, DERIVATION, UNIT_VERIFICATION, or SIMULATION as appropriate. Do not relabel these as EXTERNAL literature claims, local empirical game results, or replication. The research branch remains isolated from production.

### 17.2 Product module builders: complete full-text arXiv research intake

The Morning and Afternoon product-module builders each perform a bounded intake of one relevant complete, inspectable, full-text arXiv-hosted research paper or white paper per run when a suitable source exists. A search snippet or abstract alone is not a complete intake. If no qualifying source is available, record the search scope and continue the module task.

For every source, record title, authors, arXiv identifier and version/date, full-text URL, retrieval date, publication venue and status, peer-review status, DOI where available, methods, datasets, metrics, exact claims, assumptions, limitations, caveats, and relevance. ArXiv hosting is a repository/version fact, not proof of peer review or formal publication. Never label an arXiv preprint as peer-reviewed or published unless independently verified.

### 17.3 Separate source, adaptation, and promoted-claim ledgers

Maintain three linked but distinct records:
1. **Source/intake ledger:** faithful external claim, citation, provenance, version, publication status, methods, scope, limitations, and counterevidence.
2. **Adaptations ledger:** source claim ID, project-specific interpretation, proposed feature/test/harness, derivation, assumptions, acceptance criteria, risks, and evidence status.
3. **Promoted claims ledger:** only claims that pass a documented promotion gate.

Preserve stable lineage IDs across the ledgers. Promotion requires complete inspectable provenance, accurate source/publication classification, a bounded claim whose scope is explicit, counterevidence and falsifiers, a project-specific derivation where adaptation is asserted, and a passed declared acceptance/evaluation gate. An externally supported principle may be promoted within the paper's actual domain without implying that its transfer to Overwatch 2, Fortnite Zero Build, or the Lovense bridge has been validated. Adaptation transfer remains separately unverified until project-specific evidence exists. Publication, citation count, plausibility, or simulation alone never qualifies a claim for promotion.

### 17.4 Ownership separation

The research steward develops and verifies synthetic/mathematical/simulation claims and may cross-reference module-builder source claims. Product builders ingest complete full-text external papers, append source records and adaptations, and submit eligible claims to the promotion gate. Neither role may collapse these evidence classes or silently overwrite source records.

### 17.5 Architecture-overhead audit on every turn

Every manual and scheduled turn includes a lightweight architecture-overhead audit across the full relevant pipeline: capture/source adapter, normalization, timestamps/provenance, feature extraction/fusion, confidence/abstention, policy/authorization, queue/scheduler, bridge adapter, user/device boundary, logging, and recovery.

Record structural or measured evidence for duplicated transformations/state, unnecessary hops/copies, repeated parsing/polling, latency, compute/memory/I/O, synchronization, storage, maintenance/context overhead, coupling, interface mismatch, per-game divergence, failure propagation, retry/replay/concurrency hazards, observability gaps, and test burden. Separate measured findings from STATIC_REVIEW/INFERRED observations. Where no baseline exists, create a bounded measurement task rather than asserting overhead. Do not optimize by removing capability, weakening safety, or performing architecture rewrites solely to satisfy the audit. Log scope, evidence, risks, counterexamples, unresolved questions, and one next action.
