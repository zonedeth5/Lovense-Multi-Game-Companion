package domain.command;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicLong;

public final class AuthorizationGrantValidatorTest {
    private static int checks;

    public static void main(String[] args) throws Exception {
        rejectsMissingGrantAndBinding();
        acceptsExactCurrentBindingOnce();
        rejectsReplayOfConsumedGrant();
        rejectsEveryBindingDimensionMismatchWithoutConsuming();
        rejectsModifiedIntentDigest();
        rejectsMalformedGrantIdentifiersAndUnsupportedBinding();
        rejectsExpiredGrantAtExclusiveBoundary();
        acceptsImmediatelyBeforeExpiry();
        rejectsFutureIssuedGrant();
        rejectsOverlongAndInvalidGrantLifetimes();
        rejectsInvalidLifetimeConfiguration();
        sharedReplayRegistryRejectsCrossInstanceReuse();
        rejectsMonotonicClockRegression();
        concurrentConsumptionAllowsExactlyOneUse();
        rejectsWhenReplayCacheIsFullAndPrunesExpiredEntries();
        computesStableDomainSeparatedGrantDigest();
        System.out.println("PASS: " + checks + " assertions across 16 authorization-grant scenarios");
    }

    private static void rejectsMissingGrantAndBinding() {
        var clock = new AtomicLong(1_000_000_000L);
        var validator = validator(clock);
        expect(AuthorizationGrantValidator.Rejection.GRANT_MISSING,
                validator.validateAndConsume(null, binding()));
        var grant = grant(binding(), "grant-01", "nonce-01", "user-action-01", clock.get(), clock.get() + 1_000_000_000L);
        expect(AuthorizationGrantValidator.Rejection.COMMAND_BINDING_MISSING,
                validator.validateAndConsume(grant, null));
    }

    private static void acceptsExactCurrentBindingOnce() {
        var clock = new AtomicLong(1_000_000_000L);
        var validator = validator(clock);
        var expected = binding();
        var result = validator.validateAndConsume(
                grant(expected, "grant-02", "nonce-02", "user-action-02", clock.get(), clock.get() + 1_000_000_000L),
                expected);
        check(result.accepted(), "an exact, current, unconsumed grant should be accepted");
        check(result.rejection() == null, "accepted grant must not carry a rejection");
    }

    private static void rejectsReplayOfConsumedGrant() {
        var clock = new AtomicLong(1_000_000_000L);
        var validator = validator(clock);
        var expected = binding();
        var grant = grant(expected, "grant-03", "nonce-03", "user-action-03", clock.get(), clock.get() + 1_000_000_000L);
        check(validator.validateAndConsume(grant, expected).accepted(), "first use should be accepted");
        expect(AuthorizationGrantValidator.Rejection.GRANT_ALREADY_CONSUMED,
                validator.validateAndConsume(grant, expected));
    }

    private static void rejectsEveryBindingDimensionMismatchWithoutConsuming() {
        var clock = new AtomicLong(1_000_000_000L);
        var validator = validator(clock);
        var original = binding();
        var grant = grant(original, "grant-04", "nonce-04", "user-action-04", clock.get(), clock.get() + 1_000_000_000L);
        var target = original.target();
        List<AuthorizationGrantValidator.CommandBinding> mismatches = List.of(
                new AuthorizationGrantValidator.CommandBinding("v1", "cmd-002", original.kind(), target, original.parametersSha256()),
                new AuthorizationGrantValidator.CommandBinding("v1", original.commandId(), AuthorizationGrantValidator.CommandKind.ACTIVATE, target, original.parametersSha256()),
                new AuthorizationGrantValidator.CommandBinding("v1", original.commandId(), original.kind(),
                        new StopTargetValidator.TargetRef("toy-02", target.snapshotId(), target.generation()), original.parametersSha256()),
                new AuthorizationGrantValidator.CommandBinding("v1", original.commandId(), original.kind(),
                        new StopTargetValidator.TargetRef(target.toyId(), "snapshot-2", target.generation()), original.parametersSha256()),
                new AuthorizationGrantValidator.CommandBinding("v1", original.commandId(), original.kind(),
                        new StopTargetValidator.TargetRef(target.toyId(), target.snapshotId(), 8), original.parametersSha256()),
                new AuthorizationGrantValidator.CommandBinding("v1", original.commandId(), original.kind(), target, "b".repeat(64))
        );
        for (var mismatch : mismatches) {
            expect(AuthorizationGrantValidator.Rejection.GRANT_BINDING_MISMATCH,
                    validator.validateAndConsume(grant, mismatch));
        }
        check(validator.validateAndConsume(grant, original).accepted(),
                "failed binding checks must not consume the otherwise valid grant");
    }

    private static void rejectsModifiedIntentDigest() {
        var clock = new AtomicLong(1_000_000_000L);
        var expected = binding();
        var grant = new AuthorizationGrantValidator.AuthorizationGrant(
                "grant-05", "nonce-05", "user-action-05", expected, "0".repeat(64),
                clock.get(), clock.get() + 1_000_000_000L);
        expect(AuthorizationGrantValidator.Rejection.GRANT_DIGEST_MISMATCH,
                validator(clock).validateAndConsume(grant, expected));
        String originalDigest = AuthorizationGrantValidator.computeIntentDigest(
                expected, "grant-05b", "nonce-05b", "user-action-05b",
                clock.get(), clock.get() + 1_000_000_000L);
        var tamperedExpiry = new AuthorizationGrantValidator.AuthorizationGrant(
                "grant-05b", "nonce-05b", "user-action-05b", expected, originalDigest,
                clock.get(), clock.get() + 1_000_000_001L);
        expect(AuthorizationGrantValidator.Rejection.GRANT_DIGEST_MISMATCH,
                validator(clock).validateAndConsume(tamperedExpiry, expected));
    }

    private static void rejectsMalformedGrantIdentifiersAndUnsupportedBinding() {
        var clock = new AtomicLong(1_000_000_000L);
        var expected = binding();
        expect(AuthorizationGrantValidator.Rejection.GRANT_ID_INVALID,
                validator(clock).validateAndConsume(grant(expected, " ", "nonce-06", "user-action-06",
                        clock.get(), clock.get() + 1_000_000_000L), expected));
        expect(AuthorizationGrantValidator.Rejection.ACTION_NONCE_INVALID,
                validator(clock).validateAndConsume(grant(expected, "grant-07", "", "user-action-07",
                        clock.get(), clock.get() + 1_000_000_000L), expected));
        expect(AuthorizationGrantValidator.Rejection.USER_ACTION_ID_INVALID,
                validator(clock).validateAndConsume(grant(expected, "grant-08", "nonce-08", " ",
                        clock.get(), clock.get() + 1_000_000_000L), expected));
        var invalidParameters = new AuthorizationGrantValidator.CommandBinding(
                "v1", "cmd-001", AuthorizationGrantValidator.CommandKind.FUNCTION_STOP,
                expected.target(), "not-a-sha256-digest");
        expect(AuthorizationGrantValidator.Rejection.COMMAND_BINDING_INVALID,
                validator(clock).validateAndConsume(
                        grant(invalidParameters, "grant-09", "nonce-09", "user-action-09",
                                clock.get(), clock.get() + 1_000_000_000L), invalidParameters));
        var unsupportedVersion = new AuthorizationGrantValidator.CommandBinding(
                "v2", "cmd-001", AuthorizationGrantValidator.CommandKind.FUNCTION_STOP,
                expected.target(), expected.parametersSha256());
        expect(AuthorizationGrantValidator.Rejection.COMMAND_BINDING_INVALID,
                validator(clock).validateAndConsume(
                        grant(unsupportedVersion, "grant-09b", "nonce-09b", "user-action-09b",
                                clock.get(), clock.get() + 1_000_000_000L), unsupportedVersion));
    }

    private static void rejectsExpiredGrantAtExclusiveBoundary() {
        long issued = 1_000_000_000L;
        long expiry = issued + AuthorizationGrantValidator.DEFAULT_GRANT_LIFETIME.toNanos();
        var clock = new AtomicLong(expiry);
        expect(AuthorizationGrantValidator.Rejection.GRANT_EXPIRED,
                validator(clock).validateAndConsume(
                        grant(binding(), "grant-10", "nonce-10", "user-action-10", issued, expiry), binding()));
    }

    private static void acceptsImmediatelyBeforeExpiry() {
        long issued = 1_000_000_000L;
        long expiry = issued + AuthorizationGrantValidator.DEFAULT_GRANT_LIFETIME.toNanos();
        var clock = new AtomicLong(expiry - 1);
        check(validator(clock).validateAndConsume(
                grant(binding(), "grant-11", "nonce-11", "user-action-11", issued, expiry), binding()).accepted(),
                "grant one nanosecond before expiry should remain valid");
    }

    private static void rejectsFutureIssuedGrant() {
        long now = 1_000_000_000L;
        var clock = new AtomicLong(now);
        expect(AuthorizationGrantValidator.Rejection.GRANT_NOT_YET_VALID,
                validator(clock).validateAndConsume(
                        grant(binding(), "grant-12", "nonce-12", "user-action-12", now + 1, now + 1_000_000_000L),
                        binding()));
    }

    private static void rejectsOverlongAndInvalidGrantLifetimes() {
        long issued = 1_000_000_000L;
        var clock = new AtomicLong(issued);
        expect(AuthorizationGrantValidator.Rejection.GRANT_LIFETIME_INVALID,
                validator(clock).validateAndConsume(
                        grant(binding(), "grant-13", "nonce-13", "user-action-13", issued,
                                issued + AuthorizationGrantValidator.DEFAULT_GRANT_LIFETIME.toNanos() + 1), binding()));
        expect(AuthorizationGrantValidator.Rejection.GRANT_LIFETIME_INVALID,
                validator(clock).validateAndConsume(
                        grant(binding(), "grant-14", "nonce-14", "user-action-14", issued, issued), binding()));
        expect(AuthorizationGrantValidator.Rejection.GRANT_LIFETIME_INVALID,
                validator(clock).validateAndConsume(
                        grant(binding(), "grant-15", "nonce-15", "user-action-15", issued, issued - 1), binding()));
    }

    private static void rejectsInvalidLifetimeConfiguration() {
        expectIllegalArgument(() -> new AuthorizationGrantValidator(Duration.ZERO, () -> 1L, new AuthorizationGrantValidator.ReplayRegistry()));
        expectIllegalArgument(() -> new AuthorizationGrantValidator(Duration.ofSeconds(-1), () -> 1L, new AuthorizationGrantValidator.ReplayRegistry()));
        expectIllegalArgument(() -> new AuthorizationGrantValidator(Duration.ofSeconds(Long.MAX_VALUE), () -> 1L, new AuthorizationGrantValidator.ReplayRegistry()));
    }

    private static void sharedReplayRegistryRejectsCrossInstanceReuse() {
        long now = 1_000_000_000L;
        var clock = new AtomicLong(now);
        var sharedRegistry = new AuthorizationGrantValidator.ReplayRegistry();
        var firstValidator = new AuthorizationGrantValidator(
                AuthorizationGrantValidator.DEFAULT_GRANT_LIFETIME, clock::get, sharedRegistry);
        var secondValidator = new AuthorizationGrantValidator(
                AuthorizationGrantValidator.DEFAULT_GRANT_LIFETIME, clock::get, sharedRegistry);
        var expected = binding();
        var grant = grant(expected, "grant-shared", "nonce-shared", "user-action-shared",
                now, now + 1_000_000_000L);
        check(firstValidator.validateAndConsume(grant, expected).accepted(),
                "first validator should consume the shared grant");
        expect(AuthorizationGrantValidator.Rejection.GRANT_ALREADY_CONSUMED,
                secondValidator.validateAndConsume(grant, expected));
    }

    private static void rejectsMonotonicClockRegression() {
        var clock = new AtomicLong(1_000_000_000L);
        var validator = validator(clock);
        var expected = binding();
        var grant = grant(expected, "grant-clock", "nonce-clock", "user-action-clock",
                900_000_000L, 2_000_000_000L);
        check(validator.validateAndConsume(grant, expected).accepted(), "first monotonic observation should be valid");
        clock.set(999_999_999L);
        expect(AuthorizationGrantValidator.Rejection.CLOCK_REGRESSION,
                validator.validateAndConsume(
                        grant(binding(), "grant-clock-2", "nonce-clock-2", "user-action-clock-2",
                                900_000_000L, 2_000_000_000L), expected));

        var sharedRegistry = new AuthorizationGrantValidator.ReplayRegistry();
        var laterClock = new AtomicLong(1_000_000_100L);
        var earlierClock = new AtomicLong(1_000_000_099L);
        var laterValidator = new AuthorizationGrantValidator(
                AuthorizationGrantValidator.DEFAULT_GRANT_LIFETIME, laterClock::get, sharedRegistry);
        var earlierValidator = new AuthorizationGrantValidator(
                AuthorizationGrantValidator.DEFAULT_GRANT_LIFETIME, earlierClock::get, sharedRegistry);
        check(laterValidator.validateAndConsume(
                grant(expected, "grant-later", "nonce-later", "user-action-later",
                        1_000_000_000L, 1_000_000_200L), expected).accepted(),
                "shared registry accepts first monotonic observation");
        expect(AuthorizationGrantValidator.Rejection.CLOCK_REGRESSION,
                earlierValidator.validateAndConsume(
                        grant(expected, "grant-earlier", "nonce-earlier", "user-action-earlier",
                                1_000_000_000L, 1_000_000_200L), expected));
    }

    private static void concurrentConsumptionAllowsExactlyOneUse() throws Exception {
        long now = 1_000_000_000L;
        var clock = new AtomicLong(now);
        var validator = validator(clock);
        var expected = binding();
        var grant = grant(expected, "grant-16", "nonce-16", "user-action-16", now, now + 1_000_000_000L);
        try (var pool = Executors.newFixedThreadPool(8)) {
            List<Callable<Boolean>> attempts = new ArrayList<>();
            for (int i = 0; i < 16; i++) {
                attempts.add(() -> validator.validateAndConsume(grant, expected).accepted());
            }
            long accepted = pool.invokeAll(attempts).stream().filter(future -> {
                try { return future.get(); } catch (Exception failure) { throw new RuntimeException(failure); }
            }).count();
            check(accepted == 1, "concurrent attempts must produce exactly one accepted use");
        }
    }

    private static void rejectsWhenReplayCacheIsFullAndPrunesExpiredEntries() {
        long now = 1_000_000_000L;
        var clock = new AtomicLong(now);
        var validator = validator(clock);
        var expected = binding();
        for (int i = 0; i < AuthorizationGrantValidator.MAX_TRACKED_CONSUMED_GRANTS; i++) {
            String suffix = Integer.toString(i);
            var grant = grant(expected, "grant-cache-" + suffix, "nonce-cache-" + suffix,
                    "user-action-cache-" + suffix, now, now + 1_000_000_000L);
            check(validator.validateAndConsume(grant, expected).accepted(), "valid grant should consume replay-cache slot");
        }
        var overflow = grant(expected, "grant-overflow", "nonce-overflow", "user-action-overflow",
                now, now + 1_000_000_000L);
        expect(AuthorizationGrantValidator.Rejection.REPLAY_CACHE_FULL,
                validator.validateAndConsume(overflow, expected));
        clock.set(now + AuthorizationGrantValidator.DEFAULT_GRANT_LIFETIME.toNanos());
        var fresh = grant(expected, "grant-after-prune", "nonce-after-prune", "user-action-after-prune",
                clock.get(), clock.get() + 1_000_000_000L);
        check(validator.validateAndConsume(fresh, expected).accepted(),
                "expired replay records should be pruned before the next valid grant");
    }

    private static void computesStableDomainSeparatedGrantDigest() {
        var known = new AuthorizationGrantValidator.CommandBinding(
                "v1", "cmd-001", AuthorizationGrantValidator.CommandKind.FUNCTION_STOP,
                new StopTargetValidator.TargetRef("toy-01", "snapshot-1", 7), "a".repeat(64));
        String actual = AuthorizationGrantValidator.computeIntentDigest(
                known, "grant-01", "nonce-01", "user-action-01", 1_000_000_000L, 2_000_000_000L);
        check("88f1299e1f2bb3537f25014a64aaceccb25c59a893616fbc72f177df010a6e72".equals(actual),
                "canonical digest must match the independently calculated SHA-256 fixture");
    }

    private static AuthorizationGrantValidator validator(AtomicLong clock) {
        return new AuthorizationGrantValidator(AuthorizationGrantValidator.DEFAULT_GRANT_LIFETIME, clock::get, new AuthorizationGrantValidator.ReplayRegistry());
    }

    private static AuthorizationGrantValidator.CommandBinding binding() {
        return new AuthorizationGrantValidator.CommandBinding(
                "v1", "cmd-001", AuthorizationGrantValidator.CommandKind.FUNCTION_STOP,
                new StopTargetValidator.TargetRef("toy-01", "snapshot-1", 7), "a".repeat(64));
    }

    private static AuthorizationGrantValidator.AuthorizationGrant grant(
            AuthorizationGrantValidator.CommandBinding binding, String grantId, String nonce, String actionId,
            long issuedAt, long expiresAt) {
        return new AuthorizationGrantValidator.AuthorizationGrant(
                grantId, nonce, actionId, binding,
                AuthorizationGrantValidator.computeIntentDigest(binding, grantId, nonce, actionId, issuedAt, expiresAt),
                issuedAt, expiresAt);
    }

    private static void expect(AuthorizationGrantValidator.Rejection expected,
                               AuthorizationGrantValidator.ValidationResult actual) {
        check(!actual.accepted(), "expected rejection " + expected);
        check(expected == actual.rejection(), "expected " + expected + " but got " + actual.rejection());
    }

    private static void expectIllegalArgument(Runnable action) {
        boolean thrown = false;
        try { action.run(); } catch (IllegalArgumentException expected) { thrown = true; }
        check(thrown, "invalid grant lifetime configuration must be rejected");
    }

    private static void check(boolean condition, String message) {
        checks++;
        if (!condition) throw new AssertionError(message);
    }
}
