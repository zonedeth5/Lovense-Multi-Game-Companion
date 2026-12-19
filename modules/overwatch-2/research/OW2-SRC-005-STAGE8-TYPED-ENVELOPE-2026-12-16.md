# OW2-SRC-005 — Stage 8: Typed synthetic envelope and binding validation

**Run:** 2  
**Global cycle:** 114  
**Overwatch module cycle:** 113  
**Turn:** 1  
**Stage:** 8 of 9  
**Status:** COMPLETE for the typed synthetic envelope and isolated regression suite; parent task remains OPEN  
**Evidence class:** DERIVATION + SYNTHETIC  
**Branch:** community-development

## Scope

Implemented the Stage 6 Option B design: keep the strong-Kleene primitive separate and add a typed, immutable, purpose/component/asset-revision-bound envelope. The adapter validates caller-supplied structure and traceability. It does not verify evidence truth, legal rights, evidence freshness, or operational authorization.

## Implementation

Added:

- `research/eligibility-oracle/eligibility_envelope.py`
- `research/eligibility-oracle/test_eligibility_envelope.py`

The adapter defines frozen dataclasses for evidence references, predicate records, component records, versioned envelope policy, evaluation request, and result.

Enforced invariants:

1. Asset ID and immutable revision, explicit purpose ID, evaluation timestamp, schema version, and policy version are required.
2. Purpose must be in the versioned policy's explicit supported-purpose set. No default purpose allowlist was invented.
3. Every policy-required component must be present; duplicate component IDs reject.
4. Every component must carry exactly the policy-required predicate names; missing or duplicate predicates reject.
5. T/F predicates require an evidence reference with evidence ID, source ID, source revision, and ISO-8601 observed-at timestamp.
6. Conflicting records reusing one evidence ID reject. Identical references may be reused across component records.
7. NOT_APPLICABLE maps to T only when a non-empty reason and evidence reference are both present. UNKNOWN applicability must remain U.
8. Request schema/policy versions must match the supplied policy.
9. Result preserves exact asset revision, purpose, complete component ID set, schema/policy versions, evaluation time, and referenced evidence records.
10. Result explicitly returns `authorization="NOT_EVALUATED"`.

No freshness interval or revocation rule was invented. Those require a separately versioned policy and authoritative evidence state.

## Test-first and verification record

- Initial RED: 13 typed-envelope tests failed because the adapter was absent; failures were explicit assertions that the feature was not implemented.
- Additional RED: two malformed-input regression tests failed against the first implementation (scalar string accepted as a policy identifier collection; non-string predicate state raised raw TypeError).
- GREEN: `python -m unittest -v` — 27 tests passed, including 15 typed-envelope tests, 12 prior primitive tests, and exhaustive 2,187 seven-predicate T/F/U combinations.
- Compile: `python -m py_compile eligibility_oracle.py eligibility_envelope.py test_eligibility_oracle.py test_eligibility_envelope.py` — exit 0.
- Environment: isolated temporary Python workspace using Python 3.13. Tests used synthetic fixtures only.
- Full repository suite and GitHub Actions CI: NOT_RUN; no repository-wide test runner is declared in the root README.

## Limits and residual risks

- Typed validation proves only structural consistency and traceability of caller-supplied records, not truth, authority, rights, or legal sufficiency.
- The policy object is caller-supplied; its authority and governance are not established by this adapter.
- Evidence freshness/revocation remains undefined pending an authoritative versioned policy.
- The adapter is research-only and is not integrated into the game companion, runtime event path, asset ingestion, training, or device control.
- No real/private assets, annotation review, external data acquisition, training, Colab/GPU, Windows runtime, live game/provider/account/network, Lovense bridge, device, or actuation were used.
- No performance or resource benchmark was run.

## Claim and adaptation accounting

NO_NEW_CLAIM. This stage implements the previously derived OW2-KNOW-025 / ADAPT-OW2-030 design; it does not establish a new scientific or external claim. OW2-KNOW-025 remains UNPROMOTED. ADAPT-OW2-030 remains unpromoted pending full adversarial review and acceptance.

## Architecture-overhead review

The adapter adds one pure in-process validation boundary and immutable typed records. It adds no service, network hop, persistence layer, cache, data copy outside normal object construction, or runtime game/device path. Static review suggests added validation and metadata maintenance cost; runtime, memory, latency, storage, and developer-time overhead are NOT_MEASURED.

## Stage disposition

- Stage 8: COMPLETE for implementation and local synthetic verification.
- Parent TASK-OW2-SRC-005: OPEN.
- Next: Stage 9 of 9 — adversarial review, integration-boundary audit, final acceptance matrix, and persistence closure. Do not promote the claim or connect this adapter to real asset or operational decisions.
