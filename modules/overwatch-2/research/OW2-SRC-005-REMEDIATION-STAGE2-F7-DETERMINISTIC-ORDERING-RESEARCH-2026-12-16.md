# OW2-SRC-005 Remediation — Stage 2 Orthogonal Concept Research: F7 Deterministic Result Ordering

**Date:** 2026-12-16  
**Run:** 5  
**Global cycle:** 145  
**Overwatch module cycle:** 144  
**Turn:** 1  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001  
**Stage:** 2 of 9 — orthogonal concept research  
**Branch:** `community-development`  
**Scope:** F7 only — deterministic ordering of returned atomic predicate evaluations  
**Status:** RESEARCH_COMPLETE_WITH_LIMITS; CURRENT_SOURCE_CONTAINS_F7_SORT_AND_REGRESSION_TEST; ACCEPTANCE_NOT_PASSED  
**Evidence class:** EXTERNAL + STATIC_REVIEW + DERIVATION; no test execution in this stage

## 1. Ownership transfer and bounded scope

The user explicitly authorized transfer of `TASK-OW2-SRC-005-REMEDIATION-001` from Checklist Worker 03 to this manual Integrated Coding Agent. This transfer applies only to the remediation child task. The original Worker03 claim/history is retained; the separate parent `TASK-OW2-SRC-005` source-rights task remains assigned as previously recorded. No `OW2-PAIR-001.e` or `.f` work was transferred, duplicated, or modified.

The bounded action in this stage is F7 concept research and reconciliation only. No source, test, workflow, checklist, blocker, or product-runtime change is authorized or performed by this research stage.

## 2. Current-branch reconciliation — material discrepancy

The prior Stage 9 adversarial report (blob `b31efc6b56235d5d56d503cc0b4d353e3b213de2`) describes F7 as open and reports that returned `predicate_evaluations` preserve request input order. That description is stale relative to the source currently present on `community-development`.

Exact current source and test blobs fetched:

- `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope_v2.py` — blob `3b753461b58d0c23562a89f8cd61d93b7af817d2`.
- `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope_v2.py` — blob `4d11bbacd2b6e996e6fe1209f53310edcfced997`.

The same source and test blob IDs were fetched at commit `428aad82e2438d3b0e6632784afe0b5031e2424e`; the branch comparison from that commit to the current branch reports only footer and sign-in-register changes. Thus the F7 implementation/test already existed at or before that recorded branch point; this turn did not introduce them.

Static source inspection finds:

- `evaluate_envelope_v2` sorts the completed evaluation list by `(scope, scope_id, predicate_name)` before aggregation, digest construction, and result return.
- Evidence-reference tuples are separately canonicalized by `_canonical_evidence_references`.
- The test file contains `test_returned_atomic_evaluations_have_canonical_order`, which reverses global predicates, component order, and component predicate order; it asserts identical returned tuples and ascending key order.
- The test suite also contains separate coverage for evidence-reference ordering.

This is static inspection only. No test, compile, CI, benchmark, or runtime command was executed in Stage 2. F7 is therefore **IMPLEMENTED_IN_CURRENT_SOURCE / TEST_PRESENT / EXECUTION_NOT_RUN / ACCEPTANCE_NOT_PASSED**, not verified complete.

## 3. Orthogonal concept research

### 3.1 Canonical serialization: RFC 8785 (JCS)

Rundgren, Jordan, and Erdtman, *JSON Canonicalization Scheme (JCS)*, RFC 8785, June 2020, Informational RFC. Full specification: https://www.rfc-editor.org/rfc/rfc8785.html

RFC 8785 defines deterministic JSON serialization for repeatable hashing/signing. It requires recursive sorting of JSON object properties, but explicitly preserves JSON array element order. This distinction matters here: canonical object-property serialization does not decide the semantic order of an application-level array of atomic evaluation records. The application must define that array's ordering rule before returning or hashing it.

Project implication: retain an explicit application-level sort of evaluation records; do not assume `json.dumps(sort_keys=True)` canonicalizes list order. The current implementation's explicit sort addresses the exact gap described by F7. RFC 8785 is a design reference, not evidence that the Python implementation is fully JCS-conformant.

### 3.2 Causal ordering is a different problem

Saquib, Krintz, and Wolski, “Ordering Operations for Generic Replicated Data Types using Version Trees,” *Proceedings of the 9th Workshop on Principles and Practice of Consistency for Distributed Data (PaPoC ’22)*, 2022, pp. 39–46, DOI: https://doi.org/10.1145/3517209.3524038. Full text: https://sites.cs.ucsb.edu/~rich/publications/papoc-2022.pdf

The paper uses version trees, Lamport-style version stamps, and happens-before relationships to order concurrent operations so replicated data structures converge while retaining version history. That ordering encodes causal/history semantics. F7 instead concerns a fixed set of already-formed records whose input tuple order is not semantically meaningful. Importing a CRDT/version-tree mechanism would add replica identity, version state, and causal semantics that the current task does not require.

Boundary: if the records later become an event log whose order represents causality, this conclusion no longer applies; that would be a different contract and task.

## 4. Formal contract and derivation

Let (E) be the finite multiset of emitted predicate-evaluation records. Define the key:

[
k(e) = (e.scope, e.scope\_id, e.predicate\_name).
]

If (i) every emitted record has a key, (ii) keys are unique, and (iii) the comparator is fixed and total over the key domain, then sorting (E) by (k) produces one unique sequence independent of the input permutation. The current validation structure supports key uniqueness within the inspected schema:

- global predicate names are required to be unique and exactly match the fixed baseline;
- component IDs are required to be unique;
- each component's predicate names are required to be unique and exactly match its fixed baseline;
- global and component scopes are distinct.

The current Python tuple/string comparison supplies a deterministic order for identical strings/code-point sequences within this implementation. A cross-language API contract would additionally need to specify string comparison semantics (including non-ASCII identifiers and normalization policy) rather than assuming every language uses the same collation. No evidence currently establishes a cross-language consumer requirement.

A falsifier for the current invariant is any accepted request pair with the same semantic record multiset but different returned evaluation sequences, or any accepted input that creates duplicate sort keys. Stage 4 should exercise those conditions on the exact current blobs.

## 5. Design disposition

- **F7 concept:** supported. A stable application-level sort is the minimal mechanism for an unordered record set.
- **Current implementation:** present in exact fetched source blob; no new implementation proposed.
- **Current regression test:** present in exact fetched test blob; execution NOT_RUN.
- **Cross-language comparator:** unresolved unless a concrete cross-language consumer is established. Do not expand scope speculatively.
- **Architecture:** no new service, dependency, provider, queue, registry, bridge, device path, or middleware hop justified.
- **v1:** no changes.
- **F8/F9:** not assessed in this stage; preserve their separate remediation records and acceptance gates.
- **Claims:** NO_NEW_SCIENTIFIC_CLAIM; no promotion.
- **Trust/safety:** all four trust gates remain U; authorization remains NOT_EVALUATED; F3 remains EXTERNALLY_BLOCKED. No real/private assets, live game/provider/account/network, bridge, device, or actuation accessed.

## 6. Next bounded action

Stage 3 — mathematical decomposition of F7 only: formalize the sort-key domain, uniqueness argument, comparator assumptions, permutation-invariance property, and adversarial counterexamples against the exact current source/test blobs. No source edits in Stage 3. Stage 4 will be the separate synthetic verification stage; tests must be run against the exact inspected revision before F7 can be marked verified.
