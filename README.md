# Lovense Multi-Game Companion

A local-first desktop companion for manually selected game sessions in **Overwatch 2** and **Fortnite Battle Royale — Zero Build**, using the documented Lovense Remote LAN interface.

> **Status: early scaffold.** The repository contains requirements, architecture boundaries, and a Windows diagnostic proof of concept. It does not yet contain a working game companion or verified device integration.

## Project boundaries

- Local PC application; no cloud backend, web portal, or application-server dependency.
- Lovense Remote LAN mode only. No Lovense cloud command routing or developer-token callbacks.
- Manual game selection only. No process inspection, memory access, injection, hooks, game API integration, traffic interception, or anti-cheat interaction.
- No device command on connection or startup. Every activation requires an explicit user action.
- Fail closed when configuration, connection freshness, or command state is uncertain.
- An HTTP acknowledgement is transport-level evidence, not proof of physical device behavior.

## Modular development rule

Build small, independently testable modules behind explicit interfaces. If a task is blocked by an unresolved dependency, missing evidence, or unsafe coupling, do not force the implementation or silently weaken constraints. Document the blocker and acceptance criteria, then add a separate module or adapter with a mock/test boundary so other work can continue. See docs/MODULE_DEVELOPMENT.md.

## Initial safety baseline

- Default intensity: 3; hard maximum: 5.
- Finite command duration: 2–3 seconds; indefinite commands prohibited.
- Cooldown: at least 2 seconds.
- Duplicate suppression; bounded queue capacity: 32.
- Emergency Stop has priority over ordinary commands.
- No broad LAN scans, remote command server, disabled TLS verification, or plaintext secrets.

These are requirements, not claims of implementation or validation. See docs/SAFETY.md.

## Local diagnostic proof of concept

Windows users can double-click poc/Run-Diagnostics.cmd. It asks for consent, collects a bounded hardware/OS/runtime summary, and writes a JSON report locally. It does not upload anything, inspect game processes, read personal files, collect credentials, or send device commands. Review the report before sharing it. See poc/README.md.

## Governance and execution

All manual and scheduled loops use a generic queue-driven process. Each run claims one bounded task from docs/governance/OUTSTANDING_TASKS.md, advances its implementation checklist, updates the process-improvement ledger, and leaves a handoff. The three scheduled automations share this process; none is permanently limited to a research, engineering, or verification stage.

- docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md — protected operating foundation.
- docs/governance/OUTSTANDING_TASKS.md — shared task queue.
- docs/governance/MODULE_WORK_CHECKLIST.md — three-tier implementation checklist.
- docs/governance/PROCESS_IMPROVEMENT_LEDGER.md — 10% process-improvement allocation and reusable learning.
- docs/governance/MODULE_WORKSPACE_TEMPLATE.md — cloneable structure for each module.
- STATE_CONSTITUTION.md — protected project constitution.
- YAML_PERSISTENCE_STATE_FOOTER.yaml — canonical current state; YAML_PERSISTENCE_STATE_HISTORY.yaml — preserved prior state records.
- docs/verification/ — deferred joint verification records.

## Repository layout

- docs/ARCHITECTURE.md — component boundaries.
- docs/MODULE_DEVELOPMENT.md — modularization and blocker-handling rules.
- docs/SAFETY.md — safety invariants.
- docs/LOVENSE_INTEGRATION.md — bridge/API contract and evidence gates.
- docs/governance/ — queue, foundations, checklists, and improvement ledger.
- poc/ — opt-in local diagnostic POC.
- CONTRIBUTING.md — pull-request workflow.
- SECURITY.md — vulnerability reporting.

## Development

The default and integration branch is `main`. Work in `community-development` and target pull requests to `main` unless a maintainer specifies otherwise.

No runtime, build system, or test command is defined yet for the companion application. Do not infer that a feature is implemented merely because it appears in design documentation. The diagnostics POC is a separate utility and does not establish application or device-integration readiness.

## License and trademarks

Licensed under the Apache License 2.0; see LICENSE.

Lovense and the named games are trademarks of their respective owners. This independent project is not endorsed by Lovense or the game publishers.
