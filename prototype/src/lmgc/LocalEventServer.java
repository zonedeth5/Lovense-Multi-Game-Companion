package lmgc;

import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.HexFormat;
import java.util.concurrent.Executors;
import java.util.function.Consumer;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Loopback-only event intake for external detectors (your deep-learning screen model,
 * AutoHotkey/Stream Deck hotkeys, Workshop log tailers...).
 *
 *   POST /event   {"type":"elimination","confidence":0.93,"source":"dl-model"}
 *   POST /estop   (no body)
 *   GET  /status
 *
 * Every request needs header "X-LMGC-Token: <token>". The custom header also forces a CORS
 * preflight, so web pages in a browser cannot fire events. Events still pass through the
 * Governor: nothing reaches the device unless the user armed it in the UI.
 */
public final class LocalEventServer {
    public static final int MAX_BODY = 2048;
    private static final Pattern TYPE = Pattern.compile("\"type\"\\s*:\\s*\"([^\"]{1,64})\"");
    private static final Pattern SOURCE = Pattern.compile("\"source\"\\s*:\\s*\"([A-Za-z0-9_.:-]{1,48})\"");
    private static final Pattern CONF = Pattern.compile("\"confidence\"\\s*:\\s*([0-9]*\\.?[0-9]+(?:[eE][-+]?[0-9]+)?)");

    public interface Handler {
        Governor.Decision onEvent(GameEvent e);

        void onEstop(String why);

        String status();

        default String statsJson() {
            return "{}";
        }
    }

    private final Handler handler;
    private final byte[] token;
    private final Consumer<String> log;
    private HttpServer server;

    public LocalEventServer(Handler handler, String token, Consumer<String> log) {
        if (token == null || token.length() < 16) throw new IllegalArgumentException("token too short");
        this.handler = handler;
        this.token = token.getBytes(StandardCharsets.UTF_8);
        this.log = log == null ? s -> { } : log;
    }

    public static String newToken() {
        byte[] b = new byte[16];
        new SecureRandom().nextBytes(b);
        return HexFormat.of().formatHex(b);
    }

    public synchronized int start(int port) throws IOException {
        if (server != null) return server.getAddress().getPort();
        HttpServer s = HttpServer.create(new InetSocketAddress(InetAddress.getLoopbackAddress(), port), 16);
        s.createContext("/", this::handle);
        s.setExecutor(Executors.newSingleThreadExecutor(r -> {
            Thread t = new Thread(r, "local-event-server");
            t.setDaemon(true);
            return t;
        }));
        s.start();
        server = s;
        int bound = s.getAddress().getPort();
        log.accept("Local event API listening on http://127.0.0.1:" + bound);
        return bound;
    }

    public synchronized void stop() {
        if (server != null) {
            server.stop(0);
            server = null;
            log.accept("Local event API stopped");
        }
    }

    public synchronized boolean isRunning() {
        return server != null;
    }

    private void handle(HttpExchange ex) throws IOException {
        try (ex) {
            String supplied = ex.getRequestHeaders().getFirst("X-LMGC-Token");
            if (supplied == null || !MessageDigest.isEqual(token, supplied.getBytes(StandardCharsets.UTF_8))) {
                reply(ex, 401, "{\"error\":\"missing or invalid X-LMGC-Token\"}");
                return;
            }
            String path = ex.getRequestURI().getPath();
            String method = ex.getRequestMethod();
            if ("GET".equals(method) && "/status".equals(path)) {
                reply(ex, 200, handler.status());
            } else if ("GET".equals(method) && "/stats".equals(path)) {
                reply(ex, 200, handler.statsJson());
            } else if ("POST".equals(method) && "/estop".equals(path)) {
                handler.onEstop("local API");
                reply(ex, 200, "{\"ok\":true}");
            } else if ("POST".equals(method) && "/event".equals(path)) {
                String body = readBounded(ex.getRequestBody());
                if (body == null) {
                    reply(ex, 413, "{\"error\":\"body too large\"}");
                    return;
                }
                GameEvent e = parseEvent(body, System.currentTimeMillis());
                if (e == null) {
                    reply(ex, 400, "{\"error\":\"need type [a-z0-9_] and optional confidence 0..1\"}");
                    return;
                }
                Governor.Decision d = handler.onEvent(e);
                reply(ex, 200, "{\"decision\":\"" + d + "\"}");
            } else {
                reply(ex, 404, "{\"error\":\"not found\"}");
            }
        }
    }

    /** Package-visible for tests. Returns null when invalid. */
    static GameEvent parseEvent(String body, long now) {
        Matcher t = TYPE.matcher(body);
        if (!t.find() || !GameEvent.isValidType(t.group(1))) return null;
        double conf = 1.0;
        Matcher c = CONF.matcher(body);
        if (c.find()) {
            try {
                conf = Double.parseDouble(c.group(1));
            } catch (NumberFormatException e) {
                return null;
            }
            if (conf < 0 || conf > 1) return null;
        }
        Matcher s = SOURCE.matcher(body);
        String src = "api:" + (s.find() ? s.group(1) : "external");
        return new GameEvent(t.group(1), src, conf, now);
    }

    private static String readBounded(InputStream in) throws IOException {
        byte[] buf = in.readNBytes(MAX_BODY + 1);
        if (buf.length > MAX_BODY) return null;
        return new String(buf, StandardCharsets.UTF_8);
    }

    private static void reply(HttpExchange ex, int code, String json) throws IOException {
        byte[] b = json.getBytes(StandardCharsets.UTF_8);
        ex.getResponseHeaders().set("Content-Type", "application/json");
        ex.sendResponseHeaders(code, b.length);
        try (OutputStream os = ex.getResponseBody()) {
            os.write(b);
        }
    }
}
