package domain.command;

import java.util.Objects;

/**
 * Narrow package-bridge allowing the desktop prototype's armed session controller
 * to mint single-use, short-lived grants bound to an exact command intent.
 */
public final class TrustedUiGrantIssuer {
    private TrustedUiGrantIssuer() {}

    public static AuthorizationGrantValidator.AuthorizationGrant issueGrant(
            CommandAdmissionQueue.Intent intent,
            String grantId,
            String actionNonce,
            String userActionId,
            long issuedAtMonotonicNanos,
            long expiresAtMonotonicNanos) {
        Objects.requireNonNull(intent, "intent");
        AuthorizationGrantValidator.CommandKind kind =
                intent.kind() == CommandAdmissionQueue.Kind.FUNCTION_STOP
                        ? AuthorizationGrantValidator.CommandKind.FUNCTION_STOP
                        : AuthorizationGrantValidator.CommandKind.ACTIVATE;
        StopTargetValidator.TargetRef target = new StopTargetValidator.TargetRef(
                intent.targetId(), intent.targetSnapshotId(), intent.targetGeneration());
        AuthorizationGrantValidator.CommandBinding binding =
                new AuthorizationGrantValidator.CommandBinding(
                        intent.schemaVersion(), intent.commandId(), kind, target, intent.parametersDigest());
        String digest = AuthorizationGrantValidator.computeIntentDigest(
                binding, grantId, actionNonce, userActionId,
                issuedAtMonotonicNanos, expiresAtMonotonicNanos);
        return new AuthorizationGrantValidator.AuthorizationGrant(
                grantId, actionNonce, userActionId, binding, digest,
                issuedAtMonotonicNanos, expiresAtMonotonicNanos);
    }
}
