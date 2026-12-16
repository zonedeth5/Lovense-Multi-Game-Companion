package lmgc;

import java.awt.Rectangle;
import java.awt.image.BufferedImage;
import java.util.List;
import java.util.Objects;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.Consumer;
import java.util.function.Function;
import java.util.function.LongSupplier;

/**
 * Captures user-defined screen regions (java.awt.Robot - pixels only, no game process access)
 * and emits a GameEvent on the rising edge of a template match.
 * Tip: run the game in borderless-windowed mode; exclusive fullscreen may capture black.
 */
public final class ScreenWatcher {

    public static final class Rule {
        public final String name;
        public final String eventType;
        public final Rectangle region;
        public final BufferedImage template;
        public volatile double threshold;
        public volatile double release;
        public volatile long refractoryMs = 1500;
        final TemplateDetector.Prepared prepared;
        volatile double lastScore;
        volatile double peakScore;
        boolean latched;
        long lastFire = Long.MIN_VALUE / 2;

        public Rule(String name, String eventType, Rectangle region, BufferedImage template, double threshold) {
            if (!GameEvent.isValidType(eventType)) throw new IllegalArgumentException("bad event type");
            if (region.width < 4 || region.height < 4) throw new IllegalArgumentException("region too small");
            this.name = Objects.requireNonNull(name);
            this.eventType = eventType;
            this.region = new Rectangle(region);
            this.template = Objects.requireNonNull(template);
            this.threshold = threshold;
            this.release = Math.max(0.0, threshold - 0.2);
            this.prepared = TemplateDetector.prepare(template);
        }

        public double lastScore() {
            return lastScore;
        }

        public double peakScore() {
            return peakScore;
        }

        public void resetPeak() {
            peakScore = 0;
        }
    }

    private final List<Rule> rules = new CopyOnWriteArrayList<>();
    private final Function<Rectangle, BufferedImage> capture;
    private final Consumer<GameEvent> sink;
    private final LongSupplier clock;
    private volatile int fps = 8;
    private volatile Thread thread;
    private volatile Runnable onTick = () -> { };

    public ScreenWatcher(Function<Rectangle, BufferedImage> capture, Consumer<GameEvent> sink, LongSupplier clock) {
        this.capture = capture;
        this.sink = sink;
        this.clock = clock;
    }

    public List<Rule> rules() {
        return rules;
    }

    public void setFps(int fps) {
        this.fps = Math.max(1, Math.min(30, fps));
    }

    public void setOnTick(Runnable r) {
        onTick = r == null ? () -> { } : r;
    }

    /** Pure decision step (unit-tested): score a crop and return an event on rising edge, else null. */
    public GameEvent evaluate(Rule r, BufferedImage crop) {
        double s = TemplateDetector.score(r.prepared, crop);
        r.lastScore = s;
        if (s > r.peakScore) r.peakScore = s;
        long now = clock.getAsLong();
        if (r.latched) {
            if (s < r.release) r.latched = false;
            return null;
        }
        if (s >= r.threshold && now - r.lastFire >= r.refractoryMs) {
            r.latched = true;
            r.lastFire = now;
            return new GameEvent(r.eventType, "screen:" + r.name, s, now);
        }
        return null;
    }

    public synchronized void start() {
        if (thread != null) return;
        Thread t = new Thread(this::loop, "screen-watcher");
        t.setDaemon(true);
        thread = t;
        t.start();
    }

    public synchronized void stop() {
        Thread t = thread;
        thread = null;
        if (t != null) t.interrupt();
    }

    public boolean isRunning() {
        return thread != null;
    }

    private void loop() {
        while (thread == Thread.currentThread()) {
            long started = System.nanoTime();
            for (Rule r : rules) {
                try {
                    BufferedImage crop = capture.apply(r.region);
                    GameEvent e = evaluate(r, crop);
                    if (e != null) sink.accept(e);
                } catch (RuntimeException ex) {
                    r.lastScore = 0;
                }
            }
            onTick.run();
            long sleepMs = 1000L / fps - (System.nanoTime() - started) / 1_000_000L;
            try {
                Thread.sleep(Math.max(5, sleepMs));
            } catch (InterruptedException ie) {
                return;
            }
        }
    }
}
