# Contributing

Build the companion as small, independently testable modules. Discuss substantial architecture changes in an issue before opening a large pull request.

## Branch and pull requests

- Target `community-development` unless a maintainer directs you otherwise.
- Keep pull requests focused on one module or interface.
- Explain the problem, proposed change, user-visible effect, and dependencies.
- Link related issues and include exact test evidence when tests exist.
- Mark unverified behavior and assumptions explicitly.
- Do not include credentials, device identifiers, personal data, logs containing secrets, or unrelated repository material.

## Modular development and blocked work

When a task cannot safely or reliably proceed:

1. Stop at the smallest unresolved boundary; do not guess or bypass the blocker.
2. Record the missing evidence, dependency, failure, or policy uncertainty.
3. Define the module contract, inputs/outputs, failure states, and acceptance tests.
4. Add a separate module, adapter, interface, or mock that isolates the unresolved dependency, if this allows independent progress.
5. Keep the blocked integration disabled until its evidence and tests pass.
6. Link the new module to the blocker issue and state what would unblock integration.

Do not create empty abstractions without a concrete contract or test purpose. Do not add modules merely to disguise unresolved safety or policy issues.

## Non-negotiable boundaries

1. Local PC application; no cloud backend, web portal, or application-server dependency.
2. Lovense Remote LAN interface only; no cloud command routing or developer-token callbacks.
3. Manual game selection only for Overwatch 2 and Fortnite Battle Royale Zero Build.
4. No process/memory inspection, injection, hooks, game API integration, traffic interception, anti-cheat interaction, or ban-evasion features.
5. No command on startup or connection. Device activation always requires explicit user action.
6. No indefinite commands, broad LAN scans, disabled TLS verification, remote command server, or plaintext secrets.
7. Emergency Stop must pre-empt ordinary commands; uncertain states fail closed.

## Diagnostic POC data handling

The Windows diagnostic POC is opt-in and local-only. Review its JSON output before sharing. Do not expand it to collect file contents, credentials, browser data, game processes, memory, network traffic, or device identifiers without a separate, narrowly scoped design and explicit user approval.

## Evidence and testing

- Separate official documentation, derivation, assumptions, simulation, empirical transport observation, and empirical device observation.
- Cite current official documentation for protocol and publisher-policy claims.
- Distinguish a successful HTTP response from verified physical device behavior.
- Never claim tests passed unless they were actually run; include exact commands and results.
- Do not claim compatibility or safety guarantees that have not been verified.

Maintainers may request changes where safety, privacy, provenance, modularity, or scope boundaries are unclear. Contributions are licensed under Apache-2.0 as described in `LICENSE`, unless a separate written agreement applies.
