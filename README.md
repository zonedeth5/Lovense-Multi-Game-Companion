# Lovense Multi-Game Companion

A local-first desktop companion for manually selected game sessions in **Overwatch 2**, **Deadlock**, and **Fortnite**, using the documented Lovense Remote LAN interface.

> **Status: documentation scaffold.** This repository currently contains project scope, safety requirements, and contribution guidance. It does not yet contain a working application or a verified device integration.

## Project boundaries

- Local PC application; no cloud backend, web portal, or application-server dependency.
- Lovense Remote LAN mode only. No Lovense cloud command routing or developer-token callbacks.
- Manual game selection only. No process inspection, memory access, injection, hooks, game API integration, traffic interception, or anti-cheat interaction.
- No device command on connection or startup. Every activation requires an explicit user action.
- Fail closed when configuration, connection freshness, or command state is uncertain.
- An HTTP acknowledgement is transport-level evidence, not proof of physical device behavior.

## Initial safety baseline

- Default intensity: 3; hard maximum: 5.
- Finite command duration: 2–3 seconds; indefinite commands prohibited.
- Cooldown: at least 2 seconds.
- Duplicate suppression; bounded queue capacity: 32.
- Emergency Stop has priority over ordinary commands.
- No broad LAN scans, remote command server, disabled TLS verification, or plaintext secrets.

These are requirements, not claims of implementation or validation. See [docs/SAFETY.md](docs/SAFETY.md).

## Repository layout

- `docs/ARCHITECTURE.md` — component boundaries and architecture.
- `docs/SAFETY.md` — safety invariants and failure behavior.
- `docs/LOVENSE_INTEGRATION.md` — evidence gates for LAN integration.
- `CONTRIBUTING.md` — pull-request workflow.
- `SECURITY.md` — vulnerability reporting.

## Development

The community contribution branch is `community-development`. Please target pull requests to that branch unless a maintainer specifies otherwise.

No runtime, build system, or test command is defined yet. Do not infer that a feature is implemented merely because it appears in design documentation.

## License and trademarks

Licensed under the Apache License 2.0; see [LICENSE](LICENSE).

Lovense and the named games are trademarks of their respective owners. This independent project is not endorsed by Lovense or the game publishers.
