# OW2-SRC-005 — Stage 3: Multi-valued asset/purpose eligibility decomposition

**Run:** 2  
**Global cycle:** 110  
**Overwatch module cycle:** 109  
**Turn:** 1  
**Task:** TASK-OW2-SRC-005 / OW2-SRC-005  
**Stage:** 3 of 9 — Mathematical decomposition  
**Status:** DESIGN COMPLETE; NOT IMPLEMENTED; NOT PROMOTED  
**Evidence classes:** DEFINITION + DERIVATION  
**Evidence status:** SYNTHETICALLY REASONED; NO EXECUTABLE TEST RUN

## 1. Objective and boundary

Formalize the asset/purpose eligibility gate from Stage 2. Preserve three distinct epistemic outcomes: TRUE (affirmatively supported), FALSE (affirmatively contradicted), and UNKNOWN (insufficient or conflicting evidence). This stage does not inspect, download, process, train on, redistribute, or authorize any asset. It makes no legal conclusion.

## 2. Domain model

Let an asset record (a) identify an immutable resource revision and its separately governed components. Let (p) be a specific intended purpose, not a broad label such as "research". Purposes must be explicit, for example: metadata-only cataloguing, local viewing, annotation reuse, model inference, training, redistribution, commercial use, or production/live use.

The asset is decomposed into components (C(a)), where applicable:
- annotation/labels;
- model weights;
- software/code;
- underlying gameplay imagery/video/audio;
- database contents/compilation;
- trademarks/branding;
- personal data and player identifiers.

A license statement for one component does not automatically establish rights for another component.

## 3. Three-valued logic

Use the strong Kleene three-valued conjunction for evidence predicates. Let each atomic predicate take a value in ({T,F,U}).

For conjunction (x \land_3 y):

| (x) | (y) | (x \land_3 y) |
|---|---|---|
| T | T | T |
| T | F | F |
| T | U | U |
| F | T | F |
| F | F | F |
| F | U | F |
| U | T | U |
| U | F | F |
| U | U | U |

For a finite set of predicates (P):
- result is **T** iff every predicate is T;
- result is **F** iff at least one predicate is F;
- otherwise result is **U**.

This avoids the unsafe collapse (U \mapsto T) and also avoids incorrectly treating missing evidence as affirmative proof of prohibition. Operationally, only T may satisfy an eligibility gate; F and U both deny the requested operation, but must remain distinguishable for diagnosis and remediation.

## 4. Predicate decomposition

For each required component (c \in C(a)) and requested purpose (p), define:

1. (I(a)): exact asset identity, owner/uploader, immutable revision, and provenance are known.
2. (L(c,p)): an applicable license/permission is evidenced for component (c) and purpose (p), including required attribution and conditions.
3. (A(c)): the grantor's authority over component (c) is established; an uploader's assertion alone may be insufficient.
4. (P(a,p)): platform access and acquisition method are permitted for purpose (p).
5. (D(a,p)): privacy, publicity, personal-data, and subject-related constraints are satisfied for (p).
6. (R(a,p)): retention, deletion, backup, and onward-copy obligations are known and can be met for (p).
7. (S(a,p)): the requested purpose is within the documented scope and no additional restriction is contradicted.

Then:

[
E(a,p)=I(a)\land_3
igwedge_{c\in C(a)}(L(c,p)\land_3 A(c))
\land_3 P(a,p)\land_3 D(a,p)\land_3 R(a,p)\land_3 S(a,p)
]

The component set and applicability mapping must be explicit. An inapplicable component is not silently omitted: record `NOT_APPLICABLE`, the reason, and the evidence supporting that scope decision. Only then may the implementation map that component predicate to T for this purpose. If applicability itself is uncertain, its value is U.

## 5. Three-tier decomposition

### Tier 1 — Asset and component identity
- T1.1 Exact resource identity, revision, owner/uploader, and provenance.
- T1.2 Component inventory (annotation, weights, code, media, database, marks, personal data).
- T1.3 Per-component grantor/authority chain.

### Tier 2 — Purpose-specific constraints
- T2.1 Component license scope and conditions for the exact purpose.
- T2.2 Platform access method and current terms.
- T2.3 Privacy/publicity/subject constraints.
- T2.4 Retention, deletion, and copy lifecycle.
- T2.5 Purpose definition, restrictions, and intended distribution.

### Tier 3 — Decision and audit
- T3.1 Compute three-valued conjunction without coercing U.
- T3.2 Produce a decision record with predicate values, source references, versions, and reasons.
- T3.3 Permit the requested operation only when E(a,p)=T.
- T3.4 Re-evaluate when asset revision, purpose, license, platform terms, privacy basis, retention policy, or evidence changes.
- T3.5 Preserve prior decisions append-only; a new purpose requires a new evaluation.

## 6. Derived invariants

**I1 — No unknown-to-true promotion.** Replacing any T predicate with U cannot yield T.

**I2 — Monotone denial.** Adding a known F predicate changes the aggregate to F regardless of other U/T values.

**I3 — Purpose non-transfer.** (E(a,p_1)=T) says nothing by itself about (E(a,p_2)); evaluate each purpose independently.

**I4 — Component non-transfer.** (L(c_1,p)=T) does not imply (L(c_2,p)=T).

**I5 — Evidence revocation.** If a previously T predicate loses validity or is superseded, recompute; do not preserve the former T result as current eligibility.

**I6 — Decision traceability.** Every aggregate result must be reproducible from its atomic predicate values and exact source references.

**I7 — Fail-closed operation, informative state.** U blocks the operation but remains U in the record; do not relabel it F merely because the runtime denies access.

## 7. Counterexamples and falsifiers

- A dataset card displays CC BY for annotations but underlying game video is third-party material: annotation license cannot prove media eligibility.
- A repository contains MIT-licensed code and an unlicensed dataset: code license cannot prove dataset rights.
- A platform permits viewing but prohibits unauthorized automated collection: public visibility cannot make the acquisition predicate T.
- A license covers noncommercial research but requested purpose is commercial production: purpose mismatch makes the relevant license predicate F.
- A source has a license but no evidence that the uploader controls the underlying media: authority remains U.
- A privacy policy exists but source-specific deletion/retention is absent: retention remains U.

The derivation is falsified or requires revision if a cited license or authoritative rule expressly grants broader component/purpose scope than the atomic predicates encode, or if the implementation's chosen multi-valued logic does not satisfy the stated truth table and invariants.

## 8. Verification plan (not executed)

A later pure-function test should enumerate all (3^n) combinations for a small predicate count and assert:
- aggregate T iff all inputs T;
- aggregate F iff any input F;
- otherwise aggregate U;
- changing any T input to U never preserves aggregate T;
- changing any input to F always yields aggregate F;
- changing purpose or component set requires independent evaluation;
- missing/invalid predicate values are rejected or mapped to U, never T;
- NOT_APPLICABLE requires an explicit reason and applicability evidence.

For seven atomic predicates, exhaustive truth-table coverage is (3^7=2187) combinations. This is a finite, deterministic test space. No test was executed in this stage.

## 9. Decision

The recommended representation is a purpose-scoped, component-aware, three-valued eligibility record. It is a mathematical/design result only. It does not authorize asset access, copying, annotation reuse, model use, training, redistribution, commercial use, or live deployment.

- **Stage 3:** COMPLETE for formal decomposition.
- **Task OW2-SRC-005:** OPEN; full source-by-source acceptance and later user decisions remain outstanding.
- **Claim:** OW2-KNOW-025; DERIVATION; UNPROMOTED.
- **Adaptation:** ADAPT-OW2-030; PROPOSED; NOT_IMPLEMENTED; NOT_TESTED; NOT_PROMOTED.
- **Next:** Stage 4 of 9 — construct an executable synthetic truth-table oracle and test the invariants without accessing real assets.
