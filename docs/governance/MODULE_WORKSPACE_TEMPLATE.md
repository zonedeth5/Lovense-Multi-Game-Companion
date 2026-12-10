# Module Workspace Template

Clone this structure for each new module. Preserve the source template and record the commit/revision from which the clone was made. Flatten only relevant, approved process gains; retain source pointers for everything else.

    modules/<module-id>/
      MODULE_BRIEF.md
      MODULE_FOUNDATION.md
      README.md
      CHANGELOG.md
      COMPATIBILITY.md
      WORK_CHECKLIST.md
      TASK_HANDOFF.md
      sources/
        SOURCE_REGISTER.md
        papers/
        official-docs/
        repositories/
        forums-and-kbs/
      architecture/
        OVERVIEW.md
        contracts/
        data-models/
        transformations/
      implementation/
      tests/
        fixtures/
        mocks/
        synthetic/
        regression/
        results/
      safety/
        THREAT_MODEL.md
        POLICY_ASSESSMENT.md
      docs/
        USER_GUIDE.md
        CONFIGURATION.md
        TROUBLESHOOTING.md
      process/
        ADOPTED_IMPROVEMENTS.md
        DEFERRED_CANDIDATES.md

## Clone manifest

Record:
- Module ID/name and parent product.
- Source foundation path, version, commit, and hash.
- Source module/template revision.
- Applicable constitution, safety, bridge, and API contracts.
- Approved improvements flattened into this module and their ledger IDs.
- Improvements retained as links rather than copied.
- Module-specific additions and rationale.
- Explicitly excluded rules and why they do not apply.
- Migration/compatibility notes and rollback pointer.

## Module-specific foundation

MODULE_FOUNDATION.md is a protected module baseline. It inherits applicable project foundations and records module-specific scope, interfaces, data-source constraints, safety/policy rules, acceptance standards, and lifecycle. Process-improvement agents may propose amendments but cannot apply them. Changes require explicit user approval and a successor version.

# Module Workspace Template

Clone this structure for each module or large programming objective. Preserve the source template and record the commit/revision from which the clone was made. Flatten only relevant, approved process gains; retain source pointers for everything else.

    modules/<module-id>/
      MODULE_BRIEF.md
      MODULE_PRIMARY_GOVERNANCE.md
      AGENT_INSTRUCTIONS.md
      MODULE_FOUNDATION.md
      README.md
      CHANGELOG.md
      COMPATIBILITY.md
      WORK_CHECKLIST.md
      TASK_HANDOFF.md
      sources/
        SOURCE_REGISTER.md
        papers/
        official-docs/
        repositories/
        forums-and-kbs/
      architecture/
        OVERVIEW.md
        contracts/
        data-models/
        transformations/
      implementation/
      tests/
        TEST_PLAN.md
        fixtures/
        mocks/
        synthetic/
        regression/
        results/
      safety/
        THREAT_MODEL.md
        POLICY_ASSESSMENT.md
      docs/
        USER_GUIDE.md
        CONFIGURATION.md
        TROUBLESHOOTING.md
      process/
        ADOPTED_IMPROVEMENTS.md
        DEFERRED_CANDIDATES.md

## Required first-run sequence

1. Read current constitution, protected agent instructions, template versions, atomic read map, and relevant process-ledger entries.
2. Assign stable module/objective ID and clone this directory structure.
3. Create MODULE_PRIMARY_GOVERNANCE.md from docs/governance/MODULE_PRIMARY_GOVERNANCE_TEMPLATE.md.
4. Create AGENT_INSTRUCTIONS.md from docs/governance/CUSTOM_AGENT_INSTRUCTIONS_TEMPLATE.md and customize it to the module's actual goal, features, domain, sources, constraints, and skills.
5. Create MODULE_BRIEF.md, WORK_CHECKLIST.md, TASK_HANDOFF.md, SOURCE_REGISTER.md, architecture overview/contracts, safety/policy assessment, and TEST_PLAN.md.
6. Decompose the complete module into expandable three-tier sections and seed unchecked child tasks in the shared queue.
7. Map process-ledger improvements as adopted, deferred, rejected, or not applicable.
8. Verify every path, internal pointer, stable ID, dependency, and repository readback.
9. Record the first-run handoff and exactly one next bounded task.

The queue must represent these first-time setup activities as explicit steps, not implicit expectations.

## Clone manifest

Record:
- Module ID/name and parent product.
- Source foundation path, version, commit, and hash.
- Source module/template revision.
- Applicable constitution, safety, bridge, and API contracts.
- Approved improvements flattened into this module and their ledger IDs.
- Improvements retained as links rather than copied.
- Module-specific additions and rationale.
- Explicitly excluded rules and why they do not apply.
- Migration/compatibility notes and rollback pointer.

## Module-specific foundation

MODULE_FOUNDATION.md and MODULE_PRIMARY_GOVERNANCE.md are protected module baselines. They inherit applicable project foundations and record module-specific scope, interfaces, data-source constraints, safety/policy rules, acceptance standards, and lifecycle. Process-improvement agents may update only the primary governance execution checklist. All other changes require explicit user approval and a successor version.
