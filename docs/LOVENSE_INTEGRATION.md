# Lovense LAN Integration — Evidence Gate

## Current status

**Not verified in this repository.** No device connection or command has been executed from this project. Do not infer TLS compatibility from a hostname convention or from a successful HTTP acknowledgement.

## Required official evidence before implementation

Resolve each item against current official Lovense documentation or written confirmation:

1. Supported Lovense Remote versions and required LAN-mode setup.
2. Exact Standard API LAN endpoint acquisition for each supported Remote platform.
3. HTTPS hostname, port, SNI, certificate SAN, trust chain, and certificate renewal/rotation behavior.
4. Pairing and authentication requirements.
5. Supported command schema and explicit target-device selection.
6. Finite command duration behavior and rejection/handling of indefinite commands.
7. Stop command semantics, including priority and behavior during a disconnected or uncertain state.
8. Whether a response acknowledges receipt, execution, or only request acceptance.

## Transport constraints

- HTTPS only.
- TLS certificate and hostname verification must remain enabled.
- Do not infer an HTTPS endpoint from a WebSocket endpoint unless official documentation explicitly establishes equivalence.
- Do not substitute raw IP access if it breaks documented hostname verification.
- Do not use Lovense cloud APIs, developer-token callbacks, or remote command routing.

## Evidence classification

For every integration claim, label its basis as one of:

- **Official documentation** — current primary-source documentation.
- **Written confirmation** — direct response from Lovense.
- **Derivation** — logically inferred from documented facts, with assumptions stated.
- **Simulation** — mocked or simulated behavior only.
- **Empirical transport test** — real request/response observed, but not necessarily physical actuation.
- **Empirical device test** — physical device response observed under controlled conditions.

## Acceptance gate

Do not implement or enable device commands until endpoint acquisition, TLS validation, pairing/authentication, target selection, finite duration, and Stop semantics are documented sufficiently to design a fail-closed adapter. Any unresolved item must be listed as a blocker, not silently assumed.
