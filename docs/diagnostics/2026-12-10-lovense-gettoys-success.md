# Lovense LAN GetToys diagnostic — 2026-12-10

## Evidence classification

**User-supplied runtime evidence.** The report below was pasted by the user from the Windows one-click diagnostic POC. It was not independently executed or reproduced by the assistant. Preserve this distinction in all downstream claims.

## Observed result

- Timestamp: `2026-12-10T00:45:17.2119571-05:00`
- Target: `192.168.1.39:20010`
- Transport: HTTP
- Request: `POST /command`
- Payload: `{"command":"GetToys"}`
- TCP: `CONNECTED`
- HTTP status: `200`
- Lovense response: `code=200`, `type=OK`
- Toy entries: `1`
- Connected entries (`status=1`): `1`
- Reported battery: `100%`
- Reported device name: `lush`
- Reported functions: `Vibrate`

The pasted raw response included a device identifier. It is intentionally omitted from this repository record because it is not required to establish the diagnostic result.

## Safety scope reported

- Only the read-only `GetToys` command was sent.
- No stimulation/control command was sent.
- No subnet scan or alternate-host probing was performed.

## What this proves

This single observation supports successful TCP reachability, HTTP command transport, a successful Lovense `GetToys` response, and one connected device reported at the time of capture.

## What this does not prove

- Persistent connectivity or event-stream reliability.
- Physical device response to any control command.
- Game-event capture or any game adapter.
- Compatibility across other devices, hosts, app versions, or transports.
- Production readiness of the companion.

## Next validation

1. Preserve the raw local report privately; do not publish device identifiers or local network details beyond what is necessary.
2. Add parser fixtures using a redacted sample response.
3. Test malformed, empty, delayed, and stale responses.
4. Define a separate opt-in event-capture protocol before capturing game or device event streams.
5. Keep future module results independently sourced and status-labelled.
