package lmgc;

import java.io.IOException;
import java.net.InetAddress;
import java.net.ProxySelector;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Lovense Remote "Game Mode" / Standard API local transport (POST /command).
 * HTTPS uses normal JVM certificate + hostname validation (no trust-all).
 * Enforces LAN locality (loopback or RFC1918 private IPv4 / hyphenated .lovense.club).
 * Lovense's TLS cert is issued for "<a-b-c-d>.lovense.club", so a dotted private IPv4
 * is rewritten to that form automatically when HTTPS is selected.
 * Ref: https://developer.lovense.com/docs/standard-solutions/standard-api
 */
public final class LovenseLanTransport implements DeviceTransport {
    private static final Pattern HOST = Pattern.compile("[A-Za-z0-9.-]{1,253}");
    private static final Pattern IPV4 = Pattern.compile("(\\d{1,3})\\.(\\d{1,3})\\.(\\d{1,3})\\.(\\d{1,3})");
    private static final Pattern LOVENSE_CLUB_HOST =
            Pattern.compile("(\\d{1,3})-(\\d{1,3})-(\\d{1,3})-(\\d{1,3})\\.lovense\\.club", Pattern.CASE_INSENSITIVE);
    private static final Pattern CODE = Pattern.compile("\"code\"\\s*:\\s*(\\d+)");
    private static final Pattern TOY_ID_VALUE = Pattern.compile("\"id\"\\s*:\\s*\"([^\"]{1,64})\"");

    private final URI uri;
    private final HttpClient http;

    public LovenseLanTransport(String host, int port, boolean https) {
        this.uri = buildUri(host, port, https);
        this.http = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(3))
                .followRedirects(HttpClient.Redirect.NEVER)
                .proxy(ProxySelector.of(null))
                .build();
    }

    /** Validates config (local LAN / loopback only) and builds the endpoint. Package-visible for tests. */
    static URI buildUri(String host, int port, boolean https) {
        if (host == null) throw new IllegalArgumentException("host required");
        host = host.trim();
        if (!HOST.matcher(host).matches()) throw new IllegalArgumentException("invalid host: " + host);
        if (port < 1 || port > 65535) throw new IllegalArgumentException("invalid port: " + port);

        Matcher ipMatcher = IPV4.matcher(host);
        Matcher clubMatcher = LOVENSE_CLUB_HOST.matcher(host);
        if (ipMatcher.matches()) {
            String dotted = validateLocalLanIpv4(
                    ipMatcher.group(1), ipMatcher.group(2), ipMatcher.group(3), ipMatcher.group(4), host);
            if (https) host = dotted.replace('.', '-') + ".lovense.club";
        } else if (clubMatcher.matches()) {
            validateLocalLanIpv4(
                    clubMatcher.group(1), clubMatcher.group(2), clubMatcher.group(3), clubMatcher.group(4), host);
            host = host.toLowerCase(java.util.Locale.ROOT);
            if (!https) {
                throw new IllegalArgumentException("use dotted IP for plain HTTP or enable HTTPS for .lovense.club");
            }
        } else {
            throw new IllegalArgumentException(
                    "host must be a local private/loopback IPv4 or <ip-dashed>.lovense.club: " + host);
        }
        return URI.create((https ? "https" : "http") + "://" + host + ":" + port + "/command");
    }

    private static String validateLocalLanIpv4(String a, String b, String c, String d, String raw) {
        int o1 = Integer.parseInt(a);
        int o2 = Integer.parseInt(b);
        int o3 = Integer.parseInt(c);
        int o4 = Integer.parseInt(d);
        if (o1 > 255 || o2 > 255 || o3 > 255 || o4 > 255) {
            throw new IllegalArgumentException("invalid IPv4: " + raw);
        }
        String dotted = o1 + "." + o2 + "." + o3 + "." + o4;
        try {
            InetAddress addr = InetAddress.getByName(dotted);
            if (!addr.isLoopbackAddress() && !addr.isSiteLocalAddress()) {
                throw new IllegalArgumentException("only loopback or private RFC1918 LAN IPv4 allowed: " + raw);
            }
        } catch (IOException e) {
            throw new IllegalArgumentException("invalid IPv4: " + raw, e);
        }
        return dotted;
    }

    public URI uri() {
        return uri;
    }

    private String post(String json) throws IOException {
        HttpRequest req = HttpRequest.newBuilder(uri)
                .timeout(Duration.ofSeconds(5))
                .header("Content-Type", "application/json")
                .header("X-platform", "LovenseMultiGameCompanion")
                .POST(HttpRequest.BodyPublishers.ofString(json, StandardCharsets.UTF_8))
                .build();
        HttpResponse<String> resp;
        try {
            resp = http.send(req, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new IOException("interrupted", e);
        }
        if (resp.statusCode() != 200) throw new IOException("HTTP " + resp.statusCode());
        String body = resp.body();
        if (body.length() > 64 * 1024) throw new IOException("response too large");
        int code = parseCode(body);
        if (code != 200) throw new IOException("Lovense code " + code + ": " + abbreviate(body));
        return body;
    }

    static int parseCode(String body) {
        Matcher m = CODE.matcher(body);
        return m.find() ? Integer.parseInt(m.group(1)) : -1;
    }

    /** Lovense returns toys either as an object or as an escaped JSON string; extract deduplicated toy IDs. */
    static List<String> extractToyIds(String body) {
        String unescaped = body.replace("\\\"", "\"");
        Matcher m = TOY_ID_VALUE.matcher(unescaped);
        Set<String> ids = new LinkedHashSet<>();
        while (m.find()) {
            String id = m.group(1).trim();
            if (!id.isEmpty()) ids.add(id);
        }
        return new ArrayList<>(ids);
    }

    static int countToys(String body) {
        return extractToyIds(body).size();
    }

    @Override
    public Health getToys() throws IOException {
        String body = post("{\"command\":\"GetToys\"}");
        List<String> toyIds = extractToyIds(body);
        int toys = toyIds.size();
        return new Health(toys > 0, toys, toyIds,
                toys > 0 ? toys + " toy(s) reported" : "API OK but no connected toy reported");
    }

    @Override
    public void vibrate(int level, int seconds) throws IOException {
        if (level < 0 || level > 20 || seconds < 1 || seconds > 10) throw new IllegalArgumentException("out of range");
        post("{\"command\":\"Function\",\"action\":\"Vibrate:" + level + "\",\"timeSec\":" + seconds
                + ",\"toy\":\"\",\"apiVer\":1}");
    }

    @Override
    public void stop() throws IOException {
        post("{\"command\":\"Function\",\"action\":\"Stop\",\"timeSec\":0,\"toy\":\"\",\"apiVer\":1}");
    }

    @Override
    public String describe() {
        return "Lovense LAN " + uri;
    }

    private static String abbreviate(String s) {
        return s.length() > 160 ? s.substring(0, 160) + "..." : s;
    }
}
