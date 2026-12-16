package lmgc;

import java.io.IOException;
import java.util.List;

/** Minimal device boundary. Implementations must use finite timeouts. */
public interface DeviceTransport {

    record Health(boolean ok, int toyCount, List<String> toyIds, String detail) {
        public Health {
            toyIds = toyIds == null ? List.of() : List.copyOf(toyIds);
        }

        public Health(boolean ok, int toyCount, String detail) {
            this(ok, toyCount, List.of(), detail);
        }
    }

    /** Read-only status query (Lovense GetToys). Never activates a device. */
    Health getToys() throws IOException;

    /** Finite vibration; level and seconds are already clamped by the Governor. */
    void vibrate(int level, int seconds) throws IOException;

    /** Stop all activity. */
    void stop() throws IOException;

    String describe();
}
