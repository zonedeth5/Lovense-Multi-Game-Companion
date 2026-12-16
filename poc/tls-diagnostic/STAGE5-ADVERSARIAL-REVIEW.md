# TASK-POC-TLS-001 — Stage 5 Adversarial Review

**Date:** 2026-12-16  
**Branch:** `community-development`  
**Scope:** Approved Lovense PC TLS diagnostic design and implementation plan; static review only.  
**Disposition:** PASS_WITH_LIMITS — Task 1 test-first implementation may proceed. Windows and endpoint behavior remain NOT_RUN.

## Reviewed artifacts

- Design: `docs/superpowers/specs/2026-12-15-lovense-tls-diagnostic-design.md`
- Plan: `docs/superpowers/plans/2026-12-15-lovense-tls-diagnostic.md`
- Checklist: `poc/tls-diagnostic/IMPLEMENTATION_CHECKLIST.md`
- Handoff: `poc/tls-diagnostic/TASK_HANDOFF.md`
- Existing hardware diagnostic is explicitly out of scope and must remain unchanged.

## Adversarial findings and required controls

1. **Strict validation must be non-bypassable.** The certificate callback must return true only for `SslPolicyErrors.None`. Certificate capture must not alter that decision. No permissive mode, custom trust root, pinning, or trust-all fallback.
2. **Positive and negative controls must be distinguishable.** Run the negative hostname control only after the positive strict handshake succeeds. Use the same resolved IP and a deliberately mismatched TLS target name. A failure caused by DNS, TCP, missing certificate, or untrusted chain must not be reported as proof that hostname mismatch rejection works.
3. **Bound every network stage.** DNS, TCP connect, and TLS handshake require bounded timeouts. On timeout or cancellation, close the socket/stream and prevent a late completion from updating a closed UI.
4. **Avoid hidden application traffic.** The probe must send no HTTP request, headers, body, API call, device command, or application data. No retries, polling, LAN scan, telemetry, file output, upload, or background service.
5. **Keep endpoint scope fixed.** Resolve only `127-0-0-1.lovense.club`, connect only to port `30010`, and do not accept user-supplied arbitrary hosts/ports in this POC.
6. **Preserve privacy.** Display certificate metadata in memory only. Do not log DNS answers, certificate details, or machine/network identifiers to disk or transmit them.
7. **PowerShell 5.1 compatibility is a real gate.** Use only built-in .NET Framework APIs and Windows Forms. Do not assume PowerShell 7 APIs, modern cancellation-token overloads, or third-party test modules.
8. **UI close/cancel race.** Ensure one run at a time; disable the run button during execution; safely abandon/close resources if the window closes. No persistent process or hidden worker may remain.
9. **Negative-control semantics.** A negative control is PASS only when the strict validation callback rejects the deliberately mismatched target hostname after the same certificate would otherwise pass the positive handshake. Record the actual policy error category; do not collapse all TLS failures into hostname mismatch.
10. **No live acceptance inference.** Offline tests can establish model and callback behavior only. Actual Windows runtime and endpoint handshake remain user-run acceptance steps.

## Task 1 implementation boundary

Proceed tests-first with only:

- `poc/tls-diagnostic/tests/Test-DiagnosticCore.ps1`
- `poc/tls-diagnostic/DiagnosticCore.ps1`

Tests must cover result fields/status classification, absent certificate, certificate summary formatting, `SslPolicyErrors.None` acceptance, and rejection of each non-empty policy error. Do not begin network probing or UI work in this slice.

## Evidence classification

- Design constraints: DEFINITION / user-approved specification.
- Static failure-mode analysis: DERIVATION.
- Runtime behavior: NOT_RUN.
- Windows PowerShell execution: NOT_RUN.
- Lovense endpoint DNS/TCP/TLS: NOT_RUN.
- Device/account/game interaction: NOT_USED and prohibited.

## Exit decision

The reviewed design is sufficiently bounded to begin Task 1 tests-first implementation. Task 2 network probe and Task 3 UI remain sequenced behind Task 1 acceptance. No source implementation or test execution is claimed by this review.
