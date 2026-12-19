package domain.command;

import domain.adapter.CommandAdapter;
import java.util.Objects;
import java.util.function.LongSupplier;
import java.util.function.Supplier;

/** Typed facade binding one supplied authorization grant to one queued intent. */
public final class CommandAdmissionService {
    private final StopTargetValidator targetValidator;
    private final AuthorizationGrantValidator grantValidator;
    private final Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier;
    private final LongSupplier bridgeSessionGenerationSupplier;
    private final CommandAdmissionQueue queue;
    private final CommandDispatchGate dispatchGate;
    private final SessionUncertaintyLatch uncertaintyLatch;
    private final SessionRecoveryCoordinator recoveryCoordinator;

    public CommandAdmissionService(
            StopTargetValidator targetValidator,
            AuthorizationGrantValidator grantValidator,
            Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier,
            LongSupplier bridgeSessionGenerationSupplier) {
        this(targetValidator, grantValidator, snapshotSupplier, bridgeSessionGenerationSupplier,
                new SessionUncertaintyLatch(), new CommandAdmissionQueue());
    }

    /**
     * Shares only the latch across service reconstruction. Use the six-argument
     * overload with the same queue as well when recovery must cancel prior pending work.
     */
    public CommandAdmissionService(
            StopTargetValidator targetValidator,
            AuthorizationGrantValidator grantValidator,
            Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier,
            LongSupplier bridgeSessionGenerationSupplier,
            SessionUncertaintyLatch uncertaintyLatch) {
        this(targetValidator, grantValidator, snapshotSupplier, bridgeSessionGenerationSupplier,
                uncertaintyLatch, new CommandAdmissionQueue());
    }

    /**
     * Share both latch and queue with the lifecycle owner when reconstructing
     * the facade after reconnect; recovery must still see and cancel stale work.
     */
    public CommandAdmissionService(
            StopTargetValidator targetValidator,
            AuthorizationGrantValidator grantValidator,
            Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier,
            LongSupplier bridgeSessionGenerationSupplier,
            SessionUncertaintyLatch uncertaintyLatch,
            CommandAdmissionQueue queue) {
        this.targetValidator = Objects.requireNonNull(targetValidator, "targetValidator");
        this.grantValidator = Objects.requireNonNull(grantValidator, "grantValidator");
        this.snapshotSupplier = Objects.requireNonNull(snapshotSupplier, "snapshotSupplier");
        this.bridgeSessionGenerationSupplier =
                Objects.requireNonNull(bridgeSessionGenerationSupplier, "bridgeSessionGenerationSupplier");
        this.uncertaintyLatch = Objects.requireNonNull(uncertaintyLatch, "uncertaintyLatch");
        this.queue = Objects.requireNonNull(queue, "queue");
        this.dispatchGate = new CommandDispatchGate(
                this.targetValidator, this.snapshotSupplier, this.bridgeSessionGenerationSupplier,
                this.targetValidator::monotonicNow, this.uncertaintyLatch);
        this.recoveryCoordinator = new SessionRecoveryCoordinator(
                this.uncertaintyLatch, this.queue, this.targetValidator, this.snapshotSupplier,
                this.bridgeSessionGenerationSupplier);
    }

    /** Submit one intent with the grant supplied for that exact user action. */
    public CommandAdmissionQueue.Submission submit(
            CommandAdmissionQueue.Intent intent,
            AuthorizationGrantValidator.AuthorizationGrant grant) {
        ValidatedAdmissionPolicy policy = new ValidatedAdmissionPolicy(
                targetValidator, grantValidator, snapshotSupplier, ignored -> grant,
                bridgeSessionGenerationSupplier, uncertaintyLatch);
        return queue.submit(intent, policy);
    }

    /** Dispatches the next queued command only after the private dispatch gate accepts it. */
    public CommandDispatchGate.DispatchResult dispatchNext(CommandAdapter adapter) {
        if (adapter == null) {
            return CommandDispatchGate.DispatchResult.reject(CommandDispatchGate.Rejection.ADAPTER_UNAVAILABLE);
        }
        CommandAdmissionQueue.QueuedCommand next = queue.pollNext();
        if (next == null) {
            return CommandDispatchGate.DispatchResult.reject(CommandDispatchGate.Rejection.NO_PENDING_COMMAND);
        }
        return dispatchGate.dispatch(next, adapter);
    }

    CommandAdmissionQueue.QueuedCommand pollNext() {
        return queue.pollNext();
    }

    /** Explicitly recover only after the trusted UI presents the unresolved outcome and confirms. */
    public SessionRecoveryCoordinator.RecoveryResult recoverSession(
            SessionRecoveryCoordinator.ExplicitUserConfirmation confirmation) {
        return recoveryCoordinator.recover(confirmation);
    }

    public int size() {
        return queue.size();
    }
}
