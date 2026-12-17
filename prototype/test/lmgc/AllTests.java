package lmgc;

import com.sun.net.httpserver.HttpServer;
import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.Rectangle;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;

/** Dependency-free test runner (no JUnit needed): java -cp out lmgc.AllTests */
public final class AllTests {
    private static int passed;
    private static final List<String> failures = new ArrayList<>();

    public static void main(String[] args) throws Exception {
        run("governor starts disarmed and refuses to arm without health", AllTests::governorStartsDisarmed);
        run("governor accepted event clamps level and duration", AllTests::governorClamps);
        run("governor cooldown, duplicate, confidence, disabled, unmapped", AllTests::governorRejections);
        run("emergency stop drops queued command and sends Stop twice", AllTests::estopDropsQueued);
        run("stale or failed health disarms (fail closed)", AllTests::healthFailClosed);
        run("command failure disarms", AllTests::commandFailureDisarms);
        run("queue capacity bounded at 32", AllTests::queueBounded);
        run("setTransport disarms", AllTests::setTransportDisarms);
        run("uncertainty latch blocks arm/events and requires explicit recovery", AllTests::uncertaintyLatchBlocksAndRecovers);
        run("core domain bridge enforces target binding and single-use grants", AllTests::coreDomainBridgeSingleUseGrant);
        run("lovense uri building and validation", AllTests::lovenseUri);
        run("lovense response parsing", AllTests::lovenseParsing);
        run("lovense transport wire format against fake Remote", AllTests::lovenseWire);
        run("local API event parsing", AllTests::apiParsing);
        run("local API auth, decisions, body limit, estop", AllTests::apiLive);
        run("template detector scores", AllTests::templateScores);
        run("screen watcher rising edge + refractory", AllTests::watcherEdges);
        run("config rules round trip", AllTests::configRoundTrip);
        run("youtube URI allowlist and adversarial rejection", AllTests::youtubeUriValidation);
        run("event mapping game presets and round trip", AllTests::eventMappingPresetsAndRoundTrip);
        run("local API GET /stats auth and payload", AllTests::apiStatsEndpoint);
        run("ui theme palette and headless apply", AllTests::uiThemeHeadlessSafe);
        run("governor enforces no-auto-rearm after estop", AllTests::noAutoRearmAfterEstop);
        System.out.println();
        System.out.println(passed + " passed, " + failures.size() + " failed");
        for (String f : failures) System.out.println("FAIL: " + f);
        if (!failures.isEmpty()) System.exit(1);
    }

    interface Body {
        void run() throws Exception;
    }

    private static void run(String name, Body b) {
        try {
            b.run();
            passed++;
            System.out.println("PASS  " + name);
        } catch (Throwable t) {
            failures.add(name + " -> " + t);
            System.out.println("FAIL  " + name + " -> " + t);
        }
    }

    private static void check(boolean cond, String msg) {
        if (!cond) throw new AssertionError(msg);
    }

    private static void eq(Object exp, Object act, String msg) {
        if (exp == null ? act != null : !exp.equals(act)) throw new AssertionError(msg + ": expected " + exp + " got " + act);
    }

    // ------------------------------------------------------------ fixtures

    static final class FakeTransport implements DeviceTransport {
        final List<String> calls = new ArrayList<>();
        boolean healthy = true;
        boolean failCommands;

        @Override
        public Health getToys() throws IOException {
            calls.add("GetToys");
            if (!healthy) throw new IOException("unreachable");
            return new Health(true, 1, "ok");
        }

        @Override
        public void vibrate(int level, int seconds) throws IOException {
            if (failCommands) throw new IOException("boom");
            calls.add("V" + level + "/" + seconds);
        }

        @Override
        public void stop() {
            calls.add("Stop");
        }

        @Override
        public String describe() {
            return "fake";
        }
    }

    /** Executor that holds tasks until drained, to observe queue/estop interactions. */
    static final class HeldExecutor implements java.util.concurrent.Executor {
        final List<Runnable> tasks = new ArrayList<>();

        @Override
        public void execute(Runnable r) {
            tasks.add(r);
        }

        void drain() {
            List<Runnable> copy = new ArrayList<>(tasks);
            tasks.clear();
            copy.forEach(Runnable::run);
        }
    }

    static final class Rig {
        final AtomicLong now = new AtomicLong(1_000_000);
        final FakeTransport t = new FakeTransport();
        final HeldExecutor dispatch = new HeldExecutor();
        final EventMapping mapping = EventMapping.defaults();
        final Governor gov = new Governor(t, mapping, dispatch, Runnable::run, now::get, s -> { });

        GameEvent ev(String type, double conf) {
            return new GameEvent(type, "test", conf, now.get());
        }

        void armReady() {
            gov.checkHealth();
            check(gov.arm(), "arm should succeed");
        }
    }

    // ------------------------------------------------------------ governor

    static void governorStartsDisarmed() {
        Rig r = new Rig();
        check(!r.gov.isArmed(), "starts disarmed");
        eq(Governor.Decision.DISARMED, r.gov.submit(r.ev("elimination", 1)), "disarmed decision");
        check(!r.gov.arm(), "cannot arm before health check");
        check(r.t.calls.isEmpty(), "no device traffic at startup");
    }

    static void governorClamps() {
        Rig r = new Rig();
        r.mapping.get("elimination").level = 17;
        r.mapping.get("elimination").seconds = 60;
        r.armReady();
        eq(Governor.Decision.ACCEPTED, r.gov.submit(r.ev("elimination", 1)), "accepted");
        r.dispatch.drain();
        check(r.t.calls.contains("V5/3"), "clamped to level 5 / 3s, got " + r.t.calls);
        r.mapping.get("assist").level = -4;
        r.mapping.get("assist").seconds = 0;
        r.now.addAndGet(5000);
        r.gov.submit(r.ev("assist", 1));
        r.dispatch.drain();
        check(r.t.calls.contains("V1/2"), "clamped to level 1 / 2s, got " + r.t.calls);
    }

    static void governorRejections() {
        Rig r = new Rig();
        r.armReady();
        eq(Governor.Decision.ACCEPTED, r.gov.submit(r.ev("elimination", 0.9)), "first");
        r.now.addAndGet(500);
        eq(Governor.Decision.DUPLICATE, r.gov.submit(r.ev("elimination", 0.9)), "dup");
        eq(Governor.Decision.COOLDOWN, r.gov.submit(r.ev("assist", 0.9)), "cooldown");
        r.now.addAndGet(2000);
        eq(Governor.Decision.LOW_CONFIDENCE, r.gov.submit(r.ev("assist", 0.5)), "low conf");
        eq(Governor.Decision.MAPPING_DISABLED, r.gov.submit(r.ev("death", 1)), "disabled");
        eq(Governor.Decision.UNMAPPED, r.gov.submit(r.ev("nonexistent", 1)), "unmapped");
        eq(Governor.Decision.ACCEPTED, r.gov.submit(r.ev("assist", 0.8)), "after cooldown");
        r.now.addAndGet(3100);
        eq(Governor.Decision.ACCEPTED, r.gov.submit(r.ev("elimination", 0.9)), "after dedupe window");
    }

    static void estopDropsQueued() {
        Rig r = new Rig();
        r.armReady();
        r.gov.submit(r.ev("elimination", 1));
        r.gov.emergencyStop("test");
        check(!r.gov.isArmed(), "disarmed after estop");
        r.dispatch.drain();
        check(r.t.calls.stream().noneMatch(c -> c.startsWith("V")), "queued vibrate must be dropped: " + r.t.calls);
        eq(2L, r.t.calls.stream().filter("Stop"::equals).count(), "two Stop calls");
        eq(0, r.gov.pending(), "pending released");
    }

    static void healthFailClosed() {
        Rig r = new Rig();
        r.armReady();
        r.now.addAndGet(Governor.HEALTH_STALE_MS + 1);
        r.gov.enforceFreshness();
        check(!r.gov.isArmed(), "stale health disarms");
        check(!r.gov.arm(), "cannot re-arm with stale health");
        r.gov.checkHealth();
        check(r.gov.arm(), "re-arm after fresh check");
        r.t.healthy = false;
        r.gov.checkHealth();
        check(!r.gov.isArmed(), "failed health disarms");
        eq(Governor.Decision.DISARMED, r.gov.submit(r.ev("elimination", 1)), "rejected");
    }

    static void commandFailureDisarms() {
        Rig r = new Rig();
        r.armReady();
        r.t.failCommands = true;
        r.gov.submit(r.ev("elimination", 1));
        r.dispatch.drain();
        check(!r.gov.isArmed(), "disarmed after failure");
        check(!r.gov.isHealthy(), "unhealthy after failure");
    }

    static void queueBounded() {
        Rig r = new Rig();
        for (int i = 0; i < 40; i++) r.mapping.put("t" + i, new EventMapping.Pattern(true, 2, 2, 0));
        r.armReady();
        int accepted = 0;
        Governor.Decision last = null;
        for (int i = 0; i < 40; i++) {
            r.now.addAndGet(Governor.COOLDOWN_MS + 1);
            r.gov.checkHealth(); // keep fresh while clock advances
            last = r.gov.submit(r.ev("t" + i, 1));
            if (last == Governor.Decision.ACCEPTED) accepted++;
        }
        eq(Governor.QUEUE_CAPACITY, accepted, "accepted up to capacity");
        eq(Governor.Decision.QUEUE_FULL, last, "then queue full");
    }

    static void setTransportDisarms() {
        Rig r = new Rig();
        r.armReady();
        r.gov.setTransport(new FakeTransport());
        check(!r.gov.isArmed(), "disarmed");
        check(!r.gov.isHealthy(), "health reset");
    }

    static void uncertaintyLatchBlocksAndRecovers() {
        Rig r = new Rig();
        r.armReady();
        r.t.failCommands = true;
        r.gov.submit(r.ev("elimination", 1));
        r.dispatch.drain();
        check(r.gov.isUncertain(), "latch set after uncertain transport failure");
        check(!r.gov.unresolvedOutcomes().isEmpty(), "unresolved outcomes recorded");
        check(!r.gov.arm(), "cannot arm while uncertain");
        eq(Governor.Decision.SESSION_UNCERTAIN, r.gov.submit(r.ev("assist", 1)), "submit blocked while uncertain");

        // Recovery denied when user declines
        r.t.failCommands = false;
        r.t.healthy = true;
        check(!r.gov.recoverUncertainSession(outcomes -> false).recovered(), "user decline keeps latch");
        check(r.gov.isUncertain(), "still latched after decline");

        // Recovery fails when device unhealthy
        r.t.healthy = false;
        check(!r.gov.recoverUncertainSession(outcomes -> true).recovered(), "unhealthy device fails recovery");
        check(r.gov.isUncertain(), "still latched when unhealthy");

        // Recovery succeeds when healthy + explicit user confirmation
        r.t.healthy = true;
        check(r.gov.recoverUncertainSession(outcomes -> !outcomes.isEmpty()).recovered(), "explicit confirmation recovers");
        check(!r.gov.isUncertain(), "latch cleared");
        check(r.gov.arm(), "can re-arm after recovery");
    }

    static void coreDomainBridgeSingleUseGrant() {
        AtomicLong nanos = new AtomicLong(1_000_000_000L);
        CoreDomainBridge bridge = new CoreDomainBridge(nanos::get);
        bridge.updateDiscovery(List.of("toy-A"));
        var ok = bridge.admitAndDispatch(
                domain.command.CommandAdmissionQueue.Kind.ACTIVATE,
                "toy-A",
                "{\"action\":\"Vibrate:2\"}",
                intent -> domain.adapter.CommandAdapter.Outcome.acknowledged());
        check(ok.adapterInvoked(), "known toy with fresh grant should invoke adapter");

        var unknown = bridge.admitAndDispatch(
                domain.command.CommandAdmissionQueue.Kind.ACTIVATE,
                "toy-UNKNOWN",
                "{\"action\":\"Vibrate:2\"}",
                intent -> domain.adapter.CommandAdapter.Outcome.acknowledged());
        check(!unknown.adapterInvoked(), "unknown toy must be rejected at admission");
    }

    // ------------------------------------------------------------ lovense

    static void lovenseUri() {
        eq("https://127-0-0-1.lovense.club:30010/command", LovenseLanTransport.buildUri("127-0-0-1.lovense.club", 30010, true).toString(), "pc");
        eq("https://192-168-1-23.lovense.club:30010/command", LovenseLanTransport.buildUri("192.168.1.23", 30010, true).toString(), "ip->tls host");
        eq("http://192.168.1.23:20010/command", LovenseLanTransport.buildUri("192.168.1.23", 20010, false).toString(), "http keeps ip");
        for (String bad : new String[] {
                "a/b", "x@y", "", "evil.com/command?", "1.2.3.400", "h:1",
                "8.8.8.8", "1.1.1.1", "8-8-8-8.lovense.club", "evil.com"}) {
            try {
                LovenseLanTransport.buildUri(bad, 30010, true);
                throw new AssertionError("accepted bad/public host " + bad);
            } catch (IllegalArgumentException expected) {
                // ok
            }
        }
        for (int bad : new int[] {0, -1, 70000}) {
            try {
                LovenseLanTransport.buildUri("127.0.0.1", bad, true);
                throw new AssertionError("accepted bad port " + bad);
            } catch (IllegalArgumentException expected) {
                // ok
            }
        }
    }

    static void lovenseParsing() {
        String escaped = "{\"code\":200,\"data\":{\"toys\":\"{\\\"a1\\\":{\\\"id\\\":\\\"a1\\\",\\\"name\\\":\\\"lush\\\"},\\\"b2\\\":{\\\"id\\\":\\\"b2\\\"}}\",\"platform\":\"pc\"},\"type\":\"OK\"}";
        eq(200, LovenseLanTransport.parseCode(escaped), "code");
        eq(List.of("a1", "b2"), LovenseLanTransport.extractToyIds(escaped), "toy ids extracted");
        eq(2, LovenseLanTransport.countToys(escaped), "two toys in escaped string form");
        eq(0, LovenseLanTransport.countToys("{\"code\":200,\"data\":{\"toys\":\"{}\"}}"), "no toys");
        eq(-1, LovenseLanTransport.parseCode("garbage"), "no code");
    }

    static void lovenseWire() throws Exception {
        List<String> bodies = new ArrayList<>();
        AtomicReference<String> platform = new AtomicReference<>();
        HttpServer s = HttpServer.create(new InetSocketAddress(InetAddress.getLoopbackAddress(), 0), 4);
        s.createContext("/command", ex -> {
            String body = new String(ex.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
            bodies.add(body);
            platform.set(ex.getRequestHeaders().getFirst("X-platform"));
            String resp = body.contains("GetToys")
                    ? "{\"code\":200,\"data\":{\"toys\":\"{\\\"t\\\":{\\\"id\\\":\\\"t\\\"}}\"},\"type\":\"OK\"}"
                    : body.contains("Vibrate:9") ? "{\"code\":400,\"type\":\"ERROR\"}" : "{\"code\":200,\"type\":\"OK\"}";
            byte[] b = resp.getBytes(StandardCharsets.UTF_8);
            ex.sendResponseHeaders(200, b.length);
            ex.getResponseBody().write(b);
            ex.close();
        });
        s.start();
        try {
            LovenseLanTransport t = new LovenseLanTransport("127.0.0.1", s.getAddress().getPort(), false);
            DeviceTransport.Health h = t.getToys();
            check(h.ok() && h.toyCount() == 1, "health " + h);
            t.vibrate(3, 2);
            t.stop();
            check(bodies.get(1).contains("\"action\":\"Vibrate:3\"") && bodies.get(1).contains("\"timeSec\":2"), bodies.get(1));
            check(bodies.get(2).contains("\"action\":\"Stop\""), bodies.get(2));
            check(platform.get() != null, "X-platform header sent");
            try {
                t.vibrate(9, 2);
                throw new AssertionError("non-200 Lovense code must throw");
            } catch (IOException expected) {
                // ok
            }
        } finally {
            s.stop(0);
        }
    }

    // ------------------------------------------------------------ local API

    static void apiParsing() {
        GameEvent e = LocalEventServer.parseEvent("{\"type\":\"elimination\",\"confidence\":0.93,\"source\":\"dl-model\"}", 1);
        check(e != null && e.type().equals("elimination") && Math.abs(e.confidence() - 0.93) < 1e-9 && e.source().equals("api:dl-model"), "parsed " + e);
        check(LocalEventServer.parseEvent("{\"type\":\"Elimination\"}", 1) == null, "uppercase rejected");
        check(LocalEventServer.parseEvent("{\"type\":\"kill\",\"confidence\":1.5}", 1) == null, "conf > 1 rejected");
        check(LocalEventServer.parseEvent("{}", 1) == null, "missing type rejected");
        eq(1.0, LocalEventServer.parseEvent("{\"type\":\"kill\"}", 1).confidence(), "default confidence");
    }

    static void apiLive() throws Exception {
        String token = LocalEventServer.newToken();
        List<GameEvent> got = new ArrayList<>();
        List<String> stops = new ArrayList<>();
        LocalEventServer srv = new LocalEventServer(new LocalEventServer.Handler() {
            @Override
            public Governor.Decision onEvent(GameEvent e) {
                got.add(e);
                return Governor.Decision.DISARMED;
            }

            @Override
            public void onEstop(String why) {
                stops.add(why);
            }

            @Override
            public String status() {
                return "{}";
            }
        }, token, s -> { });
        int port = srv.start(0);
        try {
            HttpClient c = HttpClient.newHttpClient();
            URI ev = URI.create("http://127.0.0.1:" + port + "/event");
            String body = "{\"type\":\"elimination\",\"confidence\":0.9}";
            HttpResponse<String> noTok = c.send(HttpRequest.newBuilder(ev).POST(HttpRequest.BodyPublishers.ofString(body)).build(), HttpResponse.BodyHandlers.ofString());
            eq(401, noTok.statusCode(), "no token");
            HttpResponse<String> badTok = c.send(HttpRequest.newBuilder(ev).header("X-LMGC-Token", "wrong").POST(HttpRequest.BodyPublishers.ofString(body)).build(), HttpResponse.BodyHandlers.ofString());
            eq(401, badTok.statusCode(), "bad token");
            check(got.isEmpty(), "no events without auth");
            HttpResponse<String> ok = c.send(HttpRequest.newBuilder(ev).header("X-LMGC-Token", token).POST(HttpRequest.BodyPublishers.ofString(body)).build(), HttpResponse.BodyHandlers.ofString());
            eq(200, ok.statusCode(), "ok");
            check(ok.body().contains("DISARMED"), ok.body());
            eq(1, got.size(), "one event");
            HttpResponse<String> big = c.send(HttpRequest.newBuilder(ev).header("X-LMGC-Token", token).POST(HttpRequest.BodyPublishers.ofString("x".repeat(5000))).build(), HttpResponse.BodyHandlers.ofString());
            eq(413, big.statusCode(), "body limit");
            HttpResponse<String> st = c.send(HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + "/estop")).header("X-LMGC-Token", token).POST(HttpRequest.BodyPublishers.noBody()).build(), HttpResponse.BodyHandlers.ofString());
            eq(200, st.statusCode(), "estop");
            eq(1, stops.size(), "estop delivered");
        } finally {
            srv.stop();
        }
    }

    // ------------------------------------------------------------ screen

    static BufferedImage icon(int w, int h, int ox, int oy, Color fg) {
        BufferedImage img = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB);
        Graphics2D g = img.createGraphics();
        g.setColor(new Color(30, 32, 40));
        g.fillRect(0, 0, w, h);
        g.setColor(fg);
        g.setStroke(new java.awt.BasicStroke(6));
        g.drawLine(10 + ox, 10 + oy, w - 10 + ox, h - 10 + oy);
        g.drawLine(w - 10 + ox, 10 + oy, 10 + ox, h - 10 + oy);
        g.fillOval(w / 2 - 8 + ox, 4 + oy, 16, 16);
        g.dispose();
        return img;
    }

    static BufferedImage flat(int w, int h) {
        BufferedImage img = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB);
        Graphics2D g = img.createGraphics();
        g.setColor(new Color(30, 32, 40));
        g.fillRect(0, 0, w, h);
        g.dispose();
        return img;
    }

    static void templateScores() {
        BufferedImage tpl = icon(96, 96, 0, 0, Color.RED);
        TemplateDetector.Prepared p = TemplateDetector.prepare(tpl);
        double same = TemplateDetector.score(p, icon(96, 96, 0, 0, Color.RED));
        double shifted = TemplateDetector.score(p, icon(96, 96, 3, 2, Color.RED));
        double none = TemplateDetector.score(p, flat(96, 96));
        BufferedImage other = new BufferedImage(96, 96, BufferedImage.TYPE_INT_RGB);
        Graphics2D g = other.createGraphics();
        g.setColor(Color.WHITE);
        g.fillRect(0, 0, 96, 48);
        g.setColor(Color.BLUE);
        g.fillRect(0, 48, 96, 48);
        g.dispose();
        double diff = TemplateDetector.score(p, other);
        check(same > 0.97, "same " + same);
        check(shifted > 0.75, "shifted " + shifted);
        check(none == 0.0, "flat " + none);
        check(diff < 0.4, "different " + diff);
    }

    static void watcherEdges() {
        AtomicLong now = new AtomicLong(0);
        List<GameEvent> events = new ArrayList<>();
        ScreenWatcher w = new ScreenWatcher(r -> null, events::add, now::get);
        ScreenWatcher.Rule rule = new ScreenWatcher.Rule("elim", "elimination", new Rectangle(0, 0, 96, 96), icon(96, 96, 0, 0, Color.RED), 0.8);
        BufferedImage on = icon(96, 96, 0, 0, Color.RED);
        BufferedImage off = flat(96, 96);
        check(w.evaluate(rule, off) == null, "off -> nothing");
        now.addAndGet(100);
        GameEvent e = w.evaluate(rule, on);
        check(e != null && e.type().equals("elimination") && e.source().equals("screen:elim"), "rising edge fires");
        for (int i = 0; i < 20; i++) {
            now.addAndGet(100);
            check(w.evaluate(rule, on) == null, "held icon must not re-fire");
        }
        now.addAndGet(100);
        w.evaluate(rule, off); // release
        now.addAndGet(100);
        check(w.evaluate(rule, on) != null, "fires again after release + refractory elapsed");
        now.addAndGet(100);
        w.evaluate(rule, off);
        now.addAndGet(100);
        check(w.evaluate(rule, on) == null, "refractory blocks rapid flicker");
    }

    static void configRoundTrip() throws Exception {
        Path dir = Files.createTempDirectory("lmgc-test");
        Config c = new Config(dir);
        c.load();
        check(c.getBool("dryRun"), "dry run default");
        check(c.get("api.token").length() >= 32, "token generated");
        c.saveRules(List.of(new ScreenWatcher.Rule("a", "elimination", new Rectangle(10, 20, 30, 40), icon(30, 40, 0, 0, Color.RED), 0.77)));
        c.save();
        Config d = new Config(dir);
        d.load();
        eq(c.get("api.token"), d.get("api.token"), "token persisted");
        List<ScreenWatcher.Rule> rules = d.loadRules();
        eq(1, rules.size(), "one rule");
        eq(new Rectangle(10, 20, 30, 40), rules.get(0).region, "region");
        eq(0.77, rules.get(0).threshold, "threshold");
    }

    static void youtubeUriValidation() {
        eq("https://www.youtube.com/watch?v=xN0W05hOtao&t=60s",
                App.buildSafeYouTubeUri("leave-pov-owcs", 60).toString(), "preset");
        eq("https://www.youtube.com/watch?v=oBcta85_RMA",
                App.buildSafeYouTubeUri("https://youtu.be/oBcta85_RMA", 0).toString(), "youtu.be");
        for (String bad : new String[] {
                "", "javascript:alert(1)", "file:///C:/Windows/cmd.exe",
                "http://www.youtube.com/watch?v=xN0W05hOtao",
                "https://evil.com/watch?v=xN0W05hOtao",
                "https://www.youtube.com/watch?v=short"}) {
            try {
                App.buildSafeYouTubeUri(bad, 0);
                throw new AssertionError("accepted unsafe YouTube URL " + bad);
            } catch (IllegalArgumentException expected) {
                // ok
            }
        }
    }

    static void eventMappingPresetsAndRoundTrip() {
        EventMapping m = EventMapping.defaults();
        m.applyGamePreset("fortnite");
        check(m.get("shield_crack").enabled, "fortnite enables shield_crack");
        check(m.get("knocked").enabled, "fortnite enables knocked");
        check(!m.get("ultimate").enabled, "fortnite disables ultimate");

        m.applyGamePreset("gentle_safe");
        for (String t : m.types()) {
            EventMapping.Pattern p = m.get(t);
            check(p.level >= 1 && p.level <= 3, "gentle_safe level <= 3 for " + t);
            eq(2, p.seconds, "gentle_safe seconds == 2 for " + t);
        }

        m.applyGamePreset("overwatch2");
        java.util.Properties props = new java.util.Properties();
        m.saveTo(props);
        EventMapping loaded = new EventMapping();
        loaded.loadFrom(props);
        eq(m.types().size(), loaded.types().size(), "all event types round-tripped");
    }

    static void apiStatsEndpoint() throws Exception {
        String tok = LocalEventServer.newToken();
        LocalEventServer srv = new LocalEventServer(new LocalEventServer.Handler() {
            @Override public Governor.Decision onEvent(GameEvent e) { return Governor.Decision.DISARMED; }
            @Override public void onEstop(String why) { }
            @Override public String status() { return "{\"armed\":false}"; }
            @Override public String statsJson() { return "{\"armed\":false,\"ACCEPTED\":7}"; }
        }, tok, null);
        int port = srv.start(0);
        try {
            var client = java.net.http.HttpClient.newHttpClient();
            var unauth = client.send(
                    java.net.http.HttpRequest.newBuilder(java.net.URI.create("http://127.0.0.1:" + port + "/stats")).GET().build(),
                    java.net.http.HttpResponse.BodyHandlers.ofString());
            eq(401, unauth.statusCode(), "GET /stats requires token");

            var auth = client.send(
                    java.net.http.HttpRequest.newBuilder(java.net.URI.create("http://127.0.0.1:" + port + "/stats"))
                            .header("X-LMGC-Token", tok).GET().build(),
                    java.net.http.HttpResponse.BodyHandlers.ofString());
            eq(200, auth.statusCode(), "GET /stats authorized");
            check(auth.body().contains("\"ACCEPTED\":7"), "statsJson body returned");
        } finally {
            srv.stop();
        }
    }

    static void uiThemeHeadlessSafe() {
        UiTheme.apply(true);
        UiTheme.apply(false);
        check(UiTheme.BG_WINDOW != null && UiTheme.ACCENT_PINK != null, "palette initialized");
    }

    static void noAutoRearmAfterEstop() {
        DryRunTransport t = new DryRunTransport(null);
        Governor g = new Governor(t, EventMapping.defaults(), Runnable::run, Runnable::run,
                System::currentTimeMillis, System::nanoTime, null);
        check(g.checkHealth().ok(), "healthy");
        check(g.arm(), "armed");
        g.emergencyStop("test");
        check(!g.isArmed(), "disarmed after estop");
        eq(Governor.Decision.DISARMED, g.submit(GameEvent.manual("test")), "no auto-rearm after estop");
    }
}
