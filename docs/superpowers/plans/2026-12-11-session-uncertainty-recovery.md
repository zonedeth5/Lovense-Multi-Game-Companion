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
- [x] Write tests first for non-latched state, reconnect requirement, unavailable/stale/malformed/session-mismatched discovery, missing/declined/throwing user confirmation, successful recovery, stale-only queue cancellation, duplicate-ID retention, multiple unresolved outcomes, repeated recovery, and uncertainty/session changes during recovery.
- [x] Run the canonical Java suite and verify RED from the missing recovery API/behavior. Runs 48879881520 and 48881316967 show missing API compile failures; run 48882640187 proves the final-session-refresh race test fails before the final recheck.
- [x] Implement the latch state transitions and attach unresolved delivery metadata at the dispatch boundary.
- [x] Implement validated snapshot checks and stale-session queue cancellation.
- [x] Implement the recovery coordinator and service facade; fail closed on all provider/callback errors.
- [x] Run the complete canonical Java suite, then exact-commit CI with blob identity checks; final run 48882775860 SUCCESS.
- [ ] Append checklist, queue, handoff, test-ledger, process-ledger, architecture-audit, and root-footer records; fetch back every changed path.

**Acceptance:** A successful recovery requires a latched unresolved outcome, a nonnegative session generation different from the source generation, a structurally valid fresh snapshot, and a callback that explicitly confirms after presenting the unresolved outcome. Only after those checks may old-session pending commands be cancelled and the latch transition to CLEAR. Any new uncertain delivery during RECOVERING defeats the compare-and-set clear and leaves the latch set.

## Execution rulings — Cycle 72 review

1. Multiple ambiguous deliveries: the latch stores an immutable list rather than one latest outcome. Without one-in-flight serialization, overwriting the first uncertainty would hide unresolved work. Recovery presents the full list. Deduplication is by command ID.
2. Session-bound discovery: DiscoverySnapshot now carries bridgeSessionGeneration. The legacy four-argument constructor sets -1; recovery rejects unbound snapshots rather than guessing. Production provider integration must populate the field.
3. Human-confirmation delay and race checks: session generation and discovery are checked before the prompt and after the prompt; discovery freshness and session identity are checked again after stale-queue cancellation. A session change during final refresh is covered by a regression test.
4. Lifecycle ownership: reconstructed services must share both the uncertainty latch and pending queue. The five-argument service constructor shares only the latch; the six-argument constructor is required when pending queue state must survive facade reconstruction.
5. Deferred integration: no UI callback or production snapshot provider is wired here. Admission/dispatch must also validate the new snapshot session field; tracked as CORE-POL-009.c. Durable restart persistence, one-in-flight, and a lifecycle lock/epoch check remain separate.

Final evidence: exact-commit CI run 48882775860 SUCCESS on commit 390c7c1aa6d01e06f54b998958c23d20b849811f; 48 recovery assertions / 12 scenarios; no live operation.
