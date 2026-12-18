# Standalone Deployment Work Checklist

Parent design: DEPLOYMENT_ARCHITECTURE.md
Status vocabulary: NOT_STARTED / CLAIMED / IN_PROGRESS / BLOCKED / PASS / FAIL / DEFERRED
Evidence vocabulary: VERIFIED / USER_REPORTED / INFERRED / NOT_RUN / BLOCKED

One bounded child is claimed per turn. Do not check a parent while any required child is open. Every PASS requires an artifact or retained raw test output.

## D0 — Application inventory and buildability
- [ ] D0.1 Enumerate all tracked source files by language and executable role.
- [ ] D0.2 Identify every candidate application entrypoint.
- [ ] D0.3 Trace the UI-to-domain-to-adapter dependency direction.
- [ ] D0.4 Identify build descriptors, project files, and existing test harnesses.
- [ ] D0.5 Record all direct and transitive runtime dependencies.
- [ ] D0.6 Identify native libraries, architecture constraints, and OS APIs.
- [ ] D0.7 Identify licenses and redistribution constraints for every dependency.
- [ ] D0.8 Select the application shell only after inventory evidence; preserve alternatives and rationale.
- [ ] D0.9 Define reproducible clean-checkout build command.
- [ ] D0.10 Produce an app artifact and verify its entrypoint without device/network activation.
Acceptance: buildable app entrypoint and exact dependency graph exist. If no runnable app exists, keep installer integration blocked while independent bootstrap harness work proceeds.

## D1 — Dependency manifest and supply chain
- [ ] D1.1 Define and version the JSON Schema.
- [ ] D1.2 Define canonical manifest example and strict parser behavior.
- [ ] D1.3 Define unique payload IDs and one consumer per required payload.
- [ ] D1.4 Pin exact versions and target OS/architecture.
- [ ] D1.5 Resolve official HTTPS URLs from vendor/project release sources.
- [ ] D1.6 Obtain SHA-256 digest and expected byte length for every archive.
- [ ] D1.7 Verify publisher signatures where available.
- [ ] D1.8 Record license ID, redistribution permission, and notices.
- [ ] D1.9 Define archive format, expected file layout, and extraction root.
- [ ] D1.10 Reject floating versions, missing hashes, unsafe URLs, duplicate IDs, duplicate destinations, and unconsumed payloads.
- [ ] D1.11 Define manifest signature/authenticity and anti-downgrade policy.
- [ ] D1.12 Preserve manifest provenance and revision history.
Acceptance: strict manifest validation is deterministic and every payload is pinned, licensed, hash-verifiable, and consumed by a named component.

## D2 — PowerShell bootstrap foundation
- [ ] D2.1 Require Windows PowerShell 5.1 and detect OS build/architecture.
- [ ] D2.2 Resolve canonical application root independent of current directory.
- [ ] D2.3 Reject unsafe roots, UNC paths where unsupported, and path traversal.
- [ ] D2.4 Implement structured logging with secret/path redaction.
- [ ] D2.5 Implement -PlanOnly without writes or network.
- [ ] D2.6 Implement -SelfTest with synthetic fixtures only.
- [ ] D2.7 Implement manifest schema/version and semantic validation.
- [ ] D2.8 Implement URL allowlist and HTTPS-only validation.
- [ ] D2.9 Implement process-scoped environment configuration only.
- [ ] D2.10 Implement deterministic exit codes without terminating the caller's PowerShell host.
Acceptance: parser and offline harness pass on Windows PowerShell 5.1; self-test performs zero network/device actions.

## D3 — Download, verify, and extraction
- [ ] D3.1 Download to unique staging filenames.
- [ ] D3.2 Enforce connect/read/overall timeouts and bounded retries.
- [ ] D3.3 Support safe resume only with matching URL/length/manifest digest.
- [ ] D3.4 Rehash complete files after every download or resume.
- [ ] D3.5 Verify expected byte length and SHA-256 before extraction.
- [ ] D3.6 Verify vendor signature where supported.
- [ ] D3.7 Inspect archive entries before extraction.
- [ ] D3.8 Reject traversal, absolute paths, symlinks/reparse points, device paths, and unexpected roots.
- [ ] D3.9 Extract only to a new staging directory beneath the canonical root.
- [ ] D3.10 Verify expected files and executable identities after extraction.
- [ ] D3.11 Test truncated, corrupt, substituted, oversized, and malicious archive fixtures.
Acceptance: no unverified payload is executed or committed to the active installation.

## D4 — Transactional install and lifecycle
- [ ] D4.1 Define install state machine and persisted transaction record.
- [ ] D4.2 Stage immutable app/runtime version directories.
- [ ] D4.3 Verify app-local runtime executable and app entrypoint.
- [ ] D4.4 Write install receipt with versions, hashes, and relative paths.
- [ ] D4.5 Run offline health check before activation.
- [ ] D4.6 Atomically update current-version pointer.
- [ ] D4.7 Preserve last known-good version.
- [ ] D4.8 Recover safely from termination at every transaction state.
- [ ] D4.9 Implement rollback without overwriting user data.
- [ ] D4.10 Implement uninstall limited to receipt-owned paths.
- [ ] D4.11 Preserve Configuration/Data by default; require explicit opt-in to remove.
- [ ] D4.12 Test interrupted install, disk-full, access-denied, and corrupted pointer cases.
Acceptance: failed installs never replace a working version; recovery is deterministic and data-preserving.

## D5 — Launch, UI integration, and EXE
- [ ] D5.1 Define application launch contract and arguments.
- [ ] D5.2 Resolve app-local runtime by absolute path.
- [ ] D5.3 Ensure process-scoped environment and working directory.
- [ ] D5.4 Forward exit status and capture bounded logs.
- [ ] D5.5 Ensure no startup device discovery/activation or background command.
- [ ] D5.6 Build real launcher EXE only after launch contract is stable.
- [ ] D5.7 Verify EXE wrapper and PS1 source are byte/version-linked.
- [ ] D5.8 Sign launcher/artifacts where signing infrastructure exists.
Acceptance: launch works without global runtime/PATH and has no device side effects.

## D6 — Distribution channels
- [ ] D6.1 Publish online one-script bootstrap.
- [ ] D6.2 Publish offline ZIP with installer, manifest, app and runtime payloads.
- [ ] D6.3 Publish portable ZIP with relocation-safe paths.
- [ ] D6.4 Generate SHA-256 checksum file and provenance.
- [ ] D6.5 Publish licenses/notices and release notes.
- [ ] D6.6 Test download from a clean non-developer Windows profile.
- [ ] D6.7 Test offline installation and portable relocation.
Acceptance: recipient needs no Git, SDK, package manager, Docker, or globally installed application runtime.

## D7 — Verification and release gate
- [ ] D7.1 PowerShell 5.1 parser check.
- [ ] D7.2 Offline manifest/schema test suite.
- [ ] D7.3 Download/hash/retry/resume tests using local synthetic fixtures or injected downloader.
- [ ] D7.4 Archive traversal and malicious archive tests.
- [ ] D7.5 Install transaction and rollback fault-injection tests.
- [ ] D7.6 Uninstall path-ownership tests.
- [ ] D7.7 Upgrade and downgrade/anti-downgrade tests.
- [ ] D7.8 Clean-machine test without Git/Java/Python/Node/SDK.
- [ ] D7.9 Verify no global PATH, services, scheduled tasks, firewall, or unapproved registry mutation.
- [ ] D7.10 Verify no device activation on install, launch, or connection.
- [ ] D7.11 Retain raw output, hashes, environment, and exact commands.
- [ ] D7.12 Separate installer PASS from application/game/device/live acceptance.
Acceptance: all feasible local gates pass with retained evidence; live/device validation remains a separate user-present gate.

## Active feature pair
1. Dependency manifest validation.
2. PowerShell bootstrap preflight and local staging.
Relationship: the manifest defines exactly what the bootstrap is permitted to acquire and where it may place it. Neither component can safely operate without the other's contract.
