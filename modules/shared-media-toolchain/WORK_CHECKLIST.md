# Shared Media Toolchain — Work Checklist

Statuses: NOT_STARTED, READY, IN_PROGRESS, BLOCKED, DONE_LOCALLY, SYNTHETICALLY_CHECKED, DEFERRED_TO_JOINT_VERIFICATION, ACCEPTED, REJECTED.

## Tier 1 — Outcome

- [x] MT-001 — Define a reusable cross-workflow media dependency module. DONE_LOCALLY (design and repository artifacts only).
- [x] MT-002 — Define package profiles and least-privilege installation boundaries. DONE_LOCALLY (static design review).
- [ ] MT-003 — Verify Windows PowerShell 5.1 parser/import behavior.
- [ ] MT-004 — Verify check-only, WhatIf, and exclusive report behavior.
- [ ] MT-005 — Verify actual WinGet installation and post-install discovery.
- [ ] MT-006 — Verify optional Python profiles on selected interpreters.
- [ ] MT-007 — Integrate module into video-ingestion scripts after independent validation.

## Tier 2 — Architecture and packaging

- [x] MT-ARCH-001 — Keep module in shared top-level scope, not nested under a game module.
- [x] MT-ARCH-002 — Use FFmpeg as common CLI backend and Python wrappers as optional adapters.
- [ ] MT-ARCH-003 — Add regression coverage for package-manager failure and no-overwrite paths.

## Tier 2 — Safety and lifecycle

- [x] MT-SAFE-001 — No elevation, remote bootstrap scripts, or persistent PATH mutation.
- [x] MT-SAFE-002 — Check-only and WhatIf paths defined.
- [x] MT-SAFE-003 — Existing packages are not automatically upgraded.
- [ ] MT-SAFE-004 — Verify package-manager failure paths on Windows.

## Tier 2 — Documentation and handoff

- [x] MT-DOC-001 — Usage, profiles, and limits documented.
- [x] MT-DOC-002 — Source and package provenance registered.
- [x] MT-DOC-003 — Initial handoff recorded.
- [ ] MT-DOC-004 — User-run verification results appended.
