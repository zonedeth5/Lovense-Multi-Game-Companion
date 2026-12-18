# Standalone Windows Deployment Architecture

Status: DESIGN BASELINE — NOT AN APPLICATION RELEASE
Date: 2026-12-18
Base: integration/lovense-combined-powershell-audit at da9b0e1c755b9ddf01a2f01148d10f6f731bf7ae

## 1. Product outcome

Deliver one PowerShell 5.1-compatible installer script that can install the companion for a non-developer Windows user. The script may download pinned, verified runtime payloads and the application release, then extract them into an application-owned directory. A generated EXE may be offered as a convenience bootstrap wrapper, but the PS1 remains the inspectable source of truth.

The installed application must run without Git, a compiler, a package manager, a globally installed Java runtime, a globally installed Node runtime, or a modified machine-wide PATH. Do not bundle a runtime unless a shipped application component actually consumes it.

This repository is currently an early scaffold: README states that no companion runtime, build system, or test command is defined. Therefore installer engineering and application engineering are separate release gates. A successful installer cannot be represented as a working companion until a real application entrypoint and release artifact exist.

## 2. Deployment modes

### 2.1 Online bootstrap installer

Input: one signed/hashed `Install-LovenseCompanion.ps1` script.
- Performs preflight and displays the exact install target.
- Downloads a signed release manifest from the official project release location.
- Validates manifest schema, version, architecture, URLs, and SHA-256 values.
- Downloads only declared payloads to a staging directory.
- Verifies every payload before extraction.
- Installs into a versioned application directory.
- Atomically switches the current-version pointer only after validation.
- Writes a local install receipt and diagnostic log.
- Creates shortcuts only after a launch target has passed validation.

### 2.2 Offline bundle

A separate ZIP contains the same installer, manifest, application payload, and all required runtime archives. The installer uses the exact same validation/extraction path, but reads payloads from the bundle. This is the reliable route for machines without internet access.

A single text PS1 cannot practically contain multi-hundred-megabyte runtime archives without becoming an unwieldy generated artifact. “Single-script installer” therefore means one user-launched script for online deployment; the offline distribution is a ZIP bundle.

### 2.3 Portable mode

The same application layout can be extracted to a user-writable folder or removable drive. Portable mode must not require registry writes, machine-wide environment changes, or administrator rights. Paths must be derived from the application root, not the current working directory.

## 3. Directory contract

```text
LovenseCompanion/
  Install-LovenseCompanion.ps1
  LovenseCompanion.exe             # only after native launcher exists
  Start-LovenseCompanion.ps1
  current.json                     # atomically replaced version pointer
  install-receipt.json
  Runtime/
    <runtime-id>/<pinned-version>/
  App/
    releases/<app-version>/
  Dependencies/
    <dependency-id>/<pinned-version>/
  Configuration/
    settings.json
  Data/
    Logs/
    Diagnostics/
  Cache/
    Downloads/
    Staging/
  Uninstall-LovenseCompanion.ps1
```

All writable user data stays outside immutable versioned application payloads. Runtime paths are explicit and app-local. Do not prepend global PATH or depend on the shell's PATH to locate bundled tools.

## 4. Runtime selection policy

The repository currently contains Java source references, but README reports no build system or runnable application. The runtime inventory is therefore provisional.

- Windows PowerShell 5.1 is the installer compatibility floor and is inbox on supported Windows installations. The installer does not bootstrap PowerShell for its own execution.
- Git is build/developer tooling only. End-user installation uses a release archive, never git clone.
- Python is not an application dependency unless a shipped, approved component demonstrably requires it.
- Node.js is not an application dependency unless a shipped, approved component demonstrably requires it.
- Java is included only if the selected application architecture still ships Java bytecode. If required, bundle a pinned, redistributable Windows x64 runtime in the app-local Runtime directory and invoke it by absolute path. Verify vendor redistribution terms and archive signature/checksum before adoption.
- .NET is included only if a compiled application component requires a runtime not guaranteed by the supported Windows baseline. Prefer a self-contained .NET publish when a .NET desktop shell is selected.
- Do not install Docker, a VM, Git, SDKs, compilers, or package managers on the friend's machine. Process/container isolation is achieved by app-local directory ownership and explicit process paths, not by requiring Docker Desktop.

No runtime version is approved by this design document. Runtime versions become pinned only after the actual application entrypoint, target architecture, license, and redistribution source are established.

## 5. Manifest contract

A versioned JSON manifest is the single source of truth for payload acquisition. Each payload entry must include:
- stable ID and semantic version;
- role (application, runtime, dependency, launcher);
- target OS and architecture;
- exact official HTTPS URL;
- archive format and expected top-level layout;
- exact byte length where available;
- SHA-256 digest;
- publisher/signature verification instructions where supported;
- redistribution/license identifier and notice path;
- extraction destination relative to application root;
- required/optional status and consuming component;
- minimum supported Windows build;
- provenance/retrieval timestamp and manifest schema version.

Reject unknown schema versions, path traversal, absolute extraction paths, UNC destinations, duplicate IDs, duplicate destinations, unpinned versions, non-HTTPS sources, missing digests, digest mismatch, unexpected archive entries, and payloads without a named consumer. Never execute a downloaded installer or arbitrary post-install script. Prefer archive extraction and direct process invocation.

## 6. Installer transaction and recovery

Use a state machine:
`PREFLIGHT -> MANIFEST_VALIDATED -> DOWNLOADING -> VERIFIED -> STAGED -> INSTALLED -> HEALTH_CHECKED -> COMMITTED`.

Any failure before COMMITTED leaves the previous current version untouched. Download to a unique staging directory; verify hashes before extraction; reject archive traversal; extract into a new version directory; verify expected files; write a receipt; then atomically replace current.json. Keep the previous version until the new version passes local health checks. Cleanup is restricted to installer-owned staging paths beneath the canonical application root.

Resume is allowed only for a partial download whose expected URL, length, and manifest digest still match. A resumed file must be fully rehashed before extraction. Never trust a cache hit solely by filename.

## 7. Security and privacy

- No elevation by default. If a selected destination requires elevation, stop and offer a user-writable destination instead.
- No secrets, tokens, private toy IDs, or personal diagnostic contents in the manifest or logs.
- Do not disable TLS validation.
- Do not execute remote code through iex, Invoke-Expression, downloaded batch files, or downloaded installers.
- Restrict writes and cleanup to the installer-owned root.
- Do not add firewall rules, services, scheduled tasks, startup persistence, or broad LAN discovery.
- Do not start the Lovense bridge, discover devices, or issue device commands during installation, first launch, or connection setup.
- Preserve project policy: default intensity 3, maximum 5, finite duration 2–3 seconds, cooldown at least 2 seconds, queue capacity 32, explicit user action for every activation, and fail-closed behavior.
- Log only deployment facts needed for diagnosis; redact user-specific paths where practical before sharing.

## 8. Launch and executable packaging

The canonical launch contract must be decided after the app entrypoint exists. The EXE must be a real launcher or compiled application, not a renamed PS1. If an EXE is generated from PowerShell, it is a wrapper around the same signed/hashed PS1 and must not imply native compilation or tamper resistance. The PS1 remains available for inspection.

The launcher resolves its root from its own executable/script location, verifies current.json and the selected version directory, sets only process-scoped environment variables, invokes the exact app-local runtime executable, forwards exit status, and writes a bounded log. It must not use the current shell directory or machine PATH to discover dependencies.

## 9. Update, rollback, uninstall

- Updates install side-by-side into a new immutable version directory.
- The current pointer changes only after verification and health check.
- Rollback switches the pointer to the last known-good version.
- Uninstall removes only paths recorded in the install receipt and confirmed to be inside the application root.
- Preserve Configuration and Data by default; provide a separate explicit user choice to remove them.
- Never delete user data during update or rollback.

## 10. Recursive work breakdown and gates

### Gate A — Application reality
A1. Enumerate all source modules and classify language/runtime.
A2. Identify actual UI shell and entrypoint; if none exists, select and approve one.
A3. Define build descriptor, reproducible build command, target architecture, and output artifact.
A4. Define the supported Windows baseline and app lifecycle.
A5. Verify every proposed runtime has a concrete consumer.

Acceptance: a reproducible app artifact can be built from a clean checkout; no unowned runtime dependencies.

### Gate B — Manifest and supply chain
B1. Define JSON Schema and manifest examples.
B2. Pin exact runtime/application versions and official vendor URLs.
B3. Record redistribution licenses and notices.
B4. Verify official signatures/checksums and store expected SHA-256 values.
B5. Reject unsafe URLs, archive paths, duplicate targets, and missing consumers.

Acceptance: manifest validates deterministically; all payloads have provenance, hashes, license evidence, and consumer mapping.

### Gate C — Bootstrap implementation
C1. Implement PowerShell 5.1 preflight and canonical-root validation.
C2. Implement manifest parser/schema checks.
C3. Implement TLS-safe download, retry, resume, and hash verification.
C4. Implement safe ZIP/archive extraction with traversal checks.
C5. Implement staged install, receipt, atomic pointer, health check, and rollback.
C6. Implement process-scoped launch and deterministic exit handling.
C7. Implement safe uninstall and data-preservation behavior.

Acceptance: offline synthetic tests cover each transition and injected failure; no global state changes.

### Gate D — Packaging
D1. Publish online PS1 bootstrap.
D2. Publish offline ZIP with all required payloads.
D3. Generate optional EXE wrapper from reviewed source.
D4. Sign artifacts where signing infrastructure is available.
D5. Generate SHA-256 release checksums and release notes.

Acceptance: artifact integrity and provenance are independently verifiable.

### Gate E — Verification
E1. PowerShell 5.1 parser validation.
E2. Pester or dependency-free harness tests for manifest, URL, hash, path, extraction, transaction, rollback, and uninstall.
E3. Clean Windows user-profile test without Git, Java, Python, Node, or SDKs installed.
E4. Offline installation test.
E5. Portable extraction and relocation test.
E6. Upgrade/rollback and interrupted-download tests.
E7. Verify no startup/device activation and no unexpected network access.
E8. Joint user-present device validation remains a separate gate.

Acceptance: all local packaging tests pass with raw output retained; live/device validation is not inferred from installer success.

## 11. Current blockers and explicit non-claims

- No working companion application or entrypoint is established.
- No build system or test command is defined.
- Java source presence does not prove Java is the final runtime choice.
- No runtime versions, vendor URLs, redistribution licenses, or hashes are pinned.
- No installer, EXE, offline bundle, or clean-machine test has been produced.
- Installer tests cannot establish game integration or physical device behavior.

## 12. First implementation slice

The next bounded slice is a manifest schema plus a PowerShell 5.1 preflight/manifest-validation harness. It must support `-PlanOnly` and `-SelfTest`, make no network requests in self-test, create no services/tasks/registry entries, and never issue Lovense commands. It must fail closed on unknown or unpinned payload metadata.

