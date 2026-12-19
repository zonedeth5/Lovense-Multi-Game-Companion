# OW2-SRC-005 Remediation — Stage 2 Orthogonal Concept Research

**Run:** 3  
**Global cycle:** 117  
**Overwatch module cycle:** 116  
**Turn:** 1  
**Stage:** 2 of 9 — Orthogonal concept research  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001  
**Status:** COMPLETE for source-backed concept comparison; no implementation  
**Branch:** community-development  
**Evidence classes:** EXTERNAL + DERIVATION  
**Claim disposition:** NO_NEW_SCIENTIFIC_CLAIM

## 1. Objective and boundaries

Research mature patterns from software supply-chain security and inventory-description standards that can inform the OW2 synthetic eligibility adapter's unresolved policy-authority and component-inventory boundaries.

This is an orthogonal design study. It does not select a cryptographic algorithm, trust-root owner, signer identity, expiry interval, external service, or legal authority. No code, tests, keys, manifests, real assets, or product integration were changed.

## 2. Primary-source comparison

### 2.1 The Update Framework (TUF): trusted metadata distribution

TUF 1.0.37 defines a role-based metadata architecture:
- A pre-trusted root role specifies keys and signature thresholds for the other roles.
- Targets metadata identifies target files by hashes and sizes and can delegate limited trust.
- Snapshot metadata binds a consistent set of target metadata versions/hashes.
- Timestamp metadata points to the current snapshot and has short expiry to help detect freeze/replay.
- Client workflows check signatures, version monotonicity, hashes, and expiry to resist arbitrary metadata, rollback, freeze, and mix-and-match attacks.

**Transferable design pattern:** a policy manifest should not be trusted merely because a caller supplied a self-consistent version label or digest. A host must begin with a separately trusted root and resolve policy metadata through that root. Versions, hashes, delegated roles, and expiry can protect distribution and freshness after that trust root exists.

**Important limitation:** TUF secures distribution of metadata from trusted parties; it does not bootstrap trust for an arbitrary manually installed root and does not decide whether a policy is legally correct. Its specification explicitly leaves application-specific error decisions to the consuming application. A pinned digest calculated from the same untrusted request is integrity binding, not authentication.

### 2.2 in-toto Attestation Framework: subject binding and attester identity

The in-toto Attestation Framework v1.2 separates:
- **Predicate:** typed claims/metadata about a subject.
- **Statement:** binds the predicate to a particular subject and predicate type.
- **Envelope:** authentication and serialization.
- **Bundle:** grouping of attestations.

Its validation model accepts a set of recognized attesters, verifies the envelope signatures, checks the statement type, and matches a subject digest to the exact artifact being verified. The extracted predicate and matched subject are then passed to a separate policy engine.

**Transferable design pattern:** keep claim content, subject/revision binding, signer identity, and policy decision as separate layers. An inventory attestation could bind an inventory predicate to the exact asset-revision digest. Evidence references should identify the exact subject/source revision, and an independent policy layer should decide whether the attester is recognized for that claim type.

**Important limitation:** signature verification establishes that a recognized key/identity signed the statement under the configured trust policy. It does not prove the statement is true, that the signer owns the asset, or that the signer has rights to grant a license. The recognized-attester set is itself a trust configuration.

### 2.3 SLSA Provenance: process-level provenance for inventory generation

SLSA provenance v1.1 models the subject artifact, build definition, and run details, including the builder identity. The specification describes the builder as the platform trusted to have correctly performed the operation and populated the provenance.

**Transferable design pattern:** an inventory manifest can record how it was generated: tool/process identity, inputs, source revision, output digest, and execution metadata. This is useful for auditability and reproducibility of the inventory-generation process.

**Important limitation:** build provenance is not a rights determination and does not prove that an inventory is complete unless the trusted builder/process is specifically responsible for, and capable of, establishing completeness. SLSA provenance does not provide the trust owner for media rights.

### 2.4 Sigstore: signer identity, transparency, and trust policy

Sigstore keyless signing associates a signature with an identity authenticated through an OIDC provider, uses a short-lived certificate, and records signing events in transparency logs. Its threat model states that a valid signature can show that a signer authenticated as a particular identity at a time. It does **not** establish that the signer should have been allowed to sign the message or that the signed artifact is good. A verifier therefore needs a separate policy identifying which identities are trusted for which artifacts.

Sigstore's documentation also describes TUF as the root-of-trust mechanism used to distribute and revoke Sigstore service key material.

**Transferable design pattern:** identity proof, signature validity, transparency evidence, and authorization policy must remain distinct. A signed inventory statement can improve accountability, but the policy must still map the signer to the relevant authority for the exact asset, component, and purpose.

**Important limitation:** an OIDC identity is not source-owner authority. A transparency log records signing events; it does not adjudicate the truth or legal sufficiency of the signed statement.

### 2.5 CycloneDX: component inventory and declared completeness

CycloneDX 1.7 provides a structured BOM object model for components, dependencies, relationships, provenance, annotations, declarations, and citations. Its composition model distinguishes complete, incomplete, and unknown inventory states. BOM identity uses a serial number and version; citations can connect contributed information to a source and time.

**Transferable design pattern:** an asset-component inventory should be a separately versioned object with a stable inventory identity, exact component references, source/provenance citations, and an explicit completeness state. UNKNOWN or INCOMPLETE must not be treated as a complete component inventory.

**Important limitation:** CycloneDX is a software/hardware supply-chain inventory standard, not a media-rights standard. A declared complete composition is still a producer claim; it requires a trusted producer or independent verification. Its fields should not be copied wholesale into the OW2 schema.

## 3. Cross-domain synthesis

These standards separate five concerns that the current adapter currently conflates or leaves implicit:

1. **Content integrity:** a digest binds exact bytes/normalized content. It detects change but does not authenticate who supplied the content.
2. **Authenticity:** a signature/attestation binds a statement to a recognized signer or key. Recognition depends on an independently provisioned trust policy.
3. **Freshness and rollback resistance:** version/expiry/snapshot mechanisms can detect stale or mixed metadata. They do not prove that an underlying license or rights assertion remains legally valid.
4. **Subject and inventory completeness:** a manifest must bind to the exact asset revision and state whether its component set is complete, incomplete, or unknown. A hash of an incomplete inventory does not make it complete.
5. **Authorization/policy:** a separate policy decision must map a recognized source/attester to authority for the specific asset, component, purpose, and requested operation. Cryptographic authenticity alone does not establish that mapping.

This distinction directly addresses F3: evaluation_digest is an integrity commitment over supplied inputs, not proof that the policy or inventory is authoritative.

## 4. Candidate architecture boundary (research recommendation, not implementation approval)

A minimal offline-capable design can use the following logical separation:

Pinned host trust configuration  
→ Policy manifest resolver  
→ Versioned policy manifest (ID, version, digest, allowed purposes, required predicates)

Asset-revision identity  
→ Inventory manifest (inventory ID/version/digest, exact component IDs, completeness state, provenance references)  
→ Inventory attestation (subject = exact asset revision digest; predicate = inventory manifest)

Evidence references + atomic global/component predicate records  
→ Policy evaluation  
→ Immutable traceable result + strong-Kleene aggregate + authorization=NOT_EVALUATED

Recommended constraints:
- The caller supplies policy and inventory identifiers/references, not arbitrary policy objects that can silently weaken the required schema.
- A host-controlled resolver must resolve those references against a separately provisioned trust root. The resolver's owner and bootstrap method must be explicitly named before implementation.
- A content digest is necessary for integrity, but a digest computed from the same caller-controlled object is not a trust anchor.
- The inventory manifest binds to both asset ID and exact asset revision; its completeness state is explicit.
- An attestation subject digest binds the statement to that revision. Attester recognition is separate from the statement's contents.
- The result returns every atomic global and per-component predicate evaluation, its applicability and rationale, and exact evidence mapping. The aggregate can then be recomputed independently.
- The adapter remains offline and pure. No TUF client, Sigstore service, network registry, signing key, or remote authority is introduced in this prototype stage.

## 5. Threat-to-control mapping

| Threat / failure mode | Relevant pattern | What it can establish | What it cannot establish |
|---|---|---|---|
| Caller substitutes weaker policy under same version label | TUF-style trusted root, role delegation, signed/versioned metadata | Metadata came through a configured trust chain and has expected version/content | That the policy is legally correct or the root owner has rights |
| Policy/inventory modified after approval | Canonical digest plus signature/attestation | Exact content integrity and signer identity under a trust policy | Truth of claims in the manifest |
| Old policy/inventory replayed | Version monotonicity, expiry, snapshot consistency | Detects rollback/freeze/mix-and-match under a correctly provisioned root | Whether a license or permission remains valid under law |
| Component omitted from inventory | Versioned BOM-like inventory with explicit completeness plus trusted producer attestation | Which components the producer declared and whether the inventory is declared complete | Actual completeness unless producer/process is trusted or independently audited |
| Evidence detached from asset revision | in-toto-style statement subject digest | Exact subject/revision to which an attestation refers | Source ownership or legal authority |
| Signer identity mistaken for rights authority | Recognized-attester policy separated from signature verification | Identity authenticated and signature valid under configured trust | Whether that identity may grant rights for this asset/purpose |
| Evidence marked CURRENT by caller | Trusted metadata policy, explicit freshness semantics | Only if the status source and rules are independently trusted | A free-form CURRENT field is not proof of freshness |

## 6. Stage 3 implications and unresolved trust questions

The next mathematical decomposition should define:
- a policy-manifest identity tuple: (policy_id, schema_version, policy_version, canonical_digest, trust-root reference);
- an inventory identity tuple: (asset_id, asset_revision, inventory_id, inventory_version, inventory_digest, completeness_state, provenance reference);
- an attestation binding: subject_digest = digest(asset_id, asset_revision) and a typed inventory predicate;
- a predicate result tuple: (scope, scope_id, predicate_id, T/F/U, applicability, N/A rationale, evidence references);
- a deterministic aggregate over all five global predicates plus license/authority for every component in the verified inventory;
- a trust-state distinction between STRUCTURE_VALID, CONTENT_INTEGRITY_VERIFIED, ATTESTER_RECOGNIZED, and POLICY_AUTHORITY_VERIFIED.

Open questions that cannot be solved by the standards alone:
1. Who is the host-owned trust-root owner for this app?
2. Who is authorized to publish policy manifests and rotate/revoke that authority?
3. What source can establish a complete component inventory for a specific asset revision?
4. Which identity/organization can attest to that inventory, and who recognizes that identity?
5. What external process determines source-owner authority and component-specific rights?
6. Is policy distribution local and pinned for the prototype, or does a future product require a signed metadata update mechanism?
7. What evidence-status/freshness policy, if any, is authorized? No expiry interval is proposed here.

## 7. Falsifiers and limits

- If the host cannot name and provision a trusted policy root, F3 remains externally blocked; no caller-supplied digest can close it.
- If no recognized inventory producer or independent completeness check exists, inventory completeness remains UNKNOWN.
- If signer identity cannot be mapped to authority for the exact asset/component/purpose, signature verification cannot make the corresponding rights predicate T.
- If metadata is only hashed but not authenticated, a caller can replace both the object and its digest; this does not solve policy substitution.
- If a signed inventory is incomplete or false, the signature proves who signed it, not that it is true.
- TUF's version/expiry mechanisms protect metadata distribution freshness, not the continuing legal validity of a license. Do not reuse them as arbitrary rights-expiry intervals.
- The standards examined address software supply chains, attestations, or software/hardware BOMs. Their patterns are analogies, not direct proof of media-rights correctness.

## 8. Disposition

- Stage 2: COMPLETE for orthogonal concept research and source-backed synthesis.
- No cryptographic algorithm, key type, trust root, registry owner, expiry interval, or external service selected.
- No code/tests/manifest modified. No external data or assets acquired.
- F1/F2 remain open. F3 remains open pending a named host trust owner and authoritative inventory source. F4/F5 are candidate fixes from current source but still require exact-blob test execution. F6 requires replacement of the vacuous test. Evidence status semantics remain deferred until an authoritative versioned policy exists.
- NO_NEW_SCIENTIFIC_CLAIM; this stage records external standard patterns and a proposed architectural mapping only.

## 9. Primary sources

1. The Update Framework Specification v1.0.37, scope, roles, trust root, metadata, versioning, and threat model: https://theupdateframework.github.io/specification/latest/
2. TUF metadata roles and signatures/thresholds: https://theupdateframework.io/docs/metadata/
3. in-toto Attestation Framework Specification v1.2: https://github.com/in-toto/attestation/blob/main/spec/README.md
4. in-toto validation model: https://github.com/in-toto/attestation/blob/main/docs/validation.md
5. SLSA Provenance v1.1: https://slsa.dev/spec/v1.1/provenance
6. Sigstore signing overview: https://docs.sigstore.dev/cosign/signing/overview/
7. Sigstore threat model and policy considerations: https://docs.sigstore.dev/about/threat-model/
8. CycloneDX Specification Overview v1.7: https://cyclonedx.org/specification/overview/

**Next bounded action:** Stage 3 mathematical decomposition of policy/inventory binding, global/component predicate aggregation, completeness state, and atomic result reproducibility. No implementation.


## Source-version correction — appended 2026-12-16

The Stage 2 body and source list initially cited **SLSA Provenance v1.1**. That version reference is superseded for current design guidance: the current approved specification is **SLSA Build Provenance v1.2** at https://slsa.dev/spec/v1.2/build-provenance (OW2-SRC-073). The v1.1 wording is retained as historical evidence of the original research snapshot, not as the current reference. The Stage 2 comparison remains an external-pattern analogy only; no new scientific claim, key, trust root, signer, rights authority, implementation, or product permission is inferred.

The current source register also now contains OW2-SRC-070..075 for TUF, DSSE, in-toto, SLSA v1.2, Sigstore, and CycloneDX. The earlier Stage 2 list described five concept families; DSSE is recorded separately from in-toto because its authenticated envelope protocol and key-management boundary are distinct.
