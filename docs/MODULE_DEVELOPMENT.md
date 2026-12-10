# Modular Development Protocol

## Objective

Keep development moving without hiding unresolved dependencies or weakening safety requirements. Each module should have a narrow responsibility, explicit contract, independent tests, and documented integration conditions.

## Module definition

Before implementation, record:

- purpose and non-goals;
- owned responsibilities and data;
- public inputs/outputs and versioned contract;
- dependencies and dependency direction;
- validation, error, timeout, cancellation, and shutdown behavior;
- privacy/security boundary;
- unit and contract acceptance tests;
- evidence classification for external claims.

## Work sequence

1. Identify the smallest useful vertical slice.
2. Define its interface and acceptance tests before coupling it to other modules.
3. Implement the module with deterministic unit tests.
4. Test contract behavior with a fake adapter or fixture.
5. Integrate only after dependency gates are met.
6. Record exact commands, results, and remaining limitations.

## When blocked: add a module, do not force the dependency

A blocker includes unavailable official documentation, unresolved TLS behavior, missing hardware, uncertain publisher policy, unavailable SDK, failed external service, or a dependency that cannot yet be safely validated.

When blocked:

1. Stop before crossing the uncertain boundary.
2. Create or update a blocker record with observed evidence, unknowns, and what would falsify the current assumption.
3. Specify the narrow interface needed by the rest of the application.
4. Add an independent module, adapter interface, simulator, fixture, or test harness only if it enables useful work now.
5. Keep the real adapter disabled or uninstantiated until its integration gate passes.
6. Add contract tests that make the boundary explicit.
7. Record the next action and evidence required to unblock it.

Never represent mock results as external or empirical results. Never implement a fake adapter as a hidden fallback in production.

## Module boundaries recommended for this project

- `domain/`: command intent, game selection enum, validated value objects.
- `policy/`: consent, limits, cooldown, deduplication, queue, Stop priority.
- `application/`: orchestration/use cases.
- `adapters/lovense_lan/`: real LAN adapter, blocked pending protocol/TLS evidence.
- `adapters/mock/`: deterministic test adapter; never silently selected in production.
- `desktop/`: local interface and lifecycle.
- `diagnostics/`: opt-in local environment diagnostics.
- `tests/unit/`, `tests/contracts/`, `tests/integration/`: distinct evidence levels.

These are logical boundaries, not a mandate to create empty directories before a concrete module needs them.

## Acceptance criteria for a new module

A module is ready to merge when:

- its contract and non-goals are documented;
- its dependencies point in the intended direction;
- invalid inputs and failure states are tested;
- no prohibited data collection or unsafe side effects are introduced;
- mocks are clearly distinguished from real adapters;
- tests are reproducible and their results are reported accurately.

## Change control

Prefer additive, focused pull requests. Changes to safety invariants or project boundaries require explicit maintainer review and a documented rationale. Do not silently relax requirements to unblock a feature.


## Queue-driven module checklist and reusable foundations

All manual and scheduled agents use the shared queue and generic loop defined in docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md and docs/governance/OUTSTANDING_TASKS.md. Do not assign permanent research, engineering, or verification roles to individual automations.

Every module must maintain an implementation checklist separate from the verification register. Use docs/governance/MODULE_WORK_CHECKLIST.md and expand its three tiers/subsections as needed. Work may continue against the user's stated bridge-connectivity assumption while actual integration verification is deferred; do not label the assumption as verified evidence.

Reserve approximately 10% of available compute for process improvement and record candidate methods, skills, domain knowledge, mathematical transforms, architecture, tools, testing, research methods, safety, documentation, and resource improvements in docs/governance/PROCESS_IMPROVEMENT_LEDGER.md. This ledger cannot modify protected foundations or make product design decisions.

New modules clone the relevant structure from docs/governance/MODULE_WORKSPACE_TEMPLATE.md. Foundational documents remain outside autonomous improvement and may only be amended with explicit user authorization. Reviewed gains may be flattened into a successor foundation for a future module with a migration map and preserved source pointers.
