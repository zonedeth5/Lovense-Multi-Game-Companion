package domain.command;

import java.time.Duration;
import java.util.List;
import java.util.concurrent.atomic.AtomicLong;
import java.util.function.LongSupplier;
import java.util.function.Supplier;

public final class CommandAdmissionServiceTest {
    private static int checks;

    public static void main(String[] args) {
        admitsExactCurrentStopBindingAndReturnsReceipt();
        mapsActivationKindAndRejectsMismatchedGrant();
        rejectsStaleAndUnknownTargetsWithoutConsumingGrant();
        rejectsUnavailableSnapshotAndInvalidSessionBeforeGrantConsumption();
        rejectsUnboundAndMismatchedSnapshotsWithoutConsumingGrant();
        consumesExactGrantOnceAcrossAdmissionServiceInstances();
        rejectsMissingAndExpiredGrants();
        queueCapacityRejectionDoesNotConsumeGrant();
        System.out.println("PASS: " + checks + " assertions across 7 typed admission scenarios");
    }

    private static void admitsExactCurrentStopBindingAndReturnsReceipt() {
        long now = 10_000_000_000L;
        AtomicLong clock = new AtomicLong(now);
        CommandAdmissionQueue.Intent intent = intent("stop-1", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-A");
        var grant = grant(intent, "grant-stop-1", clock);
        var fixture = fixture(clock, () -> snapshot(now, "toy-A"), () -> 7L);

        var result = fixture.service().submit(intent, grant);
        check(result.accepted(), "exact current Stop target and grant should be admitted");
        check(result.rejection() == null, "accepted submission has no rejection");
        var queued = result.queuedCommand();
        check(queued != null, "accepted submission returns queued command");
        check(queued.receipt().commandId().equals(intent.commandId()), "receipt binds command ID");
        check(queued.receipt().grantId().equals(grant.grantId()), "receipt binds grant ID");
        check(queued.receipt().bindingDigest().equals(grant.intentDigest()), "receipt binds grant digest");
        check(queued.receipt().targetSnapshotId().equals("snapshot-1"), "receipt binds snapshot ID");
        check(queued.receipt().targetGeneration() == 3L, "receipt binds target generation");
        check(queued.receipt().grantExpiresAtMonotonicNanos() == grant.expiresAtMonotonicNanos(),
                "receipt binds grant expiry");
        check(queued.receipt().bridgeSessionGeneration() == 7L, "receipt binds bridge session generation");
        check(fixture.service().size() == 1, "accepted command enters bounded queue");
    }

    private static void mapsActivationKindAndRejectsMismatchedGrant() {
        long now = 20_000_000_000L;
        AtomicLong clock = new AtomicLong(now);
        var intent = intent("activate-1", CommandAdmissionQueue.Kind.ACTIVATE, "toy-A");
        var wrongKind = grant(intent, "grant-activate-wrong-kind", clock,
                AuthorizationGrantValidator.CommandKind.FUNCTION_STOP);
        var fixture = fixture(clock, () -> snapshot(now, "toy-A"), () -> 8L);
        var denied = fixture.service().submit(intent, wrongKind);
        check(!denied.accepted(), "Stop grant must not authorize activation");
        check(denied.rejection() == CommandAdmissionQueue.Rejection.ADMISSION_DENIED,
                "mismatched grant is rejected at admission policy boundary");

        var correctGrant = grant(intent, "grant-activate-correct-kind", clock);
        var accepted = fixture.service().submit(intent, correctGrant);
        check(accepted.accepted(), "exact activation grant should be accepted");
    }

    private static void rejectsStaleAndUnknownTargetsWithoutConsumingGrant() {
        long now = 30_000_000_000L;
        AtomicLong clock = new AtomicLong(now);
        var intent = intent("stop-stale", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-A");
        var grant = grant(intent, "grant-stale-target", clock);
        var staleFixture = fixture(clock, () -> new StopTargetValidator.DiscoverySnapshot(
                "snapshot-1", 3L, now - Duration.ofSeconds(5).toNanos(), List.of("toy-A")), () -> 9L);
        check(!staleFixture.service().submit(intent, grant).accepted(), "stale discovery must reject");

        var freshFixture = fixture(clock, () -> snapshot(now, "toy-A"), () -> 9L);
        check(freshFixture.service().submit(intent, grant).accepted(),
                "target rejection must happen before grant consumption");

        var unknownIntent = intent("stop-unknown", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-B");
        var unknownGrant = grant(unknownIntent, "grant-unknown-target", clock);
        var unknownFixture = fixture(clock, () -> snapshot(now, "toy-A"), () -> 9L);
        check(!unknownFixture.service().submit(unknownIntent, unknownGrant).accepted(),
                "unknown explicit target must reject");
    }

    private static void rejectsUnavailableSnapshotAndInvalidSessionBeforeGrantConsumption() {
        long now = 40_000_000_000L;
        AtomicLong clock = new AtomicLong(now);
        var intent = intent("stop-provider", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-A");
        var grant = grant(intent, "grant-provider-failure", clock);
        var unavailable = fixture(clock, () -> { throw new IllegalStateException("snapshot unavailable"); }, () -> 10L);
        check(!unavailable.service().submit(intent, grant).accepted(),
                "snapshot provider failure must fail closed");

        var invalidSession = fixture(clock, () -> snapshot(now, "toy-A"), () -> -1L);
        check(!invalidSession.service().submit(intent, grant).accepted(),
                "negative bridge session generation must fail closed");

        var recovered = fixture(clock, () -> snapshot(now, "toy-A"), () -> 10L);
        check(recovered.service().submit(intent, grant).accepted(),
                "pre-grant provider failures must not consume the grant");
    }

    private static void rejectsUnboundAndMismatchedSnapshotsWithoutConsumingGrant() {
        long now = 45_000_000_000L;
        AtomicLong clock = new AtomicLong(now);
        var intent = intent("stop-session-binding", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-A");
        var grant = grant(intent, "grant-session-binding", clock);
        var snapshot = new java.util.concurrent.atomic.AtomicReference<>(
                new StopTargetValidator.DiscoverySnapshot("snapshot-1", 3L, now, List.of("toy-A")));
        var service = new CommandAdmissionService(
                new StopTargetValidator(Duration.ofSeconds(5), clock::get), grantValidator(clock),
                snapshot::get, () -> 14L);

        check(!service.submit(intent, grant).accepted(),
                "legacy unbound snapshot must reject before grant consumption");
        snapshot.set(new StopTargetValidator.DiscoverySnapshot(
                "snapshot-1", 3L, now, List.of("toy-A"), 13L));
        check(!service.submit(intent, grant).accepted(),
                "snapshot from another bridge session must reject before grant consumption");
        snapshot.set(new StopTargetValidator.DiscoverySnapshot(
                "snapshot-1", 3L, now, List.of("toy-A"), 14L));
        check(service.submit(intent, grant).accepted(),
                "same grant remains usable after unbound and mismatched snapshot rejection");
    }

    private static void consumesExactGrantOnceAcrossAdmissionServiceInstances() {
        long now = 50_000_000_000L;
        AtomicLong clock = new AtomicLong(now);
        var intent = intent("stop-replay", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-A");
        var grant = grant(intent, "grant-replay", clock);
        var validator = grantValidator(clock);
        Supplier<StopTargetValidator.DiscoverySnapshot> snapshot =
                () -> new StopTargetValidator.DiscoverySnapshot(
                        "snapshot-1", 3L, now, List.of("toy-A"), 11L);
        var first = new CommandAdmissionService(new StopTargetValidator(Duration.ofSeconds(5), clock::get),
                validator, snapshot, () -> 11L);
        var second = new CommandAdmissionService(new StopTargetValidator(Duration.ofSeconds(5), clock::get),
                validator, snapshot, () -> 11L);
        check(first.submit(intent, grant).accepted(), "first admission consumes and accepts grant");
        var replay = second.submit(intent, grant);
        check(!replay.accepted(), "second service cannot replay consumed grant");
        check(replay.rejection() == CommandAdmissionQueue.Rejection.ADMISSION_DENIED,
                "replay fails closed at queue boundary");
        check(second.size() == 0, "replayed command never enters second queue");
    }

    private static void rejectsMissingAndExpiredGrants() {
        long now = 60_000_000_000L;
        AtomicLong clock = new AtomicLong(now);
        var intent = intent("stop-expired", CommandAdmissionQueue.Kind.FUNCTION_STOP, "toy-A");
        var fixture = fixture(clock, () -> snapshot(clock.get(), "toy-A"), () -> 12L);
        check(!fixture.service().submit(intent, null).accepted(), "missing grant must reject");
        var expired = grant(intent, "grant-expired", clock);
        clock.addAndGet(Duration.ofSeconds(5).toNanos());
        check(!fixture.service().submit(intent, expired).accepted(), "expired grant must reject");
        check(fixture.service().size() == 0, "missing/expired grant never queues");
    }

    private static void queueCapacityRejectionDoesNotConsumeGrant() {
        long now = 70_000_000_000L;
        AtomicLong clock = new AtomicLong(now);
        var fixture = fixture(clock, () -> snapshot(now, "toy-A"), () -> 13L);
        for (int i = 0; i < CommandAdmissionQueue.MAX_PENDING_COMMANDS; i++) {
            var intent = intent("fill-" + i, CommandAdmissionQueue.Kind.ACTIVATE, "toy-A");
            check(fixture.service().submit(intent, grant(intent, "grant-fill-" + i, clock)).accepted(),
                    "queue fill command " + i + " should be admitted");
        }
        var overflow = intent("overflow-1", CommandAdmissionQueue.Kind.ACTIVATE, "toy-A");
        var overflowGrant = grant(overflow, "grant-overflow", clock);
        var rejected = fixture.service().submit(overflow, overflowGrant);
        check(!rejected.accepted(), "command beyond queue capacity must reject");
        check(rejected.rejection() == CommandAdmissionQueue.Rejection.QUEUE_FULL,
                "queue capacity rejection is explicit");
        fixture.service().pollNext();
        check(fixture.service().submit(overflow, overflowGrant).accepted(),
                "queue capacity rejection must not consume authorization grant");
    }

    private static Fixture fixture(AtomicLong clock,
                                   Supplier<StopTargetValidator.DiscoverySnapshot> snapshots,
                                   LongSupplier sessionGeneration) {
        Supplier<StopTargetValidator.DiscoverySnapshot> sessionBoundSnapshots = () -> {
            StopTargetValidator.DiscoverySnapshot current = snapshots.get();
            if (current == null) return null;
            return new StopTargetValidator.DiscoverySnapshot(
                    current.snapshotId(), current.generation(), current.capturedAtMonotonicNanos(),
                    current.toyIds(), sessionGeneration.getAsLong());
        };
        return new Fixture(new CommandAdmissionService(
                new StopTargetValidator(Duration.ofSeconds(5), clock::get),
                grantValidator(clock), sessionBoundSnapshots, sessionGeneration));
    }

    private static AuthorizationGrantValidator grantValidator(AtomicLong clock) {
        return new AuthorizationGrantValidator(AuthorizationGrantValidator.DEFAULT_GRANT_LIFETIME,
                clock::get, new AuthorizationGrantValidator.ReplayRegistry());
    }

    private static StopTargetValidator.DiscoverySnapshot snapshot(long now, String... toyIds) {
        return new StopTargetValidator.DiscoverySnapshot("snapshot-1", 3L, now, List.of(toyIds));
    }

    private static CommandAdmissionQueue.Intent intent(String id, CommandAdmissionQueue.Kind kind, String toyId) {
        return new CommandAdmissionQueue.Intent("v1", id, kind, toyId, "snapshot-1", 3L, "a".repeat(64));
    }

    private static AuthorizationGrantValidator.AuthorizationGrant grant(
            CommandAdmissionQueue.Intent intent, String grantId, AtomicLong clock) {
        AuthorizationGrantValidator.CommandKind kind = intent.kind() == CommandAdmissionQueue.Kind.FUNCTION_STOP
                ? AuthorizationGrantValidator.CommandKind.FUNCTION_STOP
                : AuthorizationGrantValidator.CommandKind.ACTIVATE;
        return grant(intent, grantId, clock, kind);
    }

    private static AuthorizationGrantValidator.AuthorizationGrant grant(
            CommandAdmissionQueue.Intent intent, String grantId, AtomicLong clock,
            AuthorizationGrantValidator.CommandKind grantKind) {
        var binding = new AuthorizationGrantValidator.CommandBinding("v1", intent.commandId(), grantKind,
                new StopTargetValidator.TargetRef(intent.targetId(), intent.targetSnapshotId(),
                        intent.targetGeneration()), intent.parametersDigest());
        long issued = clock.get();
        long expiry = issued + Duration.ofSeconds(2).toNanos();
        String nonce = "nonce-" + grantId;
        String actionId = "user-action-" + grantId;
        String digest = AuthorizationGrantValidator.computeIntentDigest(
                binding, grantId, nonce, actionId, issued, expiry);
        return new AuthorizationGrantValidator.AuthorizationGrant(
                grantId, nonce, actionId, binding, digest, issued, expiry);
    }

    private record Fixture(CommandAdmissionService service) { }

    private static void check(boolean condition, String message) {
        checks++;
        if (!condition) throw new AssertionError(message);
    }
}
