# OW2-SRC-005 — Stage 7: Claim certification

**Run:** 2  
**Global cycle:** 114  
**Overwatch module cycle:** 113  
**Turn:** 1  
**Stage:** 7 of 9 — Claim certification  
**Status:** COMPLETE for the bounded synthetic-logic claim; UNPROMOTED  
**Claim:** OW2-KNOW-025  
**Adaptation:** ADAPT-OW2-030 — partially implemented; typed envelope remains Stage 8  
**Evidence classes:** EXTERNAL + DERIVATION + SIMULATION  
**Branch:** community-development

## 1. Sequence reconciliation

The controlling nine-stage sequence in `docs/governance/ATOMIC_READ_MAP.md` defines Stage 7 as claim certification and Stage 8 as architecture adaptation. The prior Stage 7 primitive-hardening artifact is preserved as an implementation supplement produced before this certification turn; it does not replace the required Stage 7 claim-certification record. No historical artifact or status is rewritten.

## 2. Claim under certification

**OW2-KNOW-025:** Asset/purpose eligibility is represented as a component-aware conjunction over TRUE/FALSE/UNKNOWN predicates. Only aggregate TRUE satisfies the synthetic eligibility gate; FALSE and UNKNOWN remain distinct in the audit result.

**Bounded scope:** The claim concerns the semantics of the declared predicate model and its deterministic software implementation. It does not assert that any real license, grantor authority, platform permission, privacy basis, retention condition, or intended use is true or legally sufficient.

## 3. Provenance and evidence chain

1. **External source intake:** Stage 2 rights/provenance review, `OW2-SRC-005-STAGE2-RIGHTS-PROVENANCE-RESEARCH-2026-12-16.md`, blob `42272758e1f758da3d148f4cb890070b5691f9d2`. Public source terms and asset cards were reviewed within their stated scope; no asset binaries were acquired or inspected.
2. **Derivation:** Stage 3 decomposition, `OW2-SRC-005-STAGE3-MULTIVALUED-ELIGIBILITY-DECOMPOSITION-2026-12-16.md`, blob `010715b92aa4bfb5dc3dee1e0d73295b717988b5`. It defines strong-Kleene conjunction and seven atomic evidence dimensions.
3. **Synthetic verification:** Stage 4 report, `OW2-SRC-005-STAGE4-TECHNICAL-VERIFICATION-2026-12-16.md`, blob `edb154d6cd2732d54d1512512e3b914972a1dea1`. The prior recorded result is 7/7 tests and all 2,187 combinations; this turn independently re-executed the current Stage 7 primitive/test artifacts below.
4. **Adversarial review:** Stage 5 report, blob `7930871fff63fe6524e6656e89e34cd3c532e9fe`, identified missing purpose/component/revision binding, over-broad `permitted` wording, unsupported NOT_APPLICABLE handling, and scalar-input ambiguity.
5. **Design synthesis:** Stage 6 report, blob `b20ca14cd9c53ff67a532123a98f2e6d37dc6045`, selected a narrow pure primitive plus a separate typed, purpose-bound adapter.

## 4. Exact-revision verification performed in this turn

The current branch files were fetched and their Git blob identities independently reproduced with `git hash-object` in an isolated Python 3.13.5 environment:

| Artifact | Expected/current Git blob | Local Git blob check |
|---|---|---|
| `research/eligibility-oracle/eligibility_oracle.py` | `10ec495200a62c0a2fb7357b008810ecfceb5ed3` | MATCH |
| `research/eligibility-oracle/test_eligibility_oracle.py` | `bb00d58a22de9966c27b2c98e14bf3401fc25165` | MATCH |

Exact fetched test command: `python3 -m unittest -v test_eligibility_oracle`  
Result: exit 0; **12/12 tests passed**, including exhaustive evaluation of all **3^7 = 2,187** T/F/U combinations.  
Compile command: `python3 -m py_compile eligibility_oracle.py test_eligibility_oracle.py`  
Result: exit 0.

This is local synthetic software verification of the fetched repository revision. Full repository tests and GitHub Actions CI were not run.

## 5. Claim-class separation

- **EXTERNAL:** The source/terms statements in Stage 2 are observations about the cited public source revisions only.
- **DERIVATION:** The strong-Kleene aggregate rule follows from the declared three-valued truth table and predicate decomposition.
- **SIMULATION:** The 12 deterministic tests and exhaustive 2,187-case enumeration exercise the software against synthetic inputs.
- **EMPIRICAL:** NOT_ESTABLISHED. No real asset, license, annotation, model, media, platform account, or production use was examined or validated.

## 6. Assumptions, limitations, and alternatives

**Assumptions**
- The caller-supplied T/F/U states are correctly assigned before entering the primitive.
- The seven-predicate decomposition is a conservative audit model for the stated synthetic scope.
- Exact component applicability and evidence provenance must be supplied by a later typed adapter.

**Limitations**
- The primitive cannot prove evidence truth, grantor authority, legal sufficiency, freshness, revocation state, or platform permission.
- The current primitive accepts a caller-supplied set of predicates; it does not itself prove the set is complete for a particular asset, revision, component, or purpose.
- Evidence freshness/revocation semantics remain deferred until a separately versioned policy exists; no arbitrary expiry interval is introduced.
- A TRUE aggregate is not permission to acquire, inspect, process, train, redistribute, commercialize, deploy, or activate any asset or device.

**Alternative:** A two-valued fail-closed result could collapse UNKNOWN into FALSE, but that loses the distinction between contradicted evidence and missing evidence. The three-valued audit state is retained; both FALSE and UNKNOWN remain non-eligible for the synthetic gate.

## 7. Falsifiers and acceptance boundary

The bounded claim is falsified if any tested combination violates: aggregate T iff all inputs are T; aggregate F iff any input is F; otherwise U. It also fails if scalar strings/bytes are treated as sequences, a non-iterable leaks a raw TypeError, or the result implies authorization.

The broader asset/purpose adaptation remains incomplete until Stage 8 supplies immutable binding to asset revision, canonical purpose, component inventory, evidence references, and policy/schema versions; missing predicates and unsupported NOT_APPLICABLE records must be rejected or remain UNKNOWN. A separate authorization boundary remains outside this oracle.

## 8. Certification decision

- **OW2-KNOW-025:** CERTIFIED_FOR_SYNTHETIC_LOGIC_SCOPE_ONLY; DERIVATION; UNPROMOTED.
- **ADAPT-OW2-030:** PROPOSED; primitive-hardening slice implemented and synthetically tested; typed envelope not yet implemented; NOT_PROMOTED.
- **Task OW2-SRC-005:** OPEN. Source-by-source rights/retention acceptance and all real-use decisions remain unresolved.
- **Rights and permission:** UNKNOWN / UNREVIEWED_RESEARCH_ONLY; no permission inferred.
- **New claim:** NO_NEW_CLAIM. This turn certifies the existing bounded claim; it adds no independent scientific claim.

## 9. Safety and next stage

No assets, images, weights, private data, or annotations were downloaded or inspected. No inference, training, Colab/GPU, live game, provider, account, network, bridge, device, or actuation was used.

**Next:** Stage 8 of 9 — architecture adaptation: implement the separate typed synthetic envelope with purpose/component/asset-revision binding and evidence-backed NOT_APPLICABLE handling, tests-first. Keep evidence freshness/revocation and operational authorization explicitly unimplemented unless their independent policies are defined.
