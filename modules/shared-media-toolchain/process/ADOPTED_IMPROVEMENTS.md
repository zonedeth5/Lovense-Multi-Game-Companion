# Adopted Process Improvements

| Source | Adaptation | Status |
|---|---|---|
| Shared module workspace template v1.0 | Keep reusable dependency tooling in a top-level shared module rather than a game-specific folder. | ADOPTED / DOCUMENTED |
| Foundational agent instructions v1.1 | One bounded task, explicit status/evidence, fetchback, no unsupported local execution claims. | ADOPTED |
| WinGet exact package search | Verify exact package ID and source before installation. | ADOPTED / DESIGN |
| PowerShell ShouldProcess | Expose WhatIf and confirmation semantics. | ADOPTED / NOT_RUNTIME_TESTED |
| FileMode.CreateNew | Prevent accidental overwrite of dependency reports. | ADOPTED / NOT_RUNTIME_TESTED |
