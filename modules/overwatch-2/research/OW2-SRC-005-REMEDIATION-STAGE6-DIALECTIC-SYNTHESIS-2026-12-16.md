# TASK-OW2-SRC-005-REMEDIATION-001 — Stage 6 dialectic synthesis

**Run:** 3  
**Global cycle:** 122  
**Overwatch module cycle:** 121  
**Turn:** 1  
**Stage:** 6 of 9 — Dialectic synthesis  
**Parent task:** TASK-OW2-SRC-005 (OPEN)  
**Branch:** `community-development`  
**Status:** DESIGN_SYNTHESIS_COMPLETE; F1/F2 SPECIFIED_NOT_IMPLEMENTED; F3 EXTERNALLY_BLOCKED; NO_IMPLEMENTATION  
**Evidence classes:** USER_DECISION + EXTERNAL + DERIVATION + OBSERVATION (prior-stage source/test inspection)  
**Scope:** Compare policy and inventory trust-boundary designs; no code, tests, registry, key, or product integration.

## 1. Question and decision boundary

Determine the smallest defensible design that prevents callers from weakening mandatory eligibility predicates or presenting self-consistent policy/inventory objects as authoritative, while preserving the pure strong-Kleene primitive, explicit unknown states, atomic traceability, and the fixed non-authorization boundary.

The task has four candidate approaches:

- A — caller-supplied arbitrary policy and inventory objects;
- B — host-resolved policy and inventory instances;
- C — immutable package-owned baseline schema and mandatory constraints;
- D — user-selected hybrid: C for the non-weakenable baseline plus B for concrete, host-resolved policy instances.

The user-selected design in GK-005 is controlling as a design preference. This stage evaluates its defensible scope and unresolved dependencies; it does not reinterpret that decision as implementation approval or proof that a trust owner exists.

## 2. Evidence reviewed

1. Project constitution v1.3, including immutable core, least privilege, offline-first isolation, evidence, and change-control rules.
2. Shared knowledge GK-001 through GK-006, including the user-directed GK-005 hybrid.
3. Stage 1 remediation plan: `OW2-SRC-005-REMEDIATION-STAGE1-PLAN-2026-12-16.md`, blob `a62792a5a53f18c9cf55bd4c38df7c7c3263cb59`.
4. Stage 2 orthogonal concept research: `OW2-SRC-005-REMEDIATION-STAGE2-ORTHOGONAL-CONCEPT-RESEARCH-2026-12-16.md`, blob `cc0b59187950f1cd25d40fe3a77de8a5deca5e55`.
5. Stage 3 mathematical decomposition: `OW2-SRC-005-REMEDIATION-STAGE3-MATHEMATICAL-DECOMPOSITION-2026-12-16.md`, blob `1ba3871c38f8cf2a9d7b5b323b2fe8baeb5eee20`.
6. Stage 5 adversarial review: `OW2-SRC-005-REMEDIATION-STAGE5-ADVERSARIAL-REVIEW-2026-12-16.md`, blob `d526d6bf4a9988dacc38b628204e55186f487b69`.
7. Prior Stage 6 decision retaining a pure T/F/U primitive behind a separate typed purpose-bound adapter: `OW2-SRC-005-STAGE6-DIALECTIC-SYNTHESIS-2026-12-16.md`, blob `b20ca14cd9c53ff67a532123a98f2e6d37dc6045`.
8. Canonical Stage 4 adapter and contract tests: blobs `ad9c5583e9271ec6beb15ad5a02b279a2d253017` and `8dcbaacf034508faf9d7cab3bce96a88fcb39d6e`.
9. Stage 4 supplemental reference model and workflow: blobs `fcb84ea0b52f3f29722997512e9c8f95cffddb79` and `2c1b538fc0f9669d7426c53354871a331b45169f`; Actions run `49735253610` passed 18/18 tests, but the model is noncanonical and caller-controlled.

The Stage 2 standards (TUF, in-toto/DSSE, SLSA, Sigstore, and CycloneDX) are used only for architectural analogies. They do not establish media rights, source-owner authority, truth, inventory completeness, or the identity of this application's trust owner.

## 3. Competing approaches

### A — Caller-supplied arbitrary policy and inventory

**Model:** The caller constructs and passes policy fields, required predicate sets, component lists, completeness declarations, and evidence references directly to the evaluator.

**Advantages**
- Minimal host infrastructure and simple deterministic fixtures.
- Flexible for exploratory offline experiments and multiple synthetic scenarios.
- Easy to serialize and hash.

**Failure modes**
- A caller can weaken mandatory predicates while preserving a self-consistent version label and matching request.
- The caller can omit the same component from both policy and inventory; set equality then proves only self-consistency.
- Caller-declared `COMPLETE`, `CURRENT`, signer identity, or N/A booleans do not establish independent authority.
- A digest of caller-controlled data authenticates nothing; the caller can replace both the data and digest.
- The evaluator cannot distinguish trusted policy from a convenient test fixture unless trust is separately sourced.

**Disposition:** REJECTED as the trust-bearing interface. Retain only as explicitly untrusted test-fixture input; its trust gates must be U, never promoted by the fixture itself.

### B — Host-resolved concrete policy and inventory instances

**Model:** The caller supplies identifiers/references and purpose selection. A host-controlled resolver obtains concrete policy and inventory metadata from a separately provisioned trusted registry/configuration. The evaluator receives only the resolved records plus independently produced trust assessments.

**Advantages**
- Prevents arbitrary caller policy objects from silently becoming the authoritative policy.
- Enables stable policy identity/version/digest and a controlled update/revocation path.
- Allows inventory records to bind to the exact asset ID and immutable revision.
- Separates resolver authority from the untrusted request path.

**Costs and failure modes**
- Requires a named host trust owner, bootstrap method, registry authority, resolver identity, and rotation/revocation process.
- A host resolver is not trustworthy merely because it runs inside the host; its owner and trust configuration must be independently provisioned.
- A registry may contain false or legally insufficient assertions. Authenticity does not prove rights or truth.
- A trusted inventory attester may still omit components; attester recognition alone does not prove completeness.
- Network distribution, cryptographic signing, metadata expiry, and remote services would add operational dependencies not authorized or selected here.

**Disposition:** REQUIRED for concrete authority-bearing instances, but NOT IMPLEMENTABLE as a trusted production path until the host trust owner, registry/bootstrap authority, resolver, and inventory producer/attester are identified. No network registry or cryptographic mechanism is selected.

### C — Immutable package-owned baseline schema and mandatory constraints

**Model:** The adapter package contains a versioned, immutable schema and a non-weakenable set of required global and per-component predicate types. Concrete policy values are not inferred from the package baseline.

**Advantages**
- Prevents callers from deleting or renaming mandatory predicate dimensions within a given schema version.
- Provides deterministic structural validation and a stable contract for the five global predicates plus license/authority per component.
- Can be tested offline without a registry or external trust service.
- Keeps the pure strong-Kleene primitive small and independent from policy/provenance concerns.

**Costs and failure modes**
- A package baseline cannot establish the applicable rights or conditions for a particular asset, component, platform, purpose, or time.
- It cannot determine whether a purpose-specific restriction has changed.
- Package immutability is relative to a particular reviewed artifact/release; it is not a trust root unless package distribution and host installation provenance are themselves trusted.
- An embedded baseline alone cannot establish inventory completeness or identify the producer of an asset's component manifest.

**Disposition:** ACCEPT as the mandatory structural floor, not as a complete policy or authority source.

### D — User-selected hybrid: embedded baseline plus host-resolved instances

**Model:** The package owns a versioned immutable schema and mandatory baseline constraints (C-like). The host-controlled resolver supplies concrete policy instances and trust assessments from a separately provisioned trusted registry/configuration (B-like). The caller may select an allowed policy identifier and purpose, but may not pass an arbitrary policy object, redefine required predicates, or set trust states. Inventory identity/completeness is resolved and attested separately, bound to the exact asset revision.

**Advantages**
- Preserves non-weakenable schema constraints while supporting concrete, versioned policy instances.
- Separates package-level structural guarantees from host-level trust and authority.
- Makes missing trust dependencies explicit as U rather than silently accepting caller claims.
- Supports deterministic offline tests with fixture resolvers while keeping those fixtures untrusted.
- Fits the user's explicit GK-005 decision and the Stage 2/3 trust separation.

**Costs and failure modes**
- More layers and version compatibility work than A or C alone.
- The host trust owner, registry authority, resolver, trust-root bootstrap, inventory producer/attester, and source-owner authority remain external dependencies.
- A resolver may be misconfigured or compromised; a trusted signer may make a false statement; a signed inventory may be incomplete.
- A package baseline may itself be changed in a later release; the package release/update trust path remains a separate dependency.
- It is possible to accidentally expose resolver injection or trust-state setters to the untrusted caller; the composition boundary must prevent this.

**Disposition:** SELECTED as the architecture direction because it is user-directed and is the only option among the four that combines a non-weakenable structural floor with independently resolved concrete policy. Selection does not close F3 or authorize implementation of a production trust path.

## 4. Minimal defensible synthesis

The following logical boundaries are supported:

1. **Pure primitive:** retain the existing strong-Kleene T/F/U conjunction as a small deterministic function. It receives normalized states; it does not resolve policy, authenticate sources, or authorize actions.
2. **Package-owned baseline:** a versioned immutable schema fixes the five global predicate types and the two per-component predicate types, required record cardinality, allowed enum vocabulary, structural validation, and `authorization=NOT_EVALUATED`. The caller cannot weaken or replace these requirements.
3. **Caller request:** may identify the asset/revision, requested purpose, and an allowed policy identifier/reference. It may supply candidate evidence data only as untrusted evidence input. It cannot supply authoritative policy objects, trusted inventory-completeness values, signer recognition, or T trust gates.
4. **Host-resolved policy:** the trusted application composition boundary resolves the selected policy identifier against a separately provisioned trust configuration. The concrete manifest binds policy ID, schema version, policy version, canonical digest, source/registry revision, and resolver identity/revision. A digest is integrity binding only; authenticity/authority is separately assessed.
5. **Separately resolved inventory:** an inventory manifest binds asset ID and exact immutable asset revision to inventory ID/version/digest, component references, provenance, producer/attester identity, and explicit completeness state. The inventory trust assessment is distinct from policy authenticity. Missing producer/attester or unverified completeness remains U.
6. **Subject binding:** inventory/attestation subject must match the exact asset ID and revision under evaluation. A known mismatch is F or a hard validation failure; an unverifiable binding is U. The trust aggregate must not treat a caller-provided matching string as an independently trusted attestation.
7. **Atomic evaluation:** emit every global and component predicate as a stable record keyed by (scope, scope ID, predicate ID), preserving T/F/U, applicability, N/A rationale, and exact typed evidence references. Result ordering is canonical and independent of input order.
8. **Separate outputs:** preserve structure validity, content eligibility, policy authenticity, inventory-attester recognition, subject binding, and inventory completeness as distinct fields. Recompute the content aggregate from returned atomic records. The trusted aggregate is T only when all applicable trust/completeness gates and content eligibility are T; any U gate prevents trusted T.
9. **N/A:** only a trusted policy rule plus a separately trusted applicability determination may map NOT_APPLICABLE to effective T. A caller's reason string, `CURRENT` label, or boolean is not enough. Without that trust, N/A remains U or the record is rejected as malformed.
10. **Non-authorization:** every result keeps `authorization=NOT_EVALUATED`. Even a synthetic trusted aggregate T does not grant permission, legal rights, product execution, bridge access, training, redistribution, or device actuation.

### Trust-state composition clarification

Stage 3 expresses the trusted aggregate as policy authenticity AND inventory provenance/attester recognition AND inventory completeness AND content eligibility. Exact subject binding is a required inventory-attestation validation dimension. To avoid hiding it inside an opaque label, Stage 6 recommends returning subject binding explicitly and requiring it to be T before the inventory trust gate can be T. This is a clarification of result observability, not a new source of trust or a change to the seven domain predicates.

A missing trust owner, registry, resolver, inventory producer, attester, or independently justified completeness basis leaves the corresponding trust state U. A known invalid signature/identity or mismatched subject may be F. No caller or agent may set these states directly.

## 5. Threat/control matrix

| Threat | Required control | Residual limitation |
|---|---|---|
| Weakened policy with same version label | Package baseline rejects missing/altered required predicate schema; resolver returns concrete policy by ID | Host resolver authority/bootstrap still unidentified |
| Caller substitutes policy object and digest | Caller cannot inject authoritative policy object; host resolver binds resolved manifest identity/digest | Digest is not authenticity; trust root must be provisioned |
| Caller and policy jointly omit component | Separate inventory authority and completeness gate bound to exact asset revision | No trusted inventory producer/attester currently identified |
| Inventory replayed for another revision | Subject binding to exact asset ID/revision plus versioned inventory identity | Signature/attestation does not prove inventory truth |
| Caller marks evidence CURRENT | Caller status remains descriptive only; evidence freshness rules require an authoritative versioned policy/source | No maximum age/revocation interval selected |
| Caller turns N/A into T | Trusted policy applicability rule and independently trusted scope decision; otherwise U | Applicable authority and evidence source remain unknown |
| Evidence references swapped between predicates | Immutable atomic result records preserve exact predicate-to-evidence links; recompute aggregate | Truth of cited evidence remains external |
| Result mistaken for permission | Explicit authorization remains NOT_EVALUATED; separate product authorization gate | Product/legal/publisher approval remains outside this evaluator |

## 6. Explicit unresolved dependencies

These are intentionally NOT_SELECTED or UNIDENTIFIED; do not invent values to make the design appear complete:

- Host trust owner and accountable operator.
- Trusted registry/configuration authority and root bootstrap process.
- Policy manifest publisher, authorized policy maintainers, and revocation authority.
- Resolver implementation identity, deployment boundary, and compromise/recovery procedure.
- Inventory producer capable of enumerating the complete component set for an exact asset revision.
- Inventory attester identity and the party that recognizes its authority.
- Source-owner/grantor authority for component-specific license predicates.
- Signature/envelope format, key-management system, algorithms, thresholds, and rotation policy.
- Metadata freshness/expiry/revocation interval and trusted clock assumptions.
- Package release/update trust path for the embedded baseline.
- Any external process that can establish rights, privacy/publicity constraints, retention obligations, or purpose permission.

**Current trust result:** policy authenticity U; inventory provenance/attester trust U; inventory completeness U; subject binding U unless independently verified from a trusted source. No trusted eligibility T is available from the current repository artifacts. Content eligibility remains a synthetic calculation over explicitly supplied atoms only.

## 7. Implementation boundary and tests-first handoff

Stage 6 is design-only. The next implementation plan must not assume a real host trust owner or inventory producer exists. A safe offline implementation can encode the interface and abstention behavior, but must use fixture resolvers explicitly labelled SYNTHETIC/UNTRUSTED and force all real trust gates to U.

Before implementation, tests should establish:

- Package baseline requires exactly the five global predicate types and two component predicate types per component; caller cannot weaken or replace them.
- Arbitrary caller-supplied policy objects and trust-state setters are rejected at the public adapter boundary.
- Caller-supplied policy ID is resolved only through the host-owned resolver interface; absent resolver or unknown policy ID yields U/abstention, not trusted T.
- Resolver fixture outputs are marked synthetic and cannot claim production authenticity.
- Inventory manifest binds exact asset ID/revision; missing, extra, duplicate, or mismatched component references are rejected or yield U/F as specified.
- Inventory completeness cannot be promoted from caller declaration or digest alone.
- Atomic output preserves every global/component state, applicability, N/A reason, and exact evidence reference; independent recomputation matches the recorded aggregate.
- N/A cannot become T from caller reason/status/boolean alone.
- Policy trust, inventory trust, subject binding, completeness, content eligibility, and authorization remain separate.
- All result paths preserve `authorization=NOT_EVALUATED`.
- Mutation tests cover policy ID/version/digest, resolver identity/revision, inventory ID/version/digest, asset revision, purpose, component set, predicate/evidence associations, and trust-state changes.
- Canonical serialization is order-invariant and semantically changed inputs alter the digest.

No tests are run or claimed in Stage 6. No resolver, registry, signing key, signature algorithm, package trust mechanism, or external service is created here.

## 8. Stage decision

- **Architecture direction:** D — user-selected GK-005 hybrid, with A rejected as a trust-bearing interface, C retained as the immutable structural floor, and B required for concrete authority-bearing instances.
- **Prior decision preserved:** pure strong-Kleene primitive + separate typed adapter.
- **F1/F2:** requirements are sufficiently specified for tests-first implementation planning; not implemented or accepted.
- **F3:** remains externally blocked. The hybrid is an architecture direction, not a functioning trust chain.
- **F4/F5:** existing structural checks remain recorded as passes; no Stage 6 rerun.
- **F6:** targeted mutation test remains corrected; additional policy/inventory/resolver mutations required after schema versioning.
- **Claims:** NO_NEW_SCIENTIFIC_CLAIM. OW2-KNOW-025 remains UNPROMOTED. ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED.
- **Rights and authorization:** UNKNOWN; no permission inferred.
- **Next stage:** Stage 7 of 9 — claim certification of the remediation design and evidence boundaries. No implementation in Stage 7.
