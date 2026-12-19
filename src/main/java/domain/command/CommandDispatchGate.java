package domain.command;

import domain.adapter.CommandAdapter;
import java.util.Objects;
import java.util.function.LongSupplier;
import java.util.function.Supplier;

/**
 * Revalidates an admitted command immediately before the typed adapter call.
 * It never consumes or recreates an authorization grant.
 */
public final class CommandDispatchGate {
    public enum Rejection {
        COMMAND_MISSING,
        NO_PENDING_COMMAND,
        RECEIPT_MISSING,
        RECEIPT_MISMATCH,
        GRANT_EXPIRED,
        CLOCK_UNAVAILABLE,
        BRIDGE_SESSION_UNAVAILABLE,
        BRIDGE_SESSION_MISMATCH,
        SNAPSHOT_UNAVAILABLE,
        TARGET_REJECTED,
        ADAPTER_UNAVAILABLE,
        SESSION_UNCERTAIN
    }

    /** A denied result guarantees that the adapter was not invoked. */
    public record DispatchResult(
            boolean adapterInvoked,
            Rejection rejection,
            CommandAdapter.Outcome outcome) {
        public DispatchResult {
            if (adapterInvoked == (rejection != null) || adapterInvoked != (outcome != null)) {
                throw new IllegalArgumentException(
                        "Dispatch result must contain either a rejection or an invoked adapter outcome");
            }
        }

        static DispatchResult reject(Rejection reason) {
            return new DispatchResult(false, Objects.requireNonNull(reason, "reason"), null);
        }

        static DispatchResult invoked(CommandAdapter.Outcome outcome) {
            return new DispatchResult(true, null, Objects.requireNonNull(outcome, "outcome"));
        }
    }

    private final StopTargetValidator targetValidator;
    private final Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier;
    private final LongSupplier bridgeSessionGenerationSupplier;
    private final LongSupplier monotonicClock;
    private final SessionUncertaintyLatch uncertaintyLatch;

    public CommandDispatchGate(
            StopTargetValidator targetValidator,
            Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier,
            LongSupplier bridgeSessionGenerationSupplier,
            LongSupplier monotonicClock) {
        this(targetValidator, snapshotSupplier, bridgeSessionGenerationSupplier,
                monotonicClock, new SessionUncertaintyLatch());
    }

    public CommandDispatchGate(
            StopTargetValidator targetValidator,
            Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier,
            LongSupplier bridgeSessionGenerationSupplier,
            LongSupplier monotonicClock,
            SessionUncertaintyLatch uncertaintyLatch) {
        this.targetValidator = Objects.requireNonNull(targetValidator, "targetValidator");
        this.snapshotSupplier = Objects.requireNonNull(snapshotSupplier, "snapshotSupplier");
        this.bridgeSessionGenerationSupplier =
                Objects.requireNonNull(bridgeSessionGenerationSupplier, "bridgeSessionGenerationSupplier");
        this.monotonicClock = Objects.requireNonNull(monotonicClock, "monotonicClock");
        this.uncertaintyLatch = Objects.requireNonNull(uncertaintyLatch, "uncertaintyLatch");
    }

    /**
     * Revalidates receipt, expiry, session, and current target before invoking
     * the adapter. The caller must supply a command removed from the pending
     * queue; this method does not retry or reinsert rejected/uncertain commands.
     */
    public DispatchResult dispatch(
            CommandAdmissionQueue.QueuedCommand command,
            CommandAdapter adapter) {
        if (command == null) return DispatchResult.reject(Rejection.COMMAND_MISSING);
        if (adapter == null) return DispatchResult.reject(Rejection.ADAPTER_UNAVAILABLE);

        CommandAdmissionQueue.Intent intent = command.intent();
        CommandAdmissionQueue.AdmissionReceipt receipt = command.receipt();
        if (intent == null) return DispatchResult.reject(Rejection.COMMAND_MISSING);
        if (receipt == null) return DispatchResult.reject(Rejection.RECEIPT_MISSING);

        String expectedCommandDigest = CommandAdmissionQueue.commandBindingDigest(intent);
        if (expectedCommandDigest == null
                || !intent.commandId().equals(receipt.commandId())
                || !expectedCommandDigest.equals(receipt.commandBindingDigest())
                || !isSha256(receipt.bindingDigest())
                || !isCanonicalId(receipt.grantId())
                || !intent.targetSnapshotId().equals(receipt.targetSnapshotId())
                || intent.targetGeneration() != receipt.targetGeneration()
                || receipt.bridgeSessionGeneration() < 0) {
            return DispatchResult.reject(Rejection.RECEIPT_MISMATCH);
        }

        final StopTargetValidator.DiscoverySnapshot snapshot;
        if (uncertaintyLatch.blocks(intent.kind())) {
            return DispatchResult.reject(Rejection.SESSION_UNCERTAIN);
        }

        try {
            snapshot = snapshotSupplier.get();
        } catch (RuntimeException unavailable) {
            return DispatchResult.reject(Rejection.SNAPSHOT_UNAVAILABLE);
        }
        if (snapshot == null) return DispatchResult.reject(Rejection.SNAPSHOT_UNAVAILABLE);

        StopTargetValidator.TargetRef target = new StopTargetValidator.TargetRef(
                intent.targetId(), intent.targetSnapshotId(), intent.targetGeneration());
        try {
            StopTargetValidator.ValidationResult targetResult = targetValidator.validate(target, snapshot);
            if (!targetResult.accepted()) {
                return DispatchResult.reject(
                        targetResult.rejection() == StopTargetValidator.Rejection.TARGET_CLOCK_UNAVAILABLE
                                ? Rejection.CLOCK_UNAVAILABLE
                                : Rejection.TARGET_REJECTED);
            }
        } catch (RuntimeException validationFailure) {
            return DispatchResult.reject(Rejection.TARGET_REJECTED);
        }

        // Read session and time after potentially slow discovery refresh so the
        // final authorization checks are as close as possible to adapter entry.
        final long currentSession;
        try {
            currentSession = bridgeSessionGenerationSupplier.getAsLong();
        } catch (RuntimeException unavailable) {
            return DispatchResult.reject(Rejection.BRIDGE_SESSION_UNAVAILABLE);
        }
        if (currentSession < 0) return DispatchResult.reject(Rejection.BRIDGE_SESSION_UNAVAILABLE);
        if (currentSession != receipt.bridgeSessionGeneration()) {
            return DispatchResult.reject(Rejection.BRIDGE_SESSION_MISMATCH);
        }

        final long now;
        try {
            now = monotonicClock.getAsLong();
        } catch (RuntimeException unavailable) {
            return DispatchResult.reject(Rejection.CLOCK_UNAVAILABLE);
        }
        // Monotonic instants are signed; subtraction is wrap-safe for the
        // short, bounded grant lifetime used by this application.
        if (now - receipt.grantExpiresAtMonotonicNanos() >= 0) {
            return DispatchResult.reject(Rejection.GRANT_EXPIRED);
        }

        if (uncertaintyLatch.blocks(intent.kind())) {
            return DispatchResult.reject(Rejection.SESSION_UNCERTAIN);
        }

        try {
            CommandAdapter.Outcome outcome = adapter.dispatch(intent);
            if (outcome == null) {
                return invokedOutcome(CommandAdapter.Outcome.uncertain("ADAPTER_OUTCOME_MISSING"), intent, receipt);
            }
            return invokedOutcome(outcome, intent, receipt);
        } catch (RuntimeException ambiguousFailure) {
            // Invocation began; do not retry or claim that no bytes were sent.
            return invokedOutcome(
                    CommandAdapter.Outcome.uncertain("ADAPTER_EXCEPTION_AFTER_INVOCATION"), intent, receipt);
        }
    }

    private DispatchResult invokedOutcome(
            CommandAdapter.Outcome outcome,
            CommandAdmissionQueue.Intent intent,
            CommandAdmissionQueue.AdmissionReceipt receipt) {
        if (outcome.state() == CommandAdapter.DeliveryState.UNCERTAIN) {
            uncertaintyLatch.markUncertain(new SessionUncertaintyLatch.UnresolvedOutcome(
                    intent.commandId(), intent.kind(), receipt.bridgeSessionGeneration(), outcome.code()));
        }
        return DispatchResult.invoked(outcome);
    }

    private static boolean isSha256(String value) {
        return value != null && value.matches("[0-9a-f]{64}");
    }

    private static boolean isCanonicalId(String value) {
        return value != null && !value.isBlank() && value.length() <= 128
                && value.equals(value.strip())
                && value.codePoints().noneMatch(Character::isISOControl);
    }
}
