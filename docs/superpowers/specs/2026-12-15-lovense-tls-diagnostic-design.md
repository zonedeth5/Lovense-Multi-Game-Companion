# Lovense PC TLS Diagnostic POC — Design

**Date:** 2026-12-15  
**Status:** User-approved approach; implementation plan pending review  
**Scope:** Standalone Windows diagnostic under `poc/`

## Intent

Ship a small, user-launched Windows utility that determines whether the documented Lovense Remote for PC endpoint can be resolved, reached over TCP, and authenticated with normal TLS certificate-chain and hostname validation. This is a connection diagnostic, not a device integration.

## Existing project context

The repository already contains `poc/Collect-Diagnostics.ps1`, which gathers OS/hardware/runtime metadata and writes a local JSON report. That utility is a different diagnostic and remains unchanged. This TLS POC must display results in its own window only; it must not write a report or transmit diagnostic data.

The current Lovense Standard API documentation identifies the PC Remote endpoint as `127-0-0-1.lovense.club:30010`. The documentation describes HTTPS API requests but does not establish that the TLS handshake succeeds on a particular user's machine. See [Lovense Standard API](https://developer.lovense.com/docs/standard-solutions/standard-api).

## User-visible behavior

One window with:
- Endpoint label: `127-0-0-1.lovense.club:30010`.
- One **Run diagnostic** button and a read-only results panel.
- Separate results for DNS resolution, TCP connection, positive TLS validation, and negative hostname-validation control.
- Certificate subject, SAN entries, issuer, validity interval, chain status, and hostname-validation status when a certificate is presented.
- Clear PASS / FAIL / NOT RUN labels and concise failure detail.
- A cancel/timeout state; the UI remains responsive during network operations.

## Technical approach

Use Windows PowerShell 5.1 and built-in .NET networking/security APIs, with a small Windows Forms UI. This reuses the repository's existing Windows PowerShell launcher pattern and avoids introducing a separate runtime installer for the first POC.

The probe uses `Dns.GetHostAddresses`, `TcpClient`, and `SslStream`. The positive TLS attempt connects to the resolved address and authenticates using the exact documented hostname as the TLS target host (SNI/hostname validation). The certificate callback may capture diagnostic fields but must return success only when `SslPolicyErrors.None`; it must never accept an invalid chain or hostname.

If the positive handshake succeeds, run a negative control against the same resolved address while presenting a deliberately non-matching TLS target hostname. The negative control passes only when normal validation rejects the mismatch. It must not send HTTP or application data.

## Hard constraints

- No HTTP request, including `GetToys`; no request body or application protocol data.
- No device command, activation, Stop command, or device discovery.
- No broad LAN scan; only resolve the single documented PC hostname and connect to its documented port.
- No cloud/proxy/callback service, remote listener, polling, background task, or persistent process.
- No TLS bypass, trust-all callback, custom trust root, certificate pinning, or HTTP fallback.
- No report file, log file, telemetry, upload, or data transmission beyond DNS/TCP/TLS handshake traffic to the documented endpoint.
- No elevation and no machine-wide configuration changes.
- Existing hardware diagnostics POC remains unchanged.

## Acceptance criteria

1. Launches on Windows 10/11 with built-in Windows PowerShell 5.1; no administrator rights or third-party modules required.
2. User explicitly starts each diagnostic run.
3. DNS and TCP outcomes are independently reported with bounded timeouts.
4. Positive TLS validation uses the exact endpoint hostname and standard OS trust/hostname validation.
5. The certificate callback records certificate metadata but rejects every non-empty `SslPolicyErrors` value.
6. Negative hostname control uses the same resolved IP and a deliberately mismatched target hostname; expected result is validation failure.
7. No HTTP bytes, device commands, file writes, uploads, or background loops are present.
8. Errors and timeouts are visible and do not crash or freeze the UI.
9. Automated offline tests cover result classification, strict certificate acceptance/rejection, timeout/error mapping, and the negative-control expectation.
10. Windows execution against the actual Lovense Remote PC endpoint remains a user-run acceptance step; no live endpoint success is claimed before that run.

## Non-goals

- Mobile Remote endpoint discovery or mobile IP/port configuration.
- GetToys, device names, battery status, pairing, authorization, activation, Stop, or any device-control capability.
- Integration into the main desktop application.
- General network diagnostics, LAN scanning, or automatic endpoint discovery.

## Alternatives considered

- **Standalone Windows diagnostic (selected):** quickest independently testable path and reuses the existing PowerShell launcher pattern.
- **Integrate into the future desktop shell:** cleaner eventual product UX, but the shell/runtime is not established and would delay validating TLS behavior.
- **Build the full companion first:** too many unrelated dependencies and would conflate transport validation with device-control readiness.

## Open limitations

The official API documentation specifies the hostname and port, but does not guarantee local DNS mapping, certificate presentation, chain status, or TLS success on a given Windows installation. The negative control tests the client's hostname-validation behavior against the endpoint's presented certificate; it is not a Lovense certification test. Actual endpoint behavior remains NOT_RUN until the user runs the POC on Windows with Lovense Remote PC available.
