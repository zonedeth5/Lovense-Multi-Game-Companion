package domain.command;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Duration;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.function.LongSupplier;
import java.util.regex.Pattern;

/**
 * Validates and atomically consumes one local, exact-action authorization grant.
 *
 * This is an in-process policy boundary, not a cryptographic proof of human consent.
 * A future trusted UI/service must be the only component allowed to issue grants.
 */
public final class AuthorizationGrantValidator {
    /** Conservative local application default; not an external protocol guarantee. */
    public static final Duration DEFAULT_GRANT_LIFETIME = Duration.ofSeconds(5);
    /** Bounded replay state; saturation fails closed rather than permitting reuse. */
    public static final int MAX_TRACKED_CONSUMED_GRANTS = 1024;

    private static final Pattern SHA_256_HEX = Pattern.compile("[0-9a-f]{64}");
    private static final int MAX_OPAQUE_ID_LENGTH = 128;
    private static final byte[] DIGEST_DOMAIN =
            "LOVENSE-AUTH-GRANT-V1\0".getBytes(StandardCharsets.UTF_8);

    public enum CommandKind {
        ACTIVATE,
        FUNCTION_STOP
    }

    public enum Rejection {
        GRANT_MISSING,
        COMMAND_BINDING_MISSING,
        COMMAND_BINDING_INVALID,
        GRANT_ID_INVALID,
        ACTION_NONCE_INVALID,
        USER_ACTION_ID_INVALID,
        GRANT_BINDING_MISMATCH,
        GRANT_DIGEST_MISMATCH,
        GRANT_LIFETIME_INVALID,
        GRANT_NOT_YET_VALID,
        GRANT_EXPIRED,
        GRANT_ALREADY_CONSUMED,
        REPLAY_CACHE_FULL,
        CLOCK_REGRESSION,
        CLOCK_UNAVAILABLE
    }

    /** Exact immutable command scope that a user action may authorize. */
    public record CommandBinding(
            String schemaVersion,
            String commandId,
            CommandKind kind,
            StopTargetValidator.TargetRef target,
            String parametersSha256) { }

    /**
     * Immutable local grant. Its package-private constructor limits issuance to
     * the trusted command-domain package; this is not a substitute for a future
     * trusted UI/service issuer or cryptographic authentication across processes.
     */
    public static final class AuthorizationGrant {
        private final String grantId;
        private final String actionNonce;
        private final String userActionId;
        private final CommandBinding binding;
        private final String intentDigest;
        private final long issuedAtMonotonicNanos;
        private final long expiresAtMonotonicNanos;

        AuthorizationGrant(String grantId, String actionNonce, String userActionId,
                           CommandBinding binding, String intentDigest,
                           long issuedAtMonotonicNanos, long expiresAtMonotonicNanos) {
            this.grantId = grantId;
            this.actionNonce = actionNonce;
            this.userActionId = userActionId;
            this.binding = binding;
            this.intentDigest = intentDigest;
            this.issuedAtMonotonicNanos = issuedAtMonotonicNanos;
            this.expiresAtMonotonicNanos = expiresAtMonotonicNanos;
        }

        public String grantId() { return grantId; }
        public String actionNonce() { return actionNonce; }
        public String userActionId() { return userActionId; }
        public CommandBinding binding() { return binding; }
        public String intentDigest() { return intentDigest; }
        public long issuedAtMonotonicNanos() { return issuedAtMonotonicNanos; }
        public long expiresAtMonotonicNanos() { return expiresAtMonotonicNanos; }
    }

    public record ValidationResult(boolean accepted, Rejection rejection) {
        public ValidationResult {
            if (accepted == (rejection != null)) {
                throw new IllegalArgumentException(
                        "Accepted results have no rejection; rejected results require one");
            }
        }

        public static ValidationResult accept() {
            return new ValidationResult(true, null);
        }

        public static ValidationResult reject(Rejection reason) {
            return new ValidationResult(false, Objects.requireNonNull(reason, "reason"));
        }
    }

    private final long maxGrantLifetimeNanos;
    private final LongSupplier monotonicClock;
    private final ReplayRegistry replayRegistry;
    private boolean hasObservedClock;
    private long lastObservedClockNanos;

    public AuthorizationGrantValidator(Duration maxGrantLifetime, LongSupplier monotonicClock, ReplayRegistry replayRegistry) {
        Objects.requireNonNull(maxGrantLifetime, "maxGrantLifetime");
        if (maxGrantLifetime.isZero() || maxGrantLifetime.isNegative()) {
            throw new IllegalArgumentException("Grant lifetime must be finite and positive");
        }
        try {
            this.maxGrantLifetimeNanos = maxGrantLifetime.toNanos();
        } catch (ArithmeticException overflow) {
            throw new IllegalArgumentException("Grant lifetime exceeds supported monotonic range", overflow);
        }
        if (this.maxGrantLifetimeNanos <= 0) {
            throw new IllegalArgumentException("Grant lifetime must be finite and positive");
        }
        this.monotonicClock = Objects.requireNonNull(monotonicClock, "monotonicClock");
        this.replayRegistry = Objects.requireNonNull(replayRegistry, "replayRegistry");
    }

    /**
     * Validates and consumes the grant in one synchronized operation.
     * Failed validation never consumes the grant.
     */
    public synchronized ValidationResult validateAndConsume(
            AuthorizationGrant grant, CommandBinding expectedBinding) {
        if (grant == null) return ValidationResult.reject(Rejection.GRANT_MISSING);
        if (expectedBinding == null) {
            return ValidationResult.reject(Rejection.COMMAND_BINDING_MISSING);
        }
        if (!isValidBinding(expectedBinding) || !isValidBinding(grant.binding())) {
            return ValidationResult.reject(Rejection.COMMAND_BINDING_INVALID);
        }
        if (!isCanonicalOpaqueId(grant.grantId())) {
            return ValidationResult.reject(Rejection.GRANT_ID_INVALID);
        }
        if (!isCanonicalOpaqueId(grant.actionNonce())) {
            return ValidationResult.reject(Rejection.ACTION_NONCE_INVALID);
        }
        if (!isCanonicalOpaqueId(grant.userActionId())) {
            return ValidationResult.reject(Rejection.USER_ACTION_ID_INVALID);
        }
        if (!grant.binding().equals(expectedBinding)) {
            return ValidationResult.reject(Rejection.GRANT_BINDING_MISMATCH);
        }

        String expectedDigest = computeIntentDigest(
                grant.binding(), grant.grantId(), grant.actionNonce(), grant.userActionId(),
                grant.issuedAtMonotonicNanos(), grant.expiresAtMonotonicNanos());
        if (!isSha256Hex(grant.intentDigest())
                || !MessageDigest.isEqual(
                        expectedDigest.getBytes(StandardCharsets.US_ASCII),
                        grant.intentDigest().getBytes(StandardCharsets.US_ASCII))) {
            return ValidationResult.reject(Rejection.GRANT_DIGEST_MISMATCH);
        }

        long lifetimeNanos = grant.expiresAtMonotonicNanos() - grant.issuedAtMonotonicNanos();
        if (lifetimeNanos <= 0 || lifetimeNanos > maxGrantLifetimeNanos) {
            return ValidationResult.reject(Rejection.GRANT_LIFETIME_INVALID);
        }

        final long now;
        try {
            now = monotonicClock.getAsLong();
        } catch (RuntimeException clockFailure) {
            return ValidationResult.reject(Rejection.CLOCK_UNAVAILABLE);
        }
        if (hasObservedClock && now - lastObservedClockNanos < 0) {
            return ValidationResult.reject(Rejection.CLOCK_REGRESSION);
        }
        hasObservedClock = true;
        lastObservedClockNanos = now;

        long elapsedSinceIssue = now - grant.issuedAtMonotonicNanos();
        if (elapsedSinceIssue < 0) {
            return ValidationResult.reject(Rejection.GRANT_NOT_YET_VALID);
        }
        long remainingNanos = grant.expiresAtMonotonicNanos() - now;
        if (remainingNanos <= 0) {
            return ValidationResult.reject(Rejection.GRANT_EXPIRED);
        }

        ReplayRegistry.Consumption consumption = replayRegistry.consume(
                grant.grantId(), grant.expiresAtMonotonicNanos(), now);
        return switch (consumption) {
            case CONSUMED -> ValidationResult.accept();
            case ALREADY_CONSUMED -> ValidationResult.reject(Rejection.GRANT_ALREADY_CONSUMED);
            case FULL -> ValidationResult.reject(Rejection.REPLAY_CACHE_FULL);
            case CLOCK_REGRESSION -> ValidationResult.reject(Rejection.CLOCK_REGRESSION);
        };
    }

    /**
     * Session-scoped replay state. Every validator that can admit commands in
     * the same application session must share this registry instance.
     * A new application session starts with a new registry and must not reload
     * grants from a prior process/session.
     */
    public static final class ReplayRegistry {
        private final Map<String, Long> consumedUntilByGrantId = new HashMap<>();
        private boolean hasObservedClock;
        private long lastObservedClockNanos;

        private enum Consumption { CONSUMED, ALREADY_CONSUMED, FULL, CLOCK_REGRESSION }

        private synchronized Consumption consume(String grantId, long expiresAtNanos, long nowNanos) {
            if (hasObservedClock && nowNanos - lastObservedClockNanos < 0) {
                return Consumption.CLOCK_REGRESSION;
            }
            hasObservedClock = true;
            lastObservedClockNanos = nowNanos;
            Iterator<Map.Entry<String, Long>> iterator = consumedUntilByGrantId.entrySet().iterator();
            while (iterator.hasNext()) {
                Map.Entry<String, Long> entry = iterator.next();
                if (entry.getValue() - nowNanos <= 0) iterator.remove();
            }
            if (consumedUntilByGrantId.containsKey(grantId)) return Consumption.ALREADY_CONSUMED;
            if (consumedUntilByGrantId.size() >= MAX_TRACKED_CONSUMED_GRANTS) return Consumption.FULL;
            consumedUntilByGrantId.put(grantId, expiresAtNanos);
            return Consumption.CONSUMED;
        }
    }

    private static boolean isValidBinding(CommandBinding binding) {
        if (binding == null || !"v1".equals(binding.schemaVersion())
                || binding.kind() == null || binding.target() == null) {
            return false;
        }
        StopTargetValidator.TargetRef target = binding.target();
        return isCanonicalOpaqueId(binding.commandId())
                && isCanonicalOpaqueId(target.toyId())
                && isCanonicalOpaqueId(target.snapshotId())
                && target.generation() >= 0
                && isSha256Hex(binding.parametersSha256());
    }

    private static boolean isCanonicalOpaqueId(String value) {
        return value != null && !value.isBlank() && value.length() <= MAX_OPAQUE_ID_LENGTH
                && value.equals(value.strip())
                && value.codePoints().noneMatch(Character::isISOControl);
    }

    private static boolean isSha256Hex(String value) {
        return value != null && SHA_256_HEX.matcher(value).matches();
    }

    /**
     * Deterministic domain-separated binding digest. This is an unkeyed SHA-256
     * checksum for exact field binding, not an authenticator or consent proof.
     */
    static String computeIntentDigest(CommandBinding binding, String grantId,
                                      String actionNonce, String userActionId,
                                      long issuedAtMonotonicNanos, long expiresAtMonotonicNanos) {
        Objects.requireNonNull(binding, "binding");
        Objects.requireNonNull(binding.target(), "binding.target");
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            digest.update(DIGEST_DOMAIN);
            updateString(digest, binding.schemaVersion());
            updateString(digest, binding.commandId());
            updateString(digest, binding.kind() == null ? null : binding.kind().name());
            updateString(digest, binding.target().toyId());
            updateString(digest, binding.target().snapshotId());
            updateString(digest, binding.parametersSha256());
            updateString(digest, grantId);
            updateString(digest, actionNonce);
            updateString(digest, userActionId);
            digest.update(ByteBuffer.allocate(Long.BYTES).putLong(binding.target().generation()).array());
            digest.update(ByteBuffer.allocate(Long.BYTES).putLong(issuedAtMonotonicNanos).array());
            digest.update(ByteBuffer.allocate(Long.BYTES).putLong(expiresAtMonotonicNanos).array());
            return toLowerHex(digest.digest());
        } catch (NoSuchAlgorithmException impossible) {
            throw new IllegalStateException("SHA-256 is required by the Java platform", impossible);
        }
    }

    private static void updateString(MessageDigest digest, String value) {
        byte[] bytes = value == null ? new byte[0] : value.getBytes(StandardCharsets.UTF_8);
        digest.update(ByteBuffer.allocate(Integer.BYTES).putInt(bytes.length).array());
        digest.update(bytes);
    }

    private static String toLowerHex(byte[] bytes) {
        char[] alphabet = "0123456789abcdef".toCharArray();
        char[] result = new char[bytes.length * 2];
        for (int i = 0; i < bytes.length; i++) {
            int value = bytes[i] & 0xff;
            result[i * 2] = alphabet[value >>> 4];
            result[i * 2 + 1] = alphabet[value & 0x0f];
        }
        return new String(result);
    }
}
