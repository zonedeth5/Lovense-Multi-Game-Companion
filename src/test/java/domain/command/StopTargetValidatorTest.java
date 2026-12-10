package domain.command;

import java.time.Duration;
import java.util.List;
import java.util.concurrent.atomic.AtomicLong;

public final class StopTargetValidatorTest {
    private static int checks;

    public static void main(String[] args) {
        rejectsMissingTarget();
        rejectsEmptyTargetId();
        rejectsWhitespaceAndNonCanonicalIds();
        rejectsWildcardTargets();
        rejectsUnavailableAndMismatchedSnapshots();
        rejectsUnknownAndDuplicateTargets();
        rejectsStaleSnapshotAtExclusiveBoundary();
        acceptsImmediatelyBeforeExpiry();
        rejectsInvalidFreshnessPolicy();
        acceptsExactlyOneCurrentExplicitTarget();
        System.out.println("PASS: " + checks + " assertions across 10 target-validation scenarios");
    }

    private static void rejectsMissingTarget() {
        var validator = validator(new AtomicLong(1_000_000_000L));
        expect(StopTargetValidator.Rejection.TARGET_MISSING,
                validator.validate(null, snapshot("s1", 1, 1_000_000_000L, "toy-a")));
    }

    private static void rejectsEmptyTargetId() {
        var validator = validator(new AtomicLong(1_000_000_000L));
        expect(StopTargetValidator.Rejection.TARGET_EMPTY,
                validator.validate(target("", "s1", 1), snapshot("s1", 1, 1_000_000_000L, "toy-a")));
        expect(StopTargetValidator.Rejection.TARGET_EMPTY,
                validator.validate(target(null, "s1", 1), snapshot("s1", 1, 1_000_000_000L, "toy-a")));
    }

    private static void rejectsWhitespaceAndNonCanonicalIds() {
        var validator = validator(new AtomicLong(1_000_000_000L));
        expect(StopTargetValidator.Rejection.TARGET_NON_CANONICAL,
                validator.validate(target("   ", "s1", 1), snapshot("s1", 1, 1_000_000_000L, "toy-a")));
        expect(StopTargetValidator.Rejection.TARGET_NON_CANONICAL,
                validator.validate(target(" toy-a", "s1", 1), snapshot("s1", 1, 1_000_000_000L, " toy-a")));
        expect(StopTargetValidator.Rejection.TARGET_NON_CANONICAL,
                validator.validate(target("toy-a\n", "s1", 1), snapshot("s1", 1, 1_000_000_000L, "toy-a\n")));
    }

    private static void rejectsWildcardTargets() {
        var validator = validator(new AtomicLong(1_000_000_000L));
        for (String wildcard : List.of("*", "all", "ALL_TOYS", "all-toys", "all toys", "allToys")) {
            expect(StopTargetValidator.Rejection.TARGET_WILDCARD_FORBIDDEN,
                    validator.validate(target(wildcard, "s1", 1), snapshot("s1", 1, 1_000_000_000L, wildcard)));
        }
    }

    private static void rejectsUnavailableAndMismatchedSnapshots() {
        var validator = validator(new AtomicLong(1_000_000_000L));
        expect(StopTargetValidator.Rejection.TARGET_SNAPSHOT_UNAVAILABLE,
                validator.validate(target("toy-a", "s1", 1), null));
        expect(StopTargetValidator.Rejection.TARGET_SNAPSHOT_MISMATCH,
                validator.validate(target("toy-a", "other", 1), snapshot("s1", 1, 1_000_000_000L, "toy-a")));
        expect(StopTargetValidator.Rejection.TARGET_SNAPSHOT_MISMATCH,
                validator.validate(target("toy-a", "s1", 2), snapshot("s1", 1, 1_000_000_000L, "toy-a")));
    }

    private static void rejectsUnknownAndDuplicateTargets() {
        var validator = validator(new AtomicLong(1_000_000_000L));
        expect(StopTargetValidator.Rejection.TARGET_UNKNOWN,
                validator.validate(target("toy-b", "s1", 1), snapshot("s1", 1, 1_000_000_000L, "toy-a")));
        expect(StopTargetValidator.Rejection.TARGET_DUPLICATE_IN_SNAPSHOT,
                validator.validate(target("toy-a", "s1", 1), snapshot("s1", 1, 1_000_000_000L, "toy-a", "toy-a")));
    }

    private static void rejectsStaleSnapshotAtExclusiveBoundary() {
        long captured = 1_000_000_000L;
        long maxAge = StopTargetValidator.DEFAULT_TARGET_SNAPSHOT_MAX_AGE.toNanos();
        var validator = validator(new AtomicLong(captured + maxAge));
        expect(StopTargetValidator.Rejection.TARGET_SNAPSHOT_STALE,
                validator.validate(target("toy-a", "s1", 1), snapshot("s1", 1, captured, "toy-a")));
        var regressedClock = validator(new AtomicLong(captured - 1));
        expect(StopTargetValidator.Rejection.TARGET_SNAPSHOT_STALE,
                regressedClock.validate(target("toy-a", "s1", 1), snapshot("s1", 1, captured, "toy-a")));
    }

    private static void acceptsImmediatelyBeforeExpiry() {
        long captured = 1_000_000_000L;
        long maxAge = StopTargetValidator.DEFAULT_TARGET_SNAPSHOT_MAX_AGE.toNanos();
        var validator = validator(new AtomicLong(captured + maxAge - 1));
        var result = validator.validate(target("toy-a", "s1", 1), snapshot("s1", 1, captured, "toy-a"));
        check(result.accepted(), "snapshot one nanosecond before expiry should remain valid");
    }

    private static void rejectsInvalidFreshnessPolicy() {
        expectIllegalArgument(() -> new StopTargetValidator(Duration.ZERO, () -> 1L));
        expectIllegalArgument(() -> new StopTargetValidator(Duration.ofSeconds(-1), () -> 1L));
        expectIllegalArgument(() -> new StopTargetValidator(Duration.ofSeconds(Long.MAX_VALUE), () -> 1L));
    }

    private static void acceptsExactlyOneCurrentExplicitTarget() {
        long captured = 1_000_000_000L;
        var validator = validator(new AtomicLong(captured + Duration.ofSeconds(1).toNanos()));
        var result = validator.validate(target("toy-a", "s1", 7), snapshot("s1", 7, captured, "toy-a", "toy-b"));
        check(result.accepted(), "valid explicit target should be accepted");
        check(result.rejection() == null, "accepted result must not carry a rejection");
    }

    private static StopTargetValidator validator(AtomicLong clock) {
        return new StopTargetValidator(StopTargetValidator.DEFAULT_TARGET_SNAPSHOT_MAX_AGE, clock::get);
    }

    private static StopTargetValidator.TargetRef target(String id, String snapshot, long generation) {
        return new StopTargetValidator.TargetRef(id, snapshot, generation);
    }

    private static StopTargetValidator.DiscoverySnapshot snapshot(String id, long generation, long captured, String... toys) {
        return new StopTargetValidator.DiscoverySnapshot(id, generation, captured, List.of(toys));
    }

    private static void expect(StopTargetValidator.Rejection expected, StopTargetValidator.ValidationResult actual) {
        check(!actual.accepted(), "expected rejection " + expected);
        check(expected == actual.rejection(), "expected " + expected + " but got " + actual.rejection());
    }

    private static void expectIllegalArgument(Runnable action) {
        boolean thrown = false;
        try {
            action.run();
        } catch (IllegalArgumentException expected) {
            thrown = true;
        }
        check(thrown, "invalid freshness policy must be rejected");
    }

    private static void check(boolean condition, String message) {
        checks++;
        if (!condition) throw new AssertionError(message);
    }
}
