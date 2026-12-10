# Atomic Read Map

Use this index to minimize repeated context ingestion while retaining complete governing semantics. Every pointer is a stable file + heading. Do not infer missing sections.

## Turn-open — mandatory compact compliance check

Read this section at the beginning of every turn:

1. Fetch current `STATE_CONSTITUTION.md` and confirm branch/version.
2. Read only invariant sections `#2`, `#3`, `#4`, `#12`, and `#14` plus any section explicitly implicated by the task.
3. Read the current module's `MODULE_PRIMARY_GOVERNANCE.md` Sections 1–8, but on repeat turns use its atomic pointers to retrieve only the relevant headings after verifying version unchanged.
4. Read the current module's `AGENT_INSTRUCTIONS.md` quick contract and task-specific section.
5. Read the selected queue item, module checklist slice, latest handoff, and process-ledger index plus matching entries.
6. Emit this internal compliance receipt at turn opening (in handoff/report; not a substitute for required YAML footer):
   - Foundation version unchanged: PASS/FAIL
   - Module governance version unchanged: PASS/FAIL
   - Task ID and acceptance criteria resolved: PASS/FAIL
   - Current claim/dependency status checked: PASS/FAIL
   - Applicable safety/policy gates checked: PASS/FAIL
   - Applicable skill loaded: PASS/NOT_APPLICABLE/BLOCKED
   - One bounded next action identified: PASS/FAIL
7. If any required item fails, stop only the affected work and record the blocker. Do not continue under an assumed rule.

## Atomic source pointers

| Purpose | Pointer | Retrieval rule |
|---|---|---|
| Mission/core invariants | `STATE_CONSTITUTION.md#1-4` | Every turn; section-level |
| Game isolation and authorization | `STATE_CONSTITUTION.md#12` | Every turn when game-related; always for live boundary |
| Agent loop and research | `STATE_CONSTITUTION.md#13-14` | Every turn |
| Project-specific immutable rules | `docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md#1-9` | Every turn; fetch version, then exact needed sections |
| Queue/claims | `docs/governance/OUTSTANDING_TASKS.md#queue-rules` | Every turn |
| Checklist | Module `WORK_CHECKLIST.md` exact item ID | Every turn |
| Process learning | `docs/governance/PROCESS_IMPROVEMENT_LEDGER.md#current-ledger-entries` | Index every turn; matching entry only |
| Module contract | Module `architecture/contracts/*` | When implementing against that contract |
| Source/API | Module `sources/SOURCE_REGISTER.md` and pinned source record | When current item depends on source |
| Test harness | Module `tests/TEST_PLAN.md` and relevant fixture manifest | When testing |
| YAML state | `YAML_PERSISTENCE_STATE_FOOTER.yaml` | Every turn; schema + current values |

## Read escalation

Read a full source document only when: first-time module initialization; source version changed; a relevant pointer is unresolved; a contradiction is detected; a safety/policy issue arises; or the user explicitly requests a full audit. Record escalation reason and sections read. Never trade correctness for token savings.
