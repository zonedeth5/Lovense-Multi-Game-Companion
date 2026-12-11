package domain.command;

import java.time.Duration;
import java.util.Objects;
import java.util.function.LongSupplier;
import java.util.function.Supplier;

/**
 * Typed scheduler admission boundary. It validates the current explicit target
 * and consumes the exact-action grant before the command can enter the queue.
 * This in-process gate is not proof that a trusted UI captured human consent.
 */
public final class CommandAdmissionService {
    private final StopTargetValidator targetValidator;
    private final AuthorizationGrantValidator grantValidator;
    private final Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier;
    private final LongSupplier bridgeSessionGenerationSupplier;
    private final CommandAdmissionQueue queue = new CommandAdmissionQueue();

    public CommandAdmissionService(
            StopTargetValidator targetValidator,
            AuthorizationGrantValidator grantValidator,
            Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier,
            LongSupplier bridgeSessionGenerationSupplier) {
        this.targetValidator = Objects.requireNonNull(targetValidator, "targetValidator");
        this.grantValidator = Objects.requireNonNull(grantValidator, "grantValidator");
        this.snapshotSupplier = Objects.requireNonNull(snapshotSupplier, "snapshotSupplier");
        this.bridgeSessionGenerationSupplier =
                Objects.requireNonNull(bridgeSessionGenerationSupplier, "bridgeSessionGenerationSupplier");
    }

    /** Submit one intent with the grant supplied for that exact user action. */
    public CommandAdmissionQueue.Submission submit(
            CommandAdmissionQueue.Intent intent,
            AuthorizationGrantValidator.AuthorizationGrant grant) {
        return queue.submit(intent, candidate -> admit(candidate, grant));
    }

    public CommandAdmissionQueue.QueuedCommand pollNext() {
        return queue.pollNext();
    }

    public int size() {
        return queue.size();
    }

    private CommandAdmissionQueue.AdmissionReceipt admit(
            CommandAdmissionQueue.Intent intent,
            AuthorizationGrantValidator.AuthorizationGrant grant) {
        if (intent == null || grant == null) return null;

        final StopTargetValidator.DiscoverySnapshot snapshot;
        final long bridgeSessionGeneration;
        try {
            snapshot = snapshotSupplier.get();
            bridgeSessionGeneration = bridgeSessionGenerationSupplier.getAsLong();
        } catch (RuntimeException unavailable) {
            return null;
        }
        if (snapshot == null || bridgeSessionGeneration < 0) return null;

        StopTargetValidator.TargetRef target =
                new StopTargetValidator.TargetRef(intent.targetId(), intent.targetSnapshotId(),
                        intent.targetGeneration());
        try {
            if (!targetValidator.validate(target, snapshot).accepted()) return null;
        } catch (RuntimeException validationFailure) {
            return null;
        }

        AuthorizationGrantValidator.CommandKind commandKind =
                intent.kind() == CommandAdmissionQueue.Kind.FUNCTION_STOP
                        ? AuthorizationGrantValidator.CommandKind.FUNCTION_STOP
                        : AuthorizationGrantValidator.CommandKind.ACTIVATE;
        AuthorizationGrantValidator.CommandBinding binding =
                new AuthorizationGrantValidator.CommandBinding("v1", intent.commandId(),
                        commandKind, target, intent.parametersDigest());
        AuthorizationGrantValidator.ValidationResult authorization =
                grantValidator.validateAndConsume(grant, binding);
        if (!authorization.accepted()) return null;

        return new CommandAdmissionQueue.AdmissionReceipt(
                intent.commandId(), grant.intentDigest(), grant.grantId(),
                intent.targetSnapshotId(), intent.targetGeneration(),
                grant.expiresAtMonotonicNanos(), bridgeSessionGeneration);
    }
}
