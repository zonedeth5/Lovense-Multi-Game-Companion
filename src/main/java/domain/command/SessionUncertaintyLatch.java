package domain.command;

import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Monotonic fail-closed state shared by a command service across reconnects.
 *
 * <p>The latch has no reset operation. A lifecycle owner that reconstructs a
 * service after reconnect must inject the same latch instance. Explicit user
 * recovery is a separate state-machine operation and is intentionally not
 * implemented here.</p>
 */
public final class SessionUncertaintyLatch {
    private final AtomicBoolean latched = new AtomicBoolean(false);

    /** Records an ambiguous delivery. Once set, this instance remains latched. */
    public void markUncertain() { latched.set(true); }

    public boolean isLatched() { return latched.get(); }

    /** Only ordinary activation is blocked; a new explicit Stop still uses all normal gates. */
    public boolean blocks(CommandAdmissionQueue.Kind kind) {
        return kind == CommandAdmissionQueue.Kind.ACTIVATE && latched.get();
    }
}
