package lmgc;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;

/** User-editable event-type -> haptic pattern table. The Governor clamps every value again at dispatch. */
public final class EventMapping {

    public static final class Pattern {
        public volatile boolean enabled;
        public volatile int level;
        public volatile int seconds;
        public volatile double minConfidence;

        public Pattern(boolean enabled, int level, int seconds, double minConfidence) {
            this.enabled = enabled;
            this.level = level;
            this.seconds = seconds;
            this.minConfidence = minConfidence;
        }
    }

    private final Map<String, Pattern> patterns = new LinkedHashMap<>();

    public static EventMapping defaults() {
        EventMapping m = new EventMapping();
        m.put("elimination", new Pattern(true, 3, 2, 0.75));
        m.put("assist", new Pattern(true, 2, 2, 0.75));
        m.put("final_blow", new Pattern(true, 4, 2, 0.75));
        m.put("multikill", new Pattern(true, 5, 3, 0.75));
        m.put("ultimate", new Pattern(true, 4, 3, 0.75));
        m.put("ult_ready", new Pattern(true, 2, 2, 0.75));
        m.put("on_fire", new Pattern(true, 3, 2, 0.75));
        m.put("potg", new Pattern(true, 4, 3, 0.75));
        m.put("crit_hit", new Pattern(true, 3, 2, 0.75));
        m.put("shield_crack", new Pattern(true, 4, 2, 0.75));
        m.put("knocked", new Pattern(true, 3, 2, 0.75));
        m.put("victory", new Pattern(true, 5, 3, 0.75));
        m.put("hitmarker", new Pattern(false, 1, 2, 0.75));
        m.put("overtime", new Pattern(false, 2, 2, 0.75));
        m.put("low_health", new Pattern(false, 2, 2, 0.75));
        m.put("death", new Pattern(false, 2, 2, 0.75));
        m.put("objective", new Pattern(false, 3, 3, 0.75));
        m.put("test", new Pattern(true, 2, 2, 0.0));
        return m;
    }

    public synchronized void put(String type, Pattern p) {
        if (!GameEvent.isValidType(type)) throw new IllegalArgumentException("invalid type " + type);
        patterns.put(type, p);
    }

    public synchronized Pattern get(String type) {
        return patterns.get(type);
    }

    public synchronized List<String> types() {
        return new ArrayList<>(patterns.keySet());
    }

    public synchronized void saveTo(Properties props) {
        for (Map.Entry<String, Pattern> e : patterns.entrySet()) {
            Pattern p = e.getValue();
            String k = "map." + e.getKey() + ".";
            props.setProperty(k + "enabled", Boolean.toString(p.enabled));
            props.setProperty(k + "level", Integer.toString(p.level));
            props.setProperty(k + "seconds", Integer.toString(p.seconds));
            props.setProperty(k + "minConfidence", Double.toString(p.minConfidence));
        }
    }

    public synchronized void loadFrom(Properties props) {
        for (String name : props.stringPropertyNames()) {
            if (!name.startsWith("map.") || !name.endsWith(".level")) continue;
            String type = name.substring(4, name.length() - ".level".length());
            if (!GameEvent.isValidType(type)) continue;
            String k = "map." + type + ".";
            try {
                patterns.put(type, new Pattern(
                        Boolean.parseBoolean(props.getProperty(k + "enabled", "false")),
                        Integer.parseInt(props.getProperty(k + "level", "2")),
                        Integer.parseInt(props.getProperty(k + "seconds", "2")),
                        Double.parseDouble(props.getProperty(k + "minConfidence", "0.75"))));
            } catch (NumberFormatException ignored) {
                // keep default on corrupt value
            }
        }
    }
}
