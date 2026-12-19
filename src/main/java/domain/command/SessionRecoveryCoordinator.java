package domain.command;

import java.util.List;
import java.util.Objects;
import java.util.function.LongSupplier;
import java.util.function.Supplier;

/**
 * Coordinates explicit, fail-closed recovery after uncertain adapter outcomes.
 * The confirmation callback belongs to the trusted UI: it must present all
 * unresolved outcomes and return true only after a deliberate user action.
 */
public final class SessionRecoveryCoordinator {
    public enum Rejection {
        NOT_LATCHED,
        RECOVERY_IN_PROGRESS,
        UNRESOLVED_OUTCOME_MISSING,
        BRIDGE_SESSION_UNAVAILABLE,
        SESSION_NOT_REESTABLISHED,
        SESSION_CHANGED_DURING_RECOVERY,
        SNAPSHOT_UNAVAILABLE,
        SNAPSHOT_INVALID,
        USER_CONFIRMATION_REQUIRED,
        USER_DECLINED,
        USER_CONFIRMATION_FAILED,
        RECOVERY_INTERRUPTED,
        RECOVERY_FAILED
    }

    @FunctionalInterface
    public interface ExplicitUserConfirmation {
        /** Present every unresolved outcome and return true only after explicit user approval. */
        boolean confirm(List<SessionUncertaintyLatch.UnresolvedOutcome> outcomes);
    }

    public record RecoveryResult(
            boolean recovered,
            Rejection rejection,
            long sessionGeneration,
            List<String> cancelledCommandIds) {
        public RecoveryResult {
            cancelledCommandIds = List.copyOf(cancelledCommandIds);
            if (recovered == (rejection != null)) {
                throw new IllegalArgumentException("Recovery result must contain either success or a rejection");
            }
        }
    }

    private final SessionUncertaintyLatch latch;
    private final CommandAdmissionQueue queue;
    private final StopTargetValidator targetValidator;
    private final Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier;
    private final LongSupplier bridgeSessionGenerationSupplier;

    public SessionRecoveryCoordinator(
            SessionUncertaintyLatch latch,
            CommandAdmissionQueue queue,
            StopTargetValidator targetValidator,
            Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier,
            LongSupplier bridgeSessionGenerationSupplier) {
        this.latch = Objects.requireNonNull(latch, "latch");
        this.queue = Objects.requireNonNull(queue, "queue");
        this.targetValidator = Objects.requireNonNull(targetValidator, "targetValidator");
        this.snapshotSupplier = Objects.requireNonNull(snapshotSupplier, "snapshotSupplier");
        this.bridgeSessionGenerationSupplier =
                Objects.requireNonNull(bridgeSessionGenerationSupplier, "bridgeSessionGenerationSupplier");
    }

    public RecoveryResult recover(ExplicitUserConfirmation confirmation) {
        if (!latch.isLatched()) return reject(Rejection.NOT_LATCHED, -1L, List.of());
        if (!latch.beginRecovery()) return reject(Rejection.RECOVERY_IN_PROGRESS, -1L, List.of());

        long sessionGeneration = -1L;
        try {
            List<SessionUncertaintyLatch.UnresolvedOutcome> unresolved = latch.unresolvedOutcomes();
            if (unresolved.isEmpty()) return fail(Rejection.UNRESOLVED_OUTCOME_MISSING, sessionGeneration);

            try {
                sessionGeneration = bridgeSessionGenerationSupplier.getAsLong();
            } catch (RuntimeException unavailable) {
                return fail(Rejection.BRIDGE_SESSION_UNAVAILABLE, sessionGeneration);
            }
            if (sessionGeneration < 0) {
                return fail(Rejection.BRIDGE_SESSION_UNAVAILABLE, sessionGeneration);
            }
            boolean sourceSessionStillActive = false;
            for (SessionUncertaintyLatch.UnresolvedOutcome outcome : unresolved) {
                if (sessionGeneration == outcome.bridgeSessionGeneration()) {
                    sourceSessionStillActive = true;
                    break;
                }
            }
            if (sourceSessionStillActive) {
                return fail(Rejection.SESSION_NOT_REESTABLISHED, sessionGeneration);
            }

            StopTargetValidator.DiscoverySnapshot snapshot = readSnapshot();
            if (snapshot == null) return fail(Rejection.SNAPSHOT_UNAVAILABLE, sessionGeneration);
            if (!targetValidator.validateDiscoverySnapshot(snapshot, sessionGeneration).accepted()) {
                return fail(Rejection.SNAPSHOT_INVALID, sessionGeneration);
            }
            if (confirmation == null) {
                return fail(Rejection.USER_CONFIRMATION_REQUIRED, sessionGeneration);
            }

            final boolean approved;
            try {
                approved = confirmation.confirm(unresolved);
            } catch (RuntimeException presentationOrConfirmationFailure) {
                return fail(Rejection.USER_CONFIRMATION_FAILED, sessionGeneration);
            }
            if (!approved) return fail(Rejection.USER_DECLINED, sessionGeneration);
            if (!latch.isRecoveryInProgress()) {
                return reject(Rejection.RECOVERY_INTERRUPTED, sessionGeneration, List.of());
            }

            final long confirmedSession;
            try {
                confirmedSession = bridgeSessionGenerationSupplier.getAsLong();
            } catch (RuntimeException unavailable) {
                return fail(Rejection.BRIDGE_SESSION_UNAVAILABLE, sessionGeneration);
            }
            if (confirmedSession < 0) {
                return fail(Rejection.BRIDGE_SESSION_UNAVAILABLE, confirmedSession);
            }
            if (confirmedSession != sessionGeneration) {
                return fail(Rejection.SESSION_CHANGED_DURING_RECOVERY, confirmedSession);
            }

            StopTargetValidator.DiscoverySnapshot confirmedSnapshot = readSnapshot();
            if (confirmedSnapshot == null) {
                return fail(Rejection.SNAPSHOT_UNAVAILABLE, confirmedSession);
            }
            if (!targetValidator.validateDiscoverySnapshot(confirmedSnapshot, confirmedSession).accepted()) {
                return fail(Rejection.SNAPSHOT_INVALID, confirmedSession);
            }
            if (!latch.isRecoveryInProgress()) {
                return reject(Rejection.RECOVERY_INTERRUPTED, confirmedSession, List.of());
            }

            List<String> cancelled = queue.cancelStaleSessionCommands(confirmedSession);

            // Queue cancellation is bounded but synchronized; revalidate both
            // snapshot freshness and session identity after that variable-latency step.
            if (!targetValidator.validateDiscoverySnapshot(confirmedSnapshot, confirmedSession).accepted()) {
                return fail(Rejection.SNAPSHOT_INVALID, confirmedSession, cancelled);
            }
            final long finalSession;
            try {
                finalSession = bridgeSessionGenerationSupplier.getAsLong();
            } catch (RuntimeException unavailable) {
                return fail(Rejection.BRIDGE_SESSION_UNAVAILABLE, confirmedSession, cancelled);
            }
            if (finalSession < 0) {
                return fail(Rejection.BRIDGE_SESSION_UNAVAILABLE, finalSession, cancelled);
            }
            if (finalSession != confirmedSession) {
                return fail(Rejection.SESSION_CHANGED_DURING_RECOVERY, finalSession, cancelled);
            }
            if (!latch.isRecoveryInProgress()) {
                return reject(Rejection.RECOVERY_INTERRUPTED, finalSession, cancelled);
            }
            if (!latch.completeRecovery()) {
                return reject(Rejection.RECOVERY_INTERRUPTED, finalSession, cancelled);
            }
            return new RecoveryResult(true, null, finalSession, cancelled);
        } catch (RuntimeException unexpected) {
            return fail(Rejection.RECOVERY_FAILED, sessionGeneration);
        }
    }

    private StopTargetValidator.DiscoverySnapshot readSnapshot() {
        try {
            return snapshotSupplier.get();
        } catch (RuntimeException unavailable) {
            return null;
        }
    }

    private RecoveryResult fail(Rejection rejection, long sessionGeneration) {
        return fail(rejection, sessionGeneration, List.of());
    }

    private RecoveryResult fail(
            Rejection rejection, long sessionGeneration, List<String> cancelled) {
        latch.abortRecovery();
        return reject(rejection, sessionGeneration, cancelled);
    }

    private static RecoveryResult reject(
            Rejection rejection, long sessionGeneration, List<String> cancelled) {
        return new RecoveryResult(false, Objects.requireNonNull(rejection, "rejection"),
                sessionGeneration, cancelled);
    }
}
