# CANONICAL-FEATURE-IO-001 — Stage 8 Architecture Adaptation

Date: 2026-12-15  
Run: 2 / Global Cycle 107 / Overwatch Module Cycle 106 / Turn 1  
Worker: Checklist Worker 03 / MOD-OW2  
Status: DESIGN_PROPOSAL_ONLY; ADAPT-OW2-028_REFINED; NO_IMPLEMENTATION_OR_TESTS

## 1. Scope and preflight

One bounded objective: choose the smallest enforceable architecture adaptation for one representative canonical record and its algorithm adapter, using the narrowed Stage 7 claim. This is a design proposal, not implementation authorization.

Task pointer: `OW2-PTR-CANONICAL-FEATURE-IO-001`.  
Preflight: constitution v1.3, atomic read map, module governance v1.0, agent instructions, operating standard v0.1, current handoff/checklist/queue, and blocker register reviewed. BLK-003 remains RESOLVED; BLK-006 remains an external-evidence gate for real/private data, annotation truth, training, transfer, and production claims. BLK-001/002 remain separate user decisions; BLK-004/005 do not constrain this design-only action. Decision: PROCEED_WITH_LIMITS.

## 2. Representative boundary

Use one generic canonical feature record (illustrative synthetic/offline record only):

- immutable record identity and canonical input digest;
- feature/schema version;
- source identity, observation/evidence reference, source version and timestamp uncertainty;
- input values plus per-field known/missing/unknown/conflict status;
- target/label kept in a separate channel with exact status and provenance;
- dependency-coverage state and split assignment/provenance where the requested purpose requires them;
- quality warnings and normalization lineage.

The record may be retained as an audit representation even when incomplete. Audit retention is not admission to inference, training, or evaluation. No actual Overwatch payload, label, game-derived data, or live feature is implied.

## 3. Competing enforcement approaches

| Approach | Benefit | Cost / failure mode | Disposition |
|---|---|---|---|
| A. Distinct immutable record variants and adapter signatures | Strong compile-time separation where the language supports sealed/private constructors | Can duplicate records or force a rigid linear state machine; train/eval are not successive states | Retain as an implementation option, not a requirement |
| B. Boundary-local validated capability/view | One canonical record remains authoritative; a purpose-bound admission proof is checked by the consuming adapter; no extra runtime service is required | Requires a non-forgeable construction path and a fresh revocation/evidence view at use time | PREFERRED design candidate, subject to language/storage inspection |
| C. Mutable `eligible=true` flag on a generic record | Superficially simple | Forgeable, ambiguous across purposes, difficult to revoke safely, and easy for unrelated consumers to misuse | Reject |

## 4. Smallest proposed adaptation

Keep one immutable canonical audit record. Do not create a mandatory five-state linear lifecycle, duplicate full record objects, or insert middleware.

At the consumer boundary, use a pure/boundary-local admission operation conceptually equivalent to:

`admit(record_ref, purpose, current_evidence_view) -> AdmissionProof | Rejection`

Where `purpose` is one of the distinct purposes `FEATURE_INFERENCE`, `TRAINING`, or `EVALUATION`. The proof is bound to the canonical record digest, purpose, schema/policy version, evidence/decision references, and the eligibility revision observed during validation. It is a lightweight capability/view, not a copied record.

The adapter entry point accepts the canonical record reference plus a proof for its exact purpose. It rejects:
- a proof for another record digest or purpose;
- missing, unknown, ambiguous, conflicting, or unsupported required fields;
- unknown/incomplete dependency coverage where the purpose requires closure;
- invalid target state/value/source for training or evaluation;
- missing/undeclared/conflicting split assignment where split semantics apply;
- stale eligibility revision or any recorded revocation;
- absent or inconsistent evidence/policy/version lineage.

The inference projection is built only from an explicit feature allowlist. Target values and target-only metadata are not projection inputs. Training and evaluation use separate admission predicates and target/split rules; neither is inferred from the other.

### Revocation

Eligibility is revocable. A grant and every downgrade/revocation append a transition event containing record digest, purpose, prior/new decision, evidence reference, policy/schema version, reason code, and transition revision. At each adapter invocation, compare the proof's revision with the current authoritative revocation/evidence view. A mismatch rejects the proof and requires fresh admission. The authoritative view's ownership and storage are implementation decisions; a stale caller-supplied snapshot must not be treated as current.

Transition history is append-only; current eligibility is not monotonic.

### Audit path

Audit/display accepts the immutable audit record and is read-only with respect to targets, split assignments, admission decisions, and model-facing projections. Unsupported or unsafe payloads may remain quarantined rather than being treated as ordinary audit records.

## 5. Why this is the smallest defensible choice

- One canonical record remains the source of truth; no five-object state pipeline.
- The proof is a lightweight reference/capability, not a duplicated payload.
- Enforcement occurs at existing algorithm-adapter entry points; no runtime middleware hop or new service is proposed.
- Purpose-specific predicates make training/evaluation distinctions explicit.
- Revision binding makes revocation checkable instead of relying on a stale boolean.
- If the eventual implementation language can enforce sealed variants more simply than capability proofs, Approach A remains acceptable provided it meets the same boundary and revocation tests.

No implementation-language or storage choice is asserted: the actual production schema/adapter does not yet exist in this task.

## 6. Required acceptance tests before any future implementation can be accepted

1. Audit-only/incomplete record cannot reach feature/inference, training, or evaluation adapter.
2. A valid feature/inference proof cannot be reused for training or evaluation.
3. Proof bound to a different record digest is rejected.
4. Unknown/incomplete dependency coverage is not certified complete.
5. Unknown/ambiguous/missing/rejected target states cannot become training/evaluation truth.
6. Undeclared or conflicting split provenance is rejected for split-dependent purposes.
7. Target-only mutation leaves inference projection byte-identical.
8. Audit display does not mutate target, split, proof, or projection state.
9. A grant without evidence, policy/version, and reason is rejected.
10. A revocation increments the relevant revision; previously issued proofs fail at the next adapter invocation.
11. A new valid grant after revocation requires fresh evidence and proof.
12. Serialization preserves unknown/conflict states and stable digest inputs under a pinned canonical profile.
13. The chosen mechanism does not create a duplicate runtime record or extra middleware hop without measured justification.

These are acceptance criteria, not tests executed in this turn.

## 7. Claim and adaptation accounting

- Existing claim assessed: OW2-KNOW-023, already certified for bounded design use after narrowing.
- New claim this turn: NO_NEW_CLAIM.
- Adaptation: ADAPT-OW2-028 refined as a design candidate; PROPOSED, NOT_IMPLEMENTED, NOT_TESTED, NOT_PROMOTED.
- Promotion: unchanged; promoted-claims ledger not modified.
- Evidence class: DERIVATION + DESIGN_SYNTHESIS; repository static review only.

## 8. Architecture overhead audit

Static design inference: Approach B adds a purpose-bound proof and a revision comparison at the existing adapter boundary. It avoids a full record copy, mandatory middleware, and separate runtime service. Schema/API complexity and the cost/ownership of obtaining the current revocation view remain unresolved. Runtime, memory, latency, storage, and maintenance overhead are NOT_MEASURED. If obtaining current revocation state requires a network call or duplicated cache, reassess against Approach A before implementation.

## 9. Safety and execution boundary

No code or production schema changed. Tests, CI, benchmarks, real/private data, annotation adjudication, training, Colab/GPU, Windows, live game/provider/account/network, bridge, device, and actuation were NOT_USED / NOT_RUN. Rights remain UNKNOWN / DEFERRED. No live Overwatch feature is enabled or authorized by this design.

## 10. Next stage

Stage 9 of 9 — persistence and recursive audit. Verify every changed artifact by exact fetchback, reconcile handoff/queue/checklist, run the recursive structural checklist audit as the second-to-last repository action, then update and fetch back the complete root YAML footer as the final repository action.
