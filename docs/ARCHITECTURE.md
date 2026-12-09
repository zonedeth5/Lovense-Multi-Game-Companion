# Architecture (initial design)

## Status

This is a design boundary document, not an implementation description. No application code or runtime architecture has been verified in this repository yet.

## Intended component boundaries

1. **Desktop shell** — local user interface and lifecycle; no web portal or cloud dependency.
2. **Session selector** — user manually chooses Overwatch 2, Deadlock, or Fortnite. It does not inspect running processes.
3. **Policy engine** — validates user intent against intensity, duration, cooldown, duplicate, queue, and Stop rules.
4. **LAN transport adapter** — communicates only with the documented Lovense Remote LAN interface after protocol and TLS behavior have been verified.
5. **Status and audit view** — reports local connection and command acknowledgements without representing them as proof of physical device response.

## Data flow

User action → policy validation → explicit command preview/authorization → LAN transport → acknowledgement/error → local status.

No device command is issued merely because the app starts, a device connects, or a game is selected.

## Isolation boundaries

- No game process, memory, filesystem, network traffic, or internal API inspection.
- No injection, hooks, overlays tied to game internals, or anti-cheat interaction.
- No Lovense cloud routing, remote command server, or external application backend.
- No broad LAN discovery. Connection details must be entered or obtained through an officially documented, user-authorized mechanism.

## Fail-closed behavior

Invalid configuration, untrusted TLS, stale/unavailable connection, malformed response, or uncertain command state must prevent new ordinary commands. Emergency Stop is a separate highest-priority user action; its actual delivery semantics must be verified before claiming it always succeeds.

## Future implementation gates

Before implementing the LAN adapter, resolve and record official evidence for endpoint acquisition, hostname/SNI behavior, certificate trust and renewal, pairing/authentication, supported command schema, finite duration, and Stop semantics. See [LOVENSE_INTEGRATION.md](LOVENSE_INTEGRATION.md).
