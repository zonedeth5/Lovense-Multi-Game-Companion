# Safety Requirements

These are acceptance requirements for future implementation. They are not evidence that a working safety system exists.

## Command limits

| Control | Initial requirement |
|---|---:|
| Default intensity | 3 |
| Maximum intensity | 5 |
| Command duration | 2–3 seconds, finite |
| Minimum cooldown | 2 seconds |
| Queue capacity | 32 |
| Duplicate commands | Suppressed |
| Emergency Stop | Highest priority |

No indefinite command is permitted. The implementation must validate values at the policy boundary, not rely only on UI controls.

## Explicit consent

- No device command at startup, on connection, or on game selection.
- Each activation follows an explicit user action.
- Display the target device and command parameters before execution.
- Do not silently replay queued commands after reconnect or uncertain delivery.

## Failure behavior

Fail closed for invalid configuration, untrusted TLS, stale or unavailable connection, malformed responses, and uncertain command state. Ordinary commands must not bypass cooldown, duplicate suppression, or queue limits.

Emergency Stop must pre-empt queued and in-flight ordinary work as far as the protocol permits. Do not describe Stop as guaranteed until the device and transport behavior have been empirically validated.

## Diagnostic collection

The included Windows POC is a narrowly scoped, user-launched collector. It does not elevate privileges, upload data, enumerate game processes, inspect memory, read user files, collect credentials, or issue device commands. Reports are written locally for user review. Expanding collection scope requires a separate design, an explicit explanation of fields and risks, and user approval.

## Privacy and network

- No broad LAN scans.
- No remotely exposed command server.
- No cloud command routing.
- No disabled TLS certificate verification.
- No plaintext secrets, tokens, or private device identifiers in logs.
- Collect only data necessary for the current test objective.

## Validation evidence

For each safety test, record setup, exact action, expected result, observed result, software version, and whether the observation was transport-level or physical-device-level. Simulated tests must be labeled as simulations.
