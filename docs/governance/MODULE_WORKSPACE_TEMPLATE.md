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
