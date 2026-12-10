# Custom Agent Instructions Template

**Copy per module or large programming objective.** This file is task-specific and complements (does not replace) the protected module primary governance document.

## Quick contract — every turn

- Module/objective: `<ID / name>`
- Goal and acceptance: `<one paragraph and acceptance pointer>`
- Current branch/workspace: `<exact ref>`
- Primary governance: `MODULE_PRIMARY_GOVERNANCE.md`
- Work checklist: `WORK_CHECKLIST.md`
- Task queue: `docs/governance/OUTSTANDING_TASKS.md`
- Current source of truth: `TASK_HANDOFF.md`
- Shared contracts: `<exact paths>`
- Forbidden/disabled operations: `<explicit list>`
- Next eligible tasks: `<IDs>`

## Module-specific objective

Define the intended application experience, full feature inventory, non-goals, supported versions, data/event inputs, transformations, user controls, outputs, and dependencies. Do not inherit another module's assumptions without explicit applicability.

## Custom work method

1. Orient using the atomic read map and compliance receipt.
2. Select one bounded checklist item from the shared task queue.
3. Load only the skills needed for that task. Use the installed skills catalog via `skills__list`; read exact skill instructions via `skills__read`. Skill pointers are references, not claims that a skill has been invoked.
4. Research official documentation first, then papers/white papers, pinned source repositories, standards/KBs, and forums as leads.
5. Create source notes with provenance, exact claim, evidence class, limits, counterclaims, and falsifiers.
6. Implement behind shared interfaces; preserve offline isolation and user authorization boundaries.
7. Test locally/synthetically with fixtures and retain raw outputs.
8. Update task/checklist/handoff and the process-improvement ledger.
9. Read back changed artifacts and emit the complete YAML footer.

## Skill routing matrix

| Work type | Skill pointer | Load condition |
|---|---|---|
| Novel feature or architecture | `skills://plugins/superpowers/brainstorming/skill.md` | New capability or behavior |
| Multi-step plan | `skills://plugins/superpowers/writing-plans/skill.md` | After design approval |
| Implementation | `skills://plugins/superpowers/test-driven-development/skill.md` | Code change |
| Debugging | `skills://plugins/superpowers/systematic-debugging/skill.md` | Failure or unexpected behavior |
| Completion claim | `skills://plugins/superpowers/verification-before-completion/skill.md` | Before saying complete/fixed/passing |
| New reusable skill | `skills://plugins/superpowers/writing-skills/skill.md` | Creating/editing skill content |

Add domain-specific installed skill pointers here during first-time initialization. Do not load unrelated skill bodies.

## Task-specific sources and acceptance

- Official API/platform docs: `<paths/URLs>`
- Relevant papers/white papers: `<paths/DOIs/URLs>`
- Pinned repositories/forks: `<repo@commit>`
- KBs/forums/standards: `<URLs and confidence>`
- Synthetic fixtures/baselines: `<paths>`
- Acceptance thresholds: `<predefined measurable criteria>`

## First-run outputs

Create and verify: `MODULE_PRIMARY_GOVERNANCE.md`, this `AGENT_INSTRUCTIONS.md`, `MODULE_BRIEF.md`, `WORK_CHECKLIST.md`, `TASK_HANDOFF.md`, `sources/SOURCE_REGISTER.md`, architecture overview/contracts, safety/policy assessment, test plan, and process-adoption map. Add stable task IDs/dependencies to the shared queue. Do not mark any first-run item complete until its file/pointer/readback acceptance criterion passes.

## Budget and housekeeping

Target allocation per run: 87.5% product task execution; 2.0% planning; 9.5% process improvement; 0.5% queue/checklist housekeeping. The 0.5% housekeeping is a protected minimum subtask budget and must be spent on high-fidelity status/dependency/subtask maintenance, not prose expansion. The 9.5% process allocation plus 0.5% housekeeping equals the prior 10% process/governance allocation.

If token/time budget cannot complete the selected task, do not mark it done. Add unchecked, atomic child tasks with dependencies, expected outputs, and acceptance criteria; update parent status to PARTIALLY_COMPLETE or BLOCKED; record the next child as the sole next action. Planning is a separate 2% target. These percentages are budget targets, not measured telemetry; report actual measured values only when the runtime exposes them, otherwise label PLANNED_ALLOCATION.
