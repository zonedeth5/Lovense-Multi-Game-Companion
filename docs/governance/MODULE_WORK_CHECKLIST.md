# Reusable Module Work Checklist

Use this as a per-module copy. Do not mark a checklist item complete merely because it has been discussed. Expand any section into additional tiers/subsections until the module is complete to the practical limits of offline/local development.

## Tier 1 — Module outcome and boundaries

- [ ] Define module purpose, target user workflow, and complete feature inventory.
- [ ] Define supported game/application version scope and exclusions.
- [ ] Identify user-visible success outcomes and failure behavior.
- [ ] Record upstream/downstream dependencies and shared contracts.
- [ ] Record technical-method class, per-game policy-risk class, and live disposition separately.
- [ ] Define what can be completed offline and what requires later joint verification.

## Tier 2 — Workstreams

### A. Discovery and domain knowledge
- [ ] Read current official documentation and supported interfaces.
- [ ] Review relevant papers/white papers and translate useful methods into measurable offline criteria.
- [ ] Inspect relevant open-source repositories at pinned revisions, tests, licenses, and issue history.
- [ ] Review knowledge bases, standards, and forums as lower-confidence leads; cross-check claims.
- [ ] Create a source/provenance register and preserve conflicting findings.

### B. Architecture and implementation
- [ ] Define module boundaries, public interfaces, data models, and version compatibility.
- [ ] Define inputs, normalization, domain-specific transforms, state machine, and outputs.
- [ ] Implement through shared bridge contract; no direct device transport from modules.
- [ ] Build feature-complete user workflows, configuration, UI states, and error handling.
- [ ] Implement logging/diagnostics with privacy and data minimization.
- [ ] Handle startup/shutdown, reconnect, timeout, stale data, retries, and resource cleanup.
- [ ] Document extension points and future compatibility.

### C. Safety, privacy, and policy
- [ ] Enforce explicit user action and explicit target semantics.
- [ ] Enforce intensity/duration/cooldown/queue/duplicate constraints.
- [ ] Fail closed on invalid, stale, unknown, or unsupported state.
- [ ] Keep secrets and private game/account data out of logs and public artifacts.
- [ ] Review source licensing and game-specific policy risk.
- [ ] Keep live-only or high-risk vectors disabled unless separately approved.

### D. Local and synthetic test preparation
- [ ] Build deterministic mocks and synthetic event fixtures.
- [ ] Cover normal, boundary, malformed, missing, stale, duplicate, timeout, and failure cases.
- [ ] Add regression tests for every defect and rejected candidate.
- [ ] Record exact test commands, environment, raw output, and limitations.
- [ ] Benchmark latency, resource use, accuracy, and robustness where meaningful.
- [ ] Preserve baselines and held-out fixtures; avoid evaluation leakage.

### E. Packaging and maintenance
- [ ] Define installation, configuration, update, rollback, and uninstall behavior.
- [ ] Create clear setup and troubleshooting instructions.
- [ ] Add health/status diagnostics and user-readable error messages.
- [ ] Define versioning, changelog, compatibility matrix, and maintenance owner.
- [ ] Create module handoff and cloneable workspace manifest.

## Tier 3 — Per-item execution record

For every child checklist item, record:

| Field | Required value |
|---|---|
| Item ID | Stable ID, e.g. OW2-ARCH-003 |
| Parent | Tier 1/Tier 2 item |
| Objective | One bounded outcome |
| Inputs | Exact files, sources, fixtures, dependencies |
| Action | Work performed |
| Output | Artifact path or explicit no-artifact result |
| Acceptance | Testable completion condition |
| Status | Controlled vocabulary from foundational instructions |
| Evidence | VERIFIED / USER_REPORTED / INFERRED / NOT_RUN / BLOCKED |
| Claim class | DEFINITION / DERIVATION / OBSERVATION / SIMULATION / EMPIRICAL / EXTERNAL |
| Limitations | Unresolved assumptions, risk, counterevidence |
| Next dependency | One next action or NONE |

## Completion definition

A module is DONE_LOCALLY only when its implementation checklist is complete or every remaining item is explicitly deferred with a reason, and all feasible local checks are recorded. SYNTHETICALLY_CHECKED requires actual execution of the stated synthetic tests with retained results. Neither status means live integration or physical behavior was verified. Those remain in the separate joint verification register.
