package lmgc;

import java.awt.Rectangle;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.io.Reader;
import java.io.Writer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Properties;
import javax.imageio.ImageIO;

/** Settings + screen rules persisted under %APPDATA%\LMGC (or ~/.lmgc). No secrets besides the local API token. */
public final class Config {
    public final Path dir;
    public final Properties props = new Properties();

    public Config(Path dir) {
        this.dir = dir;
    }

    public static Path defaultDir() {
        String appData = System.getenv("APPDATA");
        return appData != null ? Path.of(appData, "LMGC") : Path.of(System.getProperty("user.home"), ".lmgc");
    }

    public void load() {
        Path f = dir.resolve("config.properties");
        if (Files.isRegularFile(f)) {
            try (Reader r = Files.newBufferedReader(f, StandardCharsets.UTF_8)) {
                props.load(r);
            } catch (IOException ignored) {
                // start with defaults
            }
        }
        props.putIfAbsent("lovense.host", "127-0-0-1.lovense.club");
        props.putIfAbsent("lovense.port", "30010");
        props.putIfAbsent("lovense.https", "true");
        props.putIfAbsent("dryRun", "true");
        props.putIfAbsent("api.port", "47821");
        props.putIfAbsent("api.autostart", "true");
        props.putIfAbsent("watcher.fps", "8");
        props.putIfAbsent("ui.darkMode", "true");
        if (props.getProperty("api.token", "").length() < 16) props.setProperty("api.token", LocalEventServer.newToken());
    }

    public void save() throws IOException {
        Files.createDirectories(dir);
        try (Writer w = Files.newBufferedWriter(dir.resolve("config.properties"), StandardCharsets.UTF_8)) {
            props.store(w, "Lovense Multi-Game Companion prototype");
        }
    }

    public String get(String k) {
        return props.getProperty(k);
    }

    public int getInt(String k, int def) {
        try {
            return Integer.parseInt(props.getProperty(k));
        } catch (RuntimeException e) {
            return def;
        }
    }

    public boolean getBool(String k) {
        return Boolean.parseBoolean(props.getProperty(k));
    }

    public void set(String k, Object v) {
        props.setProperty(k, String.valueOf(v));
    }

    // ---------------------------------------------------------------- screen rules

    public void saveRules(List<ScreenWatcher.Rule> rules) throws IOException {
        Path rd = dir.resolve("rules");
        Files.createDirectories(rd);
        Properties p = new Properties();
        int i = 0;
        for (ScreenWatcher.Rule r : rules) {
            String k = "rule." + i + ".";
            p.setProperty(k + "name", r.name);
            p.setProperty(k + "event", r.eventType);
            p.setProperty(k + "x", Integer.toString(r.region.x));
            p.setProperty(k + "y", Integer.toString(r.region.y));
            p.setProperty(k + "w", Integer.toString(r.region.width));
            p.setProperty(k + "h", Integer.toString(r.region.height));
            p.setProperty(k + "threshold", Double.toString(r.threshold));
            ImageIO.write(r.template, "png", rd.resolve("rule-" + i + ".png").toFile());
            i++;
        }
        p.setProperty("count", Integer.toString(i));
        try (Writer w = Files.newBufferedWriter(rd.resolve("rules.properties"), StandardCharsets.UTF_8)) {
            p.store(w, "screen watch rules");
        }
    }

    public List<ScreenWatcher.Rule> loadRules() {
        List<ScreenWatcher.Rule> out = new ArrayList<>();
        Path rd = dir.resolve("rules");
        Path f = rd.resolve("rules.properties");
        if (!Files.isRegularFile(f)) return out;
        Properties p = new Properties();
        try (Reader r = Files.newBufferedReader(f, StandardCharsets.UTF_8)) {
            p.load(r);
            int n = Integer.parseInt(p.getProperty("count", "0"));
            for (int i = 0; i < n && i < 64; i++) {
                String k = "rule." + i + ".";
                BufferedImage img = ImageIO.read(rd.resolve("rule-" + i + ".png").toFile());
                if (img == null) continue;
                Rectangle reg = new Rectangle(Integer.parseInt(p.getProperty(k + "x")), Integer.parseInt(p.getProperty(k + "y")),
                        Integer.parseInt(p.getProperty(k + "w")), Integer.parseInt(p.getProperty(k + "h")));
                out.add(new ScreenWatcher.Rule(p.getProperty(k + "name"), p.getProperty(k + "event"), reg, img,
                        Double.parseDouble(p.getProperty(k + "threshold", "0.8"))));
            }
        } catch (IOException | RuntimeException ignored) {
            // corrupt rules are skipped, never fatal
        }
        return out;
    }
}
