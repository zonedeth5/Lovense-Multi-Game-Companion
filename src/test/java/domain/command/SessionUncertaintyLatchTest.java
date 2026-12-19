package domain.command;

import domain.adapter.CommandAdapter;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.function.Supplier;

/** Offline integration tests for the bridge-session uncertainty latch. */
public final class SessionUncertaintyLatchTest {
    private static int checks;

    public static void main(String[] args) {
        uncertainOutcomeBlocksActivationAcrossTargetsAndReconnect();
        explicitStopRemainsAvailableButDoesNotClearLatch();
        definitePreDeliveryFailureAndAcknowledgementDoNotLatch();
        adapterExceptionLatchesWithoutRetry();
        uncertaintyDuringRefreshBlocksBeforeAdapterInvocation();
        System.out.println("PASS: " + checks + " assertions across 5 session uncertainty scenarios");
    }

    private static void uncertainOutcomeBlocksActivationAcrossTargetsAndReconnect() {
        Fixture fixture = fixture();
        CommandAdmissionQueue.Intent stop = intent("uncertain-stop", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-A");
        check(fixture.service().submit(stop, grant(stop, "grant-uncertain-stop", fixture.clock())).accepted(),
                "explicit Stop with exact grant is admitted before uncertainty");
        var result = fixture.service().dispatchNext(ignored -> CommandAdapter.Outcome.uncertain("TIMEOUT_AFTER_WRITE"));
        check(result.adapterInvoked(), "uncertain result follows adapter invocation");
        check(result.outcome().state() == CommandAdapter.DeliveryState.UNCERTAIN,
                "adapter uncertainty is preserved");
        check(fixture.latch().isLatched(), "uncertain outcome latches shared session state");

        fixture.session().incrementAndGet(); // Simulate reconnect/session generation change only.
        CommandAdmissionQueue.Intent activation = intent(
                "blocked-activation", CommandAdmissionQueue.Kind.ACTIVATE, "toy-B");
        var activationGrant = grant(activation, "grant-blocked-activation", fixture.clock());
        var reconnectedService = service(fixture, fixture.latch());
        var blocked = reconnectedService.submit(activation, activationGrant);
        check(!blocked.accepted(), "latched session rejects activation on a different target after service reconstruction");
        check(reconnectedService.size() == 0, "blocked activation never enters the queue");

        // Reusing the same grant through a fresh service/latch proves the
        // blocked admission did not consume its one-shot authorization.
        var freshService = service(fixture, new SessionUncertaintyLatch());
        check(freshService.submit(activation, activationGrant).accepted(),
                "uncertainty denial occurs before consuming the activation grant");
    }

    private static void explicitStopRemainsAvailableButDoesNotClearLatch() {
        Fixture fixture = fixture();
        latchWithUncertainStop(fixture, "latch-first");
        fixture.session().incrementAndGet();

        CommandAdmissionQueue.Intent recoveryStop = intent(
                "new-explicit-stop", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-B");
        check(fixture.service().submit(recoveryStop,
                grant(recoveryStop, "grant-new-explicit-stop", fixture.clock())).accepted(),
                "new explicit Stop remains admissible while latched");
        var result = fixture.service().dispatchNext(ignored -> CommandAdapter.Outcome.acknowledged());
        check(result.adapterInvoked(), "new explicit Stop can reach the offline adapter");
        check(result.outcome().state() == CommandAdapter.DeliveryState.API_ACKNOWLEDGED,
                "Stop acknowledgement remains transport-level");
        check(fixture.latch().isLatched(), "Stop acknowledgement does not clear uncertainty");
        CommandAdmissionQueue.Intent activation = intent(
                "still-blocked", CommandAdmissionQueue.Kind.ACTIVATE, "toy-A");
        check(!fixture.service().submit(activation,
                grant(activation, "grant-still-blocked", fixture.clock())).accepted(),
                "activation remains blocked after Stop acknowledgement");
    }

    private static void definitePreDeliveryFailureAndAcknowledgementDoNotLatch() {
        Fixture fixture = fixture();
        CommandAdmissionQueue.Intent firstStop = intent(
                "not-sent-stop", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-A");
        check(fixture.service().submit(firstStop,
                grant(firstStop, "grant-not-sent-stop", fixture.clock())).accepted(),
                "pre-delivery test Stop admitted");
        var notSent = fixture.service().dispatchNext(
                ignored -> CommandAdapter.Outcome.notSent("CONNECT_FAILED_BEFORE_WRITE"));
        check(notSent.outcome().state() == CommandAdapter.DeliveryState.DEFINITELY_NOT_SENT,
                "definitive pre-delivery failure remains distinct");
        check(!fixture.latch().isLatched(), "definitive pre-delivery failure does not latch");

        CommandAdmissionQueue.Intent activation = intent(
                "activation-after-not-sent", CommandAdmissionQueue.Kind.ACTIVATE, "toy-B");
        check(fixture.service().submit(activation,
                grant(activation, "grant-after-not-sent", fixture.clock())).accepted(),
                "activation remains admissible after definitive pre-delivery failure");
        var acknowledged = fixture.service().dispatchNext(ignored -> CommandAdapter.Outcome.acknowledged());
        check(acknowledged.outcome().state() == CommandAdapter.DeliveryState.API_ACKNOWLEDGED,
                "API acknowledgement remains distinct from physical completion");
        check(!fixture.latch().isLatched(), "API acknowledgement does not latch");
    }

    private static void adapterExceptionLatchesWithoutRetry() {
        Fixture fixture = fixture();
        CommandAdmissionQueue.Intent stop = intent(
                "exception-stop", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-A");
        check(fixture.service().submit(stop,
                grant(stop, "grant-exception-stop", fixture.clock())).accepted(),
                "exception test Stop admitted");
        AtomicInteger calls = new AtomicInteger();
        var result = fixture.service().dispatchNext(ignored -> {
            calls.incrementAndGet();
            throw new IllegalStateException("ambiguous adapter failure");
        });
        check(result.outcome().state() == CommandAdapter.DeliveryState.UNCERTAIN,
                "adapter exception is classified uncertain");
        check(calls.get() == 1, "ambiguous adapter exception is not retried");
        check(fixture.latch().isLatched(), "adapter exception latches session state");
    }

    private static void uncertaintyDuringRefreshBlocksBeforeAdapterInvocation() {
        Fixture fixture = fixture();
        CommandAdmissionQueue.Intent activation = intent(
                "refresh-race-activation", CommandAdmissionQueue.Kind.ACTIVATE, "toy-A");
        var submission = fixture.service().submit(activation,
                grant(activation, "grant-refresh-race", fixture.clock()));
        check(submission.accepted(), "activation is admitted before uncertainty occurs");
        var queued = fixture.service().pollNext();
        Supplier<StopTargetValidator.DiscoverySnapshot> provider = () -> {
            fixture.latch().markUncertain(new SessionUncertaintyLatch.UnresolvedOutcome(
                    "refresh-race-activation", CommandAdmissionQueue.Kind.ACTIVATE,
                    fixture.session().get(), "SYNTHETIC_RACE"));
            return snapshot(fixture.clock().get());
        };
        var gate = new CommandDispatchGate(
                new StopTargetValidator(Duration.ofSeconds(5), fixture.clock()::get),
                provider, fixture.session()::get, fixture.clock()::get, fixture.latch());
        AtomicInteger calls = new AtomicInteger();
        var result = gate.dispatch(queued, ignored -> {
            calls.incrementAndGet();
            return CommandAdapter.Outcome.acknowledged();
        });
        check(!result.adapterInvoked(), "latch set during refresh blocks adapter at final gate");
        check(result.rejection() == CommandDispatchGate.Rejection.SESSION_UNCERTAIN,
                "late latch has stable dispatch rejection");
        check(calls.get() == 0, "late latch never invokes adapter");
    }

    private static void latchWithUncertainStop(Fixture fixture, String commandId) {
        CommandAdmissionQueue.Intent stop = intent(
                commandId, CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-A");
        check(fixture.service().submit(stop, grant(stop, "grant-" + commandId, fixture.clock())).accepted(),
                "latch setup Stop admitted");
        fixture.service().dispatchNext(ignored -> CommandAdapter.Outcome.uncertain("MALFORMED_RESPONSE"));
        check(fixture.latch().isLatched(), "latch setup reached uncertain state");
    }

    private static Fixture fixture() {
        AtomicLong clock = new AtomicLong(200_000_000_000L);
        AtomicLong session = new AtomicLong(41L);
        SessionUncertaintyLatch latch = new SessionUncertaintyLatch();
        AuthorizationGrantValidator grants = new AuthorizationGrantValidator(
                Duration.ofSeconds(5), clock::get, new AuthorizationGrantValidator.ReplayRegistry());
        return new Fixture(clock, session, latch, grants,
                service(clock, session, latch, grants));
    }

    private static CommandAdmissionService service(Fixture fixture, SessionUncertaintyLatch latch) {
        return service(fixture.clock(), fixture.session(), latch, fixture.grants());
    }

    private static CommandAdmissionService service(
            AtomicLong clock, AtomicLong session, SessionUncertaintyLatch latch,
            AuthorizationGrantValidator grants) {
        return new CommandAdmissionService(
                new StopTargetValidator(Duration.ofSeconds(5), clock::get), grants,
                () -> snapshot(clock.get(), session.get()), session::get, latch);
    }

    private static StopTargetValidator.DiscoverySnapshot snapshot(long now) {
        return new StopTargetValidator.DiscoverySnapshot(
                "snapshot-1", 3L, now, List.of("toy-A", "toy-B"));
    }

    private static StopTargetValidator.DiscoverySnapshot snapshot(long now, long bridgeSessionGeneration) {
        return new StopTargetValidator.DiscoverySnapshot(
                "snapshot-1", 3L, now, List.of("toy-A", "toy-B"), bridgeSessionGeneration);
    }

    private static CommandAdmissionQueue.Intent intent(
            String id, CommandAdmissionQueue.Kind kind, String target) {
        return new CommandAdmissionQueue.Intent(
                "v1", id, kind, target, "snapshot-1", 3L, "a".repeat(64));
    }

    private static AuthorizationGrantValidator.AuthorizationGrant grant(
            CommandAdmissionQueue.Intent intent, String grantId, AtomicLong clock) {
        var kind = intent.kind() == CommandAdmissionQueue.Kind.FUNCTION_STOP
                ? AuthorizationGrantValidator.CommandKind.FUNCTION_STOP
                : AuthorizationGrantValidator.CommandKind.ACTIVATE;
        var binding = new AuthorizationGrantValidator.CommandBinding(
                "v1", intent.commandId(), kind,
                new StopTargetValidator.TargetRef(
                        intent.targetId(), intent.targetSnapshotId(), intent.targetGeneration()),
                intent.parametersDigest());
        long issued = clock.get();
        long expiry = issued + Duration.ofSeconds(2).toNanos();
        String nonce = "nonce-" + grantId;
        String actionId = "user-action-" + grantId;
        String digest = AuthorizationGrantValidator.computeIntentDigest(
                binding, grantId, nonce, actionId, issued, expiry);
        return new AuthorizationGrantValidator.AuthorizationGrant(
                grantId, nonce, actionId, binding, digest, issued, expiry);
    }

    private record Fixture(
            AtomicLong clock, AtomicLong session, SessionUncertaintyLatch latch,
            AuthorizationGrantValidator grants, CommandAdmissionService service) { }

    private static void check(boolean condition, String message) {
        checks++;
        if (!condition) throw new AssertionError(message);
    }
}
