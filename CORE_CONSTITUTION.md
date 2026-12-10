# Core State Constitution
This branch is the reference workspace for immutable-by-default core standards.

The canonical user-approved project constitution is maintained at:
https://github.com/zonedeth5/Lovense-Multi-Game-Companion/blob/community-development/STATE_CONSTITUTION.md

Core scope:
- Lovense app bridge and device communication boundary.
- Device safety controls and explicit authorization.
- Versioned module/event contracts.
- Reliability, fault isolation, privacy, and least-privilege permissions.

Core rules:
- Extensions plug into the bridge through adapters; they do not communicate around it.
- Core behavior and safety controls are immutable by default.
- Core amendments require explicit user approval, written rationale, impact analysis, compatibility plan, and safety/regression tests.
- Extension permissions are least-privilege and fail closed.
- Branch existence does not imply branch protection is configured. Repository administration must verify protection separately.
- No automation may change core standards or permissions.

This file is a pointer and governance summary. The canonical constitution remains on `community-development`.
