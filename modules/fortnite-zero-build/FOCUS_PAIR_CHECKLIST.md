# Fortnite Zero Build — Focus-pair checklist

**Pair:** FTNZB-PAIR-001 — Session/match lifecycle + mode/playlist/context projection  
**Status:** IN_PROGRESS; offline boundary slice synthetically checked; runtime integration NOT_RUN.

## Feature A — Session/match lifecycle
- [x] FTNZB-PAIR-001.A1 Reuse the lifecycle model's current provider generation, active match epoch, and derived observation-eligibility predicate. Evidence: existing `poc/session-match-lifecycle/lifecycle_model.py`; exact repository source read before implementation.
- [ ] FTNZB-PAIR-001.A2 Preserve the lifecycle model as the sole authority that creates, closes, invalidates, and recovers match epochs.
- [ ] FTNZB-PAIR-001.A3 Verify lifecycle end, ambiguity, gap, restart, and reconnect transitions against the context-binding boundary.

## Feature B — Mode/playlist/context projection
- [x] FTNZB-PAIR-001.B1 Implement a pure binding gate that requires exact provider-generation and match-epoch equality before returning context. Evidence: `poc/mode-playlist-context/epoch_binding.py`.
- [x] FTNZB-PAIR-001.B2 Fail closed on missing/invalid epoch, missing active epoch, generation mismatch, epoch mismatch, or lifecycle ineligibility. Evidence: 9 unit tests.
- [ ] FTNZB-PAIR-001.B3 Wire the binding gate into the context projection call path without changing mode-authority precedence or context schema.
- [ ] FTNZB-PAIR-001.B4 Verify no stale context survives match end, provider reconnect, app restart, or a new match epoch.

## Relationship and adversarial acceptance
- [x] FTNZB-PAIR-001.R1 Test current-epoch valid binding against the existing lifecycle model.
- [x] FTNZB-PAIR-001.R2 Test reconnect invalidation and rejection of prior-epoch context after a new match starts.
- [ ] FTNZB-PAIR-001.R3 Add end-barrier, ambiguous-mode, and gap-latch integration cases.
- [ ] FTNZB-PAIR-001.R4 Confirm the binding boundary adds no provider calls, queues, polling, bridge hops, command authority, or device paths.
- [ ] FTNZB-PAIR-001.R5 Complete pair-level adversarial review and optimization comparison before closing either feature parent.

## Current evidence
- 12/12 synthetic tests passed across 9 unit and 3 lifecycle integration cases.
- Python bytecode compilation passed.
- No live/runtime/provider/game/account/network/bridge/device test or measured overhead.
- Pair-level checklist is additive; the primary module checklist and its parent completion states remain authoritative.
