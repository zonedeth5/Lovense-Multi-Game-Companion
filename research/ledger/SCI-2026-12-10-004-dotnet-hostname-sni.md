# Stage 1 Research Claim — .NET HTTPS Hostname and SNI Binding

**Record ID:** SCI-2026-12-10-004  
**Date:** 2026-12-10  
**Stage:** 1 — research / claim intake  
**Run / cycle:** 2 / 1  
**Project objective:** Establish the correct hostname input and a non-invasive TLS validation path for the Lovense PC Remote endpoint.  
**Repository branch:** `community-development`

## Exact proposition

For .NET `HttpClient`, the request URI hostname is used to populate the HTTP Host header and the TLS Server Name Indication (SNI) value unless explicitly overridden; Microsoft's documentation further states that the server certificate is expected to match the Host header by default. Lovense's current Standard API documentation specifies `127-0-0-1.lovense.club` as the PC Remote domain and HTTPS port `30010`. Therefore, for the documented PC Remote endpoint, the application should use the documented Lovense hostname in the HTTPS URI rather than substituting a raw loopback IP address, unless Lovense documents a different certificate-validation-compatible procedure.

## Primary sources and provenance

1. **Microsoft Learn — Customize SNI in HTTP requests (.NET)**  
   URL: https://learn.microsoft.com/en-us/dotnet/core/extensions/httpclient-sni  
   Source type: Official Microsoft technical documentation.  
   Access date: 2026-12-10.  
   Relevant statement: `HttpClient` automatically fills the Host header from the request URI; it also uses that value in SNI. By default, the client expects the server certificate to match the hostname in the Host header. The page notes that manually customizing Host also affects certificate validation.

2. **Lovense Developer — Standard API**  
   URL: https://developer.lovense.com/docs/standard-solutions/standard-api  
   Source type: Official primary API documentation.  
   Access date: 2026-12-10.  
   Relevant statement: for Lovense Remote PC, the documented domain is `127-0-0-1.lovense.club` and the HTTPS port is `30010`; the local command URL uses HTTPS.

## Evidence classification and status

- **Evidence class:** EXTERNAL.
- **Claim status:** SUPPORTED.
- **Reasoning:** Microsoft's documented .NET hostname/SNI behavior combined with Lovense's documented PC endpoint hostname supports using that hostname as the URI host so ordinary TLS hostname validation can evaluate the intended identity.
- **Scope:** .NET HttpClient requests to the documented Lovense PC Remote Standard API endpoint.
- **Not established:** The certificate actually served by the user's installed Lovense Remote version; its SAN entries, issuer/trust chain, validity dates, rotation behavior, or whether the installed Windows trust store accepts it.
- **Runtime status:** NOT_RUN.
- **Device command status:** NOT_RUN; no Lovense command or HTTP request was sent during this research.

## Relevance to current repository state

The POC currently assembles an HTTPS URL from a user-entered host and port, creates a default `HttpClientHandler`, and does not install a certificate-validation bypass. This is directionally consistent with normal validation, but the POC does not constrain or guide the host input to the documented PC hostname. The current `docs/LOVENSE_INTEGRATION.md` correctly identifies certificate SAN/trust-chain/SNI and supported validation behavior as unresolved.

## Assumptions

1. The installed application is Lovense Remote for PC, not the mobile Remote application.
2. The current Standard API documentation applies to the installed Remote version.
3. The POC's URI host is the hostname that .NET should authenticate; no custom Host header or certificate callback is introduced.
4. The system DNS resolution for `127-0-0-1.lovense.club` and the endpoint's certificate are controlled by the documented Lovense service/runtime and are not altered by a local proxy or hosts-file override.

## Uncertainty and competing explanations

- The documented hostname may resolve differently across app versions or installation modes.
- A correct URI hostname does not prove the endpoint presents a valid certificate or that the local Windows trust store accepts its chain.
- The POC may run under Windows PowerShell/.NET Framework rather than modern .NET; implementation-specific TLS behavior must be tested against the actual runtime.
- A corporate proxy, endpoint security product, local hosts-file override, or DNS manipulation could alter the observed connection path.
- Lovense may document additional requirements for certificate validation that were not present in the reviewed Standard API page.

## Counterevidence

No contrary official statement was found in the two reviewed primary sources. No certificate was retrieved or inspected, and no local TLS handshake was attempted.

## Falsifier

This proposition would require correction if:
1. current Lovense documentation or written Lovense confirmation specifies a different URI hostname for the supported PC Remote version;
2. a controlled test on the supported runtime shows the documented hostname is not accepted by the endpoint's valid certificate while a different officially documented hostname is; or
3. Microsoft documentation for the actual runtime used by the POC establishes materially different Host/SNI/certificate-name behavior.

A successful HTTP response alone is not a substitute for inspecting TLS validation outcomes and the endpoint identity.

## Raw retrieval notes

- Microsoft Learn SNI page retrieved 2026-12-10: URI hostname supplies Host and SNI by default; certificate matching follows Host by default.
- Lovense Standard API page retrieved 2026-12-10: PC Remote domain `127-0-0-1.lovense.club`, HTTPS port `30010`.
- Repository files read from `community-development`: `poc/LAN-GUI/Lovense-LAN-POC.ps1`, `docs/LOVENSE_INTEGRATION.md`, and `docs/ARCHITECTURE.md`.
- No device command, control request, code change, or TLS handshake was performed.

## Handoff — next adversarial questions

1. Does the documented PC hostname resolve to loopback on the user's supported Windows/Lovense Remote installation?
2. What certificate chain and SAN does that endpoint actually present?
3. Does the actual PowerShell/.NET runtime accept the chain and hostname with default validation enabled?
4. Does a negative control using an incorrect hostname fail certificate validation as expected?
5. Are redirects disabled or constrained so a valid initial endpoint cannot redirect a request to an unintended host?

## Exactly one next bounded engineering objective

**Perform a non-invasive TLS identity check for the documented Lovense PC hostname on the user's Windows installation:** record the runtime version, DNS resolution, peer certificate subject/SAN/issuer/validity, and hostname/chain validation result; include a negative hostname control. Use a TLS handshake only—no HTTP request and no device command. Keep certificate validation enabled, do not install trust roots, do not pin an undocumented certificate, and do not alter product code. If local access or evidence is unavailable, record the blocker and required user-side output.
