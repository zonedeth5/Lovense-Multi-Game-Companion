package domain.adapter;

import domain.command.CommandAdmissionQueue;
import java.util.Objects;

/** Typed, transport-neutral boundary for commands already admitted by policy. */
@FunctionalInterface
public interface CommandAdapter {
    /** Invokes one typed command. Implementations must not retry ambiguous delivery. */
    Outcome dispatch(CommandAdmissionQueue.Intent intent);

    enum DeliveryState {
        DEFINITELY_NOT_SENT,
        API_ACKNOWLEDGED,
        UNCERTAIN
    }

    /** Transport outcome only; this type deliberately has no physical-device completion state. */
    record Outcome(DeliveryState state, String code) {
        public Outcome {
            Objects.requireNonNull(state, "state");
            if (code == null || !code.matches("[A-Z][A-Z0-9_]{0,63}")
                    || "PHYSICALLY_STOPPED".equals(code)) {
                throw new IllegalArgumentException("Outcome code must be a stable uppercase identifier");
            }
            if (state == DeliveryState.API_ACKNOWLEDGED && !"API_ACKNOWLEDGED".equals(code)) {
                throw new IllegalArgumentException("Acknowledgement code must remain API-level only");
            }
            if (state != DeliveryState.API_ACKNOWLEDGED && "API_ACKNOWLEDGED".equals(code)) {
                throw new IllegalArgumentException("API acknowledgement code requires acknowledgement state");
            }
        }

        public static Outcome notSent(String reasonCode) {
            return new Outcome(DeliveryState.DEFINITELY_NOT_SENT, reasonCode);
        }

        public static Outcome acknowledged() {
            return new Outcome(DeliveryState.API_ACKNOWLEDGED, "API_ACKNOWLEDGED");
        }

        public static Outcome uncertain(String reasonCode) {
            return new Outcome(DeliveryState.UNCERTAIN, reasonCode);
        }
    }
}
