# OW2-SRC-005 Remediation — Stage 6 F7 Dialectic Synthesis

- Date: 2026-12-16.
- Run 5 / Global Cycle 150 / Overwatch Module Cycle 149 / Turn 1.
- Scope: F7 only; residual `EvidenceReference.status` comparator-domain gap in the synthetic v2 eligibility adapter.
- Disposition: **COMPLETE_WITH_LIMITS — DESIGN SYNTHESIS ONLY; F7 OPEN; NO IMPLEMENTATION IN THIS STAGE**.

## Evidence baseline

Stage 5 inspected source blob `c71dc36ed431f707ed11b880d68f2739fe856cc7`, test blob `57ebf72a5976c37596e9888ceb4dcac2519be377`, and adversarial report blob `fecb222fb5560779c4adee36f2fb47d25cc146ad`. Stage 4 targeted CI runs `49769116338` and `49769116346` remain valid for earlier coverage but do not cover a hostile `EvidenceReference.status` subclass. No Stage 6 test, compile, CI, benchmark, or runtime was executed.

## Competing designs

### A. Exact built-in-string validation at construction

Require `type(status) is str` before checking membership in the allowed status set.

- Establishes one fixed comparator domain, consistent with the existing `_required_text` boundary.
- Smallest change; preserves literal status values; no silent transformation; rejects unsupported subclass behavior before it reaches `_evidence_sort_key`.
- Compatibility cost: callers supplying `str` subclasses would now be rejected. No subclass-support contract was identified in the inspected module governance or Stage 5 source/test review.

### B. Explicit canonicalization to built-in strings

Convert at the boundary, validate the canonical value, and store only that value.

- Could preserve a broader caller input surface while ensuring the stored sort-key field is a built-in string.
- Requires a defined conversion primitive and ordering of conversion versus membership validation. Silent coercion may hide malformed inputs, call unintended subclass behavior, and make stored value differ from supplied value.
- No current compatibility requirement or normalization contract is evidenced. Do not silently choose this route.

### C. Sort-key-only canonical projection

Leave the record unchanged and derive a built-in key value only during sorting.

- Could isolate the comparator at one sort site.
- Leaves invalid subclass values inside typed records, duplicates policy in the sort path, and risks divergence among consumers. Larger and less coherent than constructor validation.
- Not preferred absent a requirement to preserve subclass values.

## Synthesis

**Preferred design: Option A**, conditional on the absence of a documented subclass-compatibility requirement. Add exact built-in-string validation in `EvidenceReference.__post_init__`, matching the existing text boundary. If a concrete supported caller requires subclasses, pause and define an explicit, testable canonicalization contract before implementation.

This is a design recommendation, not implementation authorization or test evidence. The next implementation stage must remain test-first: add a regression for an allowed-status subclass whose `__lt__` is overridden; observe RED on the exact revision; then apply only the one-field guard; verify the focused test, complete v2/v1 compatibility suites, and compilation on exact revisions.

## Acceptance checks for implementation stage

1. Built-in allowed status is accepted and preserved exactly.
2. Built-in disallowed status is rejected.
3. Allowed-value `str` subclass with overridden `__lt__` is rejected before entering the sort key.
4. Ordinary evidence references sort permutation-invariantly.
5. Existing component-ID subclass regression remains green.
6. Revalidation does not re-admit mutated/replaced invalid status.
7. v1 compatibility remains unchanged; v2 suite and compile pass.
8. No F8/F9 semantics, trust gates, authorization, production paths, or device/bridge behavior change.

## Falsifiers and limits

A documented subclass-preservation contract falsifies the assumption behind Option A. Any accepted subclass reaching a canonical key, permutation-dependent output for the same accepted evidence set, or revalidation bypass falsifies conformance. Cross-language collation, Unicode normalization, causal ordering, runtime performance, and production behavior remain outside scope.

## Blocker preflight and safety

Pointer: `OW2-PTR-TASK-OW2-SRC-005-REMEDIATION-001`; stale descriptive text is already recorded in the pointer registry. Preflight decision: **PROCEED_WITH_LIMITS** for offline/documentary synthesis only. BLK-001 RESOLVED; BLK-002 USER_DECISION_PENDING; BLK-003 RESOLVED; BLK-004 EVIDENCE_PENDING; BLK-005 NOT_RUN_OR_NOT_RECORDED for separate matching-oracle work; BLK-006 EXTERNAL_EVIDENCE_GATE constrains real-data, rights, annotation-truth, production, and live-use claims. No blocker status changed.

Rights UNKNOWN / DEFERRED; trust gates UNKNOWN; authorization NOT_EVALUATED. No real/private assets, training, live game, provider, account, network, bridge, device, or actuation accessed.

## Claims and architecture

- OW2-KNOW-028 appended as DERIVATION + STATIC_REVIEW; unpromoted.
- ADAPT-OW2-033 appended; proposed, not implemented or tested.
- NO_NEW_PROCESS_ADAPTATION; no process improvement claimed.
- No new layer, service, dependency, or sorting mechanism justified. Runtime, latency, memory, CPU, I/O, and benchmark overhead NOT_MEASURED.
- No checklist acceptance checkbox changed.

## Next action

**Stage 7 — Claim Certification:** certify OW2-KNOW-028 provenance, scope, derivation, evidence state, uncertainty, limitations, counterevidence, falsifiers, and non-promotion. Keep F8/F9 excluded.
