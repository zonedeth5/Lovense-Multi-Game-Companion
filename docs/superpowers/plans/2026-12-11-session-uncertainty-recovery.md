# Explicit Session-Uncertainty Recovery Implementation Plan

> **For agentic workers:** Execute inline against the existing `community-development` working branch using compare-and-swap ref updates. Preserve all existing history. Use test-driven development and exact-commit CI.

**Goal:** Clear a latched uncertain-delivery state only after a new bridge session, a fresh validated discovery snapshot, stale prior-session queue cancellation, presentation of the unresolved outcome, and explicit user confirmation.

**Architecture:** Keep the latch fail-closed through a three-state transition (`CLEAR`, `LATCHED`, `RECOVERING`). A dedicated coordinator validates recovery prerequisites, delegates unresolved-outcome presentation/confirmation to a trusted UI callback, cancels only commands bound to older session generations, then performs a compare-and-set clear. New uncertainty during recovery must restore `LATCHED` and prevent clear.

**Tech Stack:** Java 21; existing `StopTargetValidator`, `CommandAdmissionQueue`, `CommandAdmissionService`, and offline Java main-based tests. No new dependency.

**Spec:** `modules/core-command-safety/architecture/contracts/COMMAND_INTENT_CONTRACT.md` §8; protected rules in `STATE_CONSTITUTION.md` §§2–4, 12–14.

## Global Constraints

- Offline synthetic fixtures and recording callbacks only; no network, bridge, game/account, or device operation.
- Reconnect alone, Stop acknowledgement, timeout, or automatic retry never clears uncertainty.
- Every command retains an explicit target and exact-action grant; recovery grants no command authorization.
- No command replay or retargeting; command IDs remain reserved after stale cancellation.
- API acknowledgement is not physical completion.
- Do not add process-restart persistence or one-in-flight serialization in this slice.
- All source changes must pass the exact-commit Java 21 canonical runner and workflow blob checks.

## Review Focus

1. An uncertain delivery during recovery must prevent the in-progress recovery from clearing the latch.
2. A stale or malformed discovery snapshot must leave the latch set and the queue unchanged.
3. Commands from the old session must be cancelled; commands explicitly admitted under the new session must not be cancelled.
4. User decline, missing confirmation, or confirmation callback failure must leave the latch set.
5. A second concurrent recovery attempt must not race the active recovery.

---

### Task 1: Explicit recovery coordinator and queue/snapshot gates

**Files:**
- Create: `src/main/java/domain/command/SessionRecoveryCoordinator.java`
- Modify: `src/main/java/domain/command/SessionUncertaintyLatch.java`
- Modify: `src/main/java/domain/command/CommandAdmissionQueue.java`
- Modify: `src/main/java/domain/command/StopTargetValidator.java`
- Modify: `src/main/java/domain/command/CommandAdmissionService.java`
- Modify: `src/main/java/domain/command/CommandDispatchGate.java`
- Test: `src/test/java/domain/command/SessionRecoveryCoordinatorTest.java`
- Test: `src/test/java/domain/command/SessionUncertaintyLatchTest.java`
- Test: `src/test/java/domain/command/CommandAdmissionQueueTest.java`
- Test: `src/test/java/domain/command/StopTargetValidatorTest.java`
- Modify: `scripts/test-core-command-safety.sh`
- Modify: `.github/workflows/core-command-safety.yml`

**Interfaces:**
- `SessionUncertaintyLatch.UnresolvedOutcome`: immutable `commandId`, `CommandAdmissionQueue.Kind`, source bridge-session generation, and stable reason code.
- `SessionRecoveryCoordinator.ExplicitUserConfirmation`: `boolean confirm(UnresolvedOutcome outcome)`; contract requires the trusted UI to present the unresolved outcome and return true only after an explicit user action.
- `SessionRecoveryCoordinator.RecoveryResult`: success/rejection, current session generation, and immutable cancelled-command IDs.
- `CommandAdmissionQueue.cancelStaleSessionCommands(long currentSessionGeneration)`: remove only pending entries whose receipt session differs; return cancelled IDs; retain duplicate-ID reservations.
- `StopTargetValidator.validateDiscoverySnapshot(DiscoverySnapshot)`: validate snapshot identity, generation, all target identifiers/uniqueness, and monotonic freshness; an empty but structurally valid discovery list is permitted.
- `CommandAdmissionService.recoverSession(ExplicitUserConfirmation)`: invoke the coordinator without issuing any device command or authorization grant.

**Steps:**
- [ ] Write tests first for non-latched state, reconnect requirement, unavailable/stale/malformed discovery, missing/declined/throwing user confirmation, successful recovery, stale-only queue cancellation, duplicate-ID retention, repeated recovery, and uncertainty arriving during recovery.
- [ ] Run the canonical Java suite and verify RED from the missing recovery API/behavior.
- [ ] Implement the latch state transitions and attach unresolved delivery metadata at the dispatch boundary.
- [ ] Implement validated snapshot checks and stale-session queue cancellation.
- [ ] Implement the recovery coordinator and service facade; fail closed on all provider/callback errors.
- [ ] Run the complete canonical Java suite, then exact-commit CI with blob identity checks.
- [ ] Append checklist, queue, handoff, test-ledger, process-ledger, architecture-audit, and root-footer records; fetch back every changed path.

**Acceptance:** A successful recovery requires a latched unresolved outcome, a nonnegative session generation different from the source generation, a structurally valid fresh snapshot, and a callback that explicitly confirms after presenting the unresolved outcome. Only after those checks may old-session pending commands be cancelled and the latch transition to CLEAR. Any new uncertain delivery during RECOVERING defeats the compare-and-set clear and leaves the latch set.
