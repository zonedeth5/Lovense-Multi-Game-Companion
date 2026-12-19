package domain.command;

import java.util.Objects;
import java.util.function.Function;
import java.util.function.LongSupplier;
import java.util.function.Supplier;

/**
 * Admission policy that validates the current explicit discovery target and
 * atomically consumes a grant bound to the exact command before queue entry.
 */
public final class ValidatedAdmissionPolicy implements CommandAdmissionQueue.AdmissionPolicy {
    private final StopTargetValidator targetValidator;
    private final AuthorizationGrantValidator grantValidator;
    private final Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier;
    private final Function<CommandAdmissionQueue.Intent, AuthorizationGrantValidator.AuthorizationGrant> grantSupplier;
    private final LongSupplier bridgeSessionGenerationSupplier;
    private final SessionUncertaintyLatch uncertaintyLatch;

    public ValidatedAdmissionPolicy(
            StopTargetValidator targetValidator,
            AuthorizationGrantValidator grantValidator,
            Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier,
            Function<CommandAdmissionQueue.Intent, AuthorizationGrantValidator.AuthorizationGrant> grantSupplier,
            LongSupplier bridgeSessionGenerationSupplier) {
        this(targetValidator, grantValidator, snapshotSupplier, grantSupplier,
                bridgeSessionGenerationSupplier, new SessionUncertaintyLatch());
    }

    public ValidatedAdmissionPolicy(
            StopTargetValidator targetValidator,
            AuthorizationGrantValidator grantValidator,
            Supplier<StopTargetValidator.DiscoverySnapshot> snapshotSupplier,
            Function<CommandAdmissionQueue.Intent, AuthorizationGrantValidator.AuthorizationGrant> grantSupplier,
            LongSupplier bridgeSessionGenerationSupplier,
            SessionUncertaintyLatch uncertaintyLatch) {
        this.targetValidator = Objects.requireNonNull(targetValidator, "targetValidator");
        this.grantValidator = Objects.requireNonNull(grantValidator, "grantValidator");
        this.snapshotSupplier = Objects.requireNonNull(snapshotSupplier, "snapshotSupplier");
        this.grantSupplier = Objects.requireNonNull(grantSupplier, "grantSupplier");
        this.bridgeSessionGenerationSupplier =
                Objects.requireNonNull(bridgeSessionGenerationSupplier, "bridgeSessionGenerationSupplier");
        this.uncertaintyLatch = Objects.requireNonNull(uncertaintyLatch, "uncertaintyLatch");
    }

    @Override
    public CommandAdmissionQueue.AdmissionReceipt admit(CommandAdmissionQueue.Intent intent) {
        if (intent == null || uncertaintyLatch.blocks(intent.kind())) return null;

        final StopTargetValidator.DiscoverySnapshot snapshot;
        final AuthorizationGrantValidator.AuthorizationGrant grant;
        final long bridgeSessionGeneration;
        try {
            snapshot = snapshotSupplier.get();
            grant = grantSupplier.apply(intent);
            bridgeSessionGeneration = bridgeSessionGenerationSupplier.getAsLong();
        } catch (RuntimeException unavailable) {
            return null;
        }
        if (snapshot == null || grant == null || bridgeSessionGeneration < 0) return null;
        if (snapshot.bridgeSessionGeneration() != bridgeSessionGeneration) return null;

        StopTargetValidator.TargetRef target = new StopTargetValidator.TargetRef(
                intent.targetId(), intent.targetSnapshotId(), intent.targetGeneration());
        try {
            if (!targetValidator.validate(target, snapshot).accepted()) return null;
        } catch (RuntimeException validationFailure) {
            return null;
        }

        AuthorizationGrantValidator.CommandKind kind =
                intent.kind() == CommandAdmissionQueue.Kind.FUNCTION_STOP
                        ? AuthorizationGrantValidator.CommandKind.FUNCTION_STOP
                        : AuthorizationGrantValidator.CommandKind.ACTIVATE;
        AuthorizationGrantValidator.CommandBinding binding =
                new AuthorizationGrantValidator.CommandBinding("v1", intent.commandId(),
                        kind, target, intent.parametersDigest());
        if (uncertaintyLatch.blocks(intent.kind())) return null;
        AuthorizationGrantValidator.ValidationResult authorization =
                grantValidator.validateAndConsume(grant, binding);
        if (!authorization.accepted()) return null;

        return new CommandAdmissionQueue.AdmissionReceipt(
                intent.commandId(), CommandAdmissionQueue.commandBindingDigest(intent),
                grant.intentDigest(), grant.grantId(),
                intent.targetSnapshotId(), intent.targetGeneration(),
                grant.expiresAtMonotonicNanos(), bridgeSessionGeneration);
    }
}
