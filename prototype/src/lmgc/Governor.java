package lmgc;

import domain.adapter.CommandAdapter;
import domain.command.CommandAdmissionQueue;
import domain.command.CommandDispatchGate;
import domain.command.SessionRecoveryCoordinator;
import domain.command.SessionUncertaintyLatch;
import java.io.IOException;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.concurrent.Executor;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Consumer;
import java.util.function.LongSupplier;

/**
 * Single choke point between events and the device. Enforces the project safety baseline
 * (docs/SAFETY.md / README) and delegates command admission, single-use grants, target binding,
 * dispatch gating, and uncertainty latching to the repository's verified domain.command core.
 *  - never sends anything unless the user explicitly ARMED it; starts DISARMED
 *  - arming requires a fresh, healthy GetToys result and non-uncertain session; stale/failed health disarms
 *  - level clamped to 1..HARD_MAX_LEVEL (5 on Lovense's 0..20 scale); duration clamped 2..3 s
 *  - global cooldown, per-type duplicate suppression, bounded queue (32)
 *  - Emergency Stop bypasses the queue, disarms, invalidates pending work, sends Stop twice
 */
public final class Governor {
    public static final int HARD_MAX_LEVEL = 5;
    public static final int MIN_SECONDS = 2;
    public static final int MAX_SECONDS = 3;
    public static final int QUEUE_CAPACITY = 32;
    public static final long COOLDOWN_MS = 2000;
    public static final long DEDUPE_MS = 3000;
    public static final long HEALTH_STALE_MS = 30_000;

    public enum Decision {
        ACCEPTED, DISARMED, DEVICE_UNHEALTHY, SESSION_UNCERTAIN,
        UNMAPPED, MAPPING_DISABLED, LOW_CONFIDENCE, DUPLICATE, COOLDOWN, QUEUE_FULL
    }

    private final EventMapping mapping;
    private final Executor dispatcher;
    private final Executor stopper;
    private final LongSupplier clock;
    private final Consumer<String> log;
    private final CoreDomainBridge coreBridge;
    private final AtomicInteger pending = new AtomicInteger();

    private DeviceTransport transport;
    private boolean armed;
    private long generation;
    private DeviceTransport.Health lastHealth = new DeviceTransport.Health(false, 0, "not checked");
    private long lastHealthAt = Long.MIN_VALUE / 2;
    private long lastDispatchAt = Long.MIN_VALUE / 2;
    private final Map<String, Long> lastByType = new HashMap<>();
    private final Map<Decision, Integer> stats = new HashMap<>();
    private Runnable onChange = () -> { };

    public Governor(DeviceTransport transport, EventMapping mapping, Executor dispatcher, Executor stopper,
                    LongSupplier clock, Consumer<String> log) {
        this(transport, mapping, dispatcher, stopper, clock,
                () -> clock.getAsLong() * 1_000_000L, log);
    }

    public Governor(DeviceTransport transport, EventMapping mapping, Executor dispatcher, Executor stopper,
                    LongSupplier millisClock, LongSupplier nanoClock, Consumer<String> log) {
        this.transport = Objects.requireNonNull(transport);
        this.mapping = Objects.requireNonNull(mapping);
        this.dispatcher = Objects.requireNonNull(dispatcher);
        this.stopper = Objects.requireNonNull(stopper);
        this.clock = Objects.requireNonNull(millisClock);
        this.log = log == null ? s -> { } : log;
        this.coreBridge = new CoreDomainBridge(Objects.requireNonNull(nanoClock));
    }

    public void setOnChange(Runnable r) {
        this.onChange = r == null ? () -> { } : r;
    }

    public static int clampLevel(int level) {
        return Math.max(1, Math.min(HARD_MAX_LEVEL, level));
    }

    public static int clampSeconds(int s) {
        return Math.max(MIN_SECONDS, Math.min(MAX_SECONDS, s));
    }

    // ------------------------------------------------------------------ state

    public synchronized boolean isArmed() {
        return armed;
    }

    public synchronized DeviceTransport transport() {
        return transport;
    }

    public synchronized DeviceTransport.Health lastHealth() {
        return lastHealth;
    }

    public synchronized boolean isHealthy() {
        return lastHealth.ok() && clock.getAsLong() - lastHealthAt <= HEALTH_STALE_MS;
    }

    public boolean isUncertain() {
        return coreBridge.isUncertain();
    }

    public List<SessionUncertaintyLatch.UnresolvedOutcome> unresolvedOutcomes() {
        return coreBridge.unresolvedOutcomes();
    }

    public synchronized Map<Decision, Integer> stats() {
        return new HashMap<>(stats);
    }

    /** Swapping device config always disarms and forgets health. */
    public void setTransport(DeviceTransport t) {
        synchronized (this) {
            transport = Objects.requireNonNull(t);
            armed = false;
            generation++;
            lastHealth = new DeviceTransport.Health(false, 0, "not checked");
            lastHealthAt = Long.MIN_VALUE / 2;
            coreBridge.rotateSession();
        }
        log.accept("Device set to: " + t.describe() + " (disarmed)");
        onChange.run();
    }

    /** Read-only GetToys. Disarms on failure. Safe to call from a background thread. */
    public DeviceTransport.Health checkHealth() {
        DeviceTransport t;
        synchronized (this) {
            t = transport;
        }
        DeviceTransport.Health h;
        try {
            h = t.getToys();
        } catch (IOException | RuntimeException e) {
            h = new DeviceTransport.Health(false, 0, "check failed: " + e.getMessage());
        }
        boolean disarmed = false;
        synchronized (this) {
            if (t != transport) return h; // config changed meanwhile; ignore stale result
            lastHealth = h;
            lastHealthAt = clock.getAsLong();
            if (h.ok()) {
                List<String> ids = h.toyIds().isEmpty() ? List.of("toy-0") : h.toyIds();
                coreBridge.updateDiscovery(ids);
            } else if (armed) {
                armed = false;
                generation++;
                disarmed = true;
            }
        }
        if (disarmed) log.accept("Device unhealthy -> DISARMED (" + h.detail() + ")");
        onChange.run();
        return h;
    }

    /** Disarm if the last health check is too old (call periodically). */
    public void enforceFreshness() {
        boolean disarmed = false;
        synchronized (this) {
            if (armed && !isHealthy()) {
                armed = false;
                generation++;
                disarmed = true;
            }
        }
        if (disarmed) {
            log.accept("Health check stale -> DISARMED");
            onChange.run();
        }
    }

    public boolean arm() {
        synchronized (this) {
            if (coreBridge.isUncertain()) {
                log.accept("Cannot arm: session latched UNCERTAIN after transport error — recover session first");
                return false;
            }
            if (!isHealthy()) {
                log.accept("Cannot arm: device not verified healthy (run Check Device first)");
                return false;
            }
            armed = true;
        }
        log.accept("ARMED - events can now trigger the device");
        onChange.run();
        return true;
    }

    public void disarm(String why) {
        synchronized (this) {
            armed = false;
            generation++;
        }
        log.accept("DISARMED (" + why + ")");
        onChange.run();
    }

    public SessionRecoveryCoordinator.RecoveryResult recoverUncertainSession(
            SessionRecoveryCoordinator.ExplicitUserConfirmation confirmation) {
        coreBridge.rotateSession();
        checkHealth();
        SessionRecoveryCoordinator.RecoveryResult result = coreBridge.recoverSession(confirmation);
        if (result.recovered()) {
            log.accept("Session uncertainty cleared after explicit user confirmation");
        } else {
            log.accept("Session recovery rejected: " + result.rejection());
        }
        onChange.run();
        return result;
    }

    // ------------------------------------------------------------------ events

    public Decision submit(GameEvent e) {
        Decision d;
        int level = 0;
        int seconds = 0;
        long gen;
        DeviceTransport t;
        synchronized (this) {
            long now = clock.getAsLong();
            EventMapping.Pattern p = mapping.get(e.type());
            if (coreBridge.isUncertain()) d = Decision.SESSION_UNCERTAIN;
            else if (!armed) d = Decision.DISARMED;
            else if (!isHealthy()) d = Decision.DEVICE_UNHEALTHY;
            else if (p == null) d = Decision.UNMAPPED;
            else if (!p.enabled) d = Decision.MAPPING_DISABLED;
            else if (e.confidence() < p.minConfidence) d = Decision.LOW_CONFIDENCE;
            else if (now - lastByType.getOrDefault(e.type(), Long.MIN_VALUE / 2) < DEDUPE_MS) d = Decision.DUPLICATE;
            else if (now - lastDispatchAt < COOLDOWN_MS) d = Decision.COOLDOWN;
            else if (pending.get() >= QUEUE_CAPACITY) d = Decision.QUEUE_FULL;
            else {
                d = Decision.ACCEPTED;
                level = clampLevel(p.level);
                seconds = clampSeconds(p.seconds);
                lastDispatchAt = now;
                lastByType.put(e.type(), now);
                pending.incrementAndGet();
            }
            stats.merge(d, 1, Integer::sum);
            gen = generation;
            t = transport;
        }
        if (d != Decision.ACCEPTED) {
            log.accept("event " + e.type() + " from " + e.source() + String.format(" (%.2f)", e.confidence()) + " -> " + d);
            return d;
        }
        final int lv = level;
        final int sec = seconds;
        log.accept("event " + e.type() + " from " + e.source() + String.format(" (%.2f)", e.confidence())
                + " -> ACCEPTED: level " + lv + " for " + sec + "s");
        try {
            dispatcher.execute(() -> dispatch(t, gen, lv, sec));
        } catch (RuntimeException ex) {
            pending.decrementAndGet();
            log.accept("dispatch rejected: " + ex);
        }
        onChange.run();
        return d;
    }

    private void dispatch(DeviceTransport t, long gen, int level, int seconds) {
        try {
            synchronized (this) {
                if (gen != generation || !armed || t != transport || coreBridge.isUncertain()) {
                    log.accept("dropped queued command (disarmed / emergency stop / uncertain)");
                    return;
                }
            }
            String targetId = coreBridge.primaryTargetId();
            String params = "{\"action\":\"Vibrate:" + level + "\",\"timeSec\":" + seconds + "}";
            CommandDispatchGate.DispatchResult result = coreBridge.admitAndDispatch(
                    CommandAdmissionQueue.Kind.ACTIVATE,
                    targetId,
                    params,
                    intent -> {
                        try {
                            t.vibrate(level, seconds);
                            return CommandAdapter.Outcome.acknowledged();
                        } catch (IOException | RuntimeException ex) {
                            log.accept("device command failed: " + ex.getMessage());
                            return CommandAdapter.Outcome.uncertain("TRANSPORT_IO_UNCERTAIN");
                        }
                    });
            if (!result.adapterInvoked()) {
                log.accept("domain dispatch gate rejected command: " + result.rejection());
                synchronized (this) {
                    armed = false;
                    generation++;
                }
                onChange.run();
            } else if (result.outcome().state() == CommandAdapter.DeliveryState.UNCERTAIN) {
                synchronized (this) {
                    armed = false;
                    generation++;
                    lastHealth = new DeviceTransport.Health(false, 0, "command outcome uncertain");
                }
                log.accept("DISARMED & LATCHED UNCERTAIN after ambiguous command outcome (recover required)");
                onChange.run();
            }
        } finally {
            pending.decrementAndGet();
        }
    }

    /** Highest priority: disarm, invalidate queue, send Stop via domain gate & fallback Stop twice. */
    public void emergencyStop(String why) {
        DeviceTransport t;
        synchronized (this) {
            armed = false;
            generation++;
            t = transport;
        }
        log.accept("EMERGENCY STOP (" + why + ")");
        stopper.execute(() -> {
            String targetId = coreBridge.primaryTargetId();
            if (targetId != null) {
                CommandDispatchGate.DispatchResult res = coreBridge.admitAndDispatch(
                        CommandAdmissionQueue.Kind.FUNCTION_STOP,
                        targetId,
                        "{\"action\":\"Stop\"}",
                        intent -> {
                            sendStop(t);
                            return CommandAdapter.Outcome.acknowledged();
                        });
                if (!res.adapterInvoked()) {
                    sendStop(t);
                }
            } else {
                sendStop(t);
            }
            try {
                Thread.sleep(400); // catch a Function call that was already in flight
            } catch (InterruptedException ie) {
                Thread.currentThread().interrupt();
            }
            sendStop(t);
        });
        onChange.run();
    }

    private void sendStop(DeviceTransport t) {
        try {
            t.stop();
        } catch (IOException | RuntimeException ex) {
            log.accept("Stop failed: " + ex.getMessage() + " - use the Stop control in Lovense Remote");
        }
    }

    public int pending() {
        return pending.get();
    }
}
