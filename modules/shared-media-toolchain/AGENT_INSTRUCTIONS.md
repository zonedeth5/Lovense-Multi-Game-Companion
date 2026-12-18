# Agent Instructions — Shared Media Toolchain

## Quick contract

- Module: SHARED-MEDIA-TOOLCHAIN
- Goal: reusable PowerShell 5.1 dependency discovery/installation for media encoding and decoding.
- Branch: feature/shared-media-toolchain
- Primary governance: MODULE_PRIMARY_GOVERNANCE.md
- Work checklist: WORK_CHECKLIST.md
- Current source of truth: TASK_HANDOFF.md
- Shared contracts: STATE_CONSTITUTION.md; docs/SAFETY.md; docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md
- Disabled: autonomous live-game/account use, device actuation, media acquisition, arbitrary remote script execution, privilege elevation, persistent PATH mutation.

## Method

1. Read current constitution and module governance before work.
2. Claim one bounded task from the shared queue.
3. Keep package profiles explicit and optional dependencies opt-in.
4. Prefer official package sources and exact package IDs.
5. Do not silently upgrade existing packages.
6. Preserve command output and exit codes in test reports.
7. Test parser/import and check-only paths before installation.
8. Do not claim package installation or codec support without observed evidence.
9. Update checklist, handoff, task queue, and process map additively; fetch back every changed file.

## Dependency policy

- Core FFmpeg CLI is the only default installation.
- PyAV, ImageIO, imageio-ffmpeg, OpenCV, and Decord are optional profiles.
- Decord is opt-in due wheel compatibility uncertainty.
- Python is never installed by this module; supply an explicit interpreter for Python profiles.
- WhatIf and CheckOnly remain non-installing.
- No elevation, automatic persistent PATH mutation, or direct binary download.

## Acceptance

Use tests/TEST_PLAN.md. Keep codec/hardware support separate from dependency presence. Do not use this module to access media sources or the Lovense bridge.
