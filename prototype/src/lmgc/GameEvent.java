package lmgc;

import java.util.Objects;
import java.util.regex.Pattern;

/** A normalized game event from any source (manual, screen watcher, local API, log tail...). */
public record GameEvent(String type, String source, double confidence, long atMillis) {
    private static final Pattern TYPE = Pattern.compile("[a-z][a-z0-9_]{0,31}");

    public GameEvent {
        Objects.requireNonNull(type, "type");
        Objects.requireNonNull(source, "source");
        if (!isValidType(type)) throw new IllegalArgumentException("invalid event type: " + type);
        if (Double.isNaN(confidence) || confidence < 0 || confidence > 1) {
            throw new IllegalArgumentException("confidence must be within [0,1]");
        }
    }

    public static boolean isValidType(String type) {
        return type != null && TYPE.matcher(type).matches();
    }

    public static GameEvent manual(String type) {
        return new GameEvent(type, "manual", 1.0, System.currentTimeMillis());
    }
}
