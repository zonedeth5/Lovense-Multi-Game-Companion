# Module Primary Governance Template

**Template version:** 1.0  
**Template authority:** Derived from STATE_CONSTITUTION.md and docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md  
**Mutable region:** Only the append-only `## Execution Checklist — Mutable Region` section may be changed by an autonomous loop.

> Create one copy per module or large programming objective. Replace template tokens only during first-time initialization. After initialization, all prose, rules, pointers, scope, and acceptance definitions are frozen. The loop may update checklist item status and append checklist records only. Any other change requires a successor version and explicit user approval.

## 1. Identity and authority

- Module/objective ID: `MOD-OW2`
- Display name: `Overwatch 2 Game Event Module`
- Parent product: `Local Multi-Game Lovense Companion`
- Source foundation version/commit: `STATE_CONSTITUTION.md v1.2; community-development; constitution blob ec238fada77fd2de36879c38f759d1ba3491a316; template v1.0 blob b6ae48967213704af754d0915bbcc7a72e97c353; foundational instructions v1.0 blob 9b8a610727a7d06e26c5d9fc8f5c141b6f76c706`
- Module-specific agent instructions: `AGENT_INSTRUCTIONS.md`
- Work checklist: `WORK_CHECKLIST.md`
- Task queue: `../../docs/governance/OUTSTANDING_TASKS.md`
- Process improvement ledger: `../../docs/governance/PROCESS_IMPROVEMENT_LEDGER.md`
- Current state footer: `../../YAML_PERSISTENCE_STATE_FOOTER.yaml`

The project constitution, this module governance document, and the module's declared interface/safety contracts are protected. The process-improvement loop has no authority to change product goals, feature requirements, safety invariants, module permissions, or design tradeoffs.

## 2. Scope and completion boundary

**Goal:** Provide an isolated Overwatch 2 profile that can transform supported, policy-reviewed Overwatch event observations into versioned normalized events and, only through the shared Lovense bridge contract, user-authorized companion intents.

**Scope:** Overwatch 2 only. Overwolf Game Events Provider (GEP) is an investigated candidate source, not a guaranteed or exclusive source. The currently inspected Overwolf page is titled "Overwatch"; exact Overwatch 2 identity, game ID, production/development availability, feature uptime, and publisher permission for this product's precise use remain unverified. Keep these as explicit gates.

**Inputs:** Officially documented/provider-approved event and info payloads; user-directed events; authorized offline recordings; synthetic fixtures. No process memory, code injection, game-file modification, traffic interception, anti-cheat interaction, private endpoints, or unsupported bypasses.

**Outputs:** Raw observation records kept separate from normalized event envelopes; source status/health; diagnostics with data minimization; typed intents submitted only to the shared bridge boundary. The module owns no device transport and cannot independently actuate devices.

**Feature candidates:** match/game state; game mode/type/queue; map and match identifiers/outcomes; kill, assist, death, roster. These are candidates for offline schema work, not enabled gameplay features. Avoid deriving enemy location, health, ability state, ultimate readiness, or other competitive intelligence.

**Dependencies:** Shared core bridge adapter and command authorization contracts; source-specific policy assessment; exact source availability and current status; user-controlled activation.

**Acceptance:** Complete source/policy dossier; versioned raw/normalized schemas; deterministic offline fixtures; lifecycle/reconnect/error/ordering/deduplication contract tests; no direct device transport; no unsafe data enrichment; exact repository readback. Live use and device behavior remain deferred to a separate joint user-approved verification gate.

## 3. Atomic read map

Every turn reads only the required atomic instruction set, not every source document in full:

| Read tier | Pointer | When required |
|---|---|---|
| R0 — compact compliance | `docs/governance/ATOMIC_READ_MAP.md#turn-open` | Every turn; first |
| R1 — immutable invariants | `STATE_CONSTITUTION.md#2-4`, `#12`, `#14` | Every turn; fetch current version, inspect named sections |
| R2 — this module's binding rules | This file: Sections 1–8; module `AGENT_INSTRUCTIONS.md` | Every turn; read once, then section-level retrieval on subsequent turns |
| R3 — current work state | Module `WORK_CHECKLIST.md`, `TASK_HANDOFF.md`, relevant queue item | Every turn |
| R4 — process learning | `PROCESS_IMPROVEMENT_LEDGER.md` index and only entries matching the current task/category | Every turn; do not reread unrelated entries |
| R5 — technical references | Exact API, architecture, source, and test docs referenced by the current checklist item | Only when needed for that item |
| R6 — complete source refresh | All applicable foundations and source docs | First-time run, foundation version change, suspected contradiction, or explicit audit |

Atomic pointers must resolve to a stable file plus heading/anchor. If an anchor is missing, report it and use the smallest containing section; do not silently guess. Cache no content across a foundation version change.

## 4. Agent skill routing

The module-specific `AGENT_INSTRUCTIONS.md` selects the task-specific skill sequence. Use installed skills through `skills__read` when their trigger applies; do not copy entire skill bodies into every automation prompt.

Core skill pointers:
- `skills://plugins/superpowers/using-superpowers/skill.md` — skill discovery and invocation discipline.
- `skills://plugins/superpowers/brainstorming/skill.md` — scope/approach clarification before novel feature design.
- `skills://plugins/superpowers/writing-plans/skill.md` — multi-step implementation plans after design approval.
- `skills://plugins/superpowers/test-driven-development/skill.md` — implementation with tests.
- `skills://plugins/superpowers/systematic-debugging/skill.md` — unexpected failures.
- `skills://plugins/superpowers/verification-before-completion/skill.md` — before claiming completion.
- `skills://plugins/superpowers/writing-skills/skill.md` — creating or changing reusable skills.

Load only the applicable skill and supporting reference files. Record skill URI/version or retrieval date and the task that triggered it in the module handoff. If a required skill is unavailable, record the blocker and use only an explicitly approved fallback.

## 5. First-time initialization — mandatory checklist

The first run for each new module/objective must complete or explicitly defer every item below before ordinary implementation tasks are claimed:

1. Read and record source constitution, primary governance, module template, relevant safety and bridge contracts, and process-ledger index.
2. Assign stable module/objective ID and create the module workspace from `MODULE_WORKSPACE_TEMPLATE.md`.
3. Copy this primary governance template and replace identity tokens; record source revision and hashes.
4. Create module-specific `AGENT_INSTRUCTIONS.md` with scope, feature taxonomy, source hierarchy, implementation approach, applicable skill routing, acceptance criteria, and exact read pointers.
5. Create `MODULE_BRIEF.md`, `WORK_CHECKLIST.md`, `TASK_HANDOFF.md`, `SOURCE_REGISTER.md`, architecture overview/contracts, safety/policy assessment, and test plan.
6. Enumerate all known features and decompose the objective into three or more tiers as needed; create stable unchecked child items for unfinished work.
7. Record data/event source options, technical feasibility, licensing, privacy, and per-platform policy disposition separately.
8. Define local/offline mocks, deterministic fixtures, acceptance tests, baseline metrics, and raw-result locations.
9. Map reusable process-ledger entries to this module; record adopted, rejected, deferred, and not-applicable entries with reasons.
10. Add all module tasks and dependencies to the shared outstanding queue.
11. Verify exact file paths, template token replacement, internal pointers, checklist coverage, and repository readback.
12. Append first-run initialization evidence and exactly one next bounded action to the handoff and state footer.

## 6. YAML state-persistence footer contract

Every user-visible project turn and scheduled run ends with one complete YAML footer conforming to the current root `YAML_PERSISTENCE_STATE_FOOTER.yaml` schema. The footer is the machine-readable state pointer, not a narrative summary.

### Required formatting
- Emit one fenced YAML block at the end of the report; valid YAML 1.2.
- Use two-space indentation, lowercase snake_case keys, quoted strings for identifiers/status text, and native numbers/booleans/null where appropriate.
- Exactly one top-level key: `yaml_persistence_state_footer`.
- Preserve every required schema field. Optional fields may be added only through a successor schema version.
- Use `UNKNOWN` for unknown counters/identities, `NOT_RUN` for unexecuted work, and `NOT_COMPUTED` for uncomputed hashes/metrics. Never invent values.
- Current step describes the action actually completed. `next_turn` contains exactly one next bounded action.
- Record evidence class and evidence status separately. Simulation never means empirical verification.
- Keep artifact paths and commit/readback identities exact. Never state local PC writes unless confirmed by an actual local-computer action.
- The footer is updated additively in the root state file after each completed repository run; never silently drop existing fields. A schema migration requires an explicit successor version and mapping.

### Required semantic fields
At minimum: protocol/schema version; project/module identity; run/cycle/turn/step; status; branch and exact commit when known; immutable foundation versions; current task ID; checklist delta; process/planning/housekeeping allocation; assumptions; evidence and claim classes; artifact paths/readback; blockers; safety/live-test status; and one next action.

### Compact reference shape
```yaml
yaml_persistence_state_footer:
  protocol: "<project>/<loop>"
  schema_version: "1.0"
  project: "<project-id>"
  module: "<module-id>"
  run: 1
  cycle: 1
  turn: "UNKNOWN"
  current_step: "<completed bounded action>"
  status: "<controlled status>"
  branch: "<branch>"
  commit: "<exact SHA or UNKNOWN>"
  foundations:
    constitution: "<path@version>"
    module_governance: "<path@version>"
    module_instructions: "<path@version>"
    protected: true
  task:
    id: "<stable task ID>"
    checklist_completed: []
    checklist_remaining: []
    process_improvement_delta: []
  allocation:
    product_execution_percent: 87.5
    planning_percent: 2.0
    process_improvement_percent: 9.5
    housekeeping_percent: 0.5
    measurement: "PLANNED_ALLOCATION_NOT_RUNTIME_TELEMETRY"
  assumptions: []
  evidence:
    status: "NOT_RUN"
    class: "DEFINITION"
    tests: "NOT_RUN"
    live_verification: "DEFERRED_TO_JOINT_VERIFICATION"
  artifacts:
    changed_paths: []
    readback: "NOT_RUN"
  blockers: []
  next_turn:
    step: "<one next bounded action>"
    scope: "<precise boundary>"
```

The example is a schema illustration, not reusable project telemetry. Copy the current root footer values for actual state.

## 7. Change control and only mutable region

Autonomous loops may edit only checkbox state and append dated execution rows inside the section titled `Execution Checklist — Mutable Region`. They may not change this document's prose, scope, acceptance criteria, pointers, YAML contract, or skill routing. Corrections are proposed in a separate change request. User approval creates a successor version; preserve the old file and add a migration map.

## Execution Checklist — Mutable Region

This is the sole autonomous edit surface. Preserve all prior rows and append new rows. Do not rewrite completed history.

- [x] G01 — First-time initialization completed; synthetic fixture creation/execution remains a queued implementation task.
- [x] G02 — Module workspace cloned and source manifest recorded.
- [x] G03 — Module-specific agent instructions created and read back.
- [x] G04 — Required module documents created and pointers validated.
- [x] G05 — Three-tier feature/work checklist populated.
- [x] G06 — Sources, risks, and policy dispositions registered.
- [ ] G07 — Test fixtures, baselines, and acceptance plan defined.
- [x] G08 — Applicable process improvements mapped.
- [x] G09 — Queue dependencies and task IDs registered.
- [x] G10 — YAML footer schema and current state validated.
- [x] G11 — First-run readback and handoff completed.

### Append-only execution records

| Date | Run/turn | Checklist ID | Result/evidence | Artifact/readback | Next |
|---|---|---|---|---|---|
| 2026-12-10 | Run 1 / Cycle 42 / Turn 1 | G02-G06,G08-G11,G01 | Bootstrap complete; G07 fixture artifacts/execution explicitly deferred to TASK-OW2-TEST-001; root footer updated and all module paths fetched back | modules/overwatch-2/; community-development | TASK-OW2-SRC-001 |


## Claim ownership and per-turn architecture audit — 2026-12-11

This module is a product-module builder. It ingests complete full-text external papers relevant to Overwatch 2, records source claims and separately derived adaptations, and submits only gate-qualified claims to the shared promoted-claims ledger. It does not own the research branch's synthetic/math/simulation claim ledger; that responsibility belongs to Governance Queue Steward. ArXiv hosting does not establish peer review or publication. Full provenance, version, methods, assumptions, limitations, counterevidence, falsifiers, and project-specific acceptance evidence are required. Every turn also records a lightweight end-to-end architecture-overhead audit in the shared audit ledger, distinguishing measured values from static inference.
