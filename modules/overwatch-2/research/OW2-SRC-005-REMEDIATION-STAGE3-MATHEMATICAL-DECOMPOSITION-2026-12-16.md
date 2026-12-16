# OW2-SRC-005-REMEDIATION-001 — Stage 3: Mathematical decomposition

**Run:** 3  
**Global cycle:** 118  
**Overwatch module cycle:** 117  
**Turn:** 1  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001 (child of TASK-OW2-SRC-005)  
**Stage:** 3 of 9 — Mathematical decomposition  
**Status:** DESIGN DERIVATION COMPLETE; NOT IMPLEMENTED; NOT TESTED; NOT PROMOTED  
**Evidence classes:** DEFINITION + DERIVATION, with Stage 2 EXTERNAL standards used only as architectural analogies  
**Branch:** `community-development`

## 1. Objective and boundary

Formalize the seven-dimension eligibility contract and the separate policy/inventory trust boundary identified in the Stage 1 plan and Stage 2 research. This is a mathematical/design artifact only. It does not inspect or acquire assets, establish rights, authenticate evidence, authorize processing, or change the application.

The pre-existing Stage 3 specification (Run 2, Global Cycle 110) defined the seven dimensions and strong-Kleene conjunction. This remediation-stage derivation preserves that contract and makes explicit the distinction between:
1. seven domain predicates;
2. completeness and trust of the policy/inventory inputs;
3. reproducible atomic result records; and
4. operational authorization, which remains outside this evaluator.

## 2. Variables and identity domains

Let:
- (a) be a stable asset identifier;
- (r) be an immutable revision identifier for that asset;
- (p) be one explicit, versioned purpose identifier;
- (C(a,r)=\{c_1,\ldots,c_m\}) be the component inventory for exactly revision ((a,r)), with (m\geq1);
- (\Pi) be the policy manifest selected for schema and purpose evaluation;
- (J) be the inventory manifest for ((a,r)).

A broad label such as “research” is not sufficient if it conflates materially different activities. Purpose identity must distinguish, where applicable, metadata-only cataloguing, local viewing, annotation reuse, inference, training, redistribution, commercial use, and production/live use. A result for (p_1) does not transfer to (p_2).

### 2.1 Policy identity

The policy identity tuple is:

[
\operatorname{PID}(\Pi)=(
policy\_id, schema\_version, policy\_version,
canonical\_digest, trust\_root\_ref,
resolver\_id, resolver\_revision
)
]

The canonical digest commits to policy content. It does **not** authenticate that content or establish that its publisher is authorized. The trust-root and resolver fields identify the external verification boundary; if the host has not provisioned a trust owner/resolver, policy authority is UNKNOWN, not TRUE.

### 2.2 Inventory identity

The inventory identity tuple is:

[
\operatorname{IID}(J)=(
asset\_id, asset\_revision, inventory\_id,
inventory\_version, inventory\_digest,
completeness, provenance\_ref, attester\_id
)
]

The inventory subject must match exactly ((a,r)). The inventory digest binds the declared component list; it does not prove the list is complete. Completeness and producer/attester trust are separate values.

### 2.3 Trust and completeness states

Use three-valued assessments for:
- (T_\Pi\in\{T,F,U\}): policy authenticity/authority under a host-controlled trust configuration;
- (T_J\in\{T,F,U\}): inventory provenance/attester recognition under that trust configuration;
- (M_J\in\{T,F,U\}): inventory completeness for exact asset revision ((a,r)).

Interpretation:
- (T): affirmatively established by the applicable trusted verification process;
- (F): affirmatively contradicted or rejected by that process;
- (U): not established, unavailable, conflicting, or not verifiable.

These are **trust/completeness gates**, not extra members of the seven domain dimensions. A caller-provided string such as `CURRENT`, a self-computed digest, or an unsigned completeness declaration cannot independently set any of these values to T.

## 3. Seven domain dimensions

The five global predicates are:

[
G(a,p)=\{I(a),P(a,p),D(a,p),R(a,p),S(a,p)\}
]

where:
- (I(a)): exact asset identity, immutable revision, owner/uploader and provenance are known;
- (P(a,p)): the platform access/acquisition method is permitted for purpose (p);
- (D(a,p)): privacy, publicity, personal-data and subject constraints are satisfied for (p);
- (R(a,p)): retention, deletion, backup and onward-copy obligations are known and can be met for (p);
- (S(a,p)): the requested purpose is within documented scope and no applicable restriction is contradicted.

For every component (c\in C(a,r)), the two component-scoped predicates are:

[
K(c,p)=\{L(c,p),A(c)\}
]

where:
- (L(c,p)): an applicable license/permission is evidenced for component (c) and purpose (p), including its conditions;
- (A(c)): the grantor's authority over component (c) is established.

A license or authority result for one component cannot be copied to another component by implication.

For (m) components, the number of domain predicate instances is:

[
n(m)=5+2m
]

Thus “seven dimensions” means seven predicate **types**; there are seven atomic instances only when the inventory contains exactly one component. For two components there are nine instances; for three there are eleven.

## 4. Three-valued aggregation

Let each required atomic predicate instance (q_i\) have state (v_i\in\{T,F,U\}). Define strong-Kleene conjunction over a non-empty finite collection:

[
\bigwedge_3 V =
\begin{cases}
F & \text{if at least one }v_i=F,\\
T & \text{if every }v_i=T,\\
U & \text{otherwise.}
\end{cases}
]

The declared-content aggregate is:

[
E_{content}(a,r,p)=
\left(\bigwedge_{g\in G(a,p)}g\right)
\land_3
\left(\bigwedge_{c\in C(a,r)}
  (L(c,p)\land_3 A(c))\right)
]

The trusted scoped gate is:

[
E_{trusted}(a,r,p)=
T_\Pi\land_3 T_J\land_3 M_J\land_3 E_{content}(a,r,p)
]

The two outputs must remain distinguishable:
- (E_{content}) describes the states supplied under the declared policy and inventory.
- (E_{trusted}) includes whether the policy, inventory provenance, and inventory completeness were established by the host-controlled trust boundary.

If any trust/completeness value is U, a content aggregate of T cannot produce a trusted aggregate of T. A known F remains distinguishable from U. Neither aggregate is a legal opinion or operational authorization.

### 4.1 Empty-input rule

The mathematical identity of conjunction over an empty set is T, but accepting an empty required predicate or component set would create a vacuous pass. This prototype contract therefore requires:
- all five global predicates;
- a non-empty component inventory unless a separately versioned policy explicitly defines a zero-component asset class;
- both component predicates for every listed component.

Missing or duplicate required records are structural validation errors. They are not silently dropped and are not silently converted to T. An explicitly supplied U is a valid epistemic state; absence is a schema/inventory defect.

## 5. Applicability and NOT_APPLICABLE

Applicability is a separate field, not a fourth truth value. Let:

[
\alpha_i\in\{APPLICABLE,NOT\_APPLICABLE,UNKNOWN\}
]

Effective state mapping:
- APPLICABLE: retain the explicitly evaluated (T/F/U) state;
- UNKNOWN: effective state is U;
- NOT_APPLICABLE: effective state may be T only if a policy-defined applicability rule is itself trusted and the exact scope decision has a non-empty rationale plus typed evidence reference; otherwise effective state is U.

A reason string and an evidence ID are necessary structure but do not prove that the scope decision is true. The current adapter's check for a typed reference with status `CURRENT` is structural only; because the status is caller-supplied, it cannot close the trust requirement. Do not infer that NOT_APPLICABLE has been verified merely because the constructor accepts it.

## 6. Atomic evaluation and result contract

Each atom is uniquely keyed by:

[
key_i=(scope_i,scope\_id_i,predicate\_id_i)
]

where scope is either asset-global or component. Every atomic record retains:
- scope and exact scope ID;
- stable predicate ID/name;
- T/F/U state;
- applicability state;
- NOT_APPLICABLE rationale, if present;
- exact typed evidence references, including source ID and source revision;
- evidence observation time and declared status;
- schema and policy identity context.

The result must preserve the complete sorted set of atomic records, not merely the aggregate and digest. It must also bind:
- asset ID and revision;
- purpose ID;
- exact component IDs and inventory identity/completeness;
- policy identity and trust assessment;
- evaluation timestamp;
- (E_{content}) and (E_{trusted});
- exact predicate-to-evidence associations;
- an explicit authorization field fixed to `NOT_EVALUATED`.

Recomputation is defined by:

[
E'_{content}=\bigwedge_3\{state(x):x\in result.atomic\_evaluations\}
]

and must equal the recorded (E_{content}). The trusted aggregate is recomputed from the same atomic states and the recorded, separately sourced trust/completeness states. Any mismatch is a result-integrity failure.

The digest is a deterministic commitment to the complete normalized request, policy identity, inventory identity, trust/completeness state, atomic evaluations, evidence references, and evaluation timestamp. Canonical serialization must fix field names, ordering, string encoding, and representation of nulls/enums. Sorting component, predicate, and evidence records before serialization makes the digest invariant to irrelevant input ordering. Changing a semantically relevant field must change the digest. A digest is not a signature and is not proof of source authority.

## 7. Derived invariants

1. **Global completeness:** omission of any one of the five global predicates is a structural failure; all-component T values cannot compensate.
2. **Per-component completeness:** each inventory component has exactly one license and one authority predicate; no component can inherit another component's result.
3. **Inventory binding:** the component set is bound to exact ((a,r)); missing, extra, duplicate, or wrong-revision entries cannot silently pass.
4. **No U-to-T promotion:** replacing a T atom with U cannot make a non-T aggregate become T.
5. **F absorption:** adding any known F atom makes the aggregate F, regardless of other T/U values.
6. **T identity:** adding a T atom to a non-empty conjunction does not change its result.
7. **Permutation invariance:** reordering components, predicates, or evidence references does not change the aggregate or canonical digest.
8. **Purpose non-transfer:** changing (p) requires a new policy evaluation and a different binding identity.
9. **Revision non-transfer:** changing (r) requires a new inventory binding and evaluation.
10. **Evidence traceability:** every T/F atom has its exact evidence association; every returned atom is sufficient to recompute the aggregate.
11. **N/A conservatism:** no NOT_APPLICABLE atom becomes T from a reason string or caller-declared CURRENT status alone.
12. **Trust separation:** integrity digest, attester identity, policy authority, inventory completeness, domain predicate truth, and operational authorization remain separate concepts.
13. **Authorization non-implication:** (E_{trusted}=T) is only a result of this scoped evidence model; it does not set authorization to TRUE or permit a product operation.

## 8. Exhaustive state space and computational bounds

For one component, there are seven domain atoms, so the raw domain truth-state space is:

[
3^7=2187
]

For (m\) components the domain-state space is (3^{5+2m}). Examples:
- (m=1): 2,187;
- (m=2): 19,683;
- (m=3): 177,147.

Exhaustive enumeration of the one-component state space is finite and tractable for a pure test oracle. Multi-component testing should combine small exhaustive cases with property-based or structured generated cases, including missing/extra components and per-component independence. Trust/completeness gates add separate three-valued cases; they must not be conflated with the seven domain dimensions.

Let (m) be component count, (R) total evidence-reference count, and (B) serialized payload size. Structural validation and aggregation are (O(m+R)). Canonical sorting is (O((m+R)\log(m+R))) in the general case, and serialization plus digesting is (O(B)). Space is (O(m+R+B)) if the canonical payload is materialized. These are asymptotic design bounds, not measured runtime or memory results.

## 9. Falsifiers and adversarial counterexamples

The decomposition fails acceptance if any of the following occurs:
- all component license/authority atoms are T but a missing global predicate is accepted;
- an inventory marked complete omits a required component or is not bound to the exact asset revision;
- an extra/unlisted component or duplicate atom is silently ignored;
- a caller substitutes a permissive policy with the same version label and the result still reports trusted policy authority;
- a self-computed digest or caller-declared `CURRENT` status is treated as authenticity/freshness proof;
- a NOT_APPLICABLE atom becomes T without trusted applicability evidence;
- returned atomic records cannot reproduce the aggregate exactly;
- input order changes a canonical result/digest;
- changing asset revision, purpose, policy, inventory, predicate state, or evidence revision reuses the prior binding;
- any result field implies a legal conclusion or authorization.

Counterevidence requiring a policy revision includes an authoritative rule that changes the required predicate taxonomy or establishes that a particular asset class has a legitimately empty component inventory. Such a change requires a versioned policy/schema update, not silent omission.

## 10. Acceptance mapping and unresolved dependencies

| Finding | Mathematical/design disposition | Remaining work |
|---|---|---|
| F1 — missing global predicate dimensions | Five global atoms separated from two per-component atom types | Implement and test exact global/per-component schemas |
| F2 — missing atomic result traceability | Immutable atomic result records and independent recomputation defined | Implement and test result contents/recomputation |
| F3 — caller-supplied policy/inventory authority | Policy/inventory identity and trust/completeness gates separated from digest | Host trust owner and authoritative inventory producer remain unidentified; external gate stays OPEN |
| F4 — timezone-naive timestamps | Timezone-aware timestamps remain a structural requirement | Exact-current-blob tests still required |
| F5 — malformed UNKNOWN evidence reference | UNKNOWN may carry no reference or a typed reference only | Exact-current-blob tests still required |
| F6 — vacuous substitution test | Relevant mutations must alter the actual binding and assert changed results | Replace/remove the vacuous test and execute the exact suite |

No expiry interval, signature algorithm, trust root, registry owner, evidence freshness policy, or external service is selected. The mathematical model does not solve source-owner authority or evidence truth.

## 11. Claim, evidence, and execution disposition

- **Claim:** NO_NEW_SCIENTIFIC_CLAIM. This is a formal decomposition/refinement of existing OW2-KNOW-025 and the prior Stage 3 specification.
- **Existing claim:** OW2-KNOW-025 remains DERIVATION; certified only for the narrow synthetic strong-Kleene primitive; UNPROMOTED.
- **Adaptation:** ADAPT-OW2-030 receives a proposed mathematical-contract supplement; PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED.
- **Evidence:** DEFINITION + DERIVATION. Stage 2 source standards are EXTERNAL analogies only. No empirical validation.
- **Execution:** no code or tests changed/run; no real/private assets or personal data accessed; no training/inference; no live game/provider/account/network, bridge, device, or actuation.
- **Rights/evidence truth:** UNKNOWN; no permission inferred.
- **Runtime/memory/latency:** NOT_MEASURED.

## 12. Next stage

**Stage 4 of 9 — technical verification:** build or run deterministic, offline, synthetic checks for the mathematical contract: exhaustive one-component (3^7) truth-state coverage, multi-component independence, global predicate omission, inventory completeness/binding, atomic result recomputation, N/A conservatism, trust-gate separation, permutation invariance, and digest mutation behavior. Preserve exact source/test blobs and raw outputs. No real assets or live-game/provider/device testing.

---
