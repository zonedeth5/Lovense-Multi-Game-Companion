# OW2-SRC-005 — Stage 6: Dialectic synthesis and minimal remediation plan

**Run:** 2  
**Global cycle:** 112  
**Overwatch module cycle:** 111  
**Stage:** 6 of 9 — Dialectic synthesis  
**Status:** COMPLETE for design decision; remediation implementation remains open  
**Evidence classes:** DERIVATION + DESIGN DECISION  
**Execution:** Repository-artifact analysis only; no runtime or test execution.

## 1. Question

Should the three-valued eligibility oracle itself be expanded to encode asset revision, component, purpose, evidence provenance, applicability, and authorization, or should it remain a small pure logic primitive with a separate typed adapter?

## 2. Option A — Expand the oracle API

The oracle would accept a structured request containing asset identity/revision, components, purposes, evidence references, applicability, and policy decisions.

**Advantages**
- One public interface can enforce more of the intended domain invariants.
- Callers are less likely to confuse an unscoped truth-table result with a complete decision.
- Validation and serialization could be centralized.

**Costs and risks**
- Mixes pure mathematical logic with mutable domain, provenance, policy, and authorization concerns.
- Increases coupling and makes exhaustive truth-table tests less isolated.
- Requires decisions about evidence freshness, revocation, source identity, and policy versioning that this stage cannot substantiate.
- A richer input type still cannot prove the truth of caller-supplied evidence or establish legal rights.

## 3. Option B — Keep a pure primitive; add a typed purpose-bound adapter

The current conjunction function remains a deterministic T/F/U primitive. A later adapter constructs a complete, immutable evaluation envelope and calls the primitive only after validating its structure.

Minimum envelope fields:
- asset_id and immutable asset_revision;
- explicit purpose_id (not a broad free-text purpose);
- explicit component inventory, each with stable component_id and applicability status;
- required predicate names and their T/F/U states;
- evidence references for every T or F state, plus source/revision identifiers and observed-at timestamps;
- explicit reason and evidence reference for NOT_APPLICABLE;
- policy/schema version and evaluation timestamp.

The adapter must reject missing required components/predicates, duplicate identifiers, unrecognized purposes, unsupported states, unsubstantiated NOT_APPLICABLE, and stale/revoked evidence according to a separately versioned freshness policy. It must never infer that a caller-supplied T is true merely because it is well-formed.

**Advantages**
- Keeps the strong-Kleene function small and independently exhaustible.
- Separates data validation and provenance from mathematical aggregation.
- Makes purpose/component/revision binding explicit at the boundary.
- Permits synthetic fixture tests without implying actual rights determinations.

**Costs and risks**
- More than one API layer must be maintained.
- Every caller must use the adapter rather than invoke the primitive directly for domain decisions.
- Evidence truth, authority, and legal interpretation remain external responsibilities.

## 4. Decision

**Select Option B.**

The existing oracle remains a pure synthetic logic primitive. Do not expand it into a legal, licensing, asset-ingestion, or authorization engine. The future adapter is a separately named module with a typed request/result contract and an explicit non-authorization statement.

This decision minimizes coupling while directly addressing the F1/F2 confusion. It does not establish that any source or asset is eligible for any use.

## 5. Minimal remediation sequence

1. **Primitive hardening:** reject scalar str/bytes predicate collections; explicitly reject non-iterables; retain generator support by materializing once; preserve current T/F/U rules. Rename or deprecate permitted in favor of a narrowly scoped field such as all_supplied_predicates_true, with a compatibility plan if repository consumers exist.
2. **Typed synthetic envelope:** implement a new adapter module with immutable typed structures for asset revision, purpose, components, predicates, evidence references, and applicability.
3. **Applicability rule:** only a validated NOT_APPLICABLE record with non-empty reason and evidence reference may map to T for the relevant component predicate. Missing or uncertain applicability maps to U or is rejected; never silently omit a required component.
4. **Binding invariants:** every evaluation is bound to exactly one asset revision, purpose, component inventory, and policy version. A changed revision, purpose, component inventory, evidence revision, or policy version requires a new evaluation.
5. **Adversarial tests:** test purpose/component/revision substitution, missing component, duplicate IDs, N/A without evidence, stale/revoked evidence, malformed envelope, string/bytes/non-iterable inputs, generator input, and all 3^7 primitive truth combinations.
6. **Non-authorization boundary:** the adapter result describes evidence completeness under a declared synthetic schema only. Any future product authorization requires a separately approved policy and evidence process; no automatic acquisition, training, redistribution, production, bridge, or device action may follow from this oracle.

## 6. Acceptance criteria for the remediation feature

- Primitive behavior is deterministic and all existing truth-table tests remain valid.
- Scalar strings and bytes cannot be interpreted as predicate sequences.
- Generator inputs are either explicitly supported and tested or rejected with a documented error.
- Typed envelope rejects missing/duplicate/unbound fields and unsupported purposes.
- NOT_APPLICABLE cannot produce T without reason and evidence reference.
- Each evaluation result carries the exact asset revision, purpose, component set, schema/policy version, and evidence references it evaluated.
- A purpose/revision/component change cannot reuse a prior result.
- No field or API name implies legal permission or operational authorization.
- Unit tests and compile checks pass in an isolated environment; fetchback verifies committed artifacts.
- No real/private data, live game/provider/account/network, Lovense bridge, device, or actuation is used.

## 7. Limits and unresolved issues

- The adapter can validate structure and traceability, not the truth or legal sufficiency of evidence.
- Freshness/revocation semantics need a versioned policy; no arbitrary expiration interval is invented here.
- Authority and rights determinations remain UNKNOWN unless independently supported by authoritative evidence and any required user decision.
- No runtime performance, reliability, or product integration claim is made.
- The original OW2-SRC-005 source inventory task remains open; this design does not close it.

## 8. Stage decision and next step

- Stage 6 design decision: COMPLETE.
- Selected architecture: pure primitive + typed purpose-bound synthetic adapter.
- Remediation: NOT IMPLEMENTED.
- No new claim promoted.
- Next Stage 7 of 9: implement primitive input hardening and the first typed synthetic envelope, with tests-first development and no external asset use.
