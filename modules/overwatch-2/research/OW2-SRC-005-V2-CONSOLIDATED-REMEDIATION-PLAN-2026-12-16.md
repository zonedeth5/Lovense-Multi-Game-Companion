# OW2-SRC-005 v2 — Consolidated Stage 1 Remediation Plan

**Date:** 2026-12-16  
**Run:** 4  
**Global cycle:** 133  
**Overwatch module cycle:** 132  
**Turn:** 1  
**Stage:** 1 of 9 — state extraction and governance initialization  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001  
**Branch:** `community-development`  
**Planning baseline:** `4c9b84a2efeb2cd16237adb68aee14718f1cefe1`  
**Status:** PLAN_READY; SOURCE_EDIT_APPROVAL_REQUIRED  
**Scope:** Offline synthetic v2 adapter only. v1 remains unchanged.

## 1. Objective

Consolidate the overlapping findings from the Stage 9 v2 review and its supplemental audit into one tests-first remediation sequence. Remove duplicate finding labels while preserving lineage to the original reviews. Decide timestamp and evidence-status semantics before any source or test edits.

This plan does not authorize product integration, trust enforcement, legal conclusions, or operational authorization.

## 2. Evidence reviewed

- v2 adapter: `eligibility_envelope_v2.py`, blob `e429d71712771530e859d94ac63480632eeadcea`.
- v2 tests: `test_eligibility_envelope_v2.py`, blob `0a91408455b81850e70069688ed517ac4dcef931`.
- Main Stage 9 v2 report: `OW2-SRC-005-REMEDIATION-STAGE9-V2-ADVERSARIAL-REVIEW-2026-12-16.md`, blob `b31efc6b56235d5d56d503cc0b4d353e3b213de2`.
- Supplemental Stage 9 report: blob `0286d43878356715a9da939eca6d9e8295f7187a`.
- Existing v2 implementation plan: `docs/superpowers/plans/2026-12-16-ow2-eligibility-envelope-v2.md`.
- Existing Stage 9 acceptance report: `OW2-SRC-005-STAGE9-ADVERSARIAL-ACCEPTANCE-2026-12-16.md`.

The reports are static reviews of the current source plus references to prior CI. No tests or CI were rerun for this Stage 1 plan.

## 3. Finding reconciliation

| Consolidated item | Original finding lineage | Current disposition |
|---|---|---|
| R1 — Canonical atomic result ordering | F7; S9-002 | OPEN. Digest input is sorted, returned `predicate_evaluations` is not. |
| R2 — Evidence status semantics | F8; S9-001 (revocation portion) | OPEN. A REVOKED reference can currently accompany an effective T/F predicate. |
| R3 — Evidence-time ordering and timestamp canonicalization | S9-001 (future-time portion); F9 | OPEN. Future evidence is not rejected; equivalent instants with different offsets hash differently. |
| R4 — Schema/baseline domain separation | S9-003 | OPEN. Digest payload has no explicit schema/baseline identifier. |
| R5 — Component inventory negative-case coverage | S9-004 | OPEN. Extra/duplicate component predicates, duplicate component IDs, and empty inventory lack focused tests. |

The duplicated ordering and revocation findings are merged, not counted as separate defects. Existing test coverage is retained unless a test is explicitly superseded by a stronger equivalent.

## 4. Contract decisions for the remediation

### R1 — Canonical output order

Sort the complete immutable atomic evaluation tuple using the stable key:
`(scope, scope_id, predicate_name)`.

Use the same canonical tuple for digest construction and returned output. Tests must compare complete result records, not digest equality alone, across permutations of global predicates, components, component predicates, and evidence-reference order.

### R2 — Evidence status

Treat `REVOKED` as unusable support for positive or negative T/F predicate claims. Reject a T/F predicate if any attached reference is marked REVOKED; do not silently discard a revoked reference when it is part of the supplied support set. `UNKNOWN` status must not establish T/F. `CURRENT` remains a caller-provided label only and does not establish freshness, authenticity, or truth.

Do not add a revocation registry, external lookup, freshness threshold, or authority claim.

### R3 — Timestamp semantics

- Require timezone-aware ISO-8601 values as today.
- Reject any evidence reference whose parsed instant is later than the request's parsed `evaluated_at`.
- Treat timestamp *instants* as semantically equivalent for digest canonicalization. Convert parsed aware datetimes to UTC and serialize in one documented ISO-8601 form before digest construction.
- Preserve original timestamp strings in the immutable evidence/request records for provenance display; do not replace user-supplied source spelling in the returned records.
- Add tests for UTC-Z versus equivalent explicit-offset timestamps, a genuinely later evidence instant, equal instants, and timezone-naive input.

This separates provenance spelling from semantic time binding: the digest binds the normalized instant; the record retains the original representation.

### R4 — Schema/baseline domain separation

Add fixed package-owned constants for the v2 schema identifier/version and predicate-baseline identifier/version. Include them in the canonical digest payload and expose them as immutable result metadata. These identifiers are not signatures, trust roots, policy approvals, or authenticity proofs.

Do not add caller-selectable schema versions in this remediation slice.

### R5 — Component inventory negative cases

Add distinct tests for:
- extra component predicate;
- duplicate component predicate;
- duplicate component ID;
- empty component inventory;
- missing component predicate (retain existing test);
- malformed component record types (retain existing constructor validation coverage).

Each test must assert rejection before a result or digest is returned.

## 5. Tests-first implementation sequence

1. Add focused regression tests for R1–R5 without changing the adapter.
2. Run the targeted v2 test module and preserve raw output and exit code as RED evidence. Do not treat expected RED as a product failure.
3. Implement the smallest additive v2-only change that makes the new tests pass.
4. Run targeted v2 tests, the primitive v1 regression suite, and the v2 compile command. Preserve exact raw results and exit codes.
5. Verify v1 source/test blob identities are unchanged.
6. Exact-fetch the committed v2 source, tests, and raw transcript; compare against the tested contents.
7. Re-run the consolidated adversarial review. Keep the adapter synthetic-only and all trust gates U.

Suggested commands from `modules/overwatch-2/research/eligibility-oracle`:
- `python -S -m unittest -v test_eligibility_envelope_v2`
- `python -S -m unittest -v test_eligibility_oracle`
- `python -S -m py_compile eligibility_oracle.py eligibility_envelope_v2.py test_eligibility_oracle.py test_eligibility_envelope_v2.py`

No command has been run as part of this planning turn.

## 6. Explicit non-goals and blockers

- Keep v1 files unchanged.
- Keep `authorization=NOT_EVALUATED`.
- Keep policy authenticity, inventory authenticity, inventory completeness, and subject binding at U.
- F3 remains EXTERNALLY_BLOCKED: no host trust owner, trusted registry/resolver, authoritative inventory producer/attester, or source-owner authority is provisioned.
- Caller-declared CURRENT/REVOKED/UNKNOWN labels do not authenticate evidence.
- No live game, provider, account, network, bridge, device, actuation, real/private asset, training, or product-runtime work.
- No maximum evidence age, legal-rights conclusion, production readiness, or operational permission claim.
- No claim promotion is requested.

## 7. Approval gate

**Required before source/test edits:** explicit user approval of this consolidated tests-first remediation scope and its R2/R3 semantic decisions. Until approval, work is limited to read-only review and documentation. A generic request to continue the workflow is not treated as a waiver of this explicit repository approval gate.

## 8. Stage 1 result and next action

Stage 1 reconciliation is complete as a planning artifact. The next stage is orthogonal review of the proposed status and timestamp semantics against the existing v1 contract and mathematical/canonicalization requirements. No implementation is authorized until the approval gate is satisfied.

```yaml
yaml_persistence_state_footer:
  project: "Lovense Multi-Game Companion"
  repository: "zonedeth5/Lovense-Multi-Game-Companion"
  branch: "community-development"
  baseline_commit: "4c9b84a2efeb2cd16237adb68aee14718f1cefe1"
  run: 4
  global_cycle: 133
  overwatch_module_cycle: 132
  turn: 1
  stage: "1 of 9"
  stage_title: "State extraction and governance initialization"
  stage_status: "PLAN_READY; SOURCE_EDIT_APPROVAL_REQUIRED"
  task: "TASK-OW2-SRC-005-REMEDIATION-001"
  objective: "Consolidate F7/F8/F9 and S9-001..004 into one tests-first v2 remediation plan"
  claim: "NO_NEW_SCIENTIFIC_CLAIM"
  implementation: "NOT_RUN"
  tests: "NOT_RUN"
  repository_source_changes: "NONE"
  documentation_change: "THIS_PLAN_ONLY"
  trust_gates: "U"
  authorization: "NOT_EVALUATED"
  f3: "EXTERNALLY_BLOCKED"
  next_action: "Orthogonal review of R2/R3 semantics; obtain explicit approval before source/test edits"
  live_game_or_device_testing: "NOT_AUTHORIZED"
```
