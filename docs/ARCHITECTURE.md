# Architecture (modular design)

## Status

This is a design boundary document. The repository does not yet contain a working companion application or verified device integration. The diagnostic POC is a separate, opt-in local utility.

## Module map

1. **Desktop shell** — local UI, lifecycle, and explicit user consent.
2. **Session selection** — manual selection of Overwatch 2 or Fortnite Battle Royale Zero Build; no game process discovery.
3. **Policy engine** — validates target, intensity, finite duration, cooldown, duplicates, queue capacity, and Stop priority.
4. **Command model** — typed, validated intent independent of any transport.
5. **Lovense LAN adapter** — isolated transport implementation, gated on official endpoint, TLS, pairing, command, and Stop evidence.
6. **Connection configuration** — user-controlled configuration and validation; no broad LAN scan.
7. **Status/audit module** — local diagnostics and evidence labels; transport acknowledgement is not physical-actuation proof.
8. **Test harness** — deterministic unit tests, contract tests, mocks, and explicitly labeled hardware tests.

## Dependency direction

UI → application services → domain contracts/policy → adapter interfaces.

Adapters implement interfaces; domain rules must not depend on HTTP, UI frameworks, or device-specific response formats. Test doubles implement the same contracts so work can proceed while a real integration remains blocked.

## Blocker-to-module rule

If a dependency is unavailable, undocumented, unsafe, or not yet validated, isolate it behind a narrow interface and create a separate module or adapter only when it enables independently testable progress. Record:

- blocker and evidence needed to resolve it;
- interface contract and failure semantics;
- mock behavior versus real behavior;
- acceptance tests and integration gate;
- owner/next action.

Do not weaken TLS, consent, game isolation, or command safety to get an end-to-end demo working. Do not build speculative abstractions without a concrete consumer and test.

## Data flow

Manual user action → command intent → policy validation → explicit confirmation → adapter → acknowledgement/error → status view.

No device command is issued merely because the app starts, a device connects, or a game is selected.

## Isolation boundaries

- No game process, memory, filesystem, network traffic, or internal API inspection.
- No injection, hooks, overlays tied to game internals, or anti-cheat interaction.
- No Lovense cloud routing, remote command server, or external application backend.
- No broad LAN discovery. Connection details must be entered or obtained through an officially documented, user-authorized mechanism.

## Fail-closed behavior

Invalid configuration, untrusted TLS, stale/unavailable connection, malformed response, or uncertain command state must prevent new ordinary commands. Emergency Stop is a separate highest-priority user action; actual delivery semantics must be verified before claiming it always succeeds.

## Implementation gates

Resolve official evidence for endpoint acquisition, hostname/SNI behavior, certificate trust and renewal, pairing/authentication, supported command schema, finite duration, and Stop semantics before enabling the LAN adapter. See [LOVENSE_INTEGRATION.md](LOVENSE_INTEGRATION.md).
