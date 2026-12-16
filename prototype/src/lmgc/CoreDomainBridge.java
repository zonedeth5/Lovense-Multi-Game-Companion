package lmgc;

import domain.adapter.CommandAdapter;
import domain.command.AuthorizationGrantValidator;
import domain.command.CommandAdmissionQueue;
import domain.command.CommandAdmissionService;
import domain.command.CommandDispatchGate;
import domain.command.SessionRecoveryCoordinator;
import domain.command.SessionUncertaintyLatch;
import domain.command.StopTargetValidator;
import domain.command.TrustedUiGrantIssuer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Duration;
import java.util.List;
import java.util.Objects;
import java.util.concurrent.atomic.AtomicLong;
import java.util.function.LongSupplier;

/**
 * Bridges the prototype's Governor to the repository's verified domain.command
 * safety core (CommandAdmissionService, StopTargetValidator, AuthorizationGrantValidator,
 * CommandDispatchGate, SessionUncertaintyLatch, and SessionRecoveryCoordinator).
 */
public final class CoreDomainBridge {
    private final LongSupplier nanoClock;
    private final StopTargetValidator targetValidator;
    private final AuthorizationGrantValidator grantValidator;
    private final SessionUncertaintyLatch uncertaintyLatch;
    private final CommandAdmissionQueue queue;
    private final CommandAdmissionService service;
    private final AtomicLong commandSeq = new AtomicLong();
    private final AtomicLong snapshotSeq = new AtomicLong();

    private volatile long bridgeSessionGeneration = 1L;
    private volatile StopTargetValidator.DiscoverySnapshot currentSnapshot;

    public CoreDomainBridge(LongSupplier nanoClock) {
        this.nanoClock = Objects.requireNonNull(nanoClock, "nanoClock");
        this.targetValidator = new StopTargetValidator(
                Duration.ofMillis(Governor.HEALTH_STALE_MS), this.nanoClock);
        this.grantValidator = new AuthorizationGrantValidator(
                AuthorizationGrantValidator.DEFAULT_GRANT_LIFETIME,
                this.nanoClock,
                new AuthorizationGrantValidator.ReplayRegistry());
        this.uncertaintyLatch = new SessionUncertaintyLatch();
        this.queue = new CommandAdmissionQueue();
        this.service = new CommandAdmissionService(
                this.targetValidator,
                this.grantValidator,
                () -> this.currentSnapshot,
                () -> this.bridgeSessionGeneration,
                this.uncertaintyLatch,
                this.queue);
    }

    public synchronized void rotateSession() {
        bridgeSessionGeneration++;
        currentSnapshot = null;
    }

    public synchronized void updateDiscovery(List<String> toyIds) {
        long gen = snapshotSeq.incrementAndGet();
        currentSnapshot = new StopTargetValidator.DiscoverySnapshot(
                "snap-" + gen,
                gen,
                nanoClock.getAsLong(),
                toyIds == null ? List.of() : List.copyOf(toyIds),
                bridgeSessionGeneration);
    }

    public synchronized String primaryTargetId() {
        StopTargetValidator.DiscoverySnapshot snap = currentSnapshot;
        if (snap == null || snap.toyIds() == null || snap.toyIds().isEmpty()) {
            return null;
        }
        return snap.toyIds().get(0);
    }

    public boolean isUncertain() {
        return uncertaintyLatch.isLatched();
    }

    public List<SessionUncertaintyLatch.UnresolvedOutcome> unresolvedOutcomes() {
        return uncertaintyLatch.unresolvedOutcomes();
    }

    public synchronized CommandDispatchGate.DispatchResult admitAndDispatch(
            CommandAdmissionQueue.Kind kind,
            String targetId,
            String paramsJson,
            CommandAdapter adapter) {
        StopTargetValidator.DiscoverySnapshot snap = currentSnapshot;
        if (snap == null) {
            return new CommandDispatchGate.DispatchResult(
                    false, CommandDispatchGate.Rejection.SNAPSHOT_UNAVAILABLE, null);
        }
        if (targetId == null || targetId.isBlank()) {
            return new CommandDispatchGate.DispatchResult(
                    false, CommandDispatchGate.Rejection.TARGET_REJECTED, null);
        }
        long seq = commandSeq.incrementAndGet();
        String cmdId = "cmd-" + seq;
        String grantId = "grant-" + seq;
        String nonce = "nonce-" + seq;
        String actionId = "user-act-" + seq;
        long now = nanoClock.getAsLong();
        long expires = now + AuthorizationGrantValidator.DEFAULT_GRANT_LIFETIME.toNanos();

        CommandAdmissionQueue.Intent intent = new CommandAdmissionQueue.Intent(
                "v1",
                cmdId,
                kind,
                targetId,
                snap.snapshotId(),
                snap.generation(),
                sha256Hex(paramsJson == null ? "" : paramsJson));
        AuthorizationGrantValidator.AuthorizationGrant grant = TrustedUiGrantIssuer.issueGrant(
                intent, grantId, nonce, actionId, now, expires);

        CommandAdmissionQueue.Submission submission = service.submit(intent, grant);
        if (!submission.accepted()) {
            return new CommandDispatchGate.DispatchResult(
                    false,
                    uncertaintyLatch.blocks(kind)
                            ? CommandDispatchGate.Rejection.SESSION_UNCERTAIN
                            : CommandDispatchGate.Rejection.TARGET_REJECTED,
                    null);
        }
        return service.dispatchNext(adapter);
    }

    public synchronized SessionRecoveryCoordinator.RecoveryResult recoverSession(
            SessionRecoveryCoordinator.ExplicitUserConfirmation confirmation) {
        return service.recoverSession(confirmation);
    }

    public int pendingInCoreQueue() {
        return service.size();
    }

    static String sha256Hex(String input) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] bytes = md.digest(input.getBytes(StandardCharsets.UTF_8));
            char[] hex = "0123456789abcdef".toCharArray();
            char[] out = new char[bytes.length * 2];
            for (int i = 0; i < bytes.length; i++) {
                int v = bytes[i] & 0xff;
                out[i * 2] = hex[v >>> 4];
                out[i * 2 + 1] = hex[v & 0x0f];
            }
            return new String(out);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-256 required", e);
        }
    }
}
