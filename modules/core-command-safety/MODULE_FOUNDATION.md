# Core Command Safety — Module Foundation

**Version:** 1.0  
**Status:** Protected module baseline initialized 2026-12-10.  
**Parent foundations:** STATE_CONSTITUTION.md v1.1; docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md v1.0.  
**Scope:** Shared command intent, policy enforcement, explicit target validation, and Stop safety.

This objective inherits all project foundations. Its purpose is to define a narrow, transport-independent command contract and fail-closed policy boundary. It cannot authorize device actuation or alter project-level safety limits.

## Invariants

- Single Lovense phone LAN bridge remains the only device communication boundary.
- No module can issue device commands directly.
- Explicit user action and one explicit current validated target are required for every actuation and Stop.
- Missing, blank, unknown, stale, wildcard, and implicit all-toy targets are rejected.
- Stop priority never bypasses authorization or target validation.
- Stop protocol sentinel semantics are distinct from activation duration semantics.
- API acknowledgement does not establish physical behavior.
- Uncertain command state blocks ordinary actuation pending user intervention.
- TLS verification remains enabled; no HTTP fallback.
- Offline mocks/tests only until the joint user-approved verification process.

## Completion

A local implementation is complete only when every feasible local checklist item is complete or explicitly deferred. Synthetic verification requires actual execution and retained raw results. Live/device acceptance is outside this baseline and requires a separately approved joint process.

Changes to this file require explicit user approval and a successor version.
