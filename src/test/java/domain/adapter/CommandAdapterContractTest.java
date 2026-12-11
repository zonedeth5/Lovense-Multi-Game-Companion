package domain.adapter;

import domain.command.CommandAdmissionQueue;

public final class CommandAdapterContractTest {
    public static void main(String[] args) {
        preservesTypedIntentAtAdapterBoundary();
        representsDefinitePreDeliveryFailure();
        distinguishesApiAcknowledgementFromPhysicalCompletion();
        representsAmbiguousDelivery();
        rejectsMalformedOutcomeCodes();
        System.out.println("PASS: 5 typed adapter contract scenarios");
    }

    private static void preservesTypedIntentAtAdapterBoundary() {
        CommandAdmissionQueue.Intent intent = intent();
        CommandAdapter adapter = supplied -> {
            check(supplied == intent, "adapter must receive the exact typed intent");
            return CommandAdapter.Outcome.acknowledged();
        };
        check(adapter.dispatch(intent).state() == CommandAdapter.DeliveryState.API_ACKNOWLEDGED,
                "typed intent dispatch result");
    }

    private static void representsDefinitePreDeliveryFailure() {
        CommandAdapter.Outcome outcome = CommandAdapter.Outcome.notSent("TLS_HANDSHAKE_FAILED");
        check(outcome.state() == CommandAdapter.DeliveryState.DEFINITELY_NOT_SENT,
                "pre-delivery failure must be definitive");
        check(outcome.code().equals("TLS_HANDSHAKE_FAILED"), "failure code retained");
    }

    private static void distinguishesApiAcknowledgementFromPhysicalCompletion() {
        CommandAdapter.Outcome outcome = CommandAdapter.Outcome.acknowledged();
        check(outcome.state() == CommandAdapter.DeliveryState.API_ACKNOWLEDGED,
                "acknowledgement is transport/API-level only");
        check(outcome.code().equals("API_ACKNOWLEDGED"), "acknowledgement code stable");
        for (CommandAdapter.DeliveryState state : CommandAdapter.DeliveryState.values()) {
            check(!state.name().contains("PHYSICALLY_STOPPED"), "adapter must not claim physical stop");
        }
    }

    private static void representsAmbiguousDelivery() {
        CommandAdapter.Outcome outcome = CommandAdapter.Outcome.uncertain("TIMEOUT_AFTER_POSSIBLE_SEND");
        check(outcome.state() == CommandAdapter.DeliveryState.UNCERTAIN,
                "ambiguous delivery must remain uncertain");
        check(outcome.code().equals("TIMEOUT_AFTER_POSSIBLE_SEND"), "uncertainty reason retained");
    }

    private static void rejectsMalformedOutcomeCodes() {
        expectIllegal(() -> CommandAdapter.Outcome.notSent(""));
        expectIllegal(() -> CommandAdapter.Outcome.uncertain("timeout with spaces"));
        expectIllegal(() -> new CommandAdapter.Outcome(CommandAdapter.DeliveryState.API_ACKNOWLEDGED, "PHYSICALLY_STOPPED"));
        expectIllegal(() -> CommandAdapter.Outcome.notSent("PHYSICALLY_STOPPED"));
        expectIllegal(() -> CommandAdapter.Outcome.uncertain("PHYSICALLY_STOPPED"));
    }

    private static CommandAdmissionQueue.Intent intent() {
        return new CommandAdmissionQueue.Intent("v1", "command-1", CommandAdmissionQueue.Kind.FUNCTION_STOP,
                "toy-1", "snapshot-1", 1, "b".repeat(64));
    }

    private static void expectIllegal(Runnable operation) {
        try { operation.run(); } catch (IllegalArgumentException expected) { return; }
        throw new AssertionError("expected IllegalArgumentException");
    }

    private static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
}
