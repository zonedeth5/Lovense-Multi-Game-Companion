# Problem-Specific Research Fork Backlog

**Authority:** STATE_CONSTITUTION.md; PI-2026-12-10-012  
**Owner:** Governance Queue Steward on `research/signal-fusion-pixel-mapping`  
**State:** CANDIDATES_ONLY; no fork has been activated by this backlog.

## Activation gate

Create or resume one research fork only when all of the following are true:

1. No eligible P0–P3 product, safety, source, verification, or governance task remains that should take priority.
2. The cross-project queue has been reviewed; no other project/module needs immediate ledger-janitor assistance.
3. Required source/adaptation/promotion ledger maintenance is current, with no unresolved provenance, deduplication, migration, or audit task that blocks reliable research.
4. The selected fork has a concrete falsifiable objective and can be run offline without live-game, account, protected-process, network interception, or device access.
5. A separate fork workspace, immutable goal/acceptance definition, recursive checklist, raw-results area, and YAML persistence footer are created before execution.

If any gate fails, leave the fork in backlog state and continue the first eligible project task. Do not create parallel loops merely to keep agents busy.

## Candidate forks

### RF-FTNZB-MODE-001 — Zero Build mode classification under missing, stale, and conflicting provider signals

- **Problem:** A supported provider may expose several mode-related fields whose freshness, availability, or meaning differs by game version and playlist rotation.
- **Question:** Can a small deterministic classifier distinguish documented Zero Build signals while keeping false-positive Zero Build classification at zero on the defined adversarial fixture set and abstaining on ambiguity?
- **Baseline:** Exact-field rule using documented `build_mode` and explicit no-build playlist values; unknown-by-default.
- **Alternatives:** single-field rule; multi-field deterministic rule; calibrated probabilistic rule only if labelled data and a justified calibration set exist.
- **Metrics:** false-positive rate, false-negative rate, abstention, stale-signal rejection, conflict detection, processing delay, and minimal retained fields.
- **Falsifiers:** any ambiguous/unsupported input classified as Zero Build; source-version drift silently accepted; confidence asserted without calibration data.
- **Output:** versioned parser, adversarial fixture matrix, source-version compatibility table, raw case results, and a promotion submission. Synthetic pass is not live compatibility.

### RF-OW2-SOURCE-001 — Overwatch GEP identity, health, and retail-client mapping uncertainty

- **Problem:** Provider game identity, public-test identity, retail-client mapping, and event health can diverge.
- **Question:** What minimum authoritative evidence is required to establish the exact supported retail client and feature-level availability without live gameplay or protected-process access?
- **Baseline:** Official provider type definitions, sample manifests, documented health endpoints, and provider clarification.
- **Metrics:** source identity completeness, field provenance, status freshness, unresolved mapping count, and false-availability claims.
- **Falsifiers:** treating a canonical provider ID as proof of retail-client equivalence; treating sample health JSON as current status; promoting stale/unknown feature status.
- **Output:** source dossier, provider question, health-status parser fixture, and explicit UNKNOWN/BLOCKED disposition where evidence is absent.

### RF-LOWTELEM-FUSION-001 — Minimal-telemetry multimodal evidence fusion

- **Problem:** Screen, offline video, audio, and telemetry can be correlated or derived from the same underlying frames; raw capture may add privacy, storage, and processing cost without independent evidence.
- **Question:** Does compact feature extraction preserve task performance and calibrated abstention relative to a raw-media baseline on matched session-level holdouts?
- **Baseline:** compact common-basis features versus raw-media baseline; no presumed tensor/deep-learning advantage.
- **Metrics:** Pareto vector `(FPR, FNR, abstention, delay, robustness loss)`, plus CPU/GPU, memory, bandwidth, storage, and retention burden.
- **Falsifiers:** apparent gains disappear on session-separated holdouts; correlated modalities are counted as independent; telemetry reduction worsens safety-critical abstention.
- **Output:** paired benchmark protocol, seeds, raw per-case results, Pareto comparison, and reproducible adaptation proposal.

### RF-SCHED-UNCERTAINTY-001 — Scheduler dispatch and uncertain-delivery invariants

- **Problem:** Admission-time authorization can become stale before dispatch, and uncertain delivery must not trigger unsafe replay or silent recovery.
- **Question:** Can a finite-state/property-based model establish target, grant, session-generation, queue, Stop-priority, and uncertainty-latch invariants under concurrency and clock-edge cases?
- **Baseline:** Current typed intent and validator contracts; explicit state-machine model.
- **Metrics:** invariant violations, race coverage, duplicate dispatch, unsafe retry, stale receipt acceptance, and state-space coverage.
- **Falsifiers:** any trace dispatches without fresh exact authorization/target, retries uncertain delivery automatically, or reports physical stop without evidence.
- **Output:** formal/derivational claim, model checker or deterministic trace harness, counterexamples, and bounded implementation recommendations.

## Per-fork loop contract

Every activated fork must contain:

- One primary objective and one falsifiable research question.
- A fixed scope, explicit exclusions, and dependency map.
- Source claims, adaptations, synthetic/math/simulation claims, and promoted claims kept in separate linked ledgers.
- A baseline and genuinely distinct alternatives, with matched inputs and predeclared metrics.
- Session/match-level train/validation/test separation where data are used; no frame-level leakage.
- Assumptions, equations, code revision, seeds, raw per-case outputs, uncertainty, limitations, counterexamples, and falsifiers.
- A recursive stable-ID checklist; no parent completion before all descendants pass.
- An architecture-overhead audit and full YAML footer on every turn.
- A stop/exit gate: conclude, revise, or reject when the hypothesis is falsified or marginal value is exhausted.
- No automatic production merge or claim promotion.

Forks are activated one at a time unless the user explicitly authorizes parallel execution.


## User-directed candidate selection and comparison preference — 2026-12-10

Research forks should retain a broad but bounded option set. Prioritize robust feature coverage, reliability, ease of use, low overhead, efficiency, maintainability, and frontier methods with testable value. Do not select a method merely because it is newer or smaller.

For each activated fork:
- Keep the deterministic/simple baseline and up to four materially distinct alternatives where useful.
- Include frontier methods only when a concrete problem, data permission, baseline, and falsifier exist.
- Compare on matched fixtures and report the Pareto frontier across quality, reliability, abstention, latency, CPU/GPU, memory, bandwidth, storage, privacy, and maintenance cost.
- Preserve negative results and rejected candidates.
- Do not let a weighted score override safety, policy, privacy, or user-consent gates.
- The user retains final acceptance authority over module/product choices; fork results are evidence and recommendations, not automatic adoption.
