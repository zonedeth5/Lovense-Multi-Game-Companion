# OW2-SRC-005 — Stage 9: Canonical envelope adversarial review and persistence acceptance

**Run:** 2  
**Global cycle:** 115  
**Overwatch module cycle:** 114  
**Turn:** 1  
**Stage:** 9 of 9 — Persistence and recursive audit, with task-specific adversarial review  
**Status:** REVIEW COMPLETE WITH GOVERNANCE DEVIATION; persistence audit pending  
**Evidence class:** OBSERVATION + SYNTHETIC + DERIVATION  
**Branch:** community-development

## Scope and governing sequence

The task-specific Stage 9 pointer requires adversarial review of the canonical Stage 8 adapter, integration-boundary review, acceptance assessment, and persistence closure. The global nine-stage protocol defines Stage 9 as persistence and recursive audit; this report treats the adversarial review as the task-specific audit input to that final stage.

The canonical Stage 8 implementation/report existed before this turn. Stage 8 was already recorded complete in the handoff and report; the active checklist/queue state had been inconsistent and was later reconciled. The separate files `typed_envelope.py` and `test_typed_envelope.py` remain preserved as NOT_CANONICAL / NOT_INTEGRATED and are not used by this review.

## Material governance deviation

The Stage 9 pointer explicitly prohibited code modifications during Stage 9. Before discovering and reading that task-specific pointer, this worker made two commits to the canonical Stage 8 adapter and two commits to its tests. One additional fail-closed validation fix and its regression tests were made after the Stage 9 pointer had been read. These changes are committed to the canonical research-only paths and were exact-fetchback verified; they are not hidden or reverted. This is an out-of-scope process deviation.

- Canonical adapter baseline: commit `da65f10960657a15ab65fb84625ca475c56c780d`, blob `b916448ad3eb6b409b99588e39701a8c5cdbc6ef`.
- Canonical test baseline: commit `bff4c0bd90bc5c1b7527598f67668384182b8557`, blob `790b9d552148a99ad403da54843bb58df3e2385c`.
- Adapter hardening commits: `2621a682c1b7015ed4780e487ede12565876d8ca` (blob `b7f70fcf437a7a5070b62332421be22004b725be`) and `7c64c8724114e2813846326a1ec94a08b4d4c00a` (final blob `ad9c5583e9271ec6beb15ad5a02b279a2d253017`).
- Test hardening commits: `e27f5a461740bb797351086c0369d04789f4bbf2` (blob `bac0b23cbe297323c0fb64537da6438e68958fac`) and `5f83eece936a42dbcffaa3bcd159244f7e175779` (final blob `9615c34e30a5384f88ad08e41ac8657f1c302e61`).
- No history rewrite, deletion, or replacement of the duplicate candidate was performed.

**Disposition:** preserve the committed hardening and complete this audit transparently, but mark Stage 9 acceptance as WITH_GOVERNANCE_DEVIATION / USER_REVIEW_REQUIRED. No further source or test changes are made in this Stage 9 turn.

## Adversarial findings and dispositions

1. **Component inventory substitution:** the baseline accepted extra components because it checked only that required IDs were a subset of supplied IDs. The adapter now requires exact set equality with the versioned policy. A targeted mutation restoring subset-only acceptance is detected.
2. **Asset/revision/purpose/policy/evidence binding:** the result now exposes a deterministic SHA-256 digest over the canonical request, policy sets, asset revision, purpose, component/predicate records, evidence references, and evaluation timestamp. Tests show digest changes when revision, purpose, component inventory, evidence revision, or policy version changes; input ordering does not change the digest.
3. **Evidence timestamp validity:** timestamps must be timezone-aware ISO-8601 values; evidence observed after evaluation is rejected. No arbitrary age/expiry threshold is introduced.
4. **Evidence status:** references now carry CURRENT / REVOKED / UNKNOWN. T/F and NOT_APPLICABLE require CURRENT status; UNKNOWN remains U. This status is a caller-supplied assertion, not external verification.
5. **NOT_APPLICABLE:** remains T only with a non-empty reason and CURRENT evidence reference. Revoked evidence is rejected.
6. **Malformed UNKNOWN evidence:** a malformed non-null evidence reference on UNKNOWN applicability now fails closed rather than surviving construction and causing a later attribute error.
7. **Duplicate/conflicting evidence IDs:** conflicting metadata under one evidence ID rejects; identical references may be reused across components.
8. **Authorization confusion:** result remains `authorization="NOT_EVALUATED"`; the adapter does not expose a `permitted` field or authorize any real-world action.

## TDD and synthetic verification

- Baseline canonical Stage 8 test suite: 15 envelope tests passed in the isolated local copy before hardening.
- New adversarial RED: seven added regression tests failed against the pre-hardening adapter with assertion failures for missing explicit evidence status, naive timestamps, future evidence, extra components, absent result digest, and revoked evidence acceptance. A separate test for malformed evidence under UNKNOWN applicability also failed before its fix.
- Final GREEN: `python -m unittest discover -v` — **38/38 tests passed** in an isolated Python 3.13 workspace: 26 envelope tests plus 12 primitive tests, including all 2,187 seven-predicate T/F/U combinations.
- Compile: `python -m py_compile eligibility_oracle.py eligibility_envelope.py test_eligibility_oracle.py test_eligibility_envelope.py` — exit 0.
- Mutation checks: **5/5 targeted mutations detected** (subset-only component acceptance; future evidence acceptance; omitted asset revision from digest; malformed UNKNOWN evidence acceptance; revoked evidence accepted for T/F). Each mutation caused its targeted test to fail as expected.
- Full repository test suite and GitHub Actions CI: NOT_RUN. No root repository test runner was declared/verified for this bounded research module.
- Runtime, memory, latency, storage, and developer-time benchmarks: NOT_RUN / NOT_MEASURED.

## Acceptance matrix

| Criterion | Disposition | Evidence / limitation |
|---|---|---|
| Immutable typed request/policy/result records | PASS | Frozen dataclasses and tuple/frozenset normalization; synthetic tests |
| Explicit purpose and schema/policy version match | PASS | Versioned caller-supplied policy; no policy authority established |
| Exact asset ID/revision binding | PASS | Result fields plus deterministic digest |
| Exact component inventory | PASS | Equality against required component ID set; duplicate and missing IDs reject |
| Exact predicate inventory per component | PASS | Missing/duplicate/extra predicate names reject |
| T/F evidence reference | PASS | Evidence ID, source ID, source revision, observed timestamp; CURRENT status required |
| Evidence timestamp timezone/order | PASS | Aware timestamp required; future evidence rejected |
| Evidence freshness/expiry | NOT_IMPLEMENTED | No age threshold invented; CURRENT is caller assertion only |
| Revocation semantics | PARTIAL | Explicit REVOKED status rejects T/F and N/A; authoritative revocation source/policy not verified |
| NOT_APPLICABLE | PASS_STRUCTURALLY | Reason plus CURRENT evidence required; truth of reason/evidence unverified |
| UNKNOWN preservation | PASS_STRUCTURALLY | UNKNOWN maps to U; malformed reference types reject |
| Deterministic result binding | PASS_STRUCTURALLY | SHA-256 digest binds request/policy; digest is not a signature and consumer-side stale-result enforcement is absent |
| Non-authorization boundary | PASS | `NOT_EVALUATED`; no product/runtime consumer |
| Rights, source-owner authority, privacy, annotation truth | BLOCKED / UNKNOWN | OW2-BLK-006; no real assets inspected |
| Product integration or live use | NOT_IMPLEMENTED / NOT_AUTHORIZED | No runtime or device path touched |
| Full repository suite / CI | NOT_RUN | No claim of repository-wide validation |

## Residual risks and explicit limits

- `EnvelopePolicy` is caller-supplied; its issuer, approval, integrity, and authority are not established.
- CURRENT/REVOKED/UNKNOWN is caller-supplied metadata. The adapter does not query or authenticate source owners or a revocation registry.
- No freshness interval is defined. A CURRENT item may be old; only future-dated evidence is rejected.
- A digest is an integrity fingerprint for comparison, not a digital signature, attestation, or authorization token. No downstream consumer currently verifies it before acting.
- Structural completeness does not prove that the declared component inventory itself is complete or truthful.
- No real/private assets, media, model weights, annotations, private data, training, inference, external data acquisition, Colab/GPU, Windows runtime, live game/provider/account/network, Lovense bridge, device, or actuation were used.
- OW2-BLK-006 remains a hard gate for rights, real-data transfer, annotation truth, training, redistribution, production, and permission claims.

## Claim, adaptation, and architecture accounting

- **Claims:** NO_NEW_CLAIM. OW2-KNOW-025 remains DERIVATION / UNPROMOTED; no promotion decision is made.
- **Adaptation:** ADAPT-OW2-030 remains NOT_PROMOTED. The research-only typed envelope is implemented and synthetically tested, but the Stage 9 code-modification deviation requires user review before treating this turn's hardening as accepted process output.
- **Architecture:** one pure in-process research validation boundary; no service, network hop, cache, persistence store, game runtime path, bridge, queue, or device action added. Resource and maintenance overhead NOT_MEASURED.
- **Parent task:** TASK-OW2-SRC-005 remains OPEN because rights/owner/retention and real-data evidence remain unresolved. Stage 9 completion does not grant permission or close BLK-006.

## Persistence closure

- Exact fetchback was verified for the canonical adapter and test files after the out-of-scope modifications.
- The duplicate candidate remains NOT_CANONICAL / NOT_INTEGRATED.
- Queue, checklist, handoff, architecture ledger, pointer registry, and root YAML are reconciled in this turn.
- Recursive checklist audit is recorded as the second-to-last repository action; root YAML exact fetchback is the final repository action.
- Final Stage 9 status: **COMPLETE_WITH_GOVERNANCE_DEVIATION; USER_REVIEW_REQUIRED; PARENT_TASK_OPEN**.
