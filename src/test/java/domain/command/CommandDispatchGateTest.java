package domain.command;

import domain.adapter.CommandAdapter;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;

public final class CommandDispatchGateTest {
    private static int checks;

    public static void main(String[] args) {
        dispatchesOnlyAfterAllCurrentChecksPass();
        rejectsReceiptBoundToDifferentIntentWithoutAdapterCall();
        rejectsExpiredGrantAtExclusiveBoundaryWithoutAdapterCall();
        rejectsGrantThatExpiresDuringSnapshotRefresh();
        rejectsSessionChangeDuringSnapshotRefresh();
        rejectsStaleOrChangedTargetWithoutAdapterCall();
        rejectsChangedBridgeSessionWithoutAdapterCall();
        rejectsUnavailableProvidersAndClockWithoutAdapterCall();
        rejectsMalformedReceiptWithoutAdapterCall();
        mapsAdapterExceptionToUncertainWithoutRetry();
        System.out.println("PASS: " + checks + " assertions across 8 dispatch revalidation scenarios");
    }

    private static void dispatchesOnlyAfterAllCurrentChecksPass() {
        Fixture fixture = fixture(100_000_000_000L, 21L);
        submit(fixture, "dispatch-valid", "toy-A");
        AtomicInteger calls = new AtomicInteger();
        CommandDispatchGate.DispatchResult result = fixture.service().dispatchNext(intent -> {
            calls.incrementAndGet();
            return CommandAdapter.Outcome.acknowledged();
        });
        check(result.adapterInvoked(), "valid receipt invokes adapter through service facade");
        check(result.rejection() == null, "valid receipt has no rejection");
        check(result.outcome().state() == CommandAdapter.DeliveryState.API_ACKNOWLEDGED,
                "adapter outcome is preserved as API acknowledgement");
        check(calls.get() == 1, "valid command invokes adapter exactly once");
        var empty = fixture.service().dispatchNext(intent -> {
            calls.incrementAndGet();
            return CommandAdapter.Outcome.acknowledged();
        });
        check(!empty.adapterInvoked(), "empty queue cannot invoke adapter");
        check(empty.rejection() == CommandDispatchGate.Rejection.NO_PENDING_COMMAND,
                "empty queue has explicit result");
        check(calls.get() == 1, "dequeued command cannot be dispatched twice");
    }

    private static void rejectsReceiptBoundToDifferentIntentWithoutAdapterCall() {
        Fixture fixture = fixture(110_000_000_000L, 22L);
        CommandAdmissionQueue.QueuedCommand admitted = admit(fixture, "dispatch-binding", "toy-A");
        CommandAdmissionQueue.Intent changed = new CommandAdmissionQueue.Intent(
                "v1", admitted.intent().commandId(), CommandAdmissionQueue.Kind.ACTIVATE,
                "toy-A", "snapshot-1", 3L, "b".repeat(64));
        CommandAdmissionQueue.QueuedCommand altered =
                new CommandAdmissionQueue.QueuedCommand(changed, admitted.receipt(), admitted.enqueueSequence());
        AtomicInteger calls = new AtomicInteger();
        var result = gate(fixture, () -> 22L, () -> snapshot(fixture.clock().get(), "toy-A"),
                fixture.clock()::get).dispatch(altered, intent -> {
                    calls.incrementAndGet();
                    return CommandAdapter.Outcome.acknowledged();
                });
        check(!result.adapterInvoked(), "changed command binding must block adapter");
        check(result.rejection() == CommandDispatchGate.Rejection.RECEIPT_MISMATCH,
                "changed command binding has receipt mismatch reason");
        check(calls.get() == 0, "binding mismatch never invokes adapter");
    }

    private static void rejectsExpiredGrantAtExclusiveBoundaryWithoutAdapterCall() {
        Fixture fixture = fixture(120_000_000_000L, 23L);
        CommandAdmissionQueue.QueuedCommand queued = admit(fixture, "dispatch-expired", "toy-A");
        fixture.clock().addAndGet(Duration.ofSeconds(2).toNanos());
        AtomicInteger calls = new AtomicInteger();
        var result = gate(fixture, () -> 23L, () -> snapshot(fixture.clock().get(), "toy-A"),
                fixture.clock()::get).dispatch(queued, intent -> {
                    calls.incrementAndGet();
                    return CommandAdapter.Outcome.acknowledged();
                });
        check(!result.adapterInvoked(), "grant at exclusive expiry is rejected");
        check(result.rejection() == CommandDispatchGate.Rejection.GRANT_EXPIRED,
                "expiry boundary has stable rejection");
        check(calls.get() == 0, "expired grant never invokes adapter");
    }

    private static void rejectsGrantThatExpiresDuringSnapshotRefresh() {
        Fixture fixture = fixture(125_000_000_000L, 231L);
        CommandAdmissionQueue.QueuedCommand queued = admit(fixture, "dispatch-expiry-race", "toy-A");
        AtomicInteger calls = new AtomicInteger();
        var result = gate(fixture, () -> 231L, () -> {
            fixture.clock().addAndGet(Duration.ofSeconds(2).toNanos());
            return snapshot(fixture.clock().get(), "toy-A");
        }, fixture.clock()::get).dispatch(queued, intent -> {
            calls.incrementAndGet();
            return CommandAdapter.Outcome.acknowledged();
        });
        check(!result.adapterInvoked(), "grant expiring during snapshot refresh blocks adapter");
        check(result.rejection() == CommandDispatchGate.Rejection.GRANT_EXPIRED,
                "expiry during refresh is detected at final dispatch check");
        check(calls.get() == 0, "grant expiring during refresh never invokes adapter");
    }

    private static void rejectsSessionChangeDuringSnapshotRefresh() {
        Fixture fixture = fixture(127_000_000_000L, 232L);
        CommandAdmissionQueue.QueuedCommand queued = admit(fixture, "dispatch-session-race", "toy-A");
        AtomicLong session = new AtomicLong(232L);
        AtomicInteger calls = new AtomicInteger();
        var result = gate(fixture, session::get, () -> {
            session.incrementAndGet();
            return snapshot(fixture.clock().get(), "toy-A");
        }, fixture.clock()::get).dispatch(queued, intent -> {
            calls.incrementAndGet();
            return CommandAdapter.Outcome.acknowledged();
        });
        check(!result.adapterInvoked(), "session change during snapshot refresh blocks adapter");
        check(result.rejection() == CommandDispatchGate.Rejection.BRIDGE_SESSION_MISMATCH,
                "session is re-read after snapshot refresh");
        check(calls.get() == 0, "changed session never invokes adapter");
    }

    private static void rejectsStaleOrChangedTargetWithoutAdapterCall() {
        Fixture fixture = fixture(130_000_000_000L, 24L);
        CommandAdmissionQueue.QueuedCommand queued = admit(fixture, "dispatch-stale", "toy-A");
        AtomicInteger calls = new AtomicInteger();
        var stale = gate(fixture, () -> 24L,
                () -> new StopTargetValidator.DiscoverySnapshot("snapshot-1", 3L,
                        fixture.clock().get() - Duration.ofSeconds(5).toNanos(), List.of("toy-A")),
                fixture.clock()::get).dispatch(queued, intent -> {
                    calls.incrementAndGet();
                    return CommandAdapter.Outcome.acknowledged();
                });
        check(!stale.adapterInvoked(), "stale target snapshot blocks adapter");
        check(stale.rejection() == CommandDispatchGate.Rejection.TARGET_REJECTED,
                "stale snapshot has target rejection");
        check(calls.get() == 0, "stale target never invokes adapter");

        var unknown = gate(fixture, () -> 24L, () -> snapshot(fixture.clock().get(), "toy-B"),
                fixture.clock()::get).dispatch(queued, intent -> {
                    calls.incrementAndGet();
                    return CommandAdapter.Outcome.acknowledged();
                });
        check(!unknown.adapterInvoked(), "target absent from current discovery blocks adapter");
        check(calls.get() == 0, "unknown target never invokes adapter");
    }

    private static void rejectsChangedBridgeSessionWithoutAdapterCall() {
        Fixture fixture = fixture(140_000_000_000L, 25L);
        CommandAdmissionQueue.QueuedCommand queued = admit(fixture, "dispatch-session", "toy-A");
        AtomicInteger calls = new AtomicInteger();
        var result = gate(fixture, () -> 26L, () -> snapshot(fixture.clock().get(), "toy-A"),
                fixture.clock()::get).dispatch(queued, intent -> {
                    calls.incrementAndGet();
                    return CommandAdapter.Outcome.acknowledged();
                });
        check(!result.adapterInvoked(), "changed bridge session blocks old receipt");
        check(result.rejection() == CommandDispatchGate.Rejection.BRIDGE_SESSION_MISMATCH,
                "session change has stable rejection");
        check(calls.get() == 0, "old session receipt never invokes adapter");
    }

    private static void rejectsUnavailableProvidersAndClockWithoutAdapterCall() {
        Fixture fixture = fixture(150_000_000_000L, 27L);
        CommandAdmissionQueue.QueuedCommand queued = admit(fixture, "dispatch-provider", "toy-A");
        AtomicInteger calls = new AtomicInteger();
        var snapshotFailure = gate(fixture, () -> 27L,
                () -> { throw new IllegalStateException("offline snapshot provider"); },
                fixture.clock()::get).dispatch(queued, intent -> {
                    calls.incrementAndGet();
                    return CommandAdapter.Outcome.acknowledged();
                });
        check(!snapshotFailure.adapterInvoked(), "snapshot provider failure blocks adapter");
        check(snapshotFailure.rejection() == CommandDispatchGate.Rejection.SNAPSHOT_UNAVAILABLE,
                "snapshot provider failure is explicit");

        var sessionFailure = gate(fixture,
                () -> { throw new IllegalStateException("offline session provider"); },
                () -> snapshot(fixture.clock().get(), "toy-A"), fixture.clock()::get)
                .dispatch(queued, intent -> {
                    calls.incrementAndGet();
                    return CommandAdapter.Outcome.acknowledged();
                });
        check(!sessionFailure.adapterInvoked(), "session provider failure blocks adapter");
        check(sessionFailure.rejection() == CommandDispatchGate.Rejection.BRIDGE_SESSION_UNAVAILABLE,
                "session provider failure is explicit");

        var clockFailure = gate(fixture, () -> 27L, () -> snapshot(fixture.clock().get(), "toy-A"),
                () -> { throw new IllegalStateException("offline clock"); })
                .dispatch(queued, intent -> {
                    calls.incrementAndGet();
                    return CommandAdapter.Outcome.acknowledged();
                });
        check(!clockFailure.adapterInvoked(), "clock failure blocks adapter");
        check(clockFailure.rejection() == CommandDispatchGate.Rejection.CLOCK_UNAVAILABLE,
                "clock failure is explicit");
        check(calls.get() == 0, "provider/clock failures never invoke adapter");
    }

    private static void rejectsMalformedReceiptWithoutAdapterCall() {
        Fixture fixture = fixture(160_000_000_000L, 28L);
        CommandAdmissionQueue.QueuedCommand queued = admit(fixture, "dispatch-receipt", "toy-A");
        var receipt = queued.receipt();
        var malformed = new CommandAdmissionQueue.AdmissionReceipt(
                receipt.commandId(), receipt.commandBindingDigest(), "not-a-sha256", receipt.grantId(),
                receipt.targetSnapshotId(), receipt.targetGeneration(),
                receipt.grantExpiresAtMonotonicNanos(), receipt.bridgeSessionGeneration());
        var altered = new CommandAdmissionQueue.QueuedCommand(queued.intent(), malformed, queued.enqueueSequence());
        AtomicInteger calls = new AtomicInteger();
        var result = gate(fixture, () -> 28L, () -> snapshot(fixture.clock().get(), "toy-A"),
                fixture.clock()::get).dispatch(altered, intent -> {
                    calls.incrementAndGet();
                    return CommandAdapter.Outcome.acknowledged();
                });
        check(!result.adapterInvoked(), "malformed receipt checksum blocks adapter");
        check(result.rejection() == CommandDispatchGate.Rejection.RECEIPT_MISMATCH,
                "malformed receipt has stable rejection");
        check(calls.get() == 0, "malformed receipt never invokes adapter");
    }

    private static void mapsAdapterExceptionToUncertainWithoutRetry() {
        Fixture fixture = fixture(170_000_000_000L, 29L);
        CommandAdmissionQueue.QueuedCommand queued = admit(fixture, "dispatch-exception", "toy-A");
        AtomicInteger calls = new AtomicInteger();
        var result = gate(fixture, () -> 29L, () -> snapshot(fixture.clock().get(), "toy-A"),
                fixture.clock()::get).dispatch(queued, intent -> {
                    calls.incrementAndGet();
                    throw new IllegalStateException("adapter invocation began");
                });
        check(result.adapterInvoked(), "adapter exception is after invocation begins");
        check(result.outcome().state() == CommandAdapter.DeliveryState.UNCERTAIN,
                "adapter exception is conservatively uncertain");
        check(calls.get() == 1, "ambiguous adapter exception is not retried");
    }

    private static CommandDispatchGate gate(Fixture fixture,
                                             java.util.function.LongSupplier session,
                                             java.util.function.Supplier<StopTargetValidator.DiscoverySnapshot> snapshot,
                                             java.util.function.LongSupplier clock) {
        return new CommandDispatchGate(new StopTargetValidator(Duration.ofSeconds(5), clock),
                snapshot, session, clock);
    }

    private static void submit(Fixture fixture, String id, String toyId) {
        var intent = intent(id, toyId);
        var result = fixture.service().submit(intent, grant(intent, "grant-" + id, fixture.clock()));
        check(result.accepted(), "fixture command must be admitted");
    }

    private static CommandAdmissionQueue.QueuedCommand admit(Fixture fixture, String id, String toyId) {
        var intent = intent(id, toyId);
        var result = fixture.service().submit(intent, grant(intent, "grant-" + id, fixture.clock()));
        check(result.accepted(), "fixture command must be admitted");
        return fixture.service().pollNext();
    }

    private static Fixture fixture(long now, long session) {
        AtomicLong clock = new AtomicLong(now);
        var service = new CommandAdmissionService(
                new StopTargetValidator(Duration.ofSeconds(5), clock::get),
                new AuthorizationGrantValidator(Duration.ofSeconds(5), clock::get,
                        new AuthorizationGrantValidator.ReplayRegistry()),
                () -> snapshot(clock.get(), session, "toy-A"), () -> session);
        return new Fixture(service, clock);
    }

    private static CommandAdmissionQueue.Intent intent(String id, String toyId) {
        return new CommandAdmissionQueue.Intent("v1", id, CommandAdmissionQueue.Kind.FUNCTION_STOP,
                toyId, "snapshot-1", 3L, "a".repeat(64));
    }

    private static AuthorizationGrantValidator.AuthorizationGrant grant(
            CommandAdmissionQueue.Intent intent, String grantId, AtomicLong clock) {
        var binding = new AuthorizationGrantValidator.CommandBinding("v1", intent.commandId(),
                AuthorizationGrantValidator.CommandKind.FUNCTION_STOP,
                new StopTargetValidator.TargetRef(intent.targetId(), intent.targetSnapshotId(),
                        intent.targetGeneration()), intent.parametersDigest());
        long issued = clock.get();
        long expiry = issued + Duration.ofSeconds(2).toNanos();
        String nonce = "nonce-" + grantId;
        String actionId = "action-" + grantId;
        String digest = AuthorizationGrantValidator.computeIntentDigest(
                binding, grantId, nonce, actionId, issued, expiry);
        return new AuthorizationGrantValidator.AuthorizationGrant(
                grantId, nonce, actionId, binding, digest, issued, expiry);
    }

    private static StopTargetValidator.DiscoverySnapshot snapshot(long now, String... toyIds) {
        return new StopTargetValidator.DiscoverySnapshot("snapshot-1", 3L, now, List.of(toyIds));
    }

    private static StopTargetValidator.DiscoverySnapshot snapshot(
            long now, long bridgeSessionGeneration, String... toyIds) {
        return new StopTargetValidator.DiscoverySnapshot(
                "snapshot-1", 3L, now, List.of(toyIds), bridgeSessionGeneration);
    }

    private record Fixture(CommandAdmissionService service, AtomicLong clock) { }

    private static void check(boolean condition, String message) {
        checks++;
        if (!condition) throw new AssertionError(message);
    }
}
