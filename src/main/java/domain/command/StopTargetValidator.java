package domain.command;

import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Objects;
import java.util.Set;
import java.util.function.LongSupplier;

/** Validates one explicit Stop target against the current discovery snapshot. */
public final class StopTargetValidator {
    /** Conservative application policy default; not a Lovense/API guarantee. */
    public static final Duration DEFAULT_TARGET_SNAPSHOT_MAX_AGE = Duration.ofSeconds(5);

    public enum Rejection {
        TARGET_MISSING, TARGET_EMPTY, TARGET_NON_CANONICAL, TARGET_WILDCARD_FORBIDDEN,
        TARGET_SNAPSHOT_UNAVAILABLE, TARGET_SNAPSHOT_MISMATCH, TARGET_UNKNOWN,
        TARGET_DUPLICATE_IN_SNAPSHOT, TARGET_SNAPSHOT_STALE, TARGET_CLOCK_UNAVAILABLE
    }

    public record TargetRef(String toyId, String snapshotId, long generation) { }

    /** Immutable snapshot; malformed input is retained so validation can fail closed. */
    public record DiscoverySnapshot(String snapshotId, long generation,
                                     long capturedAtMonotonicNanos, List<String> toyIds,
                                     long bridgeSessionGeneration) {
        /** Legacy unbound snapshot; recovery rejects it until a bridge session is supplied. */
        public DiscoverySnapshot(String snapshotId, long generation,
                                 long capturedAtMonotonicNanos, List<String> toyIds) {
            this(snapshotId, generation, capturedAtMonotonicNanos, toyIds, -1L);
        }
        public DiscoverySnapshot {
            toyIds = toyIds == null ? null : Collections.unmodifiableList(new ArrayList<>(toyIds));
        }
    }

    public record ValidationResult(boolean accepted, Rejection rejection) {
        public ValidationResult {
            if (accepted == (rejection != null)) {
                throw new IllegalArgumentException("Accepted results have no rejection; rejected results require one");
            }
        }
        public static ValidationResult accept() { return new ValidationResult(true, null); }
        public static ValidationResult reject(Rejection reason) {
            return new ValidationResult(false, Objects.requireNonNull(reason, "reason"));
        }
    }

    private final long maxSnapshotAgeNanos;
    private final LongSupplier monotonicClock;

    public StopTargetValidator(Duration maxSnapshotAge, LongSupplier monotonicClock) {
        Objects.requireNonNull(maxSnapshotAge, "maxSnapshotAge");
        if (maxSnapshotAge.isZero() || maxSnapshotAge.isNegative()) {
            throw new IllegalArgumentException("Snapshot max age must be finite and positive");
        }
        try {
            this.maxSnapshotAgeNanos = maxSnapshotAge.toNanos();
        } catch (ArithmeticException overflow) {
            throw new IllegalArgumentException("Snapshot max age exceeds supported monotonic range", overflow);
        }
        if (this.maxSnapshotAgeNanos <= 0) {
            throw new IllegalArgumentException("Snapshot max age must be finite and positive");
        }
        this.monotonicClock = Objects.requireNonNull(monotonicClock, "monotonicClock");
    }

    long monotonicNow() {
        return monotonicClock.getAsLong();
    }


    /** Also requires the snapshot to have been produced for the expected bridge session. */
    public ValidationResult validateDiscoverySnapshot(
            DiscoverySnapshot snapshot, long expectedBridgeSessionGeneration) {
        if (expectedBridgeSessionGeneration < 0 || snapshot == null
                || snapshot.bridgeSessionGeneration() != expectedBridgeSessionGeneration) {
            return ValidationResult.reject(Rejection.TARGET_SNAPSHOT_MISMATCH);
        }
        return validateDiscoverySnapshot(snapshot);
    }

    /**
     * Validates a complete discovery snapshot for recovery, including freshness
     * and uniqueness of every target. Empty discovery is valid: recovery itself
     * does not issue a command or require an available toy.
     */
    public ValidationResult validateDiscoverySnapshot(DiscoverySnapshot snapshot) {
        if (snapshot == null || snapshot.toyIds() == null) {
            return ValidationResult.reject(Rejection.TARGET_SNAPSHOT_UNAVAILABLE);
        }
        if (!canonicalIdentifier(snapshot.snapshotId())) {
            return ValidationResult.reject(Rejection.TARGET_NON_CANONICAL);
        }
        if (snapshot.generation() < 0) {
            return ValidationResult.reject(Rejection.TARGET_SNAPSHOT_MISMATCH);
        }
        Set<String> seen = new HashSet<>();
        for (String toyId : snapshot.toyIds()) {
            if (!canonicalIdentifier(toyId)) {
                return ValidationResult.reject(Rejection.TARGET_NON_CANONICAL);
            }
            if (isWildcard(toyId)) {
                return ValidationResult.reject(Rejection.TARGET_WILDCARD_FORBIDDEN);
            }
            if (!seen.add(toyId)) {
                return ValidationResult.reject(Rejection.TARGET_DUPLICATE_IN_SNAPSHOT);
            }
        }
        final long now;
        try {
            now = monotonicClock.getAsLong();
        } catch (RuntimeException unavailable) {
            return ValidationResult.reject(Rejection.TARGET_CLOCK_UNAVAILABLE);
        }
        long ageNanos = now - snapshot.capturedAtMonotonicNanos();
        if (ageNanos < 0 || ageNanos >= maxSnapshotAgeNanos) {
            return ValidationResult.reject(Rejection.TARGET_SNAPSHOT_STALE);
        }
        return ValidationResult.accept();
    }

    private static boolean canonicalIdentifier(String value) {
        return value != null && !value.isBlank() && value.length() <= 128
                && value.equals(value.strip()) && !containsControlCharacter(value);
    }

    public ValidationResult validate(TargetRef target, DiscoverySnapshot currentSnapshot) {
        if (target == null) return ValidationResult.reject(Rejection.TARGET_MISSING);
        String toyId = target.toyId();
        if (toyId == null || toyId.isEmpty()) return ValidationResult.reject(Rejection.TARGET_EMPTY);
        if (toyId.isBlank() || !toyId.equals(toyId.strip()) || containsControlCharacter(toyId)) {
            return ValidationResult.reject(Rejection.TARGET_NON_CANONICAL);
        }
        if (isWildcard(toyId)) return ValidationResult.reject(Rejection.TARGET_WILDCARD_FORBIDDEN);
        if (currentSnapshot == null || currentSnapshot.snapshotId() == null
                || currentSnapshot.snapshotId().isBlank() || currentSnapshot.toyIds() == null) {
            return ValidationResult.reject(Rejection.TARGET_SNAPSHOT_UNAVAILABLE);
        }
        if (!currentSnapshot.snapshotId().equals(target.snapshotId())
                || currentSnapshot.generation() != target.generation()) {
            return ValidationResult.reject(Rejection.TARGET_SNAPSHOT_MISMATCH);
        }
        int matches = 0;
        for (String discoveredToyId : currentSnapshot.toyIds()) {
            if (toyId.equals(discoveredToyId)) matches++;
        }
        if (matches == 0) return ValidationResult.reject(Rejection.TARGET_UNKNOWN);
        if (matches > 1) return ValidationResult.reject(Rejection.TARGET_DUPLICATE_IN_SNAPSHOT);
        final long now;
        try {
            now = monotonicClock.getAsLong();
        } catch (RuntimeException unavailable) {
            return ValidationResult.reject(Rejection.TARGET_CLOCK_UNAVAILABLE);
        }
        long ageNanos = now - currentSnapshot.capturedAtMonotonicNanos();
        if (ageNanos < 0 || ageNanos >= maxSnapshotAgeNanos) {
            return ValidationResult.reject(Rejection.TARGET_SNAPSHOT_STALE);
        }
        return ValidationResult.accept();
    }

    private static boolean containsControlCharacter(String value) {
        return value.codePoints().anyMatch(Character::isISOControl);
    }

    private static boolean isWildcard(String value) {
        String normalized = value.toLowerCase(Locale.ROOT);
        return normalized.equals("*") || normalized.equals("all") || normalized.equals("all toys")
                || normalized.equals("all-toys") || normalized.equals("all_toys")
                || normalized.equals("alltoys");
    }
}
