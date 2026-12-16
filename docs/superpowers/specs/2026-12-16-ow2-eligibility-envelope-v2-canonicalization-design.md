# OW2 Eligibility Envelope v2 Canonicalization — Design Record

**Date:** 2026-12-16  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001  
**Branch:** `community-development`  
**Status:** APPROACH A SELECTED; AS-BUILT R1–R5 RECORDED; F10/F11 DESIGN APPROVAL PENDING

## Intent

Maintain a deterministic, offline-only v2 eligibility-envelope adapter whose returned atomic records and digest are stable for semantically equivalent input orderings and timestamp representations. The adapter validates caller-supplied structure; it does not establish evidence truth, rights, authenticity, freshness, or authorization.

## Goals

- Preserve v1 source and tests byte-for-byte.
- Keep v2 additive and isolated from live-game, provider, account, network, bridge, device, and product-runtime paths.
- Canonicalize complete returned predicate evaluations.
- Require caller-supplied CURRENT evidence labels for applicable T/F predicates, without treating those labels as authenticated.
- Reject evidence timestamps later than the caller-supplied evaluation timestamp.
- Normalize timezone-aware instants to UTC for digest semantics while retaining original timestamp strings in immutable input/evidence records.
- Bind package-owned schema and predicate-baseline identifiers into the digest.
- Keep all four trust gates U and authorization NOT_EVALUATED.

## Non-goals and anti-goals

- No trusted registry, policy authority, clock authority, evidence resolver, rights determination, or trust service.
- No signature, authorization token, production readiness claim, or live integration.
- No maximum evidence age or proof that CURRENT evidence is actually fresh.
- No same-process hostile-code sandbox guarantee.
- No v1 changes, destructive rewrites, or unrelated module refactors.

## Approaches considered

1. **Approach A — additive strict v2 hardening (selected by user).** Tighten the existing v2 contract and tests while preserving v1. This minimizes compatibility and maintenance cost and directly addresses the observed v2/v1 semantic divergence.
2. **Approach B — preserve caller status as display-only and exact timestamp spelling as significant.** Rejected because it leaves the revoked-reference/T-state ambiguity and semantic timestamp instability.
3. **Approach C — create a separate v3 or process-isolated trust service.** Rejected as disproportionate to this bounded synthetic adapter and dependent on externally blocked F3 trust infrastructure.

## As-built R1–R5 baseline

The branch already contains the following implementation, committed before this design record was written:

- R1: top-level predicate evaluations sorted by `(scope, scope_id, predicate_name)`.
- R2: applicable T/F inputs reject non-CURRENT evidence references; CURRENT remains caller-provided metadata only.
- R3: future evidence timestamps rejected relative to evaluated_at; digest timestamps normalized to UTC with fixed microsecond precision; original strings retained in the records.
- R4: package-owned schema and predicate-baseline IDs included in digest and result metadata.
- R5: tests cover extra/duplicate component predicates, duplicate component IDs, and empty component inventories.

Recorded test-first commit: `fbf45476520392018a8482043e6c5b4c0a57f558`.  
Recorded implementation commit: `8a665420b9b13e31b1e02ace0f5be5e615b6d648`.  
Recorded targeted CI run: `49744156353` — COMPLETED / SUCCESS.  
The Stage 2 report records v1 compatibility and compile checks as passing. No full raw green-run stdout transcript is claimed.

## Remaining design decisions — proposed

Stage 3 adversarial review identified two additional defects in the same canonicalization contract:

- **F10:** returned `PredicateEvaluation.evidence_references` retain caller order even though the outer predicate-evaluation tuple is sorted. Proposed correction: sort each returned nested reference tuple by a stable key using normalized timestamp values and the remaining evidence identity/status fields.
- **F11:** digest evidence references are sorted by raw timestamp strings before timestamps are normalized in the payload. Proposed correction: sort by the same canonicalized fields that are serialized, including normalized UTC timestamp.

Add tests proving complete nested-result invariance under evidence-reference permutation and digest invariance when equivalent timestamp offsets are reassigned across otherwise tied references. Keep original timestamp spellings in the source records; normalization applies to canonical digest/output ordering only.

## Constraints and acceptance

- Preserve the existing v1 source/test blob identities.
- Do not change trust-gate values or authorization semantics.
- Do not infer authenticity, truth, rights, freshness, legal permission, or operational authorization.
- Tests must be written first and shown failing before implementation; then targeted v2 tests and compile checks must pass.
- Any additional changes require a new adversarial review and exact fetchback of changed files.
- Live-game, account, provider, network, bridge, device, and actuation tests remain outside this task.

## Builder decisions left open

The builder may choose the exact tuple sort-key layout provided it is total, stable, uses canonical timestamp values rather than source spellings, preserves all distinct evidence-reference fields, and is applied consistently to both returned tuples and digest payloads. No additional dependencies are needed.
