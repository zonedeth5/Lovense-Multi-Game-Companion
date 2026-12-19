package domain.command;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Objects;
import java.util.Set;

/**
 * Transport-independent, bounded admission queue. Authorization and target
 * validation are delegated to an injected policy boundary; this class never
 * issues grants or talks to a device.
 */
public final class CommandAdmissionQueue {
    public static final int MAX_PENDING_COMMANDS = 32;

    public enum Kind { ACTIVATE, FUNCTION_STOP }

    public enum Rejection {
        INTENT_MISSING,
        INTENT_INVALID,
        COMMAND_ID_DUPLICATE,
        ADMISSION_DENIED,
        RECEIPT_MISMATCH,
        QUEUE_FULL
    }

    public record Intent(
            String schemaVersion,
            String commandId,
            Kind kind,
            String targetId,
            String targetSnapshotId,
            long targetGeneration,
            String parametersDigest) { }

    /** Internal receipt returned only after policy validation and grant consumption. */
    public record AdmissionReceipt(
            String commandId,
            String commandBindingDigest,
            String bindingDigest,
            String grantId,
            String targetSnapshotId,
            long targetGeneration,
            long grantExpiresAtMonotonicNanos,
            long bridgeSessionGeneration) { }

    @FunctionalInterface
    public interface AdmissionPolicy {
        /** Return null on denial; successful implementations consume the grant exactly once. */
        AdmissionReceipt admit(Intent intent);
    }

    public record QueuedCommand(Intent intent, AdmissionReceipt receipt, long enqueueSequence) { }

    public record Submission(
            boolean accepted,
            Rejection rejection,
            List<String> preemptedCommandIds,
            QueuedCommand queuedCommand) {
        public Submission {
            preemptedCommandIds = List.copyOf(preemptedCommandIds);
            if (accepted == (rejection != null)) {
                throw new IllegalArgumentException("Accepted submission has no rejection; rejected submission requires one");
            }
            if (accepted != (queuedCommand != null)) {
                throw new IllegalArgumentException("Accepted submission must include its queued command");
            }
        }
    }

    private final AdmissionPolicy admissionPolicy;
    private final List<QueuedCommand> pending = new ArrayList<>();
    private final Set<String> reservedCommandIds = new HashSet<>();
    private long nextEnqueueSequence;

    /** A queue without a configured policy fails closed unless a per-submission policy is supplied. */
    public CommandAdmissionQueue() {
        this(intent -> null);
    }

    public CommandAdmissionQueue(AdmissionPolicy admissionPolicy) {
        this.admissionPolicy = Objects.requireNonNull(admissionPolicy, "admissionPolicy");
    }

    public synchronized Submission submit(Intent intent) {
        return submit(intent, admissionPolicy);
    }

    /** Per-submission policy keeps authorization context bound to this exact intent. */
    public synchronized Submission submit(Intent intent, AdmissionPolicy policy) {
        if (intent == null) return reject(Rejection.INTENT_MISSING, List.of());
        if (!isValid(intent)) return reject(Rejection.INTENT_INVALID, List.of());
        if (reservedCommandIds.contains(intent.commandId())) {
            return reject(Rejection.COMMAND_ID_DUPLICATE, List.of());
        }
        if (policy == null) return reject(Rejection.ADMISSION_DENIED, List.of());

        List<String> preemptible = new ArrayList<>();
        if (intent.kind() == Kind.FUNCTION_STOP) {
            for (QueuedCommand command : pending) {
                if (command.intent().kind() == Kind.ACTIVATE
                        && command.intent().targetId().equals(intent.targetId())) {
                    preemptible.add(command.intent().commandId());
                }
            }
        }
        // Capacity is checked before the policy consumes a single-use grant.
        if (pending.size() - preemptible.size() >= MAX_PENDING_COMMANDS) {
            return reject(Rejection.QUEUE_FULL, List.of());
        }

        final AdmissionReceipt receipt;
        try {
            receipt = policy.admit(intent);
        } catch (RuntimeException policyFailure) {
            return reject(Rejection.ADMISSION_DENIED, List.of());
        }
        if (receipt == null) return reject(Rejection.ADMISSION_DENIED, List.of());
        if (!receiptMatches(intent, receipt)) return reject(Rejection.RECEIPT_MISMATCH, List.of());
        if (nextEnqueueSequence == Long.MAX_VALUE) {
            return reject(Rejection.INTENT_INVALID, List.of());
        }

        List<String> preempted = new ArrayList<>();
        if (intent.kind() == Kind.FUNCTION_STOP) {
            pending.removeIf(command -> {
                boolean match = command.intent().kind() == Kind.ACTIVATE
                        && command.intent().targetId().equals(intent.targetId());
                if (match) preempted.add(command.intent().commandId());
                return match;
            });
        }
        QueuedCommand queued = new QueuedCommand(intent, receipt, nextEnqueueSequence++);
        reservedCommandIds.add(intent.commandId());
        pending.add(queued);
        return new Submission(true, null, preempted, queued);
    }

    /** Returns the highest-priority command, preserving FIFO within each priority. */
    public synchronized QueuedCommand pollNext() {
        if (pending.isEmpty()) return null;
        int selected = 0;
        for (int i = 1; i < pending.size(); i++) {
            QueuedCommand candidate = pending.get(i);
            QueuedCommand current = pending.get(selected);
            if (priority(candidate.intent().kind()) > priority(current.intent().kind())
                    || (priority(candidate.intent().kind()) == priority(current.intent().kind())
                    && candidate.enqueueSequence() < current.enqueueSequence())) {
                selected = i;
            }
        }
        return pending.remove(selected);
    }

    /**
     * Cancels pending commands admitted under an older bridge session.
     * Command IDs remain reserved so cancelled work cannot be replayed.
     */
    public synchronized List<String> cancelStaleSessionCommands(long currentSessionGeneration) {
        if (currentSessionGeneration < 0) {
            throw new IllegalArgumentException("Current bridge-session generation must be nonnegative");
        }
        List<String> cancelled = new ArrayList<>();
        pending.removeIf(command -> {
            AdmissionReceipt receipt = command.receipt();
            boolean stale = receipt == null
                    || receipt.bridgeSessionGeneration() != currentSessionGeneration;
            if (stale) cancelled.add(command.intent().commandId());
            return stale;
        });
        return List.copyOf(cancelled);
    }

    public synchronized int size() { return pending.size(); }

    private static int priority(Kind kind) {
        return kind == Kind.FUNCTION_STOP ? 1 : 0;
    }

    private static boolean isValid(Intent intent) {
        return "v1".equals(intent.schemaVersion())
                && canonicalId(intent.commandId())
                && intent.kind() != null
                && canonicalId(intent.targetId())
                && canonicalId(intent.targetSnapshotId())
                && intent.targetGeneration() >= 0
                && isSha256(intent.parametersDigest());
    }

    private static boolean isSha256(String value) {
        return value != null && value.matches("[0-9a-f]{64}");
    }

    private static boolean canonicalId(String value) {
        return value != null && !value.isBlank() && value.length() <= 128
                && value.equals(value.strip())
                && value.codePoints().noneMatch(Character::isISOControl);
    }

    static String commandBindingDigest(Intent intent) {
        if (!isValid(intent)) return null;
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            digest.update("LOVENSE-COMMAND-BINDING-V1\\0".getBytes(StandardCharsets.UTF_8));
            updateDigestString(digest, intent.schemaVersion());
            updateDigestString(digest, intent.commandId());
            updateDigestString(digest, intent.kind().name());
            updateDigestString(digest, intent.targetId());
            updateDigestString(digest, intent.targetSnapshotId());
            updateDigestString(digest, intent.parametersDigest());
            digest.update(ByteBuffer.allocate(Long.BYTES).putLong(intent.targetGeneration()).array());
            return toHex(digest.digest());
        } catch (NoSuchAlgorithmException impossible) {
            throw new IllegalStateException("SHA-256 is required by the Java platform", impossible);
        }
    }

    private static void updateDigestString(MessageDigest digest, String value) {
        byte[] bytes = value.getBytes(StandardCharsets.UTF_8);
        digest.update(ByteBuffer.allocate(Integer.BYTES).putInt(bytes.length).array());
        digest.update(bytes);
    }

    private static String toHex(byte[] bytes) {
        char[] alphabet = "0123456789abcdef".toCharArray();
        char[] result = new char[bytes.length * 2];
        for (int i = 0; i < bytes.length; i++) {
            int value = bytes[i] & 0xff;
            result[i * 2] = alphabet[value >>> 4];
            result[i * 2 + 1] = alphabet[value & 0x0f];
        }
        return new String(result);
    }

    private static boolean receiptMatches(Intent intent, AdmissionReceipt receipt) {
        return intent.commandId().equals(receipt.commandId())
                && commandBindingDigest(intent).equals(receipt.commandBindingDigest())
                && isSha256(receipt.bindingDigest())
                && canonicalId(receipt.grantId())
                && intent.targetSnapshotId().equals(receipt.targetSnapshotId())
                && intent.targetGeneration() == receipt.targetGeneration()
                && receipt.bridgeSessionGeneration() >= 0;
    }

    private static Submission reject(Rejection reason, List<String> preempted) {
        return new Submission(false, reason, preempted, null);
    }
}
