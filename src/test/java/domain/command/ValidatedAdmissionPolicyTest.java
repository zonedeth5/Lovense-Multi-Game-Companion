package domain.command;

import java.time.Duration;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;

public final class ValidatedAdmissionPolicyTest {
    private static int checks;

    public static void main(String[] args) {
        validatesTargetAndConsumesExactGrantOnce();
        staleTargetDoesNotConsumeGrant();
        mismatchedGrantDoesNotEnterQueue();
        invalidSessionDoesNotConsumeGrant();
        System.out.println("PASS: " + checks + " assertions across 4 validated admission scenarios");
    }

    private static void validatesTargetAndConsumesExactGrantOnce() {
        AtomicLong clock = new AtomicLong(1_000_000_000L);
        var snapshot = snapshot(clock.get());
        var intent = intent("cmd-1", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-1");
        var binding = binding(intent);
        var grant = grant(binding, "grant-1", clock.get(), clock.get() + 1_000_000_000L);
        var validator = grantValidator(clock);
        var policy = policy(clock, snapshot, grant, validator, 7);
        var queue = new CommandAdmissionQueue(policy);
        var result = queue.submit(intent);
        check(result.accepted(), "valid explicit target and exact grant should be admitted");
        check(result.queuedCommand().receipt().grantId().equals("grant-1"), "receipt binds consumed grant");
        check(result.queuedCommand().receipt().bridgeSessionGeneration() == 7, "receipt binds bridge session");
        check(result.queuedCommand().receipt().grantExpiresAtMonotonicNanos() == grant.expiresAtMonotonicNanos(),
                "receipt carries grant expiry");
        expect(AuthorizationGrantValidator.Rejection.GRANT_ALREADY_CONSUMED,
                validator.validateAndConsume(grant, binding));
    }

    private static void staleTargetDoesNotConsumeGrant() {
        AtomicLong clock = new AtomicLong(10_000_000_000L);
        var intent = intent("cmd-2", CommandAdmissionQueue.Kind.ACTIVATE, "toy-1");
        var binding = binding(intent);
        var grant = grant(binding, "grant-2", clock.get(), clock.get() + 1_000_000_000L);
        var validator = grantValidator(clock);
        var current = new AtomicReference<>(snapshot(clock.get() - Duration.ofSeconds(5).toNanos()));
        var policy = new ValidatedAdmissionPolicy(new StopTargetValidator(Duration.ofSeconds(5), clock::get),
                validator, current::get, ignored -> grant, () -> 2);
        var denied = new CommandAdmissionQueue(policy).submit(intent);
        check(!denied.accepted(), "stale discovery snapshot must reject admission");
        current.set(snapshot(clock.get()));
        var accepted = new CommandAdmissionQueue(policy).submit(intent);
        check(accepted.accepted(), "target rejection must not consume the still-valid grant");
    }

    private static void mismatchedGrantDoesNotEnterQueue() {
        AtomicLong clock = new AtomicLong(20_000_000_000L);
        var intent = intent("cmd-3", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-1");
        var wrongBinding = new AuthorizationGrantValidator.CommandBinding("v1", "different-command",
                AuthorizationGrantValidator.CommandKind.FUNCTION_STOP, target(), intent.parametersDigest());
        var grant = grant(wrongBinding, "grant-3", clock.get(), clock.get() + 1_000_000_000L);
        var policy = policy(clock, snapshot(clock.get()), grant, grantValidator(clock), 3);
        var result = new CommandAdmissionQueue(policy).submit(intent);
        check(!result.accepted(), "grant bound to another command must reject");
        check(result.rejection() == CommandAdmissionQueue.Rejection.ADMISSION_DENIED,
                "policy denial has stable queue rejection");
    }

    private static void invalidSessionDoesNotConsumeGrant() {
        AtomicLong clock = new AtomicLong(30_000_000_000L);
        var intent = intent("cmd-4", CommandAdmissionQueue.Kind.ACTIVATE, "toy-1");
        var binding = binding(intent);
        var grant = grant(binding, "grant-4", clock.get(), clock.get() + 1_000_000_000L);
        var validator = grantValidator(clock);
        var policy = policy(clock, snapshot(clock.get()), grant, validator, -1);
        var result = new CommandAdmissionQueue(policy).submit(intent);
        check(!result.accepted(), "invalid session generation must reject");
        expect(AuthorizationGrantValidator.Rejection.GRANT_ALREADY_CONSUMED,
                validator.validateAndConsume(grant, binding));
    }

    private static ValidatedAdmissionPolicy policy(AtomicLong clock,
            StopTargetValidator.DiscoverySnapshot snapshot,
            AuthorizationGrantValidator.AuthorizationGrant grant,
            AuthorizationGrantValidator validator, long session) {
        return new ValidatedAdmissionPolicy(new StopTargetValidator(Duration.ofSeconds(5), clock::get),
                validator, () -> snapshot, ignored -> grant, () -> session);
    }

    private static AuthorizationGrantValidator grantValidator(AtomicLong clock) {
        return new AuthorizationGrantValidator(Duration.ofSeconds(5), clock::get,
                new AuthorizationGrantValidator.ReplayRegistry());
    }

    private static StopTargetValidator.DiscoverySnapshot snapshot(long capturedAt) {
        return new StopTargetValidator.DiscoverySnapshot("snapshot-1", 1, capturedAt, java.util.List.of("toy-1"));
    }

    private static StopTargetValidator.TargetRef target() {
        return new StopTargetValidator.TargetRef("toy-1", "snapshot-1", 1);
    }

    private static CommandAdmissionQueue.Intent intent(String id, CommandAdmissionQueue.Kind kind, String toy) {
        return new CommandAdmissionQueue.Intent("v1", id, kind, toy, "snapshot-1", 1, "b".repeat(64));
    }

    private static AuthorizationGrantValidator.CommandBinding binding(CommandAdmissionQueue.Intent intent) {
        var kind = intent.kind() == CommandAdmissionQueue.Kind.ACTIVATE
                ? AuthorizationGrantValidator.CommandKind.ACTIVATE
                : AuthorizationGrantValidator.CommandKind.FUNCTION_STOP;
        return new AuthorizationGrantValidator.CommandBinding(intent.schemaVersion(), intent.commandId(), kind,
                new StopTargetValidator.TargetRef(intent.targetId(), intent.targetSnapshotId(), intent.targetGeneration()),
                intent.parametersDigest());
    }

    private static AuthorizationGrantValidator.AuthorizationGrant grant(
            AuthorizationGrantValidator.CommandBinding binding, String id, long issued, long expires) {
        String nonce = "nonce-" + id;
        String action = "action-" + id;
        String digest = AuthorizationGrantValidator.computeIntentDigest(binding, id, nonce, action, issued, expires);
        return new AuthorizationGrantValidator.AuthorizationGrant(id, nonce, action, binding, digest, issued, expires);
    }

    private static void expect(AuthorizationGrantValidator.Rejection expected,
                               AuthorizationGrantValidator.ValidationResult actual) {
        check(!actual.accepted() && actual.rejection() == expected, "expected grant rejection " + expected);
    }

    private static void check(boolean condition, String message) {
        checks++;
        if (!condition) throw new AssertionError(message);
    }
}
