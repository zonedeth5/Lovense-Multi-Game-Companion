# OW2-SRC-005 Remediation — Stage 7 F7 Claim Certification

- **Run:** 5
- **Global cycle:** 151
- **Overwatch module cycle:** 150
- **Turn:** 1
- **Stage:** 7 of 9 — Claim Certification
- **Task:** `TASK-OW2-SRC-005-REMEDIATION-001`
- **Claim:** `OW2-KNOW-028`
- **Disposition:** **CERTIFIED AS A BOUNDED DESIGN DERIVATION; NOT_IMPLEMENTED; NOT_TESTED; NOT_PROMOTED.**
- **Scope:** Offline synthetic Python v2 eligibility adapter only; F7 only. F8/F9 excluded.

## 1. Certification decision

The bounded design claim is supported:

> For deterministic canonical sorting, every caller-controlled field included in a sort key must be validated or normalized at a defined boundary so all accepted values obey one fixed comparator contract.

The claim is a design invariant derived from the requirement that a canonical sort key have a stable ordering relation. It is not a claim that the current adapter already satisfies the invariant. The inspected adapter contains counterexamples, so implementation conformance remains OPEN.

The certification applies to caller-controlled sort-key values and the object-read boundary in this specific synthetic Python adapter. It does not establish a general Python security boundary, protect against arbitrary same-process code, or prove production or live-game behavior.

## 2. Provenance and lineage

| Artifact | Exact revision | Role |
|---|---|---|
| Stage 5 adversarial review | `872615046de0a5ff39c10010bdb583cf86323e84` | Identifies direct status-subclass path and nested dataclass subclass / attribute-read counterexample |
| Adapter source | `c71dc36ed431f707ed11b880d68f2739fe856cc7` | Exact implementation inspected |
| Adapter tests | `57ebf72a5976c37596e9888ceb4dcac2519be377` | Exact tests inspected |
| Stage 6 dialectic report | `06aa0c8ccf59322fea2c90151f0ac6dce5ff6330` | Compares exact type, canonicalization, and sort-only projection |
| Knowledge ledger | `4775c91bee9a68dd17e1537d32369057032ec1de` | Source claim and Stage 6 scope-correction addendum |
| Adaptation ledger | `d351a70be1ed949b1872c2151c2a38bc0b351b65` | Proposed ADAPT-OW2-033 and nested-record boundary correction |

Lineage: Stage 5 counterexamples → `OW2-KNOW-028` → Stage 6 synthesis and scope-correction addendum → `ADAPT-OW2-033` → this Stage 7 certification. No source or adaptation record is overwritten.

## 3. Exact claim scope and derivation

The relevant evidence sort key is:

`(evidence_id, source_id, source_revision, canonical_timestamp, status)`.

The first three text fields use the shared exact-built-in-string validator. The timestamp is parsed and converted to a canonical UTC string. `status` is checked using `isinstance(status, str)` plus membership in the allowed set, and is then included directly as the final sort-key element. Consequently, a `str` subclass with comparison behavior can enter the sort key unless the accepted comparator domain is narrowed or explicitly canonicalized.

The Stage 5 addendum identifies a second, related object-boundary issue: nested `EvidenceReference`, `PredicateInput`, and `ComponentInput` objects are admitted using `isinstance`. A subclass may override attribute access so a validation read returns an ordinary built-in scalar while a later sort-key read returns a different comparator-bearing value. The isolated analogue in Stage 5 is SIMULATION, not execution against the repository adapter.

The Stage 6 correction properly expands the design choice:
- Exact concrete-type checks for nested records plus exact built-in-string checks for comparator fields are the smallest coherent boundary against subclass polymorphism.
- A private immutable internal snapshot offers stronger protection against repeated reads and later caller mutation, at the cost of copying/construction and a larger implementation surface.
- Sort-key-only projection is insufficient as the default because invalid values remain stored in typed records and comparison policy is duplicated.

The claim is therefore certified as a **bounded design invariant**, while the preferred implementation choice remains conditional on the threat model and compatibility contract. Exact-type validation does not prevent low-level mutation of exact instances or concurrent same-process mutation. If those actors are in scope, use a validated immutable snapshot or a separately specified concurrency-safe design.

## 4. Evidence classification

- **DERIVATION:** A canonical sort requires a stable, deterministic ordering relation over every accepted key component. A field that can supply inconsistent or user-defined comparison behavior violates that premise.
- **STATIC_REVIEW:** Exact source and test blobs inspected; the status validation and nested-record `isinstance` checks are present at the recorded lines.
- **SIMULATION:** Stage 5 isolated analogue demonstrates the possible stateful attribute-read sequence. It is not repository execution or empirical exploit evidence.
- **EMPIRICAL:** NONE for this claim.
- **EXTERNAL:** NONE required for this bounded language/design derivation; no external source is asserted.

Stage 4 CI runs remain limited to their recorded prior test scope and do not test the Stage 5 status/nested-subclass counterexamples. No tests, compile, CI, benchmark, or runtime were executed in Stage 7.

## 5. Assumptions, uncertainty, and counterevidence

**Assumptions**
1. The adapter's intended API does not promise to accept or preserve subclasses of its frozen input dataclasses.
2. Canonical output ordering is intended to be independent of caller collection order for semantically equivalent accepted inputs.
3. The current task is limited to the synthetic v2 adapter; v1 compatibility must remain unchanged.

**Uncertainty**
- The module has no documented subclass-compatibility contract in the inspected governance/instruction scope; absence of documentation is not proof that no downstream caller depends on it.
- Exact-type checks do not address deliberate low-level mutation or concurrency races involving exact instances.
- Cross-language collation, Unicode normalization, and timestamp semantic equivalence beyond existing tests are outside this claim.

**Counterevidence / alternatives**
- Explicit canonicalization could preserve subclass callers if a conversion primitive, conversion timing, validation order, and stored-value semantics are specified and tested.
- An immutable snapshot could reduce repeated caller-object reads and mutation exposure, but it is a larger adaptation and requires a threat-model decision.
- If the output contract is caller-order-preserving rather than canonical-order-independent, the claimed ordering requirement would need to be narrowed.

## 6. Falsifiers and acceptance gate

The design claim or its proposed application must be revisited if:
1. A documented supported caller contract requires subclass preservation.
2. A subclass or dynamically overridden field read reaches a canonical sort key after validation.
3. Equivalent accepted evidence sets produce different canonical results under permutation.
4. Evaluator revalidation admits a mutated invalid status or nested record.
5. The product contract does not require canonical ordering.

Implementation acceptance remains separate and requires, at minimum:
- Built-in allowed status accepted unchanged; invalid built-in status rejected.
- Comparison-overriding status subclass rejected before sorting.
- Nested record subclasses rejected or made inert by a validated immutable snapshot.
- Revalidation/mutation cases covered.
- Evidence permutation invariance.
- Existing component-ID regression remains green.
- Exact-revision focused RED then GREEN; v2 suite, v1 compatibility suite, and compilation pass.
- No F8/F9 changes; no trust, rights, authorization, production, bridge, device, or live-use claims.

## 7. Promotion and adaptation disposition

- `OW2-KNOW-028`: CERTIFIED_AS_BOUNDED_DESIGN_DERIVATION; NOT_IMPLEMENTED; NOT_TESTED; UNPROMOTED.
- `ADAPT-OW2-033`: PROPOSED; not implemented or tested. Its scope must include both status scalar validation and nested-record object-boundary handling.
- Promoted claims ledger: unchanged. No promotion requested or justified.
- No new scientific claim created; this turn certifies the existing claim and appends a certification addendum.

## 8. Architecture-overhead audit

Static review finds no evidence justifying a new service, dependency, sorting layer, or pipeline stage. The minimal candidate boundary is within the existing dataclass/evaluator path. A snapshot design would add a copy/construction step and should be considered only if the threat model requires it.

Runtime, latency, CPU, memory, I/O, allocation, and benchmark overhead are **NOT_MEASURED**. No optimization or performance improvement is claimed.

## 9. Governance, safety, and turn-opening deviation

- Constitution v1.3, foundations v1.1, module governance v1.0, module instructions, Atomic Read Map, Shared Agent Knowledge, current task queue, handoff, checklist, blocker/pointer registers, and relevant claim/adaptation/promotion records were fetched.
- **Read-order deviation:** the constitution was fetched first, but the Atomic Read Map's mandatory sign-in-before-substantive-reads requirement was not followed at the beginning of this resumed turn. A late sign-in was appended before any repository artifact mutation for the Stage 7 work; the deviation is preserved in the sign-in entry. No implementation or test action occurred before sign-in.
- Pointer preflight: `OW2-PTR-TASK-OW2-SRC-005-REMEDIATION-001`; prior Stage 6 receipt permits offline/documentary claim certification with limits. No blocker status changed.
- BLK-001 and BLK-003 remain resolved; BLK-002 user-decision/performance-evidence component remains open; BLK-004 evidence pending; BLK-005 matching-oracle execution remains NOT_RUN_OR_NOT_RECORDED; BLK-006 remains the external gate for real/private assets, truth, rights, production, and live use.
- Rights UNKNOWN / DEFERRED; trust gates UNKNOWN; authorization NOT_EVALUATED.
- No real/private assets, training, live game, provider, account, network, bridge, device, or actuation accessed.

## 10. Stage result and next action

**Stage 7:** COMPLETE_WITH_LIMITS — bounded claim certification only.  
**F7:** OPEN / ACCEPTANCE_NOT_PASSED.  
**Parent remediation:** OPEN.  
**Source/test changes:** NONE.  
**Tests/compile/CI/benchmark:** NOT_RUN in this stage.  
**Promotion:** NONE.

**Next bounded action:** Stage 8 architecture adaptation for F7 only — implement the smallest tests-first boundary correction justified by the certified claim, covering both nested-record subclass admission and the status comparator field; do not touch F8/F9. If the task's implementation plan or execution authorization is not sufficient for the required scope, record the exact blocker and stop implementation rather than assuming permission.
