# Lovense PC TLS Diagnostic POC Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deliver a standalone Windows diagnostic that validates DNS, TCP, and TLS identity for Lovense Remote PC without sending HTTP or device commands.

**Architecture:** A PowerShell 5.1 script hosts a small Windows Forms UI and uses built-in .NET DNS, TCP, and SslStream APIs. Certificate metadata is captured for display, while the production validation callback remains strict and accepts only `SslPolicyErrors.None`. A separate negative-control handshake uses the same resolved IP with a deliberately incorrect TLS target hostname.

**Tech Stack:** Windows PowerShell 5.1, .NET Framework APIs, Windows Forms, `System.Net.Sockets.TcpClient`, `System.Net.Security.SslStream`.

**Spec:** `docs/superpowers/specs/2026-12-15-lovense-tls-diagnostic-design.md`

## Global Constraints

- Target: Windows 10/11; Windows PowerShell 5.1; no third-party modules or administrator privileges.
- Endpoint: `127-0-0-1.lovense.club:30010`.
- No HTTP, API request, device discovery, device command, file write, upload, telemetry, polling, or background process.
- Standard certificate-chain and hostname validation must remain enabled; never accept certificate errors.
- Preserve the existing `poc/Collect-Diagnostics.ps1` utility unchanged.

## Review Focus

- DNS resolves to no usable address: show DNS failure and do not attempt TCP.
- TCP connection times out or is refused: show the exact stage and do not attempt TLS.
- Certificate chain is untrusted or expired: positive TLS fails closed and displays chain status.
- Certificate hostname does not match: positive TLS fails; negative control should demonstrate rejection.
- User closes the window during a run: cancel or safely abandon the operation without leaving a background process.

---

### Task 1: Diagnostic result model and strict certificate policy

**Files:**
- Create: `poc/tls-diagnostic/DiagnosticCore.ps1`
- Create: `poc/tls-diagnostic/tests/Test-DiagnosticCore.ps1`

**Interfaces:**
- `New-DiagnosticResult([string]$Stage, [string]$Status, [string]$Message, [object]$Details)` returns a stable result object.
- `Get-CertificateSummary([System.Security.Cryptography.X509Certificates.X509Certificate2]$Certificate, [System.Security.Cryptography.X509Certificates.X509Chain]$Chain, [System.Net.Security.SslPolicyErrors]$Errors)` returns display-only certificate metadata and chain statuses.
- `Test-CertificatePolicy([System.Net.Security.SslPolicyErrors]$Errors)` returns true only for `SslPolicyErrors.None`.

- [ ] **Step 1: Write tests** for `None` acceptance; each non-empty policy error rejection; result status fields; certificate metadata formatting; absent certificate handling.
- [ ] **Step 2: Run the tests** with `powershell.exe -NoProfile -File .\poc\tls-diagnostic\tests\Test-DiagnosticCore.ps1`.
- [ ] **Step 3: Implement** the three functions in `DiagnosticCore.ps1`; do not include any permissive validation mode.
- [ ] **Step 4: Re-run tests** and require all assertions to pass with no unexpected stderr.

### Task 2: Bounded DNS, TCP, positive TLS, and negative-control probe

**Files:**
- Create: `poc/tls-diagnostic/Invoke-TlsDiagnostic.ps1`
- Modify: `poc/tls-diagnostic/DiagnosticCore.ps1`
- Test: `poc/tls-diagnostic/tests/Test-DiagnosticCore.ps1`

**Interfaces:**
- `Invoke-TlsDiagnostic([string]$HostName, [int]$Port, [int]$TimeoutMilliseconds)` returns ordered stage results; defaults are the documented endpoint and a bounded 5-second timeout per network stage.
- Production positive handshake connects to a resolved IP but passes the exact endpoint hostname as the `SslStream.AuthenticateAsClient` target.
- Negative control connects to the same IP and passes `tls-negative-control.invalid` as the target hostname; it succeeds as a test only when strict validation rejects the certificate name.

- [ ] **Step 1: Add tests** for DNS/TCP/TLS stage ordering, timeout mapping, positive hostname selection, and negative-control expectation using injectable resolver/connector seams.
- [ ] **Step 2: Run tests** and verify they fail before implementation for missing probe behavior.
- [ ] **Step 3: Implement** DNS resolution, one-address TCP connect, strict positive TLS handshake, and conditional negative-control handshake; close all sockets/streams in `finally` blocks.
- [ ] **Step 4: Verify** that the probe contains no HTTP client, request serialization, device command, file output, or retry/poll loop.
- [ ] **Step 5: Run offline tests** and retain exact command/output in the handoff; actual Lovense endpoint execution remains NOT_RUN until user-run Windows acceptance.

### Task 3: Minimal Windows Forms interface and launcher

**Files:**
- Create: `poc/tls-diagnostic/Start-Tls-Diagnostic.ps1`
- Create: `poc/tls-diagnostic/Run-Tls-Diagnostic.cmd`
- Create: `poc/tls-diagnostic/README.md`

**Interfaces:**
- One **Run diagnostic** button starts a single run.
- A read-only results panel shows each stage, certificate metadata, timestamps, and errors.
- The UI disables the run button while a diagnostic is active and restores it on completion/failure.
- Launcher invokes Windows PowerShell with `-NoLogo -NoProfile`; no persistent execution-policy change and no elevation.

- [ ] **Step 1: Add a launcher smoke-check** confirming the relative script path is resolved from the launcher directory and the script exits with its return code.
- [ ] **Step 2: Implement** the form and event handlers; keep networking off the UI thread and marshal only result updates to the UI thread.
- [ ] **Step 3: Add** close/cancel handling so no operation continues after the window exits.
- [ ] **Step 4: Document** endpoint, run instructions, exact scope, privacy, failure meanings, and unverified Windows acceptance.
- [ ] **Step 5: Inspect** all created files for prohibited operations and verify the existing hardware collector is unchanged.

### Task 4: Packaging and handoff

**Files:**
- Modify: `README.md`
- Modify: `poc/README.md` only if a cross-link is needed
- Modify: `docs/governance/OUTSTANDING_TASKS.md`
- Modify: `modules/core-command-safety/TASK_HANDOFF.md`

- [ ] **Step 1: Add** a root README link to the new TLS diagnostic without changing the existing hardware diagnostic instructions.
- [ ] **Step 2: Record** exact test commands, raw outputs, environment, commit/blob identities, and limitations in the handoff.
- [ ] **Step 3: Fetch back** every changed file and verify exact content.
- [ ] **Step 4: Mark** local/synthetic work separately from user-run Windows endpoint validation; do not mark the overall integration complete.

