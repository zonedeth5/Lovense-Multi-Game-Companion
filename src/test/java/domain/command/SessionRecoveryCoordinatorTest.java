package domain.command;

import java.time.Duration;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.Supplier;

/** Offline recovery state-machine tests; no live bridge or user interface is invoked. */
public final class SessionRecoveryCoordinatorTest {
    private static int checks;

    public static void main(String[] args) {
        rejectsRecoveryWhenNotLatched();
        requiresAReestablishedBridgeSession();
        rejectsUnavailableStaleAndMalformedDiscovery();
        missingDeclinedAndThrowingConfirmationKeepLatch();
        successfulRecoveryCancelsOnlyOldSessionWorkAndRetainsIds();
        rejectsConcurrentRecoveryAttempt();
        newUncertaintyDuringRecoveryPreventsClear();
        sessionChangeDuringConfirmationPreventsClear();
        snapshotMustRemainFreshAfterConfirmation();
        snapshotMustBeBoundToReestablishedSession();
        failedRecoveryCanBeRetried();
        sessionChangeDuringFinalDiscoveryRefreshPreventsClear();
        System.out.println("PASS: " + checks + " assertions across 12 recovery scenarios");
    }

    private static void rejectsRecoveryWhenNotLatched() {
        Fixture f = fixture();
        AtomicInteger prompts = new AtomicInteger();
        var result = f.service().recoverSession(outcome -> {
            prompts.incrementAndGet();
            return true;
        });
        check(!result.recovered(), "an unlatched session cannot enter recovery");
        check(result.rejection() == SessionRecoveryCoordinator.Rejection.NOT_LATCHED,
                "unlatched recovery has stable rejection");
        check(prompts.get() == 0, "no confirmation is shown when there is no unresolved outcome");
    }

    private static void requiresAReestablishedBridgeSession() {
        Fixture f = latchedFixture();
        AtomicInteger prompts = new AtomicInteger();
        var result = f.service().recoverSession(outcome -> {
            prompts.incrementAndGet();
            return true;
        });
        check(result.rejection() == SessionRecoveryCoordinator.Rejection.SESSION_NOT_REESTABLISHED,
                "same bridge generation cannot clear uncertainty");
        check(prompts.get() == 0, "user is not prompted before a new session exists");
        check(f.latch().isLatched(), "same-session denial leaves latch set");
    }

    private static void rejectsUnavailableStaleAndMalformedDiscovery() {
        Fixture unavailable = latchedFixture();
        reconnect(unavailable);
        unavailable.snapshotMode().set("NULL");
        var noSnapshot = unavailable.service().recoverSession(outcome -> true);
        check(noSnapshot.rejection() == SessionRecoveryCoordinator.Rejection.SNAPSHOT_UNAVAILABLE,
                "missing discovery snapshot blocks recovery");
        check(unavailable.latch().isLatched(), "missing discovery leaves latch set");

        Fixture stale = latchedFixture();
        reconnect(stale);
        stale.clock().addAndGet(Duration.ofSeconds(5).toNanos());
        var staleResult = stale.service().recoverSession(outcome -> true);
        check(staleResult.rejection() == SessionRecoveryCoordinator.Rejection.SNAPSHOT_INVALID,
                "snapshot at exclusive freshness boundary blocks recovery");
        check(stale.latch().isLatched(), "stale snapshot leaves latch set");

        Fixture malformed = latchedFixture();
        reconnect(malformed);
        malformed.snapshotMode().set("DUPLICATE");
        var malformedResult = malformed.service().recoverSession(outcome -> true);
        check(malformedResult.rejection() == SessionRecoveryCoordinator.Rejection.SNAPSHOT_INVALID,
                "duplicate target IDs invalidate discovery");
        check(malformed.latch().isLatched(), "malformed discovery leaves latch set");
    }

    private static void missingDeclinedAndThrowingConfirmationKeepLatch() {
        Fixture missing = latchedFixture();
        reconnect(missing);
        var noApproval = missing.service().recoverSession(null);
        check(noApproval.rejection() == SessionRecoveryCoordinator.Rejection.USER_CONFIRMATION_REQUIRED,
                "missing confirmation callback fails closed");
        check(missing.latch().isLatched(), "missing confirmation leaves latch set");

        Fixture declined = latchedFixture();
        reconnect(declined);
        var no = declined.service().recoverSession(outcome -> false);
        check(no.rejection() == SessionRecoveryCoordinator.Rejection.USER_DECLINED,
                "user decline is distinct");
        check(declined.latch().isLatched(), "user decline leaves latch set");

        Fixture throwing = latchedFixture();
        reconnect(throwing);
        var failed = throwing.service().recoverSession(outcome -> {
            throw new IllegalStateException("synthetic UI failure");
        });
        check(failed.rejection() == SessionRecoveryCoordinator.Rejection.USER_CONFIRMATION_FAILED,
                "confirmation callback failure fails closed");
        check(throwing.latch().isLatched(), "callback failure leaves latch set");
    }

    private static void successfulRecoveryCancelsOnlyOldSessionWorkAndRetainsIds() {
        Fixture f = fixture();
        CommandAdmissionQueue.Intent oldActivation = intent(
                "old-activation", CommandAdmissionQueue.Kind.ACTIVATE, "toy-A");
        check(f.service().submit(oldActivation, grant(oldActivation, f.clock(), "old-grant")).accepted(),
                "old-session activation admitted before uncertainty");
        f.latch().markUncertain(unresolved(7, "TIMEOUT_AFTER_WRITE"));
        f.latch().markUncertain(new SessionUncertaintyLatch.UnresolvedOutcome(
                "uncertain-command-2", CommandAdmissionQueue.Kind.ACTIVATE, 7L, "SECOND_TIMEOUT"));
        reconnect(f);

        CommandAdmissionQueue.Intent currentStop = intent(
                "new-session-stop", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-B");
        check(f.service().submit(currentStop, grant(currentStop, f.clock(), "new-stop-grant")).accepted(),
                "new explicit Stop remains admissible while latched");

        // Reconstruct the facade while reusing the same lifecycle-owned latch and queue.
        CommandAdmissionService reconnected = service(f, f.latch(), f.queue());
        AtomicReference<List<SessionUncertaintyLatch.UnresolvedOutcome>> shown = new AtomicReference<>();
        var result = reconnected.recoverSession(outcome -> {
            shown.set(outcome);
            return true;
        });

        check(result.recovered(), "all recovery gates permit explicit recovery");
        check(result.rejection() == null, "successful recovery has no rejection");
        check(shown.get().size() == 2,
                "confirmation presents every unresolved outcome, not only the latest one");
        check(shown.get().get(0).commandId().equals("uncertain-command"),
                "confirmation preserves the first unresolved command");
        check(shown.get().get(1).reasonCode().equals("SECOND_TIMEOUT"),
                "confirmation also presents the later unresolved delivery");
        check(result.cancelledCommandIds().equals(List.of("old-activation")),
                "only stale prior-session commands are cancelled");
        check(reconnected.size() == 1, "new-session Stop remains queued");
        check(!f.latch().isLatched(), "latch clears only after explicit approval and stale cancellation");

        var duplicate = reconnected.submit(oldActivation,
                grant(oldActivation, f.clock(), "replay-grant"));
        check(!duplicate.accepted()
                        && duplicate.rejection() == CommandAdmissionQueue.Rejection.COMMAND_ID_DUPLICATE,
                "cancelled command ID remains reserved and cannot be replayed");
        check(reconnected.pollNext().intent().commandId().equals("new-session-stop"),
                "new-session explicit Stop remains dispatchable after recovery");
    }

    private static void rejectsConcurrentRecoveryAttempt() {
        Fixture f = latchedFixture();
        reconnect(f);
        AtomicReference<SessionRecoveryCoordinator.Rejection> nested = new AtomicReference<>();
        var outer = f.service().recoverSession(outcome -> {
            nested.set(f.service().recoverSession(ignored -> true).rejection());
            return true;
        });
        check(nested.get() == SessionRecoveryCoordinator.Rejection.RECOVERY_IN_PROGRESS,
                "second recovery attempt cannot race the active recovery");
        check(outer.recovered(), "first explicit recovery may complete");
        check(!f.latch().isLatched(), "only the active recovery clears the latch");
    }

    private static void newUncertaintyDuringRecoveryPreventsClear() {
        Fixture f = latchedFixture();
        reconnect(f);
        var result = f.service().recoverSession(outcome -> {
            f.latch().markUncertain(new SessionUncertaintyLatch.UnresolvedOutcome(
                    "second-uncertain-command", CommandAdmissionQueue.Kind.ACTIVATE,
                    f.session().get(), "SECOND_TIMEOUT"));
            return true;
        });
        check(result.rejection() == SessionRecoveryCoordinator.Rejection.RECOVERY_INTERRUPTED,
                "a new uncertain delivery interrupts recovery");
        check(f.latch().isLatched(), "new uncertainty cannot be cleared by older approval");
        check(f.latch().unresolvedOutcomes().size() == 2,
                "new uncertainty is appended without losing the earlier unresolved outcome");
        check(f.latch().unresolvedOutcomes().get(1).reasonCode().equals("SECOND_TIMEOUT"),
                "new uncertainty remains visible in the unresolved outcome set");
    }

    private static void sessionChangeDuringConfirmationPreventsClear() {
        Fixture f = latchedFixture();
        reconnect(f);
        var result = f.service().recoverSession(outcome -> {
            f.session().incrementAndGet();
            return true;
        });
        check(result.rejection() == SessionRecoveryCoordinator.Rejection.SESSION_CHANGED_DURING_RECOVERY,
                "bridge session changing during confirmation prevents recovery");
        check(f.latch().isLatched(), "session-change race leaves latch set");
    }

    private static void snapshotMustRemainFreshAfterConfirmation() {
        Fixture f = latchedFixture();
        reconnect(f);
        var result = f.service().recoverSession(outcome -> {
            f.clock().addAndGet(Duration.ofSeconds(5).toNanos());
            return true;
        });
        check(result.rejection() == SessionRecoveryCoordinator.Rejection.SNAPSHOT_INVALID,
                "snapshot that expires while user reviews unresolved outcome cannot clear latch");
        check(f.latch().isLatched(), "expired-during-confirmation snapshot leaves latch set");
    }

    private static Fixture fixture() {
        AtomicLong clock = new AtomicLong(300_000_000_000L);
        AtomicLong session = new AtomicLong(7L);
        AtomicLong snapshotCapture = new AtomicLong(clock.get());
        AtomicLong snapshotSession = new AtomicLong(7L);
        AtomicReference<String> snapshotMode = new AtomicReference<>("NORMAL");
        SessionUncertaintyLatch latch = new SessionUncertaintyLatch();
        CommandAdmissionQueue queue = new CommandAdmissionQueue();
        AuthorizationGrantValidator grants = new AuthorizationGrantValidator(
                Duration.ofSeconds(5), clock::get, new AuthorizationGrantValidator.ReplayRegistry());
        Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier = () -> {
            if ("NULL".equals(snapshotMode.get())) return null;
            List<String> toys = "DUPLICATE".equals(snapshotMode.get())
                    ? List.of("toy-A", "toy-A") : List.of("toy-A", "toy-B");
            return new StopTargetValidator.DiscoverySnapshot(
                    "snapshot-recovery", 3L, snapshotCapture.get(), toys, snapshotSession.get());
        };
        StopTargetValidator validator = new StopTargetValidator(Duration.ofSeconds(5), clock::get);
        CommandAdmissionService service = new CommandAdmissionService(
                validator, grants, snapshotSupplier, session::get, latch, queue);
        return new Fixture(clock, session, snapshotCapture, snapshotSession, snapshotMode, latch, queue,
                grants, validator, snapshotSupplier, service);
    }

    private static void reconnect(Fixture f) {
        long generation = f.session().incrementAndGet();
        f.snapshotSession().set(generation);
    }

    private static void snapshotMustBeBoundToReestablishedSession() {
        Fixture f = latchedFixture();
        f.session().incrementAndGet(); // Provider still returns a snapshot from the previous session.
        var result = f.service().recoverSession(outcome -> true);
        check(result.rejection() == SessionRecoveryCoordinator.Rejection.SNAPSHOT_INVALID,
                "a fresh-looking snapshot from the old bridge session cannot clear uncertainty");
        check(f.latch().isLatched(), "session-mismatched discovery leaves latch set");
    }

    private static void failedRecoveryCanBeRetried() {
        Fixture f = latchedFixture();
        reconnect(f);
        var declined = f.service().recoverSession(outcome -> false);
        check(declined.rejection() == SessionRecoveryCoordinator.Rejection.USER_DECLINED,
                "declined recovery returns to a retryable latched state");
        var retry = f.service().recoverSession(outcome -> true);
        check(retry.recovered(), "a later explicit approval can retry recovery");
        check(!f.latch().isLatched(), "successful retry clears the latch");
    }

    private static void sessionChangeDuringFinalDiscoveryRefreshPreventsClear() {
        Fixture f = latchedFixture();
        reconnect(f);
        AtomicInteger snapshots = new AtomicInteger();
        Supplier<StopTargetValidator.DiscoverySnapshot> supplier = () -> {
            StopTargetValidator.DiscoverySnapshot snapshot = f.snapshotSupplier().get();
            if (snapshots.incrementAndGet() == 2) {
                f.session().incrementAndGet();
            }
            return snapshot;
        };
        CommandAdmissionService service = new CommandAdmissionService(
                f.validator(), f.grants(), supplier, f.session()::get, f.latch(), f.queue());
        var result = service.recoverSession(outcome -> true);
        check(result.rejection() == SessionRecoveryCoordinator.Rejection.SESSION_CHANGED_DURING_RECOVERY,
                "session change during the final discovery refresh blocks latch clearing");
        check(f.latch().isLatched(), "late session change leaves uncertainty latched");
    }

    private static Fixture latchedFixture() {
        Fixture f = fixture();
        f.latch().markUncertain(unresolved(7, "TIMEOUT_AFTER_WRITE"));
        return f;
    }

    private static CommandAdmissionService service(
            Fixture f, SessionUncertaintyLatch latch, CommandAdmissionQueue queue) {
        return new CommandAdmissionService(f.validator(), f.grants(), f.snapshotSupplier(),
                f.session()::get, latch, queue);
    }

    private static SessionUncertaintyLatch.UnresolvedOutcome unresolved(long session, String reason) {
        return new SessionUncertaintyLatch.UnresolvedOutcome(
                "uncertain-command", CommandAdmissionQueue.Kind.FUNCTION_STOP, session, reason);
    }

    private static CommandAdmissionQueue.Intent intent(
            String id, CommandAdmissionQueue.Kind kind, String target) {
        return new CommandAdmissionQueue.Intent(
                "v1", id, kind, target, "snapshot-recovery", 3L, "b".repeat(64));
    }

    private static AuthorizationGrantValidator.AuthorizationGrant grant(
            CommandAdmissionQueue.Intent intent, AtomicLong clock, String grantId) {
        var kind = intent.kind() == CommandAdmissionQueue.Kind.FUNCTION_STOP
                ? AuthorizationGrantValidator.CommandKind.FUNCTION_STOP
                : AuthorizationGrantValidator.CommandKind.ACTIVATE;
        var binding = new AuthorizationGrantValidator.CommandBinding(
                "v1", intent.commandId(), kind,
                new StopTargetValidator.TargetRef(
                        intent.targetId(), intent.targetSnapshotId(), intent.targetGeneration()),
                intent.parametersDigest());
        long issued = clock.get();
        long expiry = issued + Duration.ofSeconds(2).toNanos();
        String nonce = "nonce-" + grantId;
        String actionId = "user-action-" + grantId;
        String digest = AuthorizationGrantValidator.computeIntentDigest(
                binding, grantId, nonce, actionId, issued, expiry);
        return new AuthorizationGrantValidator.AuthorizationGrant(
                grantId, nonce, actionId, binding, digest, issued, expiry);
    }

    private record Fixture(
            AtomicLong clock, AtomicLong session, AtomicLong snapshotCapture, AtomicLong snapshotSession,
            AtomicReference<String> snapshotMode, SessionUncertaintyLatch latch,
            CommandAdmissionQueue queue, AuthorizationGrantValidator grants,
            StopTargetValidator validator,
            Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier,
            CommandAdmissionService service) { }

    private static void check(boolean condition, String message) {
        checks++;
        if (!condition) throw new AssertionError(message);
    }
}
