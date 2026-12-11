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
    private final CommandAdmissionQueue queue = new CommandAdmissionQueue();
    private final CommandDispatchGate dispatchGate;
    private final SessionUncertaintyLatch uncertaintyLatch;

    public CommandAdmissionService(
            StopTargetValidator targetValidator,
            AuthorizationGrantValidator grantValidator,
            Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier,
            LongSupplier bridgeSessionGenerationSupplier) {
        this(targetValidator, grantValidator, snapshotSupplier, bridgeSessionGenerationSupplier,
                new SessionUncertaintyLatch());
    }

    /** Reuse the same latch instance when reconstructing this service after reconnect. */
    public CommandAdmissionService(
            StopTargetValidator targetValidator,
            AuthorizationGrantValidator grantValidator,
            Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier,
            LongSupplier bridgeSessionGenerationSupplier,
            SessionUncertaintyLatch uncertaintyLatch) {
        this.targetValidator = Objects.requireNonNull(targetValidator, "targetValidator");
        this.grantValidator = Objects.requireNonNull(grantValidator, "grantValidator");
        this.snapshotSupplier = Objects.requireNonNull(snapshotSupplier, "snapshotSupplier");
        this.bridgeSessionGenerationSupplier =
                Objects.requireNonNull(bridgeSessionGenerationSupplier, "bridgeSessionGenerationSupplier");
        this.uncertaintyLatch = Objects.requireNonNull(uncertaintyLatch, "uncertaintyLatch");
        this.dispatchGate = new CommandDispatchGate(
                this.targetValidator, this.snapshotSupplier, this.bridgeSessionGenerationSupplier,
                this.targetValidator::monotonicNow, this.uncertaintyLatch);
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

    public int size() {
        return queue.size();
    }
}
