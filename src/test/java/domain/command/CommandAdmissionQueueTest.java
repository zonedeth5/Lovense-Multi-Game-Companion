package domain.command;

import java.util.List;

public final class CommandAdmissionQueueTest {
    public static void main(String[] args) {
        stopPreemptsOnlyQueuedActivationForSameTarget();
        fullQueueRejectsWithoutExceedingCapacity();
        duplicateIdsRemainReservedAfterRemoval();
        rejectedAdmissionDoesNotEnterQueue();
        signedMonotonicExpiryIsNotAssumedPositive();
        cancelsOnlyStaleSessionCommandsAndRetainsIds();
        System.out.println("PASS: 5 scheduler admission queue scenarios");
    }

    private static void stopPreemptsOnlyQueuedActivationForSameTarget() {
        CommandAdmissionQueue queue = new CommandAdmissionQueue(CommandAdmissionQueueTest::approve);
        queue.submit(intent("a1", CommandAdmissionQueue.Kind.ACTIVATE, "toy-A"));
        queue.submit(intent("b1", CommandAdmissionQueue.Kind.ACTIVATE, "toy-B"));
        CommandAdmissionQueue.Submission stop = queue.submit(
                intent("s1", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-A"));
        check(stop.accepted(), "authorized Stop should be admitted");
        check(stop.preemptedCommandIds().equals(List.of("a1")), "only same-target queued activation is preempted");
        check(queue.pollNext().intent().commandId().equals("s1"), "Stop must be next");
        check(queue.pollNext().intent().commandId().equals("b1"), "other target retains FIFO position");
    }

    private static void fullQueueRejectsWithoutExceedingCapacity() {
        CommandAdmissionQueue queue = new CommandAdmissionQueue(CommandAdmissionQueueTest::approve);
        for (int i = 0; i < 32; i++) {
            check(queue.submit(intent("c" + i, CommandAdmissionQueue.Kind.ACTIVATE, "toy-A")).accepted(),
                    "first 32 commands should fit");
        }
        CommandAdmissionQueue.Submission overflow = queue.submit(
                intent("overflow", CommandAdmissionQueue.Kind.ACTIVATE, "toy-A"));
        check(!overflow.accepted(), "33rd command must be rejected");
        check(overflow.rejection() == CommandAdmissionQueue.Rejection.QUEUE_FULL, "stable queue-full reason");
        check(queue.size() == 32, "queue must never exceed 32");
    }

    private static void duplicateIdsRemainReservedAfterRemoval() {
        CommandAdmissionQueue queue = new CommandAdmissionQueue(CommandAdmissionQueueTest::approve);
        queue.submit(intent("same", CommandAdmissionQueue.Kind.ACTIVATE, "toy-A"));
        queue.pollNext();
        CommandAdmissionQueue.Submission duplicate = queue.submit(
                intent("same", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-A"));
        check(!duplicate.accepted(), "dispatched command ID remains reserved");
        check(duplicate.rejection() == CommandAdmissionQueue.Rejection.COMMAND_ID_DUPLICATE,
                "duplicate ID has stable rejection");
    }

    private static void rejectedAdmissionDoesNotEnterQueue() {
        CommandAdmissionQueue queue = new CommandAdmissionQueue(intent -> null);
        CommandAdmissionQueue.Submission rejected = queue.submit(
                intent("denied", CommandAdmissionQueue.Kind.ACTIVATE, "toy-A"));
        check(!rejected.accepted(), "policy denial must reject");
        check(rejected.rejection() == CommandAdmissionQueue.Rejection.ADMISSION_DENIED,
                "policy denial has stable reason");
        check(queue.size() == 0, "denied command must not enter queue");
    }

    private static void signedMonotonicExpiryIsNotAssumedPositive() {
        CommandAdmissionQueue queue = new CommandAdmissionQueue(intent ->
                new CommandAdmissionQueue.AdmissionReceipt(intent.commandId(),
                        CommandAdmissionQueue.commandBindingDigest(intent), "a".repeat(64), "grant-1",
                        intent.targetSnapshotId(), intent.targetGeneration(), -1L, 1));
        check(queue.submit(intent("negative-time", CommandAdmissionQueue.Kind.ACTIVATE, "toy-A")).accepted(),
                "monotonic clock instants may be negative; admission policy owns expiry validation");
    }


    private static void cancelsOnlyStaleSessionCommandsAndRetainsIds() {
        CommandAdmissionQueue queue = new CommandAdmissionQueue();
        queue.submit(intent("old-activation", CommandAdmissionQueue.Kind.ACTIVATE, "toy-A"),
                intent -> approveAtSession(intent, 7));
        queue.submit(intent("current-stop", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-B"),
                intent -> approveAtSession(intent, 8));

        List<String> cancelled = queue.cancelStaleSessionCommands(8);

        check(cancelled.equals(List.of("old-activation")),
                "recovery cancels only commands bound to the prior bridge session");
        check(queue.size() == 1, "current-session commands remain pending");
        check(queue.pollNext().intent().commandId().equals("current-stop"),
                "new-session explicit Stop remains queued");
        var duplicate = queue.submit(intent("old-activation", CommandAdmissionQueue.Kind.ACTIVATE, "toy-A"),
                intent -> approveAtSession(intent, 8));
        check(!duplicate.accepted()
                        && duplicate.rejection() == CommandAdmissionQueue.Rejection.COMMAND_ID_DUPLICATE,
                "cancelling stale work does not release its command ID for replay");
    }

    private static CommandAdmissionQueue.AdmissionReceipt approveAtSession(
            CommandAdmissionQueue.Intent intent, long sessionGeneration) {
        return new CommandAdmissionQueue.AdmissionReceipt(intent.commandId(),
                CommandAdmissionQueue.commandBindingDigest(intent), "a".repeat(64),
                "grant-" + intent.commandId(), intent.targetSnapshotId(), intent.targetGeneration(),
                5_000_000_000L, sessionGeneration);
    }

    private static CommandAdmissionQueue.AdmissionReceipt approve(CommandAdmissionQueue.Intent intent) {
        return new CommandAdmissionQueue.AdmissionReceipt(intent.commandId(),
                CommandAdmissionQueue.commandBindingDigest(intent), "a".repeat(64), "grant-" + intent.commandId(),
                intent.targetSnapshotId(), intent.targetGeneration(), 5_000_000_000L, 1);
    }

    private static CommandAdmissionQueue.Intent intent(String id, CommandAdmissionQueue.Kind kind, String target) {
        return new CommandAdmissionQueue.Intent("v1", id, kind, target, "snapshot-1", 1, "b".repeat(64));
    }

    private static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
