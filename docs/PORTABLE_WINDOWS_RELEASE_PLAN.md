# Portable Windows Productization Plan

**Project:** Lovense Multi-Game Companion  
**Status:** ACTIVE PLAN — planning baseline only; implementation and release readiness are not established  
**Branch:** `community-development`  
**Baseline commit:** `b413c2a9b9fa7e5feb9db582ef9984242a3ef4a8` (recovery clone reported by user and commit independently fetched)  
**Plan created:** 2026-12-18

## 1. Product outcome

Deliver a Windows application that a user can install or run portably, then share with a friend who does not have Git, Java, Python, Node.js, a compiler, or development tooling installed.

The release outputs are:

1. **Standalone installer** — one downloadable installer that places the app and its private runtime/dependencies in the selected install directory.
2. **Portable ZIP** — an extracted folder that runs in place without machine-wide runtime installation or registry-dependent application state.
3. **PowerShell 5.1 bootstrap/installer** — the auditable installation and repair entry point; it downloads only pinned, verified artifacts and installs them under the app directory.

The installed app must not require Git, Docker, Java, Python, Node.js, npm, or a globally installed .NET runtime unless a later verified source-code dependency makes one necessary.

## 2. Architecture decision (provisional until source audit)

Use a **PowerShell 5.1 bootstrapper/installer** plus a **self-contained .NET Windows desktop application** (WPF is the current UI candidate).

- PowerShell handles preflight, download, SHA-256 verification, extraction, installation, repair, uninstall, and diagnostic logging.
- The desktop application owns UI, session state, configuration, device discovery/status, policy, and game-module orchestration.
- Publish the app self-contained and app-local so the recipient does not need to install .NET separately.
- Keep every third-party runtime and library under the application directory (for example, `Runtime/`, `Dependencies/`, and `Modules/`).
- Git is a development/source-control tool, not an end-user runtime dependency. Do not bundle Git in the normal release.
- Java is excluded unless source/dependency inspection identifies a concrete runtime consumer. If required, use a supported app-local runtime distribution and record its license and hash.
- Docker/container engines are not required for this Windows desktop distribution. Use filesystem/process isolation and app-local dependencies rather than requiring the recipient to run a container platform.
- Do not choose a framework target or download binary until the actual source tree, SDK support, Windows support, licensing, and self-contained publish behavior are checked.

This separates the installer technology from the application runtime and avoids turning the recipient's PC into a development environment.

## 3. Install layout

Proposed installed/portable layout (final names may change after source audit):

```text
LovenseMultiGameCompanion/
  LovenseMultiGameCompanion.exe
  Install.ps1
  Uninstall.ps1
  Repair.ps1
  app/
    application binaries and configuration templates
  Runtime/
    private self-contained runtime, if applicable
  Dependencies/
    pinned third-party dependencies only
  Modules/
    Overwatch2/
    FortniteZeroBuild/
    Shared/
  Configuration/
    defaults/
  Data/
    user-owned local settings and logs
  Logs/
  Manifests/
    dependencies.json
    release-manifest.json
    checksums.sha256
  LICENSES/
  README-FIRST-RUN.md
```

Portable mode must keep mutable user data in a clearly defined local data location and must not silently write into the source repository. Installed mode may use a per-user data directory; portable mode must support an explicit in-place data mode. The exact policy is to be validated before implementation.

## 4. Dependency acquisition and integrity

Create a machine-readable dependency manifest. Each entry must declare:

- stable dependency ID and exact version;
- official vendor/project download URL;
- supported architecture and OS range;
- archive/package type and extraction method;
- install destination relative to the application root;
- SHA-256 digest pinned by the project;
- license identifier and license-file location;
- whether the dependency is required, optional, or build-only;
- provenance/retrieval date and update policy.

Installer rules:

1. Download over HTTPS from official or explicitly approved upstream sources.
2. Verify SHA-256 before extraction or execution.
3. Reject missing hashes, mismatches, unexpected archive paths, and unsupported architectures.
4. Extract only into a staging directory under the chosen application root.
5. Validate required files and versions, then promote staged content without deleting the last known-good installation.
6. Never modify machine-wide PATH, install global packages, or change global Java/.NET settings.
7. Support a pre-populated/offline package cache so a release can be assembled once and distributed without each recipient re-downloading every dependency.
8. Log dependency IDs, versions, hashes, and outcomes; never log credentials or private device identifiers.

Do not fetch or bundle dependencies speculatively. The source audit determines the minimum dependency set.

## 5. Six delivery stages

### Stage 0 — Reconcile and inspect the recovered repository

**Goal:** Establish the actual source/build state before choosing packaging details.

- Verify the recovery clone is on `community-development` at the expected baseline commit.
- Preserve the original non-Git directory and the recovery clone; do not overwrite either.
- Inspect all application source, project/solution files, build scripts, tests, package manifests, and existing installer/launcher experiments.
- Identify the actual UI/runtime language and all direct/transitive runtime dependencies.
- Identify which modules are implemented versus design-only/POC.
- Record exact commands and observed outputs; no test/build success claims without execution.
- Reconcile any remote changes before writing implementation files.

**Exit evidence:** source/build inventory, dependency graph, module readiness table, clean/dirty Git status, and explicit list of unknowns.

### Stage 1 — Runtime foundation and dependency bootstrap (APP-BOOT-001)

**Goal:** Make the application root self-contained and reproducible.

- Define the dependency manifest schema and validator.
- Implement PowerShell 5.1-compatible preflight, download, hash verification, safe extraction, staging, rollback, and logs.
- Implement install-root discovery and portable-root behavior.
- Pin SDK/build tooling for maintainers separately from recipient runtime dependencies.
- Build a deterministic app-local package cache.
- Add offline synthetic tests for hash mismatch, missing dependency, corrupt archive, path traversal, interrupted download, insufficient disk space, and rollback.
- Do not install Git/Java or global packages on the recipient machine.

**Exit evidence:** synthetic test results, dependency manifest, hashes, and exact install-tree inventory.

### Stage 2 — Application foundation

**Goal:** Establish a runnable desktop shell.

- Create the desktop entry point and lifecycle.
- Add structured local configuration and schema/version migration.
- Add structured logging with redaction.
- Add explicit user-visible status for app lifecycle, bridge connectivity, selected game profile, and safety lockout.
- Add clean shutdown and recovery from malformed or missing configuration.
- Ensure startup performs no device activation.

**Exit evidence:** self-contained local build, startup/shutdown tests, configuration migration tests, and clean-machine launch test.

### Stage 3 — Shared device engine and safety boundary

**Goal:** Implement the shared Lovense bridge boundary before game-specific behavior.

- Separate discovery/status from device-control permission.
- Keep one bridge adapter as the sole device transport boundary.
- Require explicit target, exact command, validated parameters, fresh session/discovery state, and a single-use authorization grant at dispatch.
- Preserve bounded queue, duplicate suppression, cooldown, finite duration, and Stop priority.
- Fail closed on stale session, malformed response, uncertain delivery, or untrusted TLS.
- No activation at startup, reconnect, discovery, or profile selection.
- No broad LAN scans, cloud command routing, remote command server, or direct-device bypass.

Initial safety constraints remain requirements, not proof of implementation: default intensity 3, maximum intensity 5, finite duration 2–3 seconds, cooldown at least 2 seconds, queue capacity 32, explicit per-action user authorization, and Stop priority. A transport acknowledgement is not proof of physical actuation.

**Exit evidence:** offline contract tests, retained raw test results, code review, and separately gated hardware validation.

### Stage 4 — Game modules

**Goal:** Add supported game profiles through shared contracts.

1. Overwatch 2 first.
2. Fortnite Battle Royale — Zero Build second.

- Manual profile selection only.
- No process inspection, memory access, injection, hooks, traffic interception, anti-cheat interaction, or unsupported game APIs.
- Game modules may create typed event intents but cannot own device transport or override policy.
- Synthetic inputs must never dispatch real device commands.
- Keep each module independently testable and fail closed when its supported signal is unavailable.

**Exit evidence:** module-specific synthetic fixtures, contract tests, event provenance, and explicit unsupported-state behavior.

### Stage 5 — Portable package and release validation

**Goal:** Produce and validate the two distribution formats.

- Build self-contained application binaries.
- Assemble the app-local runtime/dependency tree from the pinned manifest.
- Generate a portable ZIP and a standalone installer.
- Add first-run consent and a clear safety state.
- Add repair and uninstall paths that only affect the app's owned files and user-approved data.
- Validate on a clean Windows account or VM without developer tools.
- Test paths with spaces, non-admin per-user install, interrupted install, repair, uninstall, portable extraction, offline launch, and upgrade.
- Verify every distributed artifact's hash and license inventory.
- Produce a release manifest, changelog, known limitations, and reproducible build instructions.

**Exit evidence:** clean-machine test matrix, exact artifact hashes/sizes, install/uninstall logs, and release sign-off.

## 6. Acceptance gates

A release is not complete merely because the installer builds.

| Gate | Required result |
|---|---|
| Source reconciliation | Exact source state and build system identified |
| Dependency closure | Every runtime dependency is pinned, hashed, licensed, and app-local |
| Clean-machine launch | App launches without Git, Java, Python, Node, or global .NET |
| Portable mode | Runs from extracted folder without machine-wide install |
| Installer | Install, repair, upgrade, and uninstall are bounded and repeatable |
| Safety | Startup/reconnect/profile selection cannot activate a device |
| Authorization | Each activation is explicitly authorized and revalidated at dispatch |
| Offline tests | Raw results retained; synthetic tests cannot dispatch |
| Game scope | Only Overwatch 2 and Fortnite Zero Build are active |
| Privacy | No cloud backend, broad scans, credential logging, or unrelated collection |
| Release integrity | Hashes, licenses, manifest, and clean-machine evidence included |

## 7. Non-goals and exclusions

- No Docker requirement for recipients.
- No Git installation or repository clone required to run the released app.
- No Java unless a verified runtime dependency requires it.
- No global dependency installation or machine-wide environment changes.
- No cloud backend or remote command server.
- No unsupported game integration techniques.
- No live-device validation during the initial packaging/bootstrap stage.
- No claim that the app is currently functional or release-ready: the repository README currently describes an early scaffold with no working companion application or verified device integration.

## 8. First execution objective

**APP-BOOT-001 / Stage 0 — Repository source and dependency reconciliation.**

Use the recovery clone at:

`D:\Lovense-Multi-Game-Companion-community-development\Lovense-Multi-Game-Companion-recovery-20261218-072738`

Expected branch and baseline:

- Branch: `community-development`
- HEAD: `b413c2a9b9fa7e5feb9db582ef9984242a3ef4a8`
- Original project directory remains untouched.

The first implementation turn must inspect the actual source/build files and produce a bounded inventory. Do not begin downloading runtimes or generating an installer until the dependency graph and application entry point are known.

## 9. Claim and decision ledger

| ID | Type | Statement | Evidence class | Status |
|---|---|---|---|---|
| APP-CLAIM-001 | Architecture claim | A PowerShell 5.1 installer/bootstrapper plus a self-contained app-local desktop runtime can remove the need for recipient-side Git/Java/developer-tool installation, provided the source audit confirms the chosen app runtime can be published self-contained. | DERIVATION / repository facts | PROPOSED; not implemented or tested |

| Decision ID | Decision | Rationale | Status |
|---|---|---|---|
| APP-DEC-001 | Do not require Docker for recipient deployment. | A desktop folder with app-local dependencies is simpler to distribute and does not require a container engine. | PROVISIONAL |
| APP-DEC-002 | Exclude Git from the end-user runtime. | Git is needed for development and updates to source, not normal application execution. | PROVISIONAL |
| APP-DEC-003 | Bundle Java only if a verified runtime consumer exists. | Avoid unnecessary runtime size and maintenance burden. | PROVISIONAL |
| APP-DEC-004 | Produce installer and portable ZIP. | Covers normal installation and send-to-friend portable use. | APPROVED PLAN |

## 10. Verification ledger

| Check | Result | Evidence |
|---|---|---|
| Recovery branch exists remotely | PASS | GitHub branch search returned `community-development` |
| Baseline commit exists | PASS | Commit `b413c2a9b9fa7e5feb9db582ef9984242a3ef4a8` fetched |
| README fetched | PASS | README states early scaffold; no working companion or verified device integration |
| Constitution fetched | PASS | `STATE_CONSTITUTION.md`, version 1.3 |
| Architecture and safety documents fetched | PASS | `docs/ARCHITECTURE.md`, `docs/SAFETY.md` |
| Existing release plan path absent | PASS | `docs/PORTABLE_WINDOWS_RELEASE_PLAN.md` returned 404 before creation |
| Build/tests executed | NOT_CHECKED | No local execution in this planning turn |
| Installer produced | NOT_CHECKED | Not started |
| Clean-machine validation | NOT_CHECKED | Not started |

## 11. Change control

This document is a planning baseline, not an amendment to the project constitution. The existing constitution, safety requirements, architecture, module priorities, and queue remain authoritative. Any conflict is resolved in favor of those existing controls. Changes to this plan are additive and must retain prior decisions and evidence history. No implementation is considered complete without exact file readback and appropriate test evidence.
