package adapters.lovense_lan;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.Objects;

/**
 * Minimal HTTPS transport for the Lovense phone LAN command endpoint.
 *
 * Uses the configured phone LAN address and port with normal JVM TLS
 * certificate and hostname validation. No HTTP fallback or trust-all mode.
 * This class transports JSON only; policy/consent/target validation belongs
 * in the application layer before calling it.
 */
public final class LovenseLanClient {
    private static final Duration CONNECT_TIMEOUT = Duration.ofSeconds(3);
    private static final Duration REQUEST_TIMEOUT = Duration.ofSeconds(5);

    private final URI commandUri;
    private final HttpClient http;

    public LovenseLanClient(String phoneLanAddress, int httpsPort) {
        Objects.requireNonNull(phoneLanAddress, "phoneLanAddress");
        if (phoneLanAddress.isBlank() || httpsPort < 1 || httpsPort > 65535) {
            throw new IllegalArgumentException("A phone LAN address and valid HTTPS port are required");
        }

        // The address is configuration supplied by the user; no scanning or discovery.
        this.commandUri = URI.create("https://" + phoneLanAddress + ":" + httpsPort + "/command");
        if (!"https".equalsIgnoreCase(commandUri.getScheme())) {
            throw new IllegalArgumentException("Lovense LAN transport requires HTTPS");
        }

        // Default JVM TLS trust and hostname verification remain enabled.
        this.http = HttpClient.newBuilder()
                .connectTimeout(CONNECT_TIMEOUT)
                .followRedirects(HttpClient.Redirect.NEVER)
                .version(HttpClient.Version.HTTP_1_1)
                .build();
    }

    /** Sends a caller-validated JSON command and returns the HTTP response body. */
    public HttpResponse<String> postCommand(String jsonBody)
            throws IOException, InterruptedException {
        Objects.requireNonNull(jsonBody, "jsonBody");
        if (jsonBody.isBlank()) {
            throw new IllegalArgumentException("JSON command body must not be blank");
        }

        HttpRequest request = HttpRequest.newBuilder(commandUri)
                .timeout(REQUEST_TIMEOUT)
                .header("Content-Type", "application/json")
                .header("Accept", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(jsonBody))
                .build();

        return http.send(request, HttpResponse.BodyHandlers.ofString());
    }

    /** Read-only device discovery helper. Does not actuate a toy. */
    public HttpResponse<String> getToys() throws IOException, InterruptedException {
        return postCommand("{\"command\":\"GetToys\"}");
    }
}
