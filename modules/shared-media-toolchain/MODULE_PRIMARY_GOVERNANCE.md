# Shared Media Toolchain — Module Primary Governance

**Template version:** 1.0  
**Module/objective ID:** SHARED-MEDIA-TOOLCHAIN  
**Display name:** Shared Media Toolchain Dependency Manager  
**Parent product:** Lovense Multi-Game Companion research/tooling workspace  
**Source foundation:** STATE_CONSTITUTION.md v1.3 and docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md v1.1 at base commit 9d893736dc15b193301957382b76405426d65304  
**Module-specific agent instructions:** AGENT_INSTRUCTIONS.md  
**Work checklist:** WORK_CHECKLIST.md  
**Task queue:** ../../docs/governance/OUTSTANDING_TASKS.md  
**Current source of truth:** TASK_HANDOFF.md

## 1. Identity and authority

This module inherits project privacy, additive change, least-privilege, offline-first, and evidence rules. It does not modify the Lovense bridge, device safety boundary, game modules, or media-source rights policy.

## 2. Scope and completion boundary

Scope is local toolchain discovery, package installation, version reporting, encoder inventory, and reproducible dependency checks. No media acquisition or content processing is included. Package presence is not workload validation.

## 3. Atomic read map

- R0: docs/governance/ATOMIC_READ_MAP.md#turn-open — every turn.
- R1: STATE_CONSTITUTION.md#2-4, #8-10, #12-14 — every turn.
- R2: this file and AGENT_INSTRUCTIONS.md — every turn.
- R3: WORK_CHECKLIST.md, TASK_HANDOFF.md, and the module task row — every turn.
- R4: PROCESS_IMPROVEMENT_LEDGER.md index and relevant tooling entries.
- R5: exact package, Python, FFmpeg, and PowerShell references in sources/SOURCE_REGISTER.md.

## 4. Agent skill routing

Use brainstorming for novel behavior, TDD for code changes, systematic debugging for failures, and verification-before-completion before completion claims when available. Record unavailable skills rather than claiming invocation.

## 5. Initialization and acceptance

Initialization requires the module brief, protected foundation, agent instructions, checklist, handoff, source register, architecture overview, safety/policy assessments, test plan, and process mapping. First implementation acceptance requires syntax/import checks, check-only behavior, profile gating, exclusive report behavior, and post-install discovery tests. No live/product integration test is in scope.

## 6. Evidence and state

Use DEFINITION, DERIVATION, OBSERVATION, SIMULATION, EMPIRICAL, and EXTERNAL labels. Mark local execution NOT_RUN until user-run results are supplied. Record exact branch/commit and fetchback identities. Unknown counters remain UNKNOWN.

## 7. Change control

Only the Execution Checklist mutable region below may be updated autonomously. All other governance text is protected; propose a successor version for any change.

## Execution Checklist — Mutable Region

- [x] G01 — Module initialization and required documents complete.
- [x] G02 — Dependency profiles and package-source policy reviewed.
- [ ] G03 — PowerShell 5.1 parser/import tests pass.
- [ ] G04 — Check-only, WhatIf, and exclusive report behavior verified.
- [ ] G05 — FFmpeg installation and post-install discovery verified.
- [ ] G06 — Optional Python profiles verified on selected runtimes.
- [ ] G07 — Video-ingestion consumer integration verified.

### Append-only execution records

| Date | Run/turn | Checklist ID | Result/evidence | Artifact/readback | Next |
|---|---|---|---|---|---|
| 2026-12-18 | Initial bootstrap | G01-G02 | Static design review; runtime tests NOT_RUN | feature/shared-media-toolchain | Run parser/import harness |

| 2026-12-18 | Initial bootstrap | G01-G02 | Required module files created and fetchback returned non-empty content; runtime tests NOT_RUN | feature/shared-media-toolchain | Run Windows PowerShell 5.1 parser/import harness |
