# Core Command Safety — Primary Governance

**Template version:** 1.0  
**Objective ID:** CORE-CMD-SAFETY  
**Parent product:** Local Multi-Game Lovense Companion  
**Source foundation:** STATE_CONSTITUTION.md v1.1; docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md v1.0  
**Template source:** docs/governance/MODULE_PRIMARY_GOVERNANCE_TEMPLATE.md v1.0  
**Workspace source:** docs/governance/MODULE_WORKSPACE_TEMPLATE.md  
**Custom instructions:** AGENT_INSTRUCTIONS.md  
**Work checklist:** WORK_CHECKLIST.md  
**Queue:** docs/governance/OUTSTANDING_TASKS.md  
**Handoff:** TASK_HANDOFF.md

This objective defines the shared command-intent and policy boundary that all modules must use before any command reaches the Lovense LAN adapter. It is a documentation and offline-development workspace; it does not authorize device control or live integration.

## 1. Identity and authority

Objective: CORE-CMD-SAFETY — Core Command Safety and Explicit-Target Stop Contract.  
Parent product: Local Multi-Game Lovense Companion.  
Branch: community-development.  
Protected sources: STATE_CONSTITUTION.md v1.1; docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md v1.0; docs/SAFETY.md; docs/ARCHITECTURE.md; docs/LOVENSE_INTEGRATION.md.  
Task-specific agent instructions: AGENT_INSTRUCTIONS.md.  
Implementation checklist: WORK_CHECKLIST.md.  
Task queue: docs/governance/OUTSTANDING_TASKS.md.  
Process ledger: docs/governance/PROCESS_IMPROVEMENT_LEDGER.md.  
State pointer: YAML_PERSISTENCE_STATE_FOOTER.yaml.

Project foundations and this objective baseline are protected. Agents may edit only checkbox state and append dated records in the Execution Checklist — Mutable Region below. Any other change requires user approval and a successor version with migration notes.

## 2. Scope and completion boundary

In scope:
- Typed command intents independent of transport and UI.
- Explicit, current, validated single-toy target identity.
- Policy validation for user authorization, command kind, parameters, freshness, cooldown, deduplication, bounded queue, and Stop priority.
- Fail-closed state and result semantics, including uncertain delivery.
- Mapping of approved intent to the one Lovense LAN adapter.
- Deterministic offline tests and retained raw results.

Out of scope:
- Any alternate device transport, cloud routing, broad LAN scan, BLE-direct control, or module-owned device transport.
- Autonomous device actuation, live-game/account testing, game-process access, anti-cheat interaction, or original installed game-file modification.
- Claiming API acknowledgement proves physical behavior.
- Claiming Stop interrupts all in-flight operations without joint empirical evidence.

Acceptance boundary: DONE_LOCALLY requires all feasible local implementation checklist items complete or explicitly deferred with reasons. SYNTHETICALLY_CHECKED requires actual offline test execution and retained raw results. Physical-device and live integration acceptance remain separate and require the constitution's joint user-approved verification process.

## 3. Atomic read map

Every turn:
1. Fetch current STATE_CONSTITUTION.md; inspect Sections 2–4, 12–14 and any implicated section.
2. Read docs/governance/ATOMIC_READ_MAP.md#turn-open.
3. Read this document Sections 1–8, AGENT_INSTRUCTIONS.md quick contract/task section, current queue task, relevant checklist item, TASK_HANDOFF.md, and matching process-ledger entries.
4. Read exact architecture, safety, integration, and source records needed by the selected checklist item.
5. If any required pointer is unresolved or a foundation changed, stop affected work and escalate.

Technical pointers:
- docs/ARCHITECTURE.md
- docs/SAFETY.md
- docs/LOVENSE_INTEGRATION.md
- docs/CORE-001-STOP-CONTRACT-REVIEW.md
- sources/SOURCE_REGISTER.md
- architecture/OVERVIEW.md
- architecture/contracts/COMMAND_INTENT_CONTRACT.md
- tests/TEST_PLAN.md

## 4. Agent skill routing

Use installed skills only when the trigger applies. Skill pointers are not evidence of invocation.
- Novel domain/contract design: superpowers brainstorming skill, if installed and available.
- Multi-step implementation plan: superpowers writing-plans skill, after design approval.
- Code implementation: superpowers test-driven-development skill.
- Unexpected failure: superpowers systematic-debugging skill.
- Completion claim: superpowers verification-before-completion skill.
- If unavailable, record NOT_AVAILABLE; do not claim use.

The current bootstrap slice is documentation/governance initialization and does not require a coding skill.

## 5. Binding safety and technical rules

- One bridge boundary only: Lovense Remote phone LAN interface through the shared adapter.
- Modules never own device transport or bypass policy/consent.
- Explicit user action and explicit validated target required for every actuation and Stop request.
- Reject missing, blank, unknown, stale, wildcard, or implicit all-toy targets.
- General Stop uses the documented Function Stop semantics; PatternV2 Stop is a distinct operation.
- Stop protocol sentinel timeSec=0 is permitted only for Stop, never activation.
- Activation defaults intensity 3, maximum 5, finite 2–3 seconds, cooldown >=2 seconds, duplicate suppression, queue <=32.
- Emergency Stop has highest priority but does not bypass consent or target validation.
- On uncertain delivery, fail closed and block new ordinary actuation pending user intervention.
- Normal TLS chain and hostname validation; no trust-all and no HTTP fallback.
- No autonomous live game/account operation or physical device actuation.
- API acknowledgement is not physical-device evidence.

## 6. Evidence and verification

Use evidence statuses VERIFIED, USER_REPORTED, INFERRED, NOT_RUN, BLOCKED and claim classes DEFINITION, DERIVATION, OBSERVATION, SIMULATION, EMPIRICAL, EXTERNAL. Preserve source, revision, scope, assumptions, uncertainty, counterevidence, alternatives, falsifiers, and raw outputs. Offline mocks are not live evidence. The joint verification process is the only route to physical/live confirmation.

## 7. Change control

This baseline is immutable after initialization except for the checklist region below. Do not change its prose, pointers, rules, scope, or acceptance criteria autonomously. Propose corrections separately. A user-approved correction creates a successor version; preserve this version and include a migration map.

## 8. YAML state pointer

The canonical footer schema and formatting contract are defined in docs/governance/MODULE_PRIMARY_GOVERNANCE_TEMPLATE.md#6-yaml-state-persistence-footer-contract and the root YAML_PERSISTENCE_STATE_FOOTER.yaml. Every project turn must emit the complete root footer schema with exact state, UNKNOWN/NOT_RUN where appropriate, and exactly one next bounded action.

## Execution Checklist — Mutable Region

Only this section is autonomously mutable. Preserve all prior rows; update checkbox status and append dated execution rows only.

- [x] G01 — First-time objective workspace initialized.
- [x] G02 — Primary governance copy created from template; source revision recorded.
- [x] G03 — Custom AGENT_INSTRUCTIONS.md created and read back.
- [x] G04 — Brief, foundation, README, compatibility, changelog, handoff, source register, architecture, safety, test, and process documents created.
- [x] G05 — Three-tier command-safety implementation checklist populated with stable IDs.
- [x] G06 — Official Stop semantics and source provenance registered.
- [x] G07 — Explicit target, consent, queue, timeout, uncertain-state, and TLS constraints mapped.
- [x] G08 — Offline test plan and raw-result structure defined; no test claimed unless run.
- [x] G09 — Process improvement candidates mapped without promoting unverified claims.
- [x] G10 — Queue dependencies, footer pointers, and all paths read back.
- [x] G11 — First-run handoff completed; exactly one next task selected.

### Append-only execution records

| Date | Run/cycle | Checklist ID | Result/evidence | Artifact/readback | Next |
|---|---|---|---|---|---|
| 2026-12-10 | Run 1 / Cycle 37 | G01–G11 | DONE_LOCALLY; complete bootstrap bundle fetched back; queue/footer and handoff validated | 17 workspace paths read back; queue and root footer read back | TASK-CORE-001-A |

| 2026-12-10 | Run 1 / Cycle 38 | CORE-CON-001–006 | DONE_LOCALLY; typed command-intent and explicit-target Stop contract defined; implementation/tests NOT_RUN | architecture/contracts/COMMAND_INTENT_CONTRACT.md v1.0 fetched back | TASK-CORE-001-B |

| 2026-12-10 | Run 1 / Cycle 39 | CORE-POL-001; CORE-TST-001; CORE-TST-006 | DONE_LOCALLY / SYNTHETICALLY_CHECKED; 44 assertions across 10 deterministic target-validation scenarios; Java 21; no device/live testing | StopTargetValidator, test harness, runner, and raw result files committed; fetch-back pending | TASK-CORE-001-C |

| 2026-12-10 | Run 1 / Cycle 39 | CORE-POL-001; CORE-TST-001; CORE-TST-006 | Final fetch-back VERIFIED for all 13 changed paths; source/test/runner hashes match executed files | Validator d7d481516269eafebd4b716d9882233f8c6b3e94; test 8c7c4720a53abdacc20612dad6ed92388a86937c; runner c230d6158045617074a5865a730d1c3324e368f2 | TASK-CORE-001-C |

| 2026-12-10 | Run 1 / Cycle 40 | CORE-POL-006; CORE-TST-002; CORE-TST-006 | DONE_LOCALLY / SYNTHETICALLY_CHECKED; 1,088 grant assertions across 16 scenarios; isolated Java 21 harness; no device/live testing; exact checkout build not run | AuthorizationGrantValidator, shared ReplayRegistry, research note, source register, and raw result records committed; final fetch-back pending | TASK-CORE-001-D |

| 2026-12-10 | Run 1 / Cycle 40 | Research ingestion / provenance | Added claim-ledger record SCI-2026-12-10-005 for Macaroons NDSS '14 and RFC 9449; PI-2026-12-10-006 captures user-directed batched Merkle checkpoint proposal; no Merkle implementation or empirical claim promotion | Research note, source register, claim ledger, and process ledger updates; final fetch-back pending | TASK-CORE-001-D |

| 2026-12-10 | Run 1 / Cycle 40 | Final repository readback | Fetch-back VERIFIED for all 17 changed paths; code, tests, research claim ledger, process candidate, queue, and footer content checks passed; exact checkout build NOT_RUN | Validator 699fb249ec88a418703e90a287973276590f8d31; grant test b0fa075ed1252be39e50c60a4364a2801d648f07; claim ledger 4dec564cc306fe1b09ee819f39a791b90ac8b51c | TASK-CORE-001-D |


| 2026-12-10 | Run 1 / Cycle 46 | CORE-CON-007 / TASK-CORE-001-D | User selected broader scheduler; scheduler state machine and integration design defined; implementation/tests NOT_RUN | architecture/COMMAND_SCHEDULER_DESIGN.md v1.0; queue/checklist/handoff/test plan/overview/footer updated; fetch-back pending | Implement deterministic offline scheduler and mock-adapter tests |

| 2026-12-10 | Run 1 / Cycle 47 | CORE-POL-010 / CORE-TST-009 | DONE_LOCALLY / SYNTHETICALLY_CHECKED; bounded typed admission queue; 5 focused Java 21 scenarios pass; dispatch and adapter integration NOT_RUN | CommandAdmissionQueue.java and CommandAdmissionQueueTest.java; RED/GREEN/mutation result records added; fetch-back pending | Dispatch-time revalidation and serialized mock adapter boundary |\n\n### Cycle 47 execution record (append-only)\n\n| Date | Run/cycle | Checklist ID | Result/evidence | Artifact/readback | Next |\n|---|---|---|---|---|---|\n| 2026-12-10 | Run 1 / Cycle 47 | CORE-POL-010 / CORE-TST-009 | DONE_LOCALLY / SYNTHETICALLY_CHECKED; 5 focused Java 21 scenarios; parent scheduler remains incomplete | New queue, test and result files fetched back; full footer updated | Dispatch-time revalidation and serialized mock adapter boundary |


### Cycle 47 evidence qualification (append-only)

The focused queue test result is a local reconstruction check only. Local source/test Git-blob hashes did not match the committed file blob IDs. Therefore CORE-TST-009 is unchecked pending exact-byte branch execution; no claim is made that the committed test file passed.

| 2026-12-10 | Run 1 / Cycle 48 | CORE-TST-009 | SYNTHETICALLY_CHECKED; exact committed source/test Git blob IDs matched; 5 focused scenarios passed | `command-admission-queue-cycle48-exact-byte-green.txt`; source `51b6a5036d9d73c34b19565954250f197821b62d`; test `4ead0d04d4832e69ba72008e15f50f97d35a2669` | Full branch runner CORE-TST-010, then dispatch-time scheduler integration |


| 2026-12-10 | Run 1 / Cycle 49 | CORE-TST-010 | BLOCKED / NOT_RUN; exact remaining files retrievable via connector but not staged into local execution filesystem; runner audit found queue test main omitted | Cycle 49 audit appended to TASK_HANDOFF.md and tests/TEST_PLAN.md | Byte-preserving stage, blob-check, run full runner and queue harness |
### Cycle 50 — exact-commit CI verification

- Added `.github/workflows/core-command-safety.yml` (commit `8837a3f24859ce453ee5be793dbcbc24cef3f407`) to execute the existing repository runner unchanged and separately invoke `CommandAdmissionQueueTest` on Java 21.
- GitHub Actions run `48696121830`, workflow `Core Command Safety`, run number 1, completed with conclusion `success` against exact triggering commit `8837a3f24859ce453ee5be793dbcbc24cef3f407`.
- Environment: Ubuntu 26.04 runner; Temurin Java `21.0.13+2`.
- Existing `scripts/test-core-command-safety.sh`: PASS; `StopTargetValidatorTest`: 44 assertions across 10 scenarios; `AuthorizationGrantValidatorTest`: 1,088 assertions across 16 scenarios.
- Separate queue harness: PASS; 5 scheduler admission queue scenarios.
- Workflow log confirms checkout at exact triggering commit, successful compile with `javac -Xlint:all -Werror`, and successful completion of both test steps. No live game, account, bridge, or device behavior was exercised.
- Follow-up hardening: commit `8130e4b282c0ecca04c3f0e40979ef9c773e3cbc` adds explicit `git hash-object` checks for all three production classes, all three test classes, and the runner script against the known GitHub blob IDs. This follow-up commit's CI run is pending verification; do not attribute the blob-check step to run `48696121830`.
- The existing runner still omits `CommandAdmissionQueueTest`; the workflow compensates by running it as a separate explicit step. Changing the canonical script is deferred until a separate scoped test-runner change is reviewed.

| 2026-12-11 | Run 1 / Cycle 50 | CORE-TST-010 | PASS on exact triggering commit; 44 target assertions / 10 scenarios; 1,088 authorization assertions / 16 scenarios; 5 queue scenarios | GitHub Actions run 48696121830; workflow commit 8837a3f24859ce453ee5be793dbcbc24cef3f407 | Verify follow-up explicit blob-hash CI run; then begin dispatch-time integration |

| 2026-12-10 | Run 1 / Cycle 50 | CORE-TST-010 | SYNTHETICALLY_CHECKED / PASS; full runner plus separate queue harness; 44 target assertions, 1,088 grant assertions, 5 queue scenarios; seven exact Git blob identities checked in follow-up run | GitHub Actions runs 48696121830 and 48696192165; commits 8837a3f24859ce453ee5be793dbcbc24cef3f407 and 8130e4b282c0ecca04c3f0e40979ef9c773e3cbc | Implement dispatch-time validator wiring and serialized mock adapter boundary |
| 2026-12-11 | Run 1 / Cycle 62 | CORE-ADP-005 | DONE_LOCALLY / SYNTHETICALLY_CHECKED; typed adapter interface and 3-state outcome contract; 5 deterministic scenarios pass; exact-revision CI SUCCESS | CommandAdapter.java blob 86a0a567f60002a191c2f4d4ac40541860d04987; test blob 9a82e8d8461ecb4692ae2c696947361baa6f86dc; CI 48809713503 | CORE-POL-007 |
| 2026-12-11 | Run 1 / Global Cycle 67 | CORE-POL-007 / CORE-TST-012 | DONE_LOCALLY / SYNTHETICALLY_CHECKED; exact-target + single-use grant admission; 62 assertions / 7 scenarios; full Java CI SUCCESS | `ValidatedAdmissionPolicy.java`, `CommandAdmissionService.java`, queue blob `ba1084695702bfd1f3d6f30bac49a47d6afc96c8`, CI run `48822727277` | CORE-POL-008 |
| 2026-12-11 | Run 1 / Global Cycle 68 | CORE-POL-008.a | DONE_LOCALLY / SYNTHETICALLY_CHECKED; service-enforced dispatch revalidation; 42 assertions / 8 scenarios; exact-commit CI SUCCESS | `CommandDispatchGate.java` blob `f8000ec9c9d7b8af5c721ae4660215767bc75579`; `CommandAdmissionService.java` blob `b46b7f4159d9b53e3209833774e037f58b26709a`; CI run `48832204106` | CORE-POL-009.a |
| 2026-12-11 | Run 1 / Global Cycle 68 | CORE-POL-008.a race hardening | DONE_LOCALLY / SYNTHETICALLY_CHECKED; expiry/session race regressions; 50 assertions / 8 dispatch scenarios; exact-commit CI SUCCESS | StopTargetValidator blob `8fab706237c58d6c454a245ed2c456856a1ea5c6`; CommandDispatchGate blob `65752b2e68eb3d5b6bd1cec27899baac84736506`; CI run `48833476239` | CORE-POL-009.a |
| 2026-12-11 | Run 1 / Global Cycle 71 / Core Turn 2 | CORE-POL-009.a | DONE_LOCALLY / SYNTHETICALLY_CHECKED; monotonic shared uncertainty latch; 28 assertions / 5 scenarios; exact-commit Java 21 CI SUCCESS | `SessionUncertaintyLatch.java` blob `ed629c07ec87effc8b2f6b136a75679775164bc1`; CI run `48873252933` | CORE-POL-009.b |
| 2026-12-11 | Run 1 / Global Cycle 72 / Core Turn 1 | CORE-POL-009.b | DONE_LOCALLY / SYNTHETICALLY_CHECKED; 48 assertions / 12 recovery scenarios; exact-commit Java 21 CI SUCCESS | SessionRecoveryCoordinator blob 066407aa574c4d2a238e95001f15348ebec47a57; latch 18d6b00274cc461d6d3b4877269ae3bbb4770c53; CI run 48882775860 | CORE-POL-009.c |
