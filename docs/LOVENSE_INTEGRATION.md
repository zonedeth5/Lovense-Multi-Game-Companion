# Lovense LAN Integration — Evidence Gate

## Current status (documentation review: 2026-12-09)

**Documentation facts verified; runtime and physical-device behavior remain untested.** The selected transport remains Lovense Remote Game Mode with local HTTPS only. No device connection or command has been executed from this project.

## Officially documented local interface

The current Lovense Standard API documentation states:

- Local application control uses an HTTPS POST to `https://{domain}:{httpsPort}/command`; the application and Lovense Remote must be on the same LAN. The docs state that a server and Lovense server are not required for this local path.
- The required header is `X-platform`; the request body is JSON.
- For Lovense Remote PC, the documented domain is `127-0-0-1.lovense.club` and HTTPS port is `30010`.
- For mobile Remote, the Standard API page says `domain` and `httpsPort` are obtained from callback information. That acquisition path is not yet reconciled with this project's no-server/no-callback constraint. The official Game Mode demo separately presents manual local-IP and port entry, including HTTPS port `30010`; this does not by itself establish safe TLS hostname validation for raw-IP requests.
- Game Mode setup is documented as Discover → Game Mode → enable LAN. The app and Remote must share a LAN.
- Standard API command requests include `GetToys`, `GetToyName`, and `Function`. The `Function` action supports `Stop`; ordinary actions include Vibrate, Rotate, Pump, Thrusting, Fingering, Suction, Depth, Stroke, Oscillate, and All.
- `Function` requires `timeSec`; the docs define 0 as indefinite and otherwise require a value greater than 1 second. This project must reject 0 and constrain durations to its 2–3 second policy.
- The `toy` field is optional in Lovense's schema; omission applies the command to all connected toys. Our adapter must therefore require an explicit, validated toy ID and never omit it for an actuation command.
- `stopPrevious` defaults to 1 in documented versions, but is version-gated (Android 5.2.2, iOS 5.4.4, PC 1.6.3). Do not rely on it until the installed Remote version is known.
- Lovense documents a `Function` Stop request using action `Stop`, `timeSec: 0`, and `apiVer: 1`. This is distinct from PatternV2 Stop, which stops a predefined pattern. The project should use the Function Stop path for its initial simple command adapter and separately test its behavior.
- Lovense explicitly notes in its server-side PatternV2 documentation that HTTP 200 means the server received the command, not that the toy executed it. Treat all successful responses as transport/API acknowledgements, not proof of physical actuation.

## Pairing, authentication, TLS: unresolved details

- Lovense's Standard Solutions introduction says users pair toys using Lovense Remote. The local Standard API section does not specify a separate per-command token or pairing handshake. This is not sufficient evidence that no app-level authorization or confirmation can occur.
- The implementation will use HTTPS at the configured phone LAN address and port (currently assumed to be 192.168.1.39:20010). This is an explicit implementation assumption based on the user's instruction; the prior HTTP GetToys observation remains historical evidence and does not verify HTTPS operation.
- Use the configured host exactly as supplied and retain default JVM certificate-chain and hostname validation. Do not disable validation, install trust-all logic, or fall back to HTTP.
- Mobile endpoint acquisition remains a separate configuration concern; no cloud/callback service or PC Remote fallback is introduced.

## Required implementation contract

1. HTTPS only at the configured phone LAN address and port; normal certificate-chain and hostname validation enabled.
2. No cloud API, developer token, callback server, remote command routing, broad LAN scan, or remote command listener.
3. Explicit user action is required before every actuation. Connecting or discovering toys must not actuate.
4. Explicit target toy ID required for every actuation and Stop request; never use the API's implicit all-toys behavior.
5. Reject invalid settings and all indefinite durations. Enforce intensity 3 by default, maximum 5, duration 2–3 seconds, 2-second cooldown, duplicate suppression, and queue capacity 32.
6. Emergency Stop bypasses the ordinary queue and is dispatched with priority. If Stop cannot be confirmed at the API/transport level, report an uncertain state, block further actuation, and require user intervention. Do not claim physical stopping based only on an HTTP response.
7. Keep transport/API acknowledgement and physical-device observation as separate evidence fields.

## Evidence classification

For every integration claim, label its basis as one of:

- **Official documentation** — current primary-source documentation.
- **Written confirmation** — direct response from Lovense.
- **Derivation** — logically inferred from documented facts, with assumptions stated.
- **Simulation** — mocked or simulated behavior only.
- **Empirical transport test** — real request/response observed, but not necessarily physical actuation.
- **Empirical device test** — physical device response observed under controlled conditions.

## Current blockers

- Empirical HTTPS handshake and GetToys response at the configured phone LAN address and port (assumed, not yet tested).
- A user-controlled mobile endpoint configuration method compatible with the no-callback/no-cloud requirement.
- Exact app-level pairing/authorization behavior for the selected local endpoint.
- Empirical Stop behavior, including disconnects and uncertain command state.
- User-generated hardware diagnostic report and actual Windows execution of the diagnostic POC.

## Acceptance gate

Do not implement or enable device commands until endpoint acquisition, TLS validation, pairing/authorization, target selection, finite duration, and Stop behavior are sufficiently specified for a fail-closed adapter. Documentation review alone does not pass runtime or physical-device acceptance.

## Official sources reviewed

- [Lovense Standard API](https://developer.lovense.com/docs/standard-solutions/standard-api)
- [Lovense Standard Solutions overview](https://developer.lovense.com/docs/standard-solutions)
- [Lovense Standard API local Game Mode demo](https://developer.lovense.com/standard-api-demo-game-mode)
- [Lovense Toy Events API](https://developer.lovense.com/docs/standard-solutions/toy-events-api) — WebSocket endpoint information only; not evidence for Standard API HTTPS certificate behavior.
