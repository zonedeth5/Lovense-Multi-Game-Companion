# OW2-SRC-005 Remediation — Stage 9 Adversarial Review of v2

**Date:** 2026-12-16  
**Run:** 3  
**Global cycle:** 130  
**Overwatch module cycle:** 129  
**Turn:** 1  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001  
**Stage:** 9 of 9 — adversarial review and persistence audit  
**Branch:** `community-development`  
**Baseline commit:** `73e454bb86acd08c8af44827d881e585e970b12e`  
**Status:** REVIEW COMPLETE; ACCEPTANCE NOT PASSED; ADDITIVE REMEDIATION REQUIRED  
**Evidence class:** STATIC_REVIEW + DERIVATION; no new execution evidence

## 1. Scope and inspected artifacts

Reviewed the exact current branch versions of:

- `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope_v2.py` — blob `e429d71712771530e859d94ac63480632eeadcea`.
- `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope_v2.py` — blob `0a91408455b81850e70069688ed517ac4dcef931`.
- `modules/overwatch-2/research/eligibility-oracle/eligibility_oracle.py` — blob `10ec495200a62c0a2fb7357b008810ecfceb5ed3`.
- `docs/superpowers/plans/2026-12-16-ow2-eligibility-envelope-v2.md` — blob `ea474fda37f8ea4ab392922ecf1d4ac2005e20b6`.
- `modules/overwatch-2/research/OW2-SRC-005-REMEDIATION-STAGE8-ACCEPTANCE-AUDIT-2026-12-16.md` — blob `cff76d044aaf1d5ed64456b8cee94022ed935a2a`.
- `.github/workflows/ow2-eligibility-envelope-v2.yml` — blob `2bc9c8021dfe16bb5f706dd268625eb926b0de93`.

The Stage 8 report records CI run `49741151936`: 40 v1 tests + 11 v2 tests passed and the six-module compile step passed. This turn did not rerun those tests or CI. Findings below are from static inspection of the exact fetched blobs. No live game, provider, account, network, bridge, device, real/private asset, or product-runtime path was accessed.

## 2. Adversarial findings

### F7 — Returned atomic-record ordering is input-order dependent (MEDIUM)

The digest canonicalizes global predicates, components, component predicates, and evidence references by sorting them. However, `evaluate_envelope_v2` constructs `predicate_evaluations` by iterating the request's original tuple order and returns that tuple without canonical sorting.

**Counterexample:** Two requests containing identical semantic records but with the global predicates and components permuted produce the same `evaluation_digest`, while their returned `predicate_evaluations` tuples have different orders.

**Impact:** The digest is permutation invariant, but the complete returned API representation is not. Consumers that serialize, compare, cache, or render the returned atomic records may observe different outputs for semantically equivalent requests. The current tests assert digest invariance but do not assert canonical output ordering.

**Required remediation:** Sort emitted evaluations by a documented stable key such as `(scope, scope_id, predicate_name)` before constructing the result. Add tests asserting both tuple-order invariance and exact stable ordering across global/component/predicate permutations. Preserve v1 unchanged.

### F8 — Evidence-reference status has no defined effect on predicate evaluation (MEDIUM; contract ambiguity)

`EvidenceReference.status` accepts `CURRENT`, `REVOKED`, or `UNKNOWN`. But `_effective_state` depends only on predicate applicability and caller-supplied predicate state. An APPLICABLE predicate with state `T` and a sole `REVOKED` evidence reference remains effective `T` and can contribute to `content_eligibility == T`.

**Impact and boundary:** This does not produce trusted eligibility or authorization: the four trust gates remain fixed at U, `trusted_eligibility` remains U, and `authorization` remains `NOT_EVALUATED`. It does mean the content aggregate can read as T while its only attached reference is explicitly labelled REVOKED. The current contract does not state whether status is merely descriptive metadata or a constraint on the supplied predicate state.

**Required remediation:** Define status semantics explicitly. If REVOKED means unusable for supporting a positive predicate, add a conservative rule and tests so a predicate supported only by revoked references cannot remain T. If status is intentionally non-authoritative metadata, rename/document it accordingly and ensure output terminology cannot be mistaken for evidence validation. Do not infer evidence truth or rights from the status label.

### F9 — Digest binds timestamp spelling, not a normalized instant (LOW)

Timezone-aware timestamps are required, but the canonical payload retains their original strings. Equivalent instants such as a UTC `Z` timestamp and an equivalent explicit-offset timestamp therefore serialize differently and produce different digests.

**Impact:** This is not a hash-collision or trust bypass; SHA-256 binds the serialized representation. It is a canonicalization limitation if the intended digest equivalence class is semantic instant equality rather than exact timestamp spelling.

**Required remediation:** Decide and document whether timestamp strings are byte-significant. If semantic instant equality is intended, normalize timestamps to a single UTC representation before canonical serialization and add equivalent-offset tests. If exact source spelling is intentionally provenance-significant, retain current behavior and test/document that rule.

## 3. Controls that remain sound within the declared synthetic boundary

- Fixed five-global and two-per-component predicate inventories are enforced.
- Duplicate component IDs and duplicate/missing/extra predicate names are rejected.
- NOT_APPLICABLE and UNKNOWN applicability map to effective U.
- Four trust gates are fixed to U; caller-supplied policy/trust injection fields are absent.
- Trusted eligibility is computed with the fixed U trust gates; authorization remains NOT_EVALUATED.
- The digest binds asset ID/revision, purpose, evaluation timestamp, predicate inputs, component identities, evidence-reference fields, effective evaluations, fixed trust gates, and authorization.
- v1 source/test files were reported unchanged against the pre-v2 baseline in the Stage 8 acceptance report.

These are code-structure observations, not proof of evidence truth, source-owner authority, rights, inventory completeness, policy authenticity, or production suitability.

## 4. Disposition

**Stage 9 review is complete; acceptance is not passed.** F7 requires deterministic result ordering. F8 requires an explicit status contract and corresponding tests. F9 requires a documented canonicalization decision; it may be closed by an explicit exact-string-significance decision or by normalization plus tests.

The parent task remains OPEN. F3 remains EXTERNALLY_BLOCKED because no host trust owner, trusted registry/resolver, authoritative inventory producer/attester, or source-owner authority is provisioned. Policy authenticity, inventory authenticity, inventory completeness, and subject binding remain U. Evidence truth and legal rights remain UNKNOWN. No positive trust or operational authorization may be inferred.

No source or test code was changed in this review. No tests, compilation, full repository CI, benchmark, or live validation were executed in this turn. No new scientific claim is proposed; `OW2-KNOW-025` remains UNPROMOTED and `ADAPT-OW2-030` remains NOT_PROMOTED.

## 5. Next bounded action

Prepare a tests-first, additive remediation slice for F7 and F8; resolve F9's timestamp-equivalence contract explicitly. Preserve v1 and all prior review artifacts. Before source edits, reconcile the active task claim and obtain the required approval under the repository's task/stage protocol.