# Contributing

Thanks for considering a contribution. The project is currently at the requirements and architecture stage; discuss substantial design changes in an issue before opening a large pull request.

## Branch and pull requests

- Target `community-development` unless a maintainer directs you elsewhere.
- Keep pull requests focused and reasonably small.
- Explain the problem, proposed change, and user-visible effect.
- Link related issues and include test evidence when tests exist.
- Mark unverified behavior and assumptions explicitly.
- Do not include credentials, device identifiers, personal data, logs containing secrets, or unrelated repository material.

## Non-negotiable boundaries

Contributions must preserve these constraints:

1. Local PC application; no cloud backend, web portal, or application-server dependency.
2. Lovense Remote LAN interface only; no cloud command routing or developer-token callbacks.
3. Manual game selection only for Overwatch 2, Deadlock, and Fortnite.
4. No process/memory inspection, injection, hooks, game API integration, traffic interception, anti-cheat interaction, or ban-evasion features.
5. No command on startup or connection. Device activation always requires explicit user action.
6. No indefinite commands, broad LAN scans, disabled TLS verification, remote command server, or plaintext secrets.
7. Emergency Stop must pre-empt ordinary commands; uncertain states fail closed.

## Evidence and testing

- Separate documented facts, derivations, assumptions, simulations, and empirical observations.
- Cite current official documentation for protocol and publisher-policy claims.
- Distinguish a successful HTTP response from verified physical device behavior.
- Never claim tests passed unless they were actually run; include exact commands and results.
- Do not claim compatibility or safety guarantees that have not been verified.

## Review expectations

Maintainers may request changes where safety, privacy, provenance, maintainability, or scope boundaries are unclear. Contributions are licensed under Apache-2.0 as described in `LICENSE`, unless a separate written agreement applies.
