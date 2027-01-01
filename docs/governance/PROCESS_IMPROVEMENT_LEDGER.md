# Process Improvement Ledger

**Version:** 1.0  
**Allocation:** Historical policy was approximately 10% per run/cycle; current user-directed operational target is 1% per turn for bounded workspace-file review/adaptation screening (2026-12-15). Actual compute consumption is NOT_MEASURED.  
**Protected boundary:** This ledger may improve the work process; it cannot amend foundational documents or make product goal/design decisions.

## Purpose

Operate as an enablement/HR function for the project: discover, organize, evaluate, preserve, and make reusable the methods, skills, and knowledge that help agents execute the application work more effectively. Product goals, feature breadth, design priorities, and capability tradeoffs remain outside this ledger's authority.

## 1. Historical ten-percent allocation (superseded 2026-12-14)

- Reserve approximately 10% of each run/cycle's available reasoning and tool budget for process improvement.
- The remaining approximately 90% advances the selected product task.
- If the run is too constrained to allocate a full 10%, record the actual allocation; never fabricate compute accounting.
- Process work must not block or replace the primary task. It may be deferred and carried to the next run.
- Base candidate improvements on claims ingested, implementation experience, defects, measurable friction, and lessons from inspected forked repositories, open-source projects, forums, knowledge bases, standards, official docs, and papers.

## 2. Improvement categories

Use one or more categories; add new categories when needed.

1. MATHEMATICAL_TRANSFORMS — transforms, mappings, coordinate changes, normalization, signal processing, optimization, complexity reduction, formal methods.
2. SKILLS_AND_AGENT_METHODS — reusable skills, prompts, checklists, decomposition methods, tool-routing, research/verification procedures.
3. DOMAIN_SPECIFIC_KNOWLEDGE — game/application semantics, supported APIs, event taxonomies, device/bridge behavior, platform constraints.
4. ARCHITECTURE_AND_DESIGN_PATTERNS — module boundaries, adapters, state machines, interfaces, caching, fault isolation, extension patterns.
5. TOOLING_AND_AUTOMATION — scripts, build/test harnesses, repository workflows, task queue automation, local developer experience.
6. TESTING_AND_EVALUATION — synthetic fixtures, metrics, baselines, property tests, fuzzing, regression methods, benchmark design.
7. RESEARCH_AND_SOURCE_DISCOVERY — search strategies, source ranking, literature ingestion, reproducibility, provenance capture.
8. SAFETY_PRIVACY_AND_POLICY — fail-closed patterns, consent, minimization, policy gates, threat modeling, recovery.
9. DOCUMENTATION_AND_REUSE — templates, module cloning, onboarding, changelogs, handoff and compatibility records.
10. RESOURCE_AND_PERFORMANCE — latency, memory, CPU/GPU, build time, developer effort, cost and efficiency improvements.

## 3. Required improvement record

Every candidate receives a stable ID and records:
- Candidate ID, date, category, originating task/run/cycle.
- Source claims and provenance: exact URLs, pinned repository revisions, paper metadata, forum/KB links, or internal artifact paths.
- Observed friction/problem and the exact process step affected.
- Proposed change and mechanism of action.
- Expected benefit and measurable metric.
- Risks, capability regressions, assumptions, counterexamples, and falsifiers.
- Baseline, test design, fixed scenarios, and acceptance thresholds.
- Simulation runs/raw results if the change may involve tradeoffs.
- Status: PROPOSED, IN_REVIEW, REJECTED, SYNTHETICALLY_VERIFIED_PROCESS_ENHANCEMENT, ACCEPTED_FOR_REUSE, or DEFERRED.
- Adoption scope: turn-specific, task-specific, cycle-specific, module-specific, or cross-project.
- Exact skill/document/artifact where the improvement is implemented and readback evidence.

## 4. Evaluation and promotion

- Prefer additive improvements that preserve or increase capability, safety, reliability, and auditability.
- Never auto-promote from plausibility, agent consensus, citation count, or one favorable simulation.
- For a change with no capability tradeoff, use a bounded A/B comparison or deterministic acceptance test where practical; retain rejected candidates.
- For any economic/resource optimization that may sacrifice a capability, simulate over multiple turns and independent scenario families against a fixed baseline. Predefine non-regression constraints and measure the possibly sacrificed capabilities directly.
- A candidate may be labelled SYNTHETICALLY_VERIFIED_PROCESS_ENHANCEMENT only after the multi-turn synthetic gate passes and raw outputs are retained. This is not empirical verification and does not authorize a foundational change or product tradeoff.
- Accepted gains may be pointed to from task-, turn-, cycle-, or module-specific skill bundles for efficient adoption. Do not copy large skill text repeatedly when a stable pointer suffices.
- Foundational documents are immutable to this process. A future module's successor foundation may incorporate reviewed gains only through an explicit user-approved flattening/migration step.

## 5. Current ledger entries

### PI-2026-12-10-001 — Generic queue-driven agent loop
- **Category:** SKILLS_AND_AGENT_METHODS; TOOLING_AND_AUTOMATION; DOCUMENTATION_AND_REUSE
- **Origin:** User-directed governance redesign, 2026-12-10.
- **Proposal:** Replace fixed stage-specific automation prompts with one shared task-queue operating method.
- **Expected benefit:** Agents can progress whichever implementation checklist item is ready; fewer artificial stage boundaries and more continuity.
- **Evaluation:** Automation prompt readback and future queue completion records. No performance improvement claimed yet.
- **Status:** PROPOSED pending observed scheduled-run outcomes.
- **Adoption scope:** Cross-project process candidate; current project only until evaluated.

### PI-2026-12-10-002 — Protected foundation and successor-module flattening
- **Category:** DOCUMENTATION_AND_REUSE; SKILLS_AND_AGENT_METHODS
- **Origin:** User-directed governance redesign, 2026-12-10.
- **Proposal:** Keep foundational docs outside autonomous improvement; carry reviewed gains into the next module's successor foundation through an explicit mapping.
- **Expected benefit:** Prevent governance drift while allowing useful process knowledge to accumulate.
- **Evaluation:** Audit future module clones for source pointers, preserved invariants, and approved carry-forward map.
- **Status:** PROPOSED.
- **Adoption scope:** Module-specific and future cross-project reuse after review.


### PI-2026-12-10-003 — 10% process-learning allocation and typed improvement taxonomy
- **Category:** SKILLS_AND_AGENT_METHODS; RESEARCH_AND_SOURCE_DISCOVERY; DOCUMENTATION_AND_REUSE; RESOURCE_AND_PERFORMANCE
- **Origin:** User-directed governance redesign, 2026-12-10.
- **Proposal:** Reserve approximately 10% of each run/cycle for process learning based on ingested claims and implementation lessons; organize reusable gains into typed categories and point to turn/task/cycle/module-specific skill bundles.
- **Expected benefit:** Reduce repeated discovery and improve reuse without transferring authority over product goals or foundations to the improvement loop.
- **Evaluation:** Track actual allocation when measurable, candidate adoption, repeated-work reduction, acceptance-test performance, and capability/safety non-regression across later runs.
- **Status:** PROPOSED; no measured efficiency gain claimed.
- **Adoption scope:** Current project, with future cross-module reuse only after review.


### PI-2026-12-10-003 — Module-specific instruction bundles and atomic read map
- **Category:** SKILLS_AND_AGENT_METHODS; DOCUMENTATION_AND_REUSE; TOOLING_AND_AUTOMATION
- **Origin:** User-directed governance refinement, 2026-12-10.
- **Proposal:** Give each module/large objective its own immutable primary governance copy, custom AGENT_INSTRUCTIONS.md, atomic read map, skill routing matrix, and explicit first-run bootstrap checklist.
- **Expected benefit:** Reduce cross-module instruction contamination and repeated token ingestion while preserving all binding rules.
- **Guardrail:** The module primary governance document has exactly one autonomous edit region: its append-only execution checklist. Other changes require user-approved successor versions.
- **Evaluation:** First-run completeness, pointer-resolution rate, per-turn read volume, missed-invariant rate, and agent compliance receipts over repeated runs.
- **Status:** PROPOSED; templates committed, adoption not yet demonstrated.
- **Adoption scope:** Per-module, with project-wide template reuse.

### PI-2026-12-10-004 — Bounded housekeeping and planning budget
- **Category:** TOOLING_AND_AUTOMATION; RESOURCE_AND_PERFORMANCE; SKILLS_AND_AGENT_METHODS
- **Origin:** User-directed governance refinement, 2026-12-10.
- **Proposal:** Target 87.5% product execution, 2% planning, 9.5% process improvement, and 0.5% queue/checklist housekeeping.
- **Expected benefit:** Preserve task momentum while ensuring unfinished work becomes explicit child tasks and governance state remains consistent.
- **Guardrail:** These are planned allocation targets, not measurable runtime telemetry unless the environment exposes actual token/compute accounting.
- **Evaluation:** Track incomplete parent tasks with correctly seeded child tasks, orphaned checklist items, stale claims, and queue consistency.
- **Status:** PROPOSED.
- **Adoption scope:** All project modules and scheduled loops.


### PI-2026-12-10-005 — Dependency-free deterministic Java test entry point
- **Category:** TOOLING_AND_AUTOMATION; TESTING_AND_EVALUATION; RESOURCE_AND_PERFORMANCE
- **Origin:** Run 1 / Cycle 39, TASK-CORE-001-B.
- **Observed friction:** The inspected repository tree contains Java sources but no Maven/Gradle build descriptor or pre-existing test framework; the target-validation task still requires a repeatable offline test command.
- **Proposal:** Add a small Bash runner that compiles all Java main/test sources with the installed JDK, enables all compiler lint warnings as errors, executes a deterministic assertion harness, and cleans its temporary output.
- **Expected benefit:** Reproducible local validation without introducing a build-system dependency or network/package fetch.
- **Metric/baseline:** Baseline = no repository test command or test framework found in inspected tree; measure future rerun success, setup steps, and whether new dependencies are needed.
- **Risks/falsifiers:** Bash is not native Windows PowerShell; users on Windows need Git Bash/WSL or a later separately tested PowerShell runner. This does not replace a future canonical build system.
- **Status:** PROPOSED; the runner itself passed locally on Linux/JDK 21; no cross-platform claim.
- **Adoption scope:** Core command-safety module pending review.


### PI-2026-12-10-006 — Batched Merkle provenance checkpoints for evidence consolidation
- **Category:** RESEARCH_AND_SOURCE_DISCOVERY; TESTING_AND_EVALUATION; DOCUMENTATION_AND_REUSE; TOOLING_AND_AUTOMATION
- **Origin:** User direction during Run 1 / Cycle 40; user noted that Merkle trees/root hashing can improve provenance while adding some consolidation work.
- **Problem:** Flat per-file hashes provide integrity checks but make it harder to prove that a particular source inventory or ledger batch is exactly the set committed at a given checkpoint. Recomputing and reconciling large inventories can also add consolidation overhead.
- **Proposal:** Maintain immutable leaf records for each source/version/artifact (stable ID, canonicalization version, byte length, content hash, retrieval/commit provenance, parent/derivative lineage). At bounded checkpoints (initial proposal: end of each cycle or a fixed-size batch), construct a deterministic Merkle tree over a canonical ordered manifest and store the root plus the complete manifest and per-leaf receipts. Do not fabricate a root for an empty inventory.
- **Cryptographic hygiene:** Domain-separate leaf and internal-node hashes; version canonicalization; define stable leaf ordering, duplicate handling, tree shape, and odd-node behavior; preserve raw receipts; sign or otherwise authenticate checkpoint heads where a trusted signing boundary exists; retain independent reproduction instructions and consistency proofs when appending to a persistent history.
- **Interpretation boundary:** A root commits to the exact specified inputs. It does not prove that a source is truthful, that a claim follows from the source, that classification is honest, or that independent evidence is genuinely independent. Keep evidence-lineage DAG separate from formal/logical claim-dependency DAG.
- **Expected benefit:** More reliable tamper/change detection, reproducible batch reconstruction, and explicit lineage across source versions and derivative artifacts.
- **Consolidation tradeoff:** Batching checkpoints by cycle or fixed-size manifest is intended to amortize root construction and review; per-item hashes and immutable leaf records remain available immediately. The exact batch size/cadence is not yet selected.
- **Evaluation plan:** Compare flat-hash inventory with cycle-batched Merkle checkpoints across multiple synthetic ledger sizes. Measure ingestion overhead, checkpoint time, consolidation time, inclusion-proof verification time, missing/duplicate leaf detection, ability to reconstruct a prior root, and detection of tampered/reordered inputs. Retain raw manifests and outputs.
- **Falsifiers/risks:** If canonicalization or tree-shape rules are ambiguous, roots are not reproducible; if leaves are not lineage-aware, derivative sources can inflate apparent independence; if signed heads are absent, a malicious writer may replace the entire root history; if consolidation cost outweighs audit/retrieval benefit at observed project scale, revise cadence rather than weakening provenance.
- **Baseline:** Existing records have individual Git blob SHAs and fetch-back checks; no dedicated Merkle manifest/tree implementation was found in the inspected project tree. This is a bounded tree inspection, not a claim about all external storage.
- **Status:** PROPOSED; user-directed requirement captured; no Merkle implementation or benchmark performed in Cycle 40.
- **Adoption scope:** Project claims/evidence library; requires a separate bounded implementation task and explicit acceptance review.

### PI-2026-12-10-007 — Treat monotonic clock values as signed opaque instants

- **Category:** MATHEMATICAL_TRANSFORMS; TESTING_AND_EVALUATION; SKILLS_AND_AGENT_METHODS.
- **Origin:** Run 1 / Cycle 47, TASK-CORE-001-D queue implementation.
- **Observed issue:** A proposed receipt check treated a monotonic expiry instant as invalid when its numeric representation was non-positive. Monotonic clock APIs provide an arbitrary origin; valid instants are not guaranteed to be positive.
- **Proposal:** Validate elapsed durations and expiry relationships by subtraction/comparison against a reading from the same clock domain. Do not infer validity from an absolute monotonic timestamp's sign. Keep wall-clock values out of expiry logic.
- **Expected benefit:** Avoid rejecting valid sessions on runtimes whose monotonic origin produces negative values; reduce clock-domain assumptions.
- **Test evidence:** A deliberate positive-only mutation failed the signed-monotonic-instant test; removing the mutation restored the 5-scenario focused suite. This is a local synthetic regression result, not cross-runtime empirical proof.
- **Falsifiers/limits:** Arithmetic overflow and cross-session clock reuse still require explicit handling; this candidate does not validate any particular clock API's guarantees beyond the tested representation case.
- **Status:** PROPOSED; module-local test-backed lesson, not promoted cross-project.
- **Adoption scope:** Current scheduler module only pending review.

### PI-2026-12-10-008 — Require Git blob identity before attributing test results to committed code

- **Category:** TESTING_AND_EVALUATION; TOOLING_AND_AUTOMATION; DOCUMENTATION_AND_REUSE.
- **Origin:** Run 1 / Cycle 47–48, TASK-CORE-001-D. A locally reconstructed test pair initially passed but its Git blob hashes differed from the committed source/test blobs.
- **Problem:** A passing local reconstruction cannot establish that the exact committed bytes passed. Content drift can arise during manual reconstruction, line-ending changes, or omitted edits.
- **Method:** Fetch the exact branch contents; stage those bytes unchanged; compute Git blob identity with `git hash-object`; compare against the fetched repository blob SHA; only then execute and attribute test results to the committed artifact. Retain expected and observed hashes, exact command, toolchain, raw output, and limitations.
- **Cycle 48 evidence:** Source hash `51b6a5036d9d73c34b19565954250f197821b62d` and test hash `4ead0d04d4832e69ba72008e15f50f97d35a2669` matched fetched branch IDs; the exact pair compiled and passed 5 scenarios.
- **Limit:** This establishes exact bytes only for those two files. It does not prove the full branch checkout, full runner, transport, or device behavior. Full runner remained NOT_RUN due clone/DNS failure.
- **Status:** PROPOSED; local evidence-backed verification method, not yet promoted to a cross-project mandatory control.

### PI-2026-12-10-008 — Cycle 50 adoption evidence

- **Status:** ADOPTED_MODULE_LOCAL; automated CI gate added to `.github/workflows/core-command-safety.yml`.
- **Implementation:** CI checks out the exact triggering commit, runs `git hash-object` against three production Java files, three test files, and the core runner script, and compares each result to the expected Git blob SHA before compiling/testing.
- **Verification:** GitHub Actions run `48696192165` completed SUCCESS; all seven printed hashes matched expected values. Run `48696121830` independently passed the existing runner and separate queue harness.
- **Scope:** Adopted for the core-command-safety module only. Cross-project promotion remains pending review. Git blob identity proves byte identity, not semantic correctness or live runtime behavior.

### PI-2026-12-11-009 — Recurring nondestructive claim ingestion, synthesis, and adaptation
- **Category:** RESEARCH_AND_SOURCE_DISCOVERY; SKILLS_AND_AGENT_METHODS; DOMAIN_SPECIFIC_KNOWLEDGE; ARCHITECTURE_AND_DESIGN_PATTERNS; TESTING_AND_EVALUATION; DOCUMENTATION_AND_REUSE.
- **Origin:** Explicit user direction, 2026-12-11: claim ingestion, synthesis, and adaptation must be a regular part of the loop, while useful independent feature work continues when a selected task is blocked.
- **Problem:** Prior instructions described research ingestion and process learning, but did not make claim intake/synthesis an explicit every-run activity; some loops could treat it only as a fallback after implementation became blocked.
- **Adopted instruction:** Every run performs a bounded claim-intake and synthesis pass relevant to the active objective, whether or not implementation is blocked. Preserve source claims and provenance; append corrections/synthesis separately; adapt only defensible findings into traceable feature requirements, tests, harnesses, simulations, skills, checklists, or process changes.
- **Blocker handling:** A blocked dependency blocks only dependent work. Record the precise blocker, create stable-ID child tasks, and advance the next independent eligible item rather than waiting. Do not invent speculative work.
- **Evaluation discipline:** Where materially different methods exist, compare on matched task-derived cases with declared baseline/metrics, paired inputs, randomized order, raw outcomes, uncertainty, adverse tails, and independent holdout where feasible. Compare up to five genuinely distinct methods when useful; keep Overwatch 2 and Fortnite Zero Build results separate.
- **Evidence boundary:** This is a user-authorized process instruction, not evidence that task throughput or quality has improved. Performance evaluation remains pending. Literature claims, simulations, and local empirical results retain distinct evidence classes.
- **Status:** PROPOSED_FOR_EVALUATION; operational instruction authorized by user; effectiveness NOT_YET_MEASURED.
- **Adoption scope:** All three daily Companion Task Loop automations and manual continuations in this project.
- **Implementation pointers:** STATE_CONSTITUTION.md#16; docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md#14; saved automations Morning, Afternoon, and Governance Queue Steward.


### PI-2026-12-11-010 — Separate synthetic research claims from module external-paper intake and require per-turn architecture audit

- **Category:** RESEARCH_AND_SOURCE_DISCOVERY; MATHEMATICAL_TRANSFORMS; TESTING_AND_EVALUATION; ARCHITECTURE_AND_DESIGN_PATTERNS; DOCUMENTATION_AND_REUSE.
- **Origin:** Explicit user direction, 2026-12-11.
- **Ownership:** Governance Queue Steward owns synthetic, mathematical, formal/derivational, and simulated claims on `research/signal-fusion-pixel-mapping`. Morning and Afternoon are product-module builders responsible for complete full-text arXiv-hosted paper intake relevant to their selected module task.
- **Ledger separation:** External source/intake claims, project adaptations, and promoted claims must remain distinct linked ledgers. Source records preserve full provenance, version, venue and peer-review status, methods, datasets, exact claims, assumptions, limitations, and counterevidence. Adaptations record project-specific derivation, proposed implementation/tests, risks, and acceptance criteria. Promoted claims require a documented gate; arXiv availability, publication, citations, or simulation alone do not satisfy it.
- **Research evidence:** Synthetic/math/simulation records preserve equations, derivations, assumptions, exact code revision, seeds, generated cases, raw outputs, uncertainty, limitations, and falsifiers. They are not external literature or empirical game validation.
- **Architecture overhead:** Every turn audits the end-to-end pipeline for duplicated work/state, unnecessary hops/copies, repeated parsing/polling, resource/latency costs, synchronization, coupling, per-game divergence, failure/retry/concurrency hazards, observability, and test/maintenance burden. Findings must be labelled measured or static inference; without a baseline, create a bounded measurement task. No capability deletion or safety weakening for optimization.
- **Evaluation status:** User-authorized operating process; no throughput, overhead reduction, or quality gain is claimed until measured.
- **Adoption scope:** Morning, Afternoon, Governance Queue Steward, manual continuations.


### PI-2026-12-10-011 — Additive recursive checklist integrity and completion gating

- **Category:** SKILLS_AND_AGENT_METHODS; DOCUMENTATION_AND_REUSE; TOOLING_AND_AUTOMATION; TESTING_AND_EVALUATION.
- **Origin:** Explicit user direction, 2026-12-10.
- **Problem:** A loop could record partial progress in prose or handoff while prematurely checking a parent checklist item, leaving unfinished substeps implicit or losing a clear completion boundary.
- **Adopted module rule:** A checklist item remains unchecked until every acceptance criterion and required child task is complete and evidenced. Parent completion requires all descendants and dependencies to satisfy their declared acceptance criteria. A blocked, deferred, unverified, or partially completed item is not complete.
- **Additive decomposition:** Preserve original item IDs and text. Add stable-ID subtasks beneath the relevant item whenever additional work is discovered. Do not delete, merge away, rewrite, or weaken prior checklist entries. Checklist scope can grow additively.
- **Checkbox rule:** Checkbox state is the only mutable field on an existing checklist line. Change unchecked to checked only after completion evidence is recorded; the update is mandatory when the item actually completes. Never check a parent while any child remains open. Later defects are tracked as new corrective child tasks and audit records, preserving history.
- **Turn order:** (1) read governing rules and perform the relevant process/governance adaptation step; (2) work the first eligible incomplete item in checklist order, unless a documented dependency or safety blocker prevents it; (3) perform all remaining bounded work; (4) conduct a high-fidelity recursive audit of the entire checklist tree as the second-to-last action; (5) make the persistence/footer update and exact readback the final action.
- **Recursive audit coverage:** Every parent and descendant, stable IDs, ordering, additions, duplicates/orphans, parent-child completion consistency, dependency closure, acceptance criteria, evidence/readback, blocked/deferred states, checkbox correctness, and module-level completion gate. Record audit results and unresolved gaps.
- **Completion boundary:** Module completion is prohibited while any required item/descendant is unchecked, blocked, deferred, unverified, or lacks evidence. Optional/deferred-to-joint-verification work must be explicitly categorized by the module's approved acceptance rules; it cannot be silently treated as complete.
- **Evidence boundary:** This is a user-authorized process adaptation, not evidence of increased throughput or defect reduction. Audit effectiveness remains to be measured.
- **Status:** USER_AUTHORIZED; module implementation and first-item execution underway.
- **Adoption scope:** MOD-FTN-ZB initially; reusable template adoption requires a later additive template update.


### PI-2026-12-10-012 — Goal-oriented research forks with queue-clear activation gate

- **Category:** RESEARCH_AND_SOURCE_DISCOVERY; TESTING_AND_EVALUATION; DOCUMENTATION_AND_REUSE; SKILLS_AND_AGENT_METHODS.
- **Origin:** Explicit user direction, 2026-12-10.
- **Problem:** General research loops can continue generating work after a project has no higher-value actionable tasks, while other modules or the ledger janitor may still need support. Unbounded research also risks vague objectives and untestable claims.
- **Proposal:** Maintain a finite backlog of problem-specific research forks. Activate one fork only after the cross-project P0–P3 queue has no eligible work and no other project requires ledger-janitor assistance. Each fork must have one falsifiable objective, explicit scope/exclusions, baseline, competing methods, predeclared metrics, raw results, uncertainty, falsifiers, recursive checklist, and isolated YAML footer.
- **Initial candidates:** RF-FTNZB-MODE-001 (Zero Build mode classification under missing/stale/conflicting signals); RF-OW2-SOURCE-001 (Overwatch GEP identity/health/retail mapping); RF-LOWTELEM-FUSION-001 (compact telemetry vs raw-media fusion); RF-SCHED-UNCERTAINTY-001 (dispatch and uncertain-delivery invariants).
- **Isolation:** Research forks live under the research branch and do not alter production. Source claims, adaptations, synthetic/math/simulation claims, and promoted claims remain separate. No automatic merge or promotion.
- **Activation gate:** All eligible higher-priority work is complete or blocked with no independent next action; ledger-janitor assistance queue is empty; selected fork can proceed offline and safely. Otherwise leave candidates in backlog and advance project work.
- **Evaluation:** Measure objective completion, falsifier coverage, reproducibility, useful adaptations, and opportunity cost versus queued product work. No efficiency gain is claimed at adoption.
- **Status:** USER_AUTHORIZED_PROCESS_RULE; backlog persisted; activation NOT_AUTHORIZED_BY_GATE_IN_THIS_CYCLE.
- **Adoption scope:** Governance Queue Steward and future manual research continuations.


### PI-2026-12-10-013 — User-governed multi-objective acceptance and frontier-method comparison

- **Category:** TESTING_AND_EVALUATION; RESEARCH_AND_SOURCE_DISCOVERY; ARCHITECTURE_AND_DESIGN_PATTERNS; RESOURCE_AND_PERFORMANCE; DOCUMENTATION_AND_REUSE.
- **Origin:** Explicit user direction, 2026-12-10.
- **Problem:** A narrow feature or performance score can hide poor robustness, usability, reliability, privacy, or maintenance cost; automatic agent acceptance would also exceed the user's decision authority.
- **Adopted method:** Define the user as final acceptance judge. Separate engineering readiness, offline acceptance candidacy, joint verification, and user acceptance. Apply non-compensable safety, policy, privacy, source legitimacy, consent, and bridge-boundary hard gates before any quality comparison.
- **Quality dimensions:** feature completeness, robustness, reliability, ease of use, efficiency/low overhead, frontier capability, maintainability, and extensibility.
- **Comparison rule:** retain a deterministic baseline and up to five materially distinct methods when useful; compare matched fixtures and raw results; report Pareto tradeoffs rather than hiding all dimensions in one weighted score. Advanced methods must beat simpler baselines on a defined task and cannot override hard gates.
- **Technology exploration:** retain documented APIs, manual input, authorized offline screen/video/audio, deterministic rules/state machines, temporal/statistical methods, compact ML, multimodal fusion, quantized edge inference, selective prediction, formal/property-based/fuzz/mutation/fault-injection testing as candidates where relevant. No candidate is preselected or assumed superior.
- **Evidence boundary:** acceptance standard and comparison options are DEFINITION/design records; no implementation, benchmark, live permission, or quality gain is claimed.
- **Adoption scope:** MOD-FTN-ZB acceptance and future problem-specific research forks. Final module acceptance remains user-only.


### PI-2026-12-10-014 — Derive benchmark test cardinality from the shared scenario contract

- **Category:** TESTING_AND_EVALUATION; TOOLING_AND_AUTOMATION; RESOURCE_AND_PERFORMANCE.
- **Origin:** Run 1 / Global Cycle 56 / Research Cycle 55 / Turn 3; exact-revision CI failure in the synthetic signal-fusion benchmark.
- **Observed friction:** The benchmark evaluator enumerated seven scenarios across two game profiles, but a test retained a literal expected count of 12. The exact-revision CI run failed with an observed count of 14. The mismatch was a stale test oracle, not a runtime simulator defect.
- **Change:** Centralize the scenario set as `SCENARIOS`; use it in the evaluator and derive test cardinality from `len(GAMES) * len(SCENARIOS)` and `len(GAMES) * len(SCENARIOS) * len(METHODS)`. Assert each game/scenario stratum count independently.
- **Mechanism:** One source of truth for the finite scenario set removes duplicated cardinality literals and makes the test oracle track additions/removals to the evaluator's scenario contract.
- **Evidence:** Initial CI run `48700079103` failed on exact commit `1c7fca1a2600d1c9fbdd4a819acf39ce4d33c808` (27 passed, 1 failed; expected 12, observed 14). Corrected revision `d5c7b1c5361e582b27e41d7e2ee1ffa3aba0761c` passed GitHub Actions run `48709008179`: 28 unit tests and the six-fixture simulator command passed. Code/test blobs: `9d8eaf92c6809a2672f7b7f9efd5db9bb580deb0` / `bc0a5fb3e90e0af9fa7bdb31ea97e9ef3dc97730`.
- **Expected benefit / metric:** Fewer stale expected-count failures after scenario-set changes; measure future scenario-change maintenance errors and test-oracle drift. No measured development-time or runtime saving is claimed.
- **Risks / falsifiers:** If the evaluator and test import different scenario definitions, or an evaluator loop silently skips/duplicates cases while the shared constant remains unchanged, this change alone will not detect every defect. Mutation tests that skip/duplicate a loop iteration should fail the cardinality assertions.
- **Baseline:** Duplicated literal count 12; exact CI failure.
- **Status:** PROPOSED_FOR_EVALUATION; exact revised CI passes, but multi-change mutation testing and repeated-cycle benefit measurement remain NOT_RUN.
- **Adoption scope:** Research benchmark only; cross-project reuse requires review.


### PI-2026-12-11-001 — Commit paired benchmark protocol and salt before evaluation; execute the frozen design in CI

- **Category:** TESTING_AND_EVALUATION; RESEARCH_AND_SOURCE_DISCOVERY; TOOLING_AND_AUTOMATION.
- **Origin:** Run 1 / Global Cycle 57 / Research Cycle 55 / Turn 4.
- **Observed gap:** The existing benchmark harness supported deterministic salted fixtures, but the current workflow did not require the full predeclared case count or verify a protocol commitment before accepting a result.
- **Proposal:** Commit the scenario/method/parameter protocol and SHA-256 salt commitment before generating results; disclose the salt afterward; include an exact full-design test in CI that checks the commitment, total fixture count, and every game/scenario stratum count.
- **Mechanism:** The protocol commit establishes a reviewable pre-evaluation design record; the test prevents a smaller or altered run from being mistaken for the declared 280-fixture comparison.
- **Evidence:** Timestamp alignment protocol committed before evaluation; test now executes the predeclared 280 fixtures and checks the commitment and 20-case per-stratum counts. GitHub Actions run 48712654666 completed SUCCESS with 38 unit tests under Python 3.12.
- **Expected benefit / metric:** Reduce post-hoc scenario changes and incomplete benchmark runs. Future evaluation should track protocol/test mismatches, omitted strata, and rerun reproducibility. No measured throughput or research-quality gain is claimed.
- **Risks / falsifiers:** A salt commitment does not authenticate source truth or guarantee a trustworthy timestamp; deterministic fixture generation can still encode unrealistic assumptions. CI can verify cardinality and code execution but cannot establish empirical validity or statistical power.
- **Status:** PROPOSED_FOR_EVALUATION; one exact run passed; independent repeated-batch benefit measurement NOT_RUN.
- **Adoption scope:** Research benchmark workflows only; cross-project reuse requires review.


### PI-2026-12-11-011 — Preflight bounded capacity before consuming one-shot authorization

- **Category:** ARCHITECTURE_AND_DESIGN_PATTERNS; SAFETY_AND_PRIVACY; TESTING_AND_EVALUATION.
- **Origin:** Run 1 / Global Cycle 67 / Turn 1; CORE-POL-007 typed scheduler admission.
- **Observed hazard:** The queue originally invoked its admission policy before checking capacity. A one-use grant could therefore be consumed even though a full queue rejected the command. The original Stop path also removed same-target queued activations before the final capacity check, allowing a capacity-rejected Stop to mutate pending work.
- **Adaptation:** Calculate projected queue capacity before invoking the one-shot policy. For Stop, account for eligible same-target queued activations in projected capacity, but defer actual pre-emption until target and grant validation succeeds.
- **Mechanism:** QUEUE_FULL does not consume a grant; denied Stop does not remove queued activations. Preflight and insertion remain within the synchronized queue method.
- **Evidence:** `CommandAdmissionQueue.java` and `CommandAdmissionServiceTest.java`; test fills the 32-command queue, verifies rejection, frees one slot, then successfully reuses the same grant. Exact-commit CI run `48822727277` passed the full Java suite, including 62 typed-admission assertions across seven scenarios.
- **Expected benefit / metric:** Avoid unnecessary reauthorization and prevent unauthorized queue mutation. Future metrics: grant-consumption count on QUEUE_FULL and pending-command set before/after denied Stop. No measured UX, latency, or resource benefit is claimed.
- **Risks / falsifiers:** Capacity preflight and actual Stop pre-emption must remain equivalent. Any queue mutation outside the same synchronized method could invalidate the invariant. A regression showing grant consumption on QUEUE_FULL or queue mutation on denied Stop falsifies this implementation.
- **Status:** PROPOSED_FOR_EVALUATION; one exact-commit synthetic test suite passed; repeated-cycle mutation testing NOT_RUN.
- **Adoption scope:** Core command admission only; cross-module reuse requires review.


### PI-2026-12-11-012 — Revalidate time-sensitive authorization after variable-latency dependencies

- **Category:** SAFETY_AND_PRIVACY; ARCHITECTURE_AND_DESIGN_PATTERNS; TESTING_AND_EVALUATION.
- **Origin:** Run 1 / Global Cycle 68 / Turn 1; CORE-POL-008.a dispatch revalidation.
- **Observed hazard:** A dispatch gate checked grant expiry before calling the current discovery-snapshot provider. A provider that blocked or advanced the monotonic clock could allow the grant to expire before adapter invocation while the earlier check still passed.
- **Adaptation:** Perform variable-latency current-state refresh and target validation first; re-read bridge-session generation after refresh; perform the grant-expiry check last, immediately before adapter invocation.
- **Mechanism:** deterministic regression fixture advances the monotonic clock during snapshot refresh; dispatch must reject at the exclusive expiry boundary and must not invoke the adapter. A second fixture changes session generation during snapshot refresh and must reject the stale receipt.
- **Evidence:** dispatch test CommandDispatchGateTest; initial race run 48833059967 failed on expiry-during-refresh as expected; final exact-commit CI run 48833476239 passed 50 assertions / 8 dispatch scenarios, including both races.
- **Expected benefit / metric:** prevent dispatch based on a grant that expired during a slow dependency refresh and reject session generations invalidated during that refresh. Track adapter invocation count on expired/stale-session outcomes; no latency or resource benefit claimed.
- **Risks / falsifiers:** session generation can still change in the narrow interval after the final read and before adapter entry; a shared lifecycle lock or adapter-side epoch check is required before live transport. Provider latency may still be unbounded; future design must bound it or cancel safely. A regression where either race invokes the adapter falsifies this gate.
- **Status:** PROPOSED_FOR_EVALUATION; exact-commit synthetic test suite passed; repeated-cycle stress/mutation testing NOT_RUN.
- **Adoption scope:** core dispatch gate only; no cross-module adoption until lifecycle synchronization is defined.


### PI-2026-12-11-013 — Reuse canonical runner and consolidate user-requested test evidence

- Category: TOOLING_AND_AUTOMATION; TESTING_AND_EVALUATION; DOCUMENTATION_AND_REUSE.
- Origin: Run 1 / Global Cycle 69; explicit user request for a test ledger and one-click result collection/delivery.
- Problem: test evidence was distributed across CI logs, raw result files, handoffs, and task records; a user needed a single reproducible output and stable index.
- Adaptation: add an append-only user-requested test ledger and a PowerShell wrapper that invokes the canonical Bash runner rather than reimplementing Java compilation/test selection. It captures complete stdout/stderr, exit code, source commit, runner blob, UTC timing, and runtime summary into one timestamped Markdown report.
- Delivery: local-only by default. Optional -PushToGit stages only the report and ledger after validating clean starting worktree, expected branch, and matching origin; uses normal commit/push without force. Email intentionally excluded.
- Evidence: source artifacts created and fetched back. No PowerShell execution, test run, push, or measured time saving yet.
- Expected benefit: reduce manual copying and evidence fragmentation while preserving exact source provenance. Measure user execution success, report completeness, and manual steps avoided after repeated runs.
- Risks/falsifiers: PowerShell/Bash compatibility, Git identity/authentication, remote divergence, output sanitization, and runner drift may cause failure. A successful report generation with missing raw output or incorrect source identity falsifies acceptance.
- Status: PROPOSED_FOR_EVALUATION; artifact existence VERIFIED; operational behavior NOT_RUN.
- Adoption scope: core command-safety test workflow only; cross-module reuse requires review.


### PI-2026-12-11-014 evaluation supplement — Run 1 / Global Cycle 71

- **Evidence update:** exact-commit GitHub Actions run `48873252933` passed the full Java 21 suite and exact blob manifest; the new latch harness passed 28 assertions / 5 scenarios.
- **Status:** PROPOSED_FOR_EVALUATION; one exact-commit synthetic run passed. Repeated reconnect lifecycle tests, concurrency stress, mutation testing, durable restart behavior, and measured performance remain NOT_RUN.
- **Decision:** retain as a core-only candidate. Do not promote to a general cross-module pattern until lifecycle ownership and explicit recovery are validated.

### PI-2026-12-11-015 — Preserve all ambiguous outcomes and revalidate after human recovery delay

- Category: SAFETY_AND_PRIVACY; ARCHITECTURE_AND_DESIGN_PATTERNS; TESTING_AND_EVALUATION.
- Origin: Run 1 / Global Cycle 72 / Core Turn 1; CORE-POL-009.b review and adversarial regression tests.
- Observed hazards: a single unresolved-outcome slot could overwrite an earlier uncertain command when multiple dispatches overlap; a bridge session could change during the final discovery refresh or queue cancellation after user confirmation.
- Adaptation: retain an immutable list of unresolved command summaries; require the trusted confirmation callback to present the complete list; bind discovery snapshots to bridge-session generation; revalidate snapshot freshness and session identity after the confirmation callback and again after stale queue cancellation; clear only with an atomic RECOVERING-to-CLEAR compare-and-set.
- Mechanism: 12 offline recovery scenarios, including multiple unresolved outcomes, session-mismatched discovery, session change during confirmation, and session change during final discovery refresh. Old-session queued work is cancelled; current-session work remains; command IDs remain reserved.
- Evidence: exact-commit Java 21 CI run 48882775860 SUCCESS; 48 recovery assertions / 12 scenarios; complete canonical runner and exact blob manifest PASS. RED race run 48882640187 failed before the final session recheck.
- Expected benefit: avoid hiding concurrent uncertain deliveries and avoid clearing uncertainty against a stale bridge session or expired discovery snapshot. No performance benefit is claimed.
- Risks/falsifiers: no one-in-flight enforcement or durable process-restart persistence; unresolved list is unbounded; actual trusted UI and production session-bound snapshot provider are not wired; a narrow session transition after the final generation read and before latch CAS remains. Admission/dispatch session binding and lifecycle synchronization remain follow-ups.
- Status: PROPOSED_FOR_EVALUATION; core-only synthetic evidence. Repeated concurrency stress, mutation testing, durable restart, live integration, and measured overhead NOT_RUN.
- Adoption scope: core command-safety recovery only; no cross-module adoption until UI/lifecycle ownership and concurrency controls are validated.



### PI-2026-12-14-001 — Separate observation provenance from normalized event meaning

- **Category:** ARCHITECTURE_AND_DESIGN_PATTERNS; SAFETY_PRIVACY_AND_POLICY; DOCUMENTATION_AND_REUSE.
- **Origin:** Run 2 / Global Cycle 88 / Turn 1; FTNZB-ARCH-002-PROVENANCE-001.
- **Observed gap:** provider lifecycle contract §5 and module governance §6 define overlapping provenance metadata, but no standalone raw-observation provenance schema exists. A flat combined record risks conflating source facts, lifecycle state, and normalized event semantics; a sidecar registry introduces joins and orphan-reference risk.
- **Proposal:** define a versioned, nested, metadata-only provenance envelope attached to each observation record. Keep source/adapter/schema versions, connection generation, source and monotonic receive timestamps, uncertainty, evidence lineage/status, retention, and policy disposition explicit. Raw provider payload remains transient and excluded from logs/artifacts.
- **Expected benefit:** one traceable observation-to-derived-event lineage without creating a second lifecycle authority or storing raw telemetry.
- **Metrics:** schema validation pass rate, required provenance completeness, unresolved/unknown-field abstention correctness, orphan/missing evidence references, and metadata size; baseline NOT_MEASURED.
- **Risks/falsifiers:** duplicate lifecycle state authority; missing source/adapter version distinction; clock-domain confusion; raw payload/identifiers persisted; unknown fields silently accepted; evidence refs orphaned; metadata grows beyond bounded needs.
- **Evaluation:** deterministic schema cases for valid, missing, unknown, stale, malformed, and privacy-violating records; no runtime implementation or performance test in this turn.
- **Status:** PROPOSED; no promotion or adoption claim. User confirmation required before schema authoring.
- **Evidence:** DEFINITION / DERIVATION from existing module governance and lifecycle contract; no empirical result.


## PROC-2026-12-14-FTNZB-012 — Context metadata authority and minimization

- **Run/cycle/turn:** Run 2 / Global Cycle 91 / Turn 1; FTNZB-FEAT-002-CONTEXT-INVENTORY-001.
- **Observed issue:** Provider catalogs mix authoritative mode identity, optional descriptive context, Creative-only metadata, and sensitive player/spatial fields. Treating all catalog fields as equivalent context risks false mode inference and unnecessary collection.
- **Reusable method:** classify each field as (1) authoritative identity, (2) exact-value fallback allowlist, (3) optional context-only, (4) out-of-scope/Creative-only, or (5) sensitive/excluded. Attach minimum provider version and dynamic-source caveat; unknown/stale/conflicting values abstain.
- **Expected benefit:** prevents descriptive labels and map names from silently becoming mode evidence; limits collection to declared context need.
- **Evaluation:** compare field classification against the current official provider page and the versioned module taxonomy; later synthetic tests must cover missing, stale, conflicting, rotated, and unknown values.
- **Evidence:** DEFINITION/DERIVATION from official Overwolf GEP docs and repository contracts; no runtime or performance measurement.
- **Status:** PROCESS_METHOD_RECORDED; no promotion or runtime adoption claimed.


### PI-2026-12-14-002 — Dual-track discovery for official documentation versus licensed source access

- **Category:** RESEARCH_AND_SOURCE_DISCOVERY; SKILLS_AND_AGENT_METHODS; DOCUMENTATION_AND_REUSE.
- **Origin:** Run 2 / Global Cycle 95 / Turn 1; Epic developer repository discovery for the Fortnite lifecycle/context focus pair.
- **Observed friction:** A task can incorrectly stall when an agent assumes that official documentation must have a matching public source repository, or asks the user for a URL before exhausting available discovery routes. The reverse error is also possible: public product documentation may be mistaken for access to licensed implementation source.
- **Reusable method:** Run two separate discovery tracks. (1) Search the official product documentation for the public API/semantic contract. (2) Search the official publisher's public GitHub organization and the connected account's discoverable/installed repositories for the exact licensed source repository. Record each search scope and result independently. If no exact repository is surfaced, classify repository access as NOT_VERIFIED; do not infer invitation failure, repository absence, or license terms. Continue with public documentation while preserving the private-source inspection task as an explicit dependency.
- **Mechanism:** Distinguish documentation authority, public repository visibility, connected-account discoverability, and actual licensed-source access. Attach immutable revision/blob identifiers only after a concrete repository is found. Map product semantics to an external provider only after a provider-specific contract establishes equivalence.
- **Evidence in this run:** Official Epic developer documentation hub and Fortnite documentation located; Epic GitHub public repository search for Fortnite returned no result; connected GitHub installed-repository searches for Fortnite, UEFN, UnrealEngine, Epic Online Services, and EpicGames returned no matches. These bounded negative search results do not prove that a private invitation or repository does not exist.
- **Expected benefit:** Avoids false claims of source access, prevents unnecessary user blocking, and lets implementation research continue against authoritative public contracts without importing unverified semantics.
- **Metrics:** Time-to-first-authoritative-source; percentage of repository-access claims supported by exact owner/name/ref; number of tasks stalled solely on missing private-repository identifiers; number of incorrect cross-domain semantic transfers.
- **Risks/falsifiers:** Public GitHub search may omit private or unindexed repositories; connected-repository search coverage depends on app installation and permissions; a docs-only path may be insufficient for implementation. The method is falsified as a sufficient discovery path if a known granted repository is consistently invisible despite confirmed account linkage and permissions.
- **Evaluation:** Proposed reusable method. No A/B timing comparison or independent repository-permission audit performed.
- **Status:** PROPOSED; no process-performance gain or cross-project adoption claimed.
- **Adoption scope:** Current Fortnite source-intake task; candidate for cross-module reuse after one independent successful/failed access-discovery comparison.

### PI-2026-12-14-003 — Require a semantic crosswalk and canonical-state binding before adapter composition

- **Category:** ARCHITECTURE_AND_DESIGN_PATTERNS; TESTING_AND_EVALUATION; DOCUMENTATION_AND_REUSE.
- **Origin:** Run 2 / Global Cycle 95 / Turn 2; Fortnite lifecycle + mode/context focus pair.
- **Repository-only inputs:** Existing Epic game-state/phase intake and FTNZB-KNOW-003 scope limits; Overwolf Fortnite GEP source register; provider lifecycle contract; session/match lifecycle contract and reference model; mode/context design; existing epoch-binding POC and tests. No external process research was used for this process entry.
- **Observed friction/risk:** Similar labels across product documentation and provider contracts can invite unsupported enum mapping. A second risk is passing copied lifecycle generation, active epoch, and eligibility values separately from the lifecycle owner, allowing caller-side drift.
- **Reusable method:** (1) Build a field-by-field crosswalk before adapter code; classify each relation VERIFIED, PARTIAL, UNKNOWN, or CONTRADICTED. (2) Record product scope and provider/version caveats. (3) Keep unmatched semantics provider-specific; unknown mappings abstain. (4) At composition boundaries, read lifecycle authority from its canonical model rather than accepting caller-copied state facts. (5) Add independent mismatch tests for generation, epoch, mode, reconnect, and ended state.
- **Mechanism:** A crosswalk blocks accidental semantic coercion; canonical-state reads reduce duplicated mutable facts; adversarial fixtures demonstrate which independent identity dimension caused rejection.
- **Expected benefit:** Fewer false cross-provider mappings and fewer stale-context admissions caused by duplicated lifecycle snapshots. No performance or correctness gain is claimed beyond the tested synthetic cases.
- **Metrics:** unsupported mapping count; caller-copied lifecycle fields at adapter boundaries; rejection correctness under generation/epoch mutation; test maintenance burden; p50/p95 projection latency once a runtime baseline exists.
- **Risks/falsifiers:** Direct model reads may require synchronization under concurrency; an immutable, atomically captured admission snapshot could be equally safe. Crosswalk statuses can become stale as provider documentation evolves.
- **Evaluation:** PROPOSED_FOR_EVALUATION. This turn's direct-binding wrapper passed 7/7 synthetic tests; repeated/concurrent tests, mutation tests, production integration, and performance measurement NOT_RUN.
- **Allocation:** 2% of per-turn compute is the user-directed process-improvement target. Actual compute consumption is NOT_MEASURED. The process entry uses only the repository materials listed above.
- **Adoption scope:** Fortnite POC only; cross-module adoption requires a separate provider-specific review.

## Current allocation directive — 2026-12-14

- **Current target:** Allocate 2% of each turn's available compute to process-wide optimization, per explicit user instruction.
- **Evidence boundary:** Process improvements in this run may use only information already present in the GitHub repository at the start of the turn.
- **Work boundary:** One process ledger entry or at most three tightly related claims per turn; one code-base folder per turn. Keep process work bounded and subordinate to the module objective.
- **Accounting:** The 2% is a planning target only. Runtime compute/time telemetry is unavailable; actual consumption is NOT_MEASURED.
- **History:** The earlier ten-percent allocation section is retained as historical policy and is not the current allocation.

### PI-2026-12-15-OW2-001 — Enforce a shared executable contract for checklist validators

- **Category:** TESTABILITY_AND_RELIABILITY; WORKFLOW_AUTOMATION; DOCUMENTATION_AND_REUSE.
- **Origin:** Run 2 / Global Cycle 96 / Overwatch Module Cycle 64 / Turn 4; OW2-PAIR-001.b CLI compatibility repair.
- **Repository-only inputs:** `validate_source_groups.py` originally exposed only `audit_source_groups()`; `validate_semantic_status.py` and `validate_provenance_contract.py` expose command-line entrypoints; `Invoke-OfflineItem.ps1` passes `--offline --synthetic-only --report-json` and requires a report file; the PowerShell README documented the mismatch.
- **Observed friction:** A function can pass import-level unit tests while its one-click task launcher is unusable because the executable contract is missing.
- **Reusable method:** Define one CLI contract for every checklist item: required offline/synthetic flags, self-located committed fixture, report path argument, machine-readable report, meaningful exit code, and subprocess test invoked from an unrelated working directory. Keep the fixture source explicit; do not make a synthetic-only CLI silently ingest arbitrary files.
- **Mechanism:** Tests the actual launcher boundary rather than only the inner function. This catches missing entrypoints, cwd-dependent paths, absent reports, and status misclassification before the user batch-runs PowerShell.
- **Expected benefit:** Fewer false-ready checklist items and earlier detection of launcher/validator interface drift. No measured time savings or Windows reliability gain claimed.
- **Acceptance metric:** Count implemented entrypoints satisfying the common CLI contract and passing a subprocess report test; require 100% before the batch runner is marked ready. At this checkpoint, .a/.b/.c have CLI entrypoints; .d–.g remain unimplemented.
- **Risks/falsifiers:** An overly generic CLI could encourage arbitrary data ingestion; a subprocess test on Ubuntu does not establish PowerShell behavior on Windows; some tools may need different input contracts. The method is insufficient if Windows launcher execution fails despite the subprocess test.
- **Evaluation:** .b CLI regression failed before implementation because no report was created; after implementation GitHub Actions run 49461823478 passed 67/67 tests and py_compile. Windows launcher execution NOT_RUN.
- **Allocation:** 2% process-improvement target; actual compute/time allocation NOT_MEASURED.
- **Status:** TESTED_SYNTHETICALLY; proposed reusable method, not yet validated across .d–.g or Windows.
- **Adoption scope:** Overwatch offline checklist runners only; no cross-module adoption inferred.


### PI-2026-12-15-OW2-002 — Generate identity-valid synthetic fixtures before testing downstream partition boundaries

- **Category:** TEST_FIXTURE_DESIGN; TESTABILITY_AND_RELIABILITY; WORKFLOW_AUTOMATION.
- **Origin:** Run 2 / Global Cycle 96 / Turn 6; OW2-PAIR-001.d TEMP-A.
- **Repository-only inputs:** Existing .a provenance validator, .b source-group validator, .c semantic/lineage audit, shared synthetic fixture, new TEMP-A tests and CI output. No external process research was used.
- **Observed friction:** The first temporal-grouping CI run failed the source-group isolation test before reaching the grouper because the test helper reused one asset SHA-256 across two source groups. This was correct upstream behavior, not a grouper defect. The fixture did not isolate the dimension under test.
- **Reusable method:** When a downstream test intentionally varies one identity dimension (for example source_group_id), generate all other identity-bearing fields with valid, unique deterministic values. Use SHA-256 of a stable synthetic record key for each asset digest; keep all other fixture invariants valid. Assert the intended downstream boundary only after the composed upstream validators accept the fixture.
- **Mechanism:** Prevents upstream validation from preempting the intended test and makes failure attribution clearer, while retaining composed-pipeline protection against accidental leakage.
- **Expected benefit:** More diagnostic adversarial tests and fewer false interpretations of fixture-construction failures as downstream algorithm failures. No measured time savings or defect-rate reduction claimed.
- **Acceptance metric:** Test reaches the intended layer; the deliberately varied identity field triggers the expected partition result; upstream provenance/source-group validators pass; exact fixture hash values remain deterministic.
- **Evaluation:** First CI run 49463255497 failed for cross-group identical-byte fixture reuse; helper changed to SHA-256(record_id); follow-up run 49463393004 passed 85/85 tests. The evidence supports this specific test-design lesson only.
- **Allocation:** 2% process-improvement target; actual compute/time allocation NOT_MEASURED.
- **Status:** TESTED_SYNTHETICALLY; proposed reusable fixture convention.
- **Adoption scope:** Overwatch dataset-audit synthetic tests only; broader adoption requires another independent module example.


## PI-2026-12-15-OW2-003 — Counterexample-driven tests for information limits

- **Origin:** Run 2 / Global Cycle 96 / Turn 7; OW2-PAIR-001.e.
- **Category:** TESTING_AND_EVALUATION; SKILLS_AND_AGENT_METHODS.
- **Source:** Internal TEMP-A code and the 10-test f3/f4 integration suite; exact test commit `b009a1186341a441ac6ad4ad798727005befc793`.
- **Friction/problem:** A conventional happy-path grouping suite can show that a threshold is implemented consistently while concealing that the observable inputs are insufficient to identify event truth.
- **Proposed method:** Pair a false-merge scenario and a fragmentation scenario. Give the test author an explicit latent scenario interpretation, but keep that identity unavailable to the grouper; assert the actual deterministic output and its non-claim semantics. This tests the information boundary rather than tuning the threshold against labels the implementation cannot observe.
- **Mechanism / expected benefit:** Exposes irreducible ambiguity and prevents synthetic test success from being misread as semantic correctness. Metric: both counterexample families remain reproducible and reported without ground-truth claims.
- **Risks / counterexamples:** Poorly constructed scenarios may not be observationally comparable; an alternative method with independently validated event identity or continuity signals may resolve them. Keep those added signals and their provenance explicit.
- **Baseline / verification:** Prior TEMP-A tests covered deterministic threshold behavior; new integration tests add adjacent-event false merge and sparse-event fragmentation. GitHub Actions run 49467123752 / job 152278192652 passed 95/95 tests and py_compile. No benchmark or real-data validation.
- **Status:** PROPOSED; synthetically exercised as a test-design pattern, not accepted as a general performance or accuracy improvement.
- **Adoption scope:** OW2 f3/f4 evaluation; candidate reusable for other threshold-based event grouping tasks after independent review.
- **Allocation:** 2% per-turn target; actual compute/time NOT_MEASURED.

## PI-2026-12-15-OW2-004 — Separate event matching, observation coverage, and time-normalized rates

- **Origin:** Run 2 / Global Cycle 96 / Turn 8; OW2-PAIR-001.f manual parallel evaluator implementation.
- **Category:** TESTING_AND_EVALUATION; MATHEMATICAL_TRANSFORMS; REPRODUCIBILITY.
- **Problem:** Event-level metrics can become ambiguous when a prediction is allowed to match multiple reference events, observation admission is conflated with event accuracy, or frame counts are converted to per-minute rates without a verified frame-rate mapping.
- **Method:** Declare one-to-one maximum-cardinality bipartite matching under a temporal-IoU threshold and exact source-group/timebase/source-clock/label partition. Report observation coverage and abstention separately from TP/FP/FN. Keep onset/offset errors in frame units and emit an explicit NOT_COMPUTED status for false-events-per-minute when the mapping is unavailable.
- **Concrete mechanism:** A synthetic adversarial graph demonstrates why a greedy highest-IoU edge can strand a second prediction while an augmenting-path maximum-cardinality matcher finds two admissible matches. Empty denominators remain undefined rather than being silently scored as perfect.
- **Expected benefit:** Comparable event-level metrics with fewer hidden matching/clock assumptions. No measured improvement in real-data accuracy or engineering time is claimed.
- **Falsifiers / risks:** The maximum-cardinality objective is not maximum total IoU; pair-level onset/offset error may differ under alternative optimal matchings. A later preregistered evaluation may prefer a different assignment objective or calibrated time-normalized rate.
- **Verification:** GitHub Actions run 49467984039 / job 152281010929 SUCCESS; 107/107 tests PASS; explicit py_compile PASS. Initial run 49467960217 failed due inconsistent observation accounting; evaluator and tests were corrected to require grouped + abstained = checked records.
- **Status:** PROPOSED_FOR_EVALUATION; module-local synthetic method, not promoted across the project.
- **Adoption scope:** OW2 f3/f4 synthetic evaluation only pending Stage 2 orthogonal-concept review and matched TEMP-A/B/C comparison.
- **Allocation:** 2% process-improvement target; actual compute/time allocation NOT_MEASURED.



### PI-2026-12-15-OW2-005 — Separate assignment algorithm from optimization objective

- **Category:** TESTING_AND_EVALUATION; MATHEMATICAL_TRANSFORMS; DOCUMENTATION_AND_REUSE.
- **Origin:** Run 2 / Global Cycle 96 / Turn 10; OW2-PAIR-001.f Stage 3.
- **Repository-only inputs:** Existing evaluator implementation and its declared maximum-cardinality objective; prior OW2-KNOW-009 research note describing Hungarian/IoU-maximizing assignment; current f3/f4 matching contract.
- **Observed ambiguity:** Saying “Hungarian matching” or “bipartite matching” does not specify whether the objective maximizes cardinality, total overlap, a lexicographic combination, or how unmatched vertices and below-threshold pairs are handled.
- **Reusable method:** State (1) admissible-edge construction, (2) one-to-one constraints, (3) primary objective, (4) secondary/tie objective, and (5) unmatched-vertex policy separately. Before comparing implementations, build a small counterexample showing whether candidate objectives can yield different match counts or metric values.
- **Expected benefit:** Reduces false equivalence between assignment solvers and makes evaluator results reproducible from the objective definition. No measured time savings or accuracy gain claimed.
- **Falsifiers / risks:** The chosen counterexample may depend on threshold and dummy/unmatched conventions; a method comparison must use identical partitions, thresholds, and fixtures.
- **Evaluation:** Hand-derived 2x2 interval example demonstrates a cardinality-two versus total-IoU-optimal cardinality-one result at tau=0.10. No executable validation, performance comparison, or empirical dataset test in this turn.
- **Allocation:** 2% process-improvement target; actual compute/time allocation NOT_MEASURED.
- **Status:** PROPOSED; module-local method, not promoted or cross-module adopted.
- **Adoption scope:** OW2 temporal-event evaluator objective specification only.


### PI-2026-12-15-OW2-006 — Use exact-rational exhaustive oracles for small assignment fixtures

- **Category:** TESTING_AND_EVALUATION; REPRODUCIBILITY; MATHEMATICAL_TRANSFORMS.
- **Origin:** Run 2 / Global Cycle 96 / Turn 11; OW2-PAIR-001.f Stage 4.
- **Method:** For small synthetic bipartite graphs, enumerate all admissible one-to-one matchings with exact rational weights, then compute the maximum-cardinality, maximum-total-weight, and lexicographic optima separately. Keep partition filtering and inclusive thresholding in the edge-construction layer.
- **Expected benefit:** Makes objective semantics inspectable and avoids floating-point ambiguity in minimal counterexamples. No measured engineering-time or accuracy gain claimed.
- **Limits:** Exponential in graph size; use only as a small-fixture oracle, not as the production matcher. A locally run equivalent implementation passed five cases; exact committed-file execution and CI were not performed.
- **Status:** PROPOSED; module-local; not promoted across the project.
- **Allocation:** 2% process-improvement target; actual compute/time NOT_MEASURED.


### PI-2026-12-15-OW2-006 — Compare matching objectives on identical thresholded graphs

- **Category:** TESTING_AND_EVALUATION; MATHEMATICAL_TRANSFORMS; REPRODUCIBILITY.
- **Origin:** Run 2 / Global Cycle 96 / Turn 11; OW2-PAIR-001.f Stage 4.
- **Problem:** Comparing assignment methods on different inputs or conflating objective tie-breaking with the primary objective makes results uninterpretable. “Hungarian” or “bipartite” alone does not define unmatched handling or tie semantics.
- **Method:** Freeze one canonical admissible graph per fixture, then apply each candidate objective to that same graph. Specify edge threshold, one-to-one constraints, unmatched policy, primary objective, secondary/tie rule, and raw output fields separately. Include at least one exact rational counterexample and paired tests for threshold boundaries, duplicates, partition isolation, empty cases, and input-order invariance.
- **Mechanism / expected benefit:** Isolates objective effects from data/fixture differences and exposes whether match counts or pair-level boundary metrics change. No measured accuracy gain, time savings, or runtime benefit claimed.
- **Acceptance:** Same fixture hash and admissible edge list for every method; objective invariants pass; raw pairs/unmatched IDs and totals retained; deterministic results under input permutation.
- **Risks / falsifiers:** A threshold or unmatched penalty may dominate the observed objective difference; floating-point tolerance can obscure ties; human event semantics may not align with any interval-overlap objective.
- **Evaluation:** Design artifact added at `modules/overwatch-2/experiments/OW2-PAIR-001-F-OBJECTIVE-COMPARISON-TEST-DESIGN-2026-12-15.md`. Fixture A arithmetic independently checked as exact rationals. No executable tests, benchmarks, or empirical validation this turn.
- **Allocation:** 2% process-improvement target; actual compute/time allocation NOT_MEASURED.
- **Status:** PROPOSED; module-local test-design method, not promoted or cross-module adopted.
- **Adoption scope:** OW2 temporal-event matching comparison only.

### PI-2026-12-15-OW2-007 — Validate graph inputs before comparing assignment objectives

- **Category:** TESTING_AND_EVALUATION; REPRODUCIBILITY; INPUT_VALIDATION.
- **Origin:** Run 2 / Global Cycle 96 / Turn 12; OW2-PAIR-001.f Stage 5.
- **Problem:** Objective comparisons can silently differ when malformed threshold, ID, or partition inputs are defaulted or coerced. A design-level tie rule is not verified if the oracle only uses positional indices.
- **Method:** Add pre-solver validation for finite 0 < tau <= 1; unique nonempty stable IDs; exact partition-array length; four nonempty typed partition fields; and explicit None-only defaults. Test duplicate IDs, explicit empty/short/long partition arrays, malformed partition tuples, threshold domain edges, and input-order invariance with stable IDs.
- **Mechanism / expected benefit:** Reject malformed graphs before matching so all objectives receive the same well-defined vertex and edge identities. No measured accuracy, time, or runtime benefit claimed.
- **Risks / falsifiers:** A shared upstream validator may already enforce these conditions; duplicated validation could add maintenance burden. Confirm actual call boundaries before implementation.
- **Evaluation:** Static review of Stage 4 design and fetched-back oracle only. No tests, benchmarks, or implementation this turn.
- **Status:** PROPOSED; module-local; not promoted.
- **Allocation:** 2% process-improvement target; actual compute/time NOT_MEASURED.


### PI-2026-12-15-OW2-007 — Keep an exact-rational oracle isolated from the production matcher

- **Origin:** Run 2 / Global Cycle 96 / Turn 11; supplemental Stage 4 oracle implementation.
- **Method:** Use Fraction-based exhaustive enumeration only on small synthetic bipartite graphs to compute maximum-cardinality, maximum-total-IoU, and lexicographic optima against the same admissible edge set. Keep the script outside production imports and runtime paths.
- **Expected benefit:** Exact, inspectable objective checks without float tolerance or production code coupling. No measured productivity or accuracy improvement claimed.
- **Verification boundary:** Equivalent local oracle 5/5 PASS; exact committed script execution and CI NOT_RUN. Exponential complexity prohibits production-scale use.
- **Concurrency note:** PI-2026-12-15-OW2-006 was concurrently appended twice by separate Worker 03 processes; both records preserved. This distinct PI-007 documents the supplemental oracle specifically.
- **Status:** PROPOSED / MODULE_LOCAL / NOT_PROMOTED.
- **Allocation:** 2% target; actual compute/time NOT_MEASURED.


### PI-2026-12-15-OW2-008 — Separate metric policy from assignment solver selection

- **Category:** EVALUATION_DESIGN; REPRODUCIBILITY; DECISION_GOVERNANCE.
- **Origin:** Run 2 / Global Cycle 96 / Turn 13; OW2-PAIR-001.f Stage 6.
- **Problem:** Solver names and deterministic output can conceal different evaluation priorities. MC, MT, and LC can report different TP/FP/FN from the same admissible interval graph.
- **Method:** Freeze the validated graph first; state the primary objective, unmatched policy, secondary objective (if any), and final representative tie rule separately. Compare event count, aggregate IoU, matched-only boundary error, and unmatched IDs without conflating them. Require independently justified annotation semantics and metric priorities before selecting an objective.
- **Mechanism / expected benefit:** Prevents a technical solver substitution from silently changing the meaning of event-level metrics. No measured accuracy, time, or runtime benefit claimed.
- **Risks / falsifiers:** A validated domain policy may explicitly prioritize one metric; in that case, the policy should determine the objective rather than a generic preference. Synthetic fixtures alone cannot justify a production objective.
- **Evaluation:** Dialectic synthesis only. No tests, benchmarks, code, or production behavior changed.
- **Status:** PROPOSED; module-local; not promoted.
- **Allocation:** 2% process-improvement target; actual compute/time NOT_MEASURED.


### PI-2026-12-15-OW2-009 — Continue independent work while a user-decision gate is pending

- **Category:** SKILLS_AND_AGENT_METHODS; TOOLING_AND_AUTOMATION; DOCUMENTATION_AND_REUSE.
- **Origin:** Run 2 / Global Cycle 96 / Turn 21; user correction after Stage 8 review stalled at the proposed exhaustive-search cap.
- **Problem:** Treating one pending approval as a blocker for the entire worker turn produces idle/no-claim turns, weakens claim intake, and increases state drift across long-running loops.
- **Method:** Classify work as (1) directly dependent on the pending decision and therefore blocked, or (2) independent/adjacent and safe to continue. Do not implement or finalize the blocked choice. Continue one bounded independent action such as mathematical review, claim intake, dependency traceability, source review, checklist integrity audit, or architecture-overhead audit. Record the exact decision dependency and keep next action explicit.
- **Expected benefit:** Preserve useful progress and ledger continuity without bypassing user authority. This is a process hypothesis; no measured throughput or drift reduction is claimed.
- **Guardrails:** No silent assumption of approval; no implementation of gated work; no scope/goal change; one claim or scoped NO_NEW_CLAIM per completed turn; exact fetch-back and evidence labels remain mandatory.
- **Evaluation:** Over subsequent turns, inspect whether pending decisions remain blocked while independent tasks progress, whether claims are ingested every completed turn, and whether no-update cycles decline without increases in unauthorized implementation or state inconsistency.
- **Status:** PROPOSED / USER_DIRECTED_OPERATING_REQUIREMENT / NOT_YET_EVALUATED.
- **Adoption scope:** Checklist Worker 03 / Overwatch 2 only pending review; no cross-project promotion.
- **Allocation:** 2% process-improvement target; actual compute/time NOT_MEASURED.


## User-directed allocation clarification — 2026-12-15

- **Operational target:** 1% of available per-turn effort for the minimum bounded process-review pass: retrieve one relevant workspace file, inspect it, and append one adaptation entry only when a defensible, non-duplicate project adaptation exists.
- **Fallback:** If the file cannot be retrieved or reviewed adequately within the available budget, record the review as incomplete; do not lower evidence standards or invent an adaptation.
- **Scope:** This 1% target supersedes the ledger's prior 2%-per-turn operational target from 2026-12-15 for this bounded per-turn review function only. It does not amend protected foundational documents or silently replace the constitution's separate approximately 10%-per-run/cycle planning language.
- **Accounting:** Actual compute/time consumed remains NOT_MEASURED. The 1% is a planning target, not telemetry or a claim that every review consumes exactly 1%.
- **Authority:** Explicit user agreement in chat, 2026-12-15. No foundational amendment authorized.


## Run 2 / Global Cycle 98 / Turn 34 — bounded process review

- **File reviewed:** poc/tls-diagnostic/research/TLS-STRICT-POLICY-STATE-MODEL-2026-12-15.md.
- **Screening:** Compared proposed test seam and observation/expectation split against existing ADAPT-TLS-001 and the current module plan.
- **Disposition:** NO_NEW_ADAPTATION. The matrix operationalizes existing adaptation requirements; no distinct process improvement was supported.
- **Allocation:** 1% per-turn process-review target; actual compute/time NOT_MEASURED.
- **Evidence:** STATIC_REVIEW. No measured efficiency, quality, or runtime improvement claimed.

### PI-2026-12-16-OW2-010 — Reconcile current branch stage and canonical paths before any write

- **Category:** AGENT_METHOD; STATE_PERSISTENCE; GITHUB_WORKFLOW; CHANGE_CONTROL.
- **Origin:** Run 2 / Global Cycle 115 continuation of TASK-OW2-SRC-005 after Stage 9 was already completed in the current handoff.
- **Problem:** A stale conversation summary/root footer and incomplete turn-open reconciliation caused work to proceed on an already-completed Stage 8 task. A Stage 8 pointer was redundantly created, and canonical Stage 8 files were modified after the controlling Stage 9 pointer prohibited code changes.
- **Method:** Before every write, reconcile (a) current constitution and atomic stage protocol, (b) latest module handoff, (c) active checklist row and most recent audit, (d) task queue status/next action, (e) task-specific pointer and its exact write boundary, and (f) whether the target path already exists. If handoff, checklist, queue, and footer disagree, stop writes and record the contradiction first. A path-existence check must precede create_file; existing canonical paths require fetch-current-SHA then update_file only when the active stage authorizes modification.
- **Expected benefit:** Reduce duplicate artifacts, stage drift, accidental changes outside a review-only gate, and incorrect next-turn selection.
- **Guardrails:** No history rewrite/deletion; preserve out-of-scope commits and document them; no source/test changes until a fresh Stage 1 plan and preflight authorize them. Exact fetchback remains mandatory.
- **Evaluation:** On future turns, verify that no writes occur before current handoff/queue/checklist/pointer agreement is established; measure duplicate path attempts and out-of-scope writes. No measured reduction claimed.
- **Status:** PROPOSED / MODULE_LOCAL / NOT_PROMOTED. Actual time/compute overhead NOT_MEASURED.


### Run 3 / Global Cycle 117 / Overwatch Module Cycle 116 / Turn 1 — Stage 2 process-improvement screen

- Scope: screen the external trust/inventory patterns for a distinct improvement to the agent/workflow process.
- Result: NO_NEW_PROCESS_ADAPTATION. The research informs product trust-boundary design, not a demonstrated improvement to the research/implementation loop.
- PI-2026-12-16-OW2-010 (pre-write stage reconciliation and canonical-path checks) remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- Measurement: actual compute/time and process overhead NOT_MEASURED. No throughput or quality improvement claimed.


### Run 3 / Global Cycle 118 / Overwatch Module Cycle 117 / Turn 1 — bounded process-improvement screen

- **Scope:** assess whether the Stage 3 mathematical decomposition provides a distinct improvement to the agent workflow rather than to the product architecture.
- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The five-global/two-per-component predicate model and atomic-result contract are product design refinements; no measured improvement to turn discipline, provenance handling, or implementation workflow is demonstrated.
- **Existing process candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED. The current turn followed the pre-write reconciliation requirement; one compliant observation does not establish effectiveness.
- **Measurement:** duplicate-path attempts and out-of-scope writes NOT_MEASURED for this turn; actual compute/time NOT_MEASURED. No efficiency or quality gain claimed.


### Run 3 / Global Cycle 120 / Overwatch Module Cycle 119 / Turn 1 — Stage 4 process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The Stage 4 test suite improves product-contract verification; it does not demonstrate a reusable improvement to the agent workflow.
- **Process deviation:** blocker register and queue were read before the local RED run, but the new phase-change preflight receipt was appended afterward. The sequence deviation is recorded in the pointer registry and handoff; no repository code/test file was written before the receipt.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED. This turn is not evidence of effectiveness because the phase-change receipt timing was late.
- **Measurement:** duplicate-path attempts, out-of-scope writes, compute/time, and workflow latency NOT_MEASURED. No efficiency or quality gain claimed.


### Run 3 / Global Cycle 121 / Overwatch Module Cycle 120 / Turn 1 — process-improvement screen

- **Scope:** Evaluate whether the snapshot-task intake and the independently repeated replay/lifecycle verification justified a distinct workflow adaptation.
- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The handoff already identified the next bounded feature; the active same-worker Stage 5 sign-in made a second task claim inappropriate. Deferring the unclaimed snapshot candidate preserved the one-task/one-worker boundary rather than adding a new method.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED. This single collision check is not evidence of a measurable improvement in throughput or state consistency.
- **Measurement:** duplicate task claims prevented: 1 observed; workflow latency, turn count saved, compute/time, and recurrence rate NOT_MEASURED. This is a process observation, not an efficacy benchmark.
- **Status:** NO_NEW_ADAPTATION; candidate and history retained.

### Run 3 / Global Cycle 124 / Overwatch Module Cycle 123 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. Stage 7 corrected the scope of an existing claim and separated content eligibility from authorization; this improves project evidence clarity but does not demonstrate a reusable workflow improvement.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** workflow latency, duplicate-write avoidance, context/compute savings, and recurrence rate NOT_MEASURED. No efficiency or quality gain claimed.


### Run 3 / Global Cycle 127 / Overwatch Module Cycle 126 / Turn 1 — bounded process-improvement screen

- **Scope:** Assess whether the Stage 8 plan-preparation turn demonstrates a reusable improvement to the agent workflow.
- **Disposition:** NO_NEW_PROCESS_ADAPTATION. Existing pre-write branch-state reconciliation and exact-blob checks were followed; one compliant turn does not establish reduced duplication, latency, or error rate.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** duplicate-path attempts, out-of-scope writes, workflow latency, compute/time, and recurrence rate NOT_MEASURED. No efficiency or quality gain claimed.


### Run 3 / Global Cycle 128 / Overwatch Module Cycle 127 / Turn 1 — bounded process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The evidence-order test exposed a product digest invariant gap and the RED→GREEN cycle corrected it; this is product implementation/verification work, not evidence of a reusable agent-process improvement.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** workflow latency, duplicate writes, review overhead, context/compute savings, and recurrence rate NOT_MEASURED. No process-efficiency claim.


### Run 3 / Global Cycle 129 / Overwatch Module Cycle 128 / Turn 1 — bounded process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The CI compatibility workflow and exact blob comparison close a task acceptance requirement; one instance does not demonstrate a reusable agent-process improvement.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** workflow latency, compute/time, duplicate-write rate, review overhead, and recurrence rate NOT_MEASURED. No efficiency or quality gain claimed.


### Run 3 / Global Cycle 130 / Overwatch Module Cycle 129 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. Stage 9 identified product-contract gaps in deterministic output ordering, evidence-status semantics, and timestamp canonicalization; those are product adaptations, not demonstrated improvements to the agent workflow.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** workflow latency, review effort, defect recurrence, duplicate-write rate, and compute/time NOT_MEASURED. No process-efficiency or quality gain claimed.


### Run 4 / Global Cycle 133 / Overwatch Module Cycle 132 / Turn 1 — process-improvement screen

- **Scope:** Assess whether the Stage 9 findings justify a reusable agent/workflow adaptation distinct from the product adapter fix.
- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The proposed canonicalization, status semantics, and timestamp rules are product-contract changes, not demonstrated workflow improvements. The pre-write reconciliation protocol was followed for this turn, but one compliant observation does not establish candidate effectiveness.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** duplicate-path attempts, out-of-scope writes, turn latency, compute/time, and workflow efficiency NOT_MEASURED. No process improvement claim.


### Run 4 / Global Cycle 136 / Overwatch Module Cycle 135 / Turn 2 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. Strict timestamp grammar and evidence handling are product-contract/code changes, not demonstrated improvements to the agent workflow.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** workflow latency, review effort, duplicate-write recurrence, context/compute savings, and process-quality change NOT_MEASURED. This turn avoided duplicate Stage 4 code/report work after detecting the concurrent canonical completion; one observation does not establish a process improvement.


### Run 4 / Global Cycle 137 / Overwatch Module Cycle 136 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The timestamp-boundary finding and regression/compatibility gaps concern the product adapter and its verification contract, not a demonstrated reusable agent-workflow improvement.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** review latency, duplicate-write rate, defect recurrence, CI matrix coverage, context/compute savings, and process-quality change NOT_MEASURED. No process-efficiency or quality gain claimed.


### Run 4 / Global Cycle 138 / Overwatch Module Cycle 137 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The Stage 6 work corrected a task-specific evidence-lineage error and clarified product-contract test semantics; neither demonstrates a reusable agent-workflow improvement.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** review latency, duplicate-write rate, defect recurrence, current-blob CI coverage, context/compute savings, and process-quality change NOT_MEASURED. No process-efficiency or quality gain claimed.

### Run 4 / Global Cycle 139 / Overwatch Module Cycle 138 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. Stage 7 classified existing engineering findings and corrected/verified provenance; it did not demonstrate a reusable process-performance gain.
- **Candidate measurement:** review rework due to incorrect historical blob/path attribution is observed as a one-off documentation error; no recurrence baseline or measured time/cost benefit exists. Preserve append-only correction behavior; do not claim quantified improvement.
- **Measurement:** review latency, error recurrence, exact-current-blob CI coverage, context/compute savings, and process-quality change NOT_MEASURED. No adoption or promotion.

### Run 4 / Global Cycle 140 / Overwatch Module Cycle 139 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The F13 regression contract is a product test-contract clarification, not a demonstrated reusable agent/workflow improvement.
- **Candidate state:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** review latency, duplicate-write rate, defect recurrence, current-blob CI coverage, context/compute savings, and process-quality change NOT_MEASURED. No process-efficiency or quality gain claimed.


### Run 4 / Global Cycle 141 / Overwatch Module Cycle 140 / Turn 1 — bounded process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. Recording an explicit user approval against the exact plan blob and closing only the matching blocker follows existing governance; one observation does not demonstrate a new reusable process improvement.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** approval-to-record latency, blocker recurrence, review rework, duplicate-write rate, compute/time, and process-quality change NOT_MEASURED. No efficiency or quality gain claimed.

### Run 4 / Global Cycle 142 / Overwatch Module Cycle 141 / Turn 1 — bounded process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. Candidate-002 derivation and promotion assessment are product-claim certification work, not demonstrated reusable agent-workflow improvement.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** review latency, arithmetic error rate, duplicate-write rate, candidate rework, context/compute savings, and process-quality change NOT_MEASURED. No efficiency or quality gain claimed.
### Run 5 / Global Cycle 148 / Overwatch Module Cycle 147 / Turn 1 — bounded process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The exact-revision RED/GREEN CI sequence is correct execution of the already-required TDD workflow; one instance does not establish a reusable process-quality or efficiency gain.
- **Evidence:** Stage 4 F7 verification report blob a413d27730c92f86c548b71bfa6753e645f6068d; test-only RED commit 95a24d2b031ce8c532751dedb4eb8614e41696d7; source-fix commit 643cc9472ff1a166d92aeb66b2477becbd393b9c; successful targeted Actions runs 49769116338 and 49769116346.
- **Measurement:** test rework, defect recurrence, review latency, CI time/cost, context savings, and process-quality delta NOT_MEASURED. Existing process-improvement candidate PI-2026-12-16-OW2-010 remains unchanged and unpromoted.


### Run 5 / Global Cycle 150 / Overwatch Module Cycle 149 / Turn 1 — bounded process-improvement screen

- Disposition: NO_NEW_PROCESS_ADAPTATION. The comparison of exact-type validation, canonicalization, and sort-only projection is a product-contract design decision, not demonstrated reusable agent-workflow improvement.
- Existing candidate PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- Measurement: synthesis latency, implementation rework, defect recurrence, duplicate-write rate, context/compute savings, and process-quality delta NOT_MEASURED. No process efficiency or quality gain claimed.


### Run 5 / Global Cycle 151 / Overwatch Module Cycle 150 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. Stage 7 certified an existing bounded claim; it did not test a reusable process change or demonstrate a workflow efficiency/quality gain.
- **Preservation:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED. No new PI record or promotion.
- **Measurement:** duplicate-write rate, claim-review latency, certification rework, context/compute savings, and process-quality delta NOT_MEASURED.


### Run 5 / Global Cycle 152 / Overwatch Module Cycle 151 / Turn 1 — Stage 8 process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The authorization-scope check is required governance, not a demonstrated new workflow improvement.
- **Preservation:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** approval latency, scope ambiguity recurrence, implementation rework, duplicate-write rate, context/compute savings, and process-quality delta NOT_MEASURED.


### Run 5 / Global Cycle 153 / Overwatch Module Cycle 152 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The recursive checklist audit applied existing structural-integrity controls; this one instance does not demonstrate a new reusable workflow improvement.
- **Evidence:** exact checklist blob `a572e557385b53fc6f8d021149b6f2f850848044`; 75 active rows / 23 checked / 52 open; no missing, duplicate, orphan, or inconsistent checked-parent IDs.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** audit latency, checklist defect recurrence, review effort, duplicate-write rate, context/compute savings, and process-quality delta NOT_MEASURED. No efficiency or quality gain claimed.


### Run 6 / Global Cycle 155 / Overwatch Module Cycle 154 / Turn 1 — external implementation scan

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The scan used existing source hierarchy, license review, pinned-revision inspection, and static comparison; no reusable agent-workflow change was tested.
- **Evidence:** research report `modules/overwatch-2/research/OW2-IMPLEMENTATION-SCAN-2026-12-16.md`; sources OW2-SRC-076..079.
- **Candidate PI-2026-12-16-OW2-010:** unchanged PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** search time, fork setup cost, implementation effort, dependency/maintenance cost, defect recurrence, context savings, and runtime/performance deltas NOT_MEASURED.


### Run 6 / Global Cycle 157 / Overwatch Module Cycle 156 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The exact-commit RED→source-correction sequence follows existing TDD requirements; one instance does not demonstrate reusable workflow improvement.
- **Evidence:** RED runs 49785459950/49785459954; fix commit 7d201d21da02158aa4f5d985e95e3a0e9aed882e; exact source fetchback verified; GREEN not yet run.
- **Existing candidate PI-2026-12-16-OW2-010:** remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** workflow latency, review time, duplicate-write rate, defect recurrence, CI resource use, and context/compute savings NOT_MEASURED.


### Run 6 / Global Cycle 159 / Overwatch Module Cycle 158 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The test-authoring correction (moving newly added test methods above the module main guard) is a task-specific test-file placement correction, not yet evidence of a reusable workflow improvement.
- **Observation:** an initial test-only commit placed new methods after the `unittest.main()` guard; the first CI result did not discover them. The corrected test commit moved the guard to EOF, after which exact CI discovered all five new tests and produced the intended RED.
- **Candidate:** retain this as a one-off defect-prevention lesson; do not promote a process rule without recurrence or measured impact.
- **Measurement:** missed-test recurrence, CI false-green rate, review latency, rework time, and process-quality gain NOT_MEASURED. No quantified process improvement claimed.


### Run 6 / Global Cycle 159 / Overwatch Module Cycle 158 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The test-discovery correction and exact-commit RED/GREEN sequence apply existing TDD and verification requirements; this turn does not demonstrate a reusable process improvement.
- **Evidence:** test-only RED commit a565ce736937cbf728e1c3606b48efb165824383; source-fix commit e8ef7c111ad5a3bcd521116db2cfe1f994b675aa; successful Actions runs 49788477511 and 49788477599.
- **Existing candidate PI-2026-12-16-OW2-010:** remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** test discovery defect recurrence, workflow latency, review time, CI resource use, defect recurrence, context savings, and process-quality delta NOT_MEASURED. No efficiency or quality gain claimed.


### Run 6 / Global Cycle 162 / Overwatch Module Cycle 161 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. Exact-commit test execution and raw-log inspection follow existing TDD/verification controls; this single run does not demonstrate a reusable process-quality or efficiency gain.
- **Evidence:** test-only commit 34670239383d9abd6032a57e19e64a0efa2c7a96; Actions runs 49792197864 (57 targeted tests + compile) and 49792191004 (v1 40/40, v2 45/45 + compile); raw logs inspected.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Measurement:** review latency, test rework, defect recurrence, duplicate-write rate, CI resource cost, context/compute savings, and process-quality delta NOT_MEASURED. No efficiency or quality gain claimed.


### Run 6 / Global Cycle 166 / Overwatch Module Cycle 165 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The Stage 1 queue, pointer and blocker reconciliation follows existing governance requirements; this single instance does not establish a reusable process-quality or efficiency improvement.
- **Observation:** the replay-diff task had an existing atomic pointer and prior historical focused-test record, but its current preflight was refreshed because branch head and blocker state had advanced. This is correct use of the existing pointer contract, not a new process rule.
- **Measurement:** review latency, duplicate-work rate, stale-pointer recurrence, rework, context savings, CI cost and process-quality delta NOT_MEASURED.
- **Existing candidate:** PI-2026-12-16-OW2-010 remains PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Next:** retain the existing queue/pointer workflow; reassess only if repeated evidence demonstrates a specific process defect or improvement.

### Run 6 / Global Cycle 171 / Overwatch Module Cycle 170 / Turn 1 — process-improvement screen

- Disposition: NO_NEW_PROCESS_ADAPTATION. Claim certification and evidence separation used existing governance; this turn does not demonstrate a reusable process improvement.
- Evidence: Stage 7 report modules/overwatch-2/research/OW2-TEST-002-REPLAY-DIFF-STAGE7-CLAIM-CERTIFICATION-2026-12-16.md, blob 9e8c4164a6e1770ce43df6646576ac1d32c2f655.
- Measurement: review latency, duplicate-work rate, rework, context/compute savings, CI cost, claim-certification error rate, and process-quality delta NOT_MEASURED.
- Status: NO_NEW_PROCESS_ADAPTATION; no candidate created or promoted.


### Run 7 / Global Cycle 185 / Overwatch Module Cycle 184 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. P0-03 used the existing evidence-label, one-bounded-step, append-only, and architecture-audit controls. This single design turn does not establish a reusable process-quality or efficiency improvement.
- **Evidence:** Stage 9 Step 3 report modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE9-STEP3-P0-03-TYPED-NULL-MEASUREMENTS-2026-12-18.md; knowledge claim OW2-KNOW-038; architecture audit ARCH-AUDIT-2026-12-18-OW2-VIDEO-INGEST-STAGE9-STEP3.
- **Measurement:** authoring/review latency, schema defects prevented, reason-enum drift, manifest-size delta, validator CPU, aggregation cost, rework, context savings, and process-quality delta NOT_MEASURED.
- **Existing candidate PI-2026-12-16-OW2-010:** unchanged PROPOSED / NOT_ADOPTED / NOT_TESTED / NOT_PROMOTED.
- **Status:** NO_NEW_PROCESS_ADAPTATION; no process candidate created or promoted.


### PROC-OW2-GOV-001 — Full governance read, durable process-memory update, two-claim target, complete footer

- **Date / source:** 2026-12-18; explicit user direction; MOD-OW2 governance successor v1.2.
- **Change:** Require a complete current module-governance read at every project turn; read the full shared process-memory register; append durable changes or record NO_NEW_MEMORY_CHANGE; target two new high-signal source-backed claims per turn (maximum two, with explicit NO_NEW_CLAIM for unsupported slots); emit the complete YAML footer every project response and verify the root footer after repository work.
- **Evidence:** USER_DECISION + STATIC_GOVERNANCE_REVIEW. This is a process specification, not an observed efficiency gain.
- **Status:** ADOPTED_AS_USER_DIRECTED_PROCESS_RULE; operational effectiveness NOT_MEASURED.
- **Guardrails:** Does not alter one-bounded-task/stage discipline, claim ownership, source/adaptation/promotion gates, safety/rights constraints, or canonical pipeline change control.
- **Measurements:** Governance read latency, process-memory maintenance effort, claim quality/rework, footer omissions, state inconsistencies, and total turn overhead NOT_MEASURED.
- **Falsifier / review trigger:** Repeated claim-quality regression, increased missed task acceptance, inconsistent footer state, or a later explicit user revision requires review. Never lower the evidence bar to satisfy the two-claim target.



### Run 7 / Global Cycle 188 / Overwatch Module Cycle 187 / Turn 7 continuation — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. P0-01 is a product-schema derivation using existing source/revision, immutable lineage, and evidence-gate controls. This single design turn does not demonstrate a reusable process-quality or efficiency improvement.
- **Evidence:** P0-01 report modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE9-STEP4-P0-01-NORMATIVE-SCHEMA-VALIDATOR-2026-12-18.md; report blob 37648220babdeae63007ac3e17402d23acfab762.
- **Measurements:** schema authoring/review time, validator implementation cost, manifest bytes, lineage lookup cost, defect detection, rework, throughput, and process-quality delta NOT_MEASURED.
- **Status:** NO_NEW_PROCESS_ADAPTATION; no new process candidate created or promoted. Existing PI-2026-12-16-OW2-010 remains unchanged.


### Run 7 / Global Cycle 189 / Overwatch Module Cycle 188 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The Stage 5 work is a task-specific adversarial crosswalk of existing schema and timestamp/annotation requirements. It does not demonstrate a reusable process-quality or efficiency improvement.
- **Evidence:** Stage 5 crosswalk modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE9-STEP5-ADVERSARIAL-CROSSWALK-2026-12-18.md; report commit 468655d525df569729ac1e09ce78992f5cac6e5e.
- **Measurements:** crosswalk time, defect detection, later validator defects prevented, review rework, throughput, and process-quality delta NOT_MEASURED.
- **Status:** NO_NEW_PROCESS_ADAPTATION; no candidate created or promoted. Existing process rules and PI entries remain unchanged.


### Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / Turn 1 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. Stage 9 Step 6 defines a task-specific typed identity preimage and deterministic serialization profile. This single design turn does not demonstrate reusable process-quality or efficiency improvement.
- **Evidence:** Formal Definitions Register amendment A5; Stage 9 Step 6 report; RFC 8949 §4.2.1 and RFC 8785.
- **Potential reusable lesson:** Stable artifact identity should be derived from a closed typed projection and explicit serialization profile; mutable operational metadata remains outside the identity preimage. This is recorded in GK-016 as a design rule, not an adopted process optimization.
- **Measurements:** Encoding CPU, serialized bytes, manifest growth, hash throughput, cross-language defect rate, rework, review latency and process-quality delta NOT_MEASURED.
- **Status:** NO_NEW_PROCESS_ADAPTATION; no process candidate created or promoted. Existing PI-2026-12-16-OW2-010 remains unchanged.


### PI-2026-12-18-OW2-011 — Use pinned Windows PowerShell 5.1 CI for offline PS1 test-first verification

- **Category:** AGENT_METHOD; TEST_AUTOMATION; WINDOWS_COMPATIBILITY.
- **Origin:** TASK-OW2-PS1-POC-001; Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / Turn 2.
- **Problem:** The connected authoring environment does not provide an observed Windows PowerShell 5.1 runtime, so exact target-runtime RED/GREEN evidence cannot be produced locally.
- **Method:** Add a path-filtered GitHub Actions workflow on windows-latest using `shell: powershell` (not `pwsh`); print `$PSVersionTable.PSVersion`; execute the exact dependency-free test script; fetch run/job logs and bind results to the exact commit SHA. Keep the test harness offline and do not use Actions to probe live endpoints or devices.
- **Observed evidence:** Windows PowerShell 5.1.0.26100.34029 was reported by runner logs. Two expected RED runs (50430576634, 50430665210) failed specifically because the core module was absent. Core implementation was subsequently authored; GREEN remains pending at run 50430722786.
- **Expected benefit:** Reproducible target-runtime verification without requiring the user to run local commands; earlier syntax/compatibility feedback and exact-commit evidence.
- **Guardrails:** CI is not a substitute for the user's Windows endpoint acceptance. Do not claim live TLS, bridge, game, or device behavior from this workflow. Preserve raw logs and exact commit/test blobs.
- **Evaluation:** Measure workflow queue time, run duration, repeatability, failure-localization time, local/user effort avoided, and RED-to-GREEN rework across multiple completed slices. Current baseline and process-efficiency delta NOT_MEASURED.
- **Falsifier/review trigger:** Runner no longer supplies Windows PowerShell 5.1, the workflow silently executes pwsh, or results cannot be tied to the exact tested commit; then suspend or revise this method.
- **Status:** PROPOSED / MODULE_LOCAL / NOT_ADOPTED_AS_GLOBAL_STANDARD / NOT_PROMOTED. GREEN NOT_YET_OBSERVED.


### Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / manual continuation sequence 4 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The Stage 9 Step 7 second pass identified schema/registry defects and improved the review record, but this single static review does not demonstrate a reusable process-quality or efficiency improvement.
- **Evidence:** `modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE9-STEP7-ADVERSARIAL-REVIEW-0.3.0-2026-12-19.md`; exact schema/registry/vector blobs cited therein.
- **Measurements:** review minutes, defect detection rate, false-positive rate, downstream rework prevented, validator effort, and accepted knowledge bytes per review minute NOT_MEASURED.
- **Status:** NO_NEW_PROCESS_ADAPTATION; no process candidate created or promoted.


### Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / manual continuation sequence 4 — process-improvement screen

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The Stage 9 Step 7 second pass identified schema/registry defects and improved the review record, but this single static review does not demonstrate a reusable process-quality or efficiency improvement.
- **Evidence:** `modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE9-STEP7-ADVERSARIAL-REVIEW-0.3.0-2026-12-19.md`; exact schema/registry/vector blobs cited therein.
- **Measurements:** review minutes, defect detection rate, false-positive rate, downstream rework prevented, validator effort, and accepted knowledge bytes per review minute NOT_MEASURED.
- **Status:** NO_NEW_PROCESS_ADAPTATION; no process candidate created or promoted.


### Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / Turn 2 — single-file video-ingestion candidate process review

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The candidate reused the existing PowerShell 5.1 and synthetic-first test workflow. The actual catalog parsing step was added to CI and exposed catalog row/header inconsistency; the parser was revised to preserve raw fields, use header mapping only when the URL column aligns, and recover URLs/dates conservatively.
- **Evidence:** candidate script blob b92fa2f31253b52b6f9343b95652669ee4c74890; workflow blob 77bd508f194827f08c3dfd343b294119a0c1f756; Actions run 50476723737 / job 155749684392; 15 synthetic assertions PASS; actual catalog 112 IDs parsed.
- **Observed process value:** CI catches PowerShell runtime-specific behavior (hashtable duplicate-key mutation and reserved automatic variable Host) and the actual catalog integration catches malformed assumptions that fixture-only tests miss. These are task-local defect discoveries, not a measured process-quality delta.
- **Measurements:** implementation time, rework time, review effort, defect-prevention rate, CI duration improvement, compute allocation and process-efficiency gain NOT_MEASURED.
- **Status:** NO_NEW_PROCESS_ADAPTATION; no process improvement promoted; 10% process-improvement budget remains a target, not a measured result.


### Unified Project Loop — Afternoon / Run 11 — 2026-12-26 — no new process adaptation

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The selected work was a bounded reconciliation of an existing Windows CI synthetic-media artifact; the existing GitHub Actions artifact plus local hash comparison was sufficient to verify the recorded outputs. No new research, implementation, or governance workflow change is proposed from this run.
- **Provenance:** Actions run 50481571970 / job 155764575747 / artifact 17306399012; reconciliation report modules/overwatch-2/research/OW2-VIDEO-INGEST-SYNTHETIC-E2E-ARTIFACT-RECONCILIATION-2026-12-26.md.
- **Expected measurable benefit:** none claimed; no before/after time, cost, throughput, or error-rate measurement was collected.
- **Risks/compatibility:** artifact verification is limited to retained candidate CI outputs and does not establish community-branch CI, real-media correctness, or rights clearance.
- **Validation/adoption:** exact artifact digest and local backup tree SHA-256 equality independently checked; no reusable process change proposed, implemented, or adopted.
- **Status:** CLOSED_NO_NEW_ADAPTATION; preserve the identified frame-boundary gap for the product task, not as a process improvement claim.

### Run 10 / 2026-12-28 — bounded process review

- **Disposition:** NO_NEW_PROCESS_ADAPTATION.
- **Scope:** task-claim expiry/reclaim, stage namespace reconciliation, full-text research intake, evidence routing, and separate continuity-ledger preservation for TASK-OW2-VIDEO-INGEST-001.
- **Rationale:** The stale-claim rule and distinct Atomic Read Map versus candidate-milestone scopes were applied using current repository records. The new timing-sentinel proposal is a task-specific adaptation, not a general process/harness improvement.
- **Expected measurable benefit:** none claimed this turn; future evaluation would require claim-conflict recurrence, stage-pointer mismatch recurrence, duplicate research intake, and task-to-evidence traceability measures.
- **Risks/compatibility:** additional state pointers can increase reconciliation effort; preserve the existing schema and avoid adding redundant IDs or changing protected governance.
- **Validation:** current queue, footer, pointer, handoff, checklist and ledgers fetched; new queue/pointer/source/knowledge/adaptation records fetched back exactly. No workflow-performance benchmark.
- **Adoption status:** NO_NEW_PROCESS_ADAPTATION; actual compute/time and process-efficiency gain NOT_MEASURED.


### Run 11 — 2026-12-29 — bounded connector-readback limitation

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. No reusable process change was implemented or adopted.
- **Observation:** the authenticated GitHub connector returned branch names and exact file blobs but did not expose the selected candidate branch's current HEAD SHA. This prevents safe branch mutation even when individual file blobs match historical revisions.
- **Potential improvement:** expose an authenticated branch-ref read action returning branch name, commit SHA and commit URL; this would close the pre-mutation identity check without relying on cached SHA values.
- **Status:** DEFERRED / NOT_IMPLEMENTED / NOT_VALIDATED. No measurable benefit claimed. Risk: a branch lookup wrapper must be authenticated and must not silently substitute the default branch. Validation: compare returned SHA with GitHub's branch page/ref API and fetch commit metadata.


### Unified Project Loop — Afternoon / Run 11 / 2026-12-31 — bounded process review

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. No general workflow change was implemented or adopted.
- **Rationale/provenance:** The 2026-12-29 connector-readback limitation was rechecked using the authenticated GitHub fetch action against the exact Git refs endpoint. It returned both branch refs and exact commit SHAs, resolving the branch-head visibility gap without a new connector or repository utility. The prior candidate process opportunity is therefore not evidence of a missing platform capability.
- **Expected measurable benefit:** none claimed; time saved, error reduction, and reconciliation throughput NOT_MEASURED.
- **Risks/compatibility:** continue to fetch exact refs and commit metadata before mutation; never infer HEAD from matching file blobs or silently fall back to default branch. Candidate remains isolated and diverged.
- **Validation:** authenticated ref response and candidate commit metadata inspected; candidate branch HEAD 17447306f7fe703667bf4adb4aee7127429d4d50; current comparison at opening community HEAD e29a15f0fe7d9eec6ca698c953483596c8a58d14 returned 50 ahead / 107 behind. No code, benchmark or process tool change.
- **Adoption:** NO_NEW_PROCESS_ADAPTATION; no new ID; existing deferred opportunity preserved with this correction. Actual runtime/compute and process-efficiency gain NOT_MEASURED.



### Unified Project Loop — Morning / 2027-01-01 — bounded process review

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. No reusable workflow change was implemented or adopted.
- **Rationale/provenance:** Stage 3 formalization clarified the mathematical interface between source-frame ordinals, rational timestamps, primary chunk intervals, physical chunk correspondence and gap/overlap accounting. This is task-specific design work, not a general process/harness improvement. Existing sign-in, claim, pointer-preflight and exact-readback controls were applied.
- **Expected measurable benefit:** no measured process-time, error-rate, throughput or reconciliation improvement claimed. A future oracle can report exact missing/duplicate primary ownership counts; that is a product acceptance metric, not a process-efficiency measurement.
- **Risks/compatibility:** additional mapping metadata can increase storage and implementation complexity; do not add a generic runtime component or alter the protected governance schema. Candidate branch remains isolated and diverged.
- **Validation/adoption:** repository definitions and candidate refs were inspected; the Stage 3 report was persisted. No tests, benchmark or runtime measurements. NO_NEW_PROCESS_ADAPTATION; NOT_IMPLEMENTED / NOT_ADOPTED.



### 2027-01-01 — Unified Project Loop Afternoon — Atomic Stage 4

- **Disposition:** NO_NEW_PROCESS_ADAPTATION. The bounded result is a module-specific HUP-OW2-001 implementation slice, not a reusable cross-project process change.
- **Evidence:** candidate oracle/test/result artifacts were committed and fetched back; a local Python 3.13.5 prototype suite reported 19/19 pass. Exact local-to-committed file identity, CI execution, and Windows/PowerShell behavior remain unverified.
- **Rationale:** do not promote a local synthetic harness result into a general process optimization or claim measurable efficiency without a baseline.
- **Expected benefit / measurement:** no general benefit claimed; no CPU, memory, latency, throughput, I/O, or context-efficiency measurements collected.
- **Risks:** treating an abstract ordinal-marker oracle as physical-media verification would overstate coverage; candidate branch remains isolated.
- **Validation/adoption:** no process adaptation proposed, implemented, verified, or adopted.
