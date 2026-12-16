# TASK-OW2-SRC-005-RM-001 — Stage 1 remediation acceptance plan

**Run:** 3  
**Global cycle:** 116  
**Overwatch module cycle:** 115  
**Turn:** 1  
**Stage:** 1 of 9 — State extraction and governance initialization  
**Status:** PLAN COMPLETE; PROPOSED; NO IMPLEMENTATION AUTHORIZED  
**Parent:** TASK-OW2-SRC-005 (OPEN)  
**Claim:** OW2-KNOW-025 remains UNPROMOTED  
**Adaptation:** ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / NOT_PROMOTED  
**Branch:** ow2-src-005-remediation-run3-2026-12-16  
**Base branch:** community-development  
**Evidence class:** OBSERVATION + DERIVATION; repository-state review only

## 1. Bounded objective

Create a tests-first remediation plan for the canonical synthetic eligibility adapter against Stage 3's seven-dimensional asset/purpose eligibility model and Stage 9's adversarial findings. This run does not implement code, ingest assets, determine rights, or authorize any operation.

The active feature remains the Overwatch 2 synthetic eligibility-envelope adapter. No Fortnite or shared-bridge feature is started.

## 2. Governance and preflight receipt

- Constitution: STATE_CONSTITUTION.md v1.3; immutable-by-default core, least privilege, bridge-only device boundary, offline-first development, evidence labels, additive change control.
- Foundational instructions: v1.1; one bounded task slice, task claim, current queue/handoff, process-ledger review, exact fetchback, and architecture-overhead audit.
- Module governance: MOD-OW2 primary governance v1.0; protected except its append-only execution checklist. No protected prose changed.
- Module instructions: one feature at a time; canonical I/O separation; no live game/provider/account/network, bridge, or device operations.
- Stage protocol: nine numbered stages; this turn is Stage 1 only. Stage 1 setup/plan does not authorize implementation.
- Parent task: TASK-OW2-SRC-005 remains OPEN; Stage 9 review is complete but full acceptance is NOT_PASSED.
- Claim/adaptation: OW2-KNOW-025 UNPROMOTED; ADAPT-OW2-030 PARTIALLY_IMPLEMENTED / NOT_PROMOTED.
- Pointer: OW2-PTR-TASK-OW2-SRC-005-RM-001 (created with this plan).
- Blocker preflight against current BLOCKER_REGISTER:
  - OW2-BLK-001 USER_DECISION_PENDING — NOT_RELEVANT to synthetic adapter remediation planning; pertains to a separate MatchingGraphInputBoundary plan.
  - OW2-BLK-002 USER_DECISION_PENDING — NOT_RELEVANT; separate matching-oracle cap decision.
  - OW2-BLK-003 RESOLVED — TRACEABILITY_RECONCILED; NOT_RELEVANT to this adapter plan.
  - OW2-BLK-004 EVIDENCE_PENDING — NOT_RELEVANT; separate user-reported read-only script evidence.
  - OW2-BLK-005 NOT_RUN_OR_NOT_RECORDED — NOT_RELEVANT; separate matching-oracle execution evidence.
  - OW2-BLK-006 EXTERNAL_EVIDENCE_GATE — CONSTRAINS real/private asset use, source-owner authority, annotation truth, real-data transfer, training, redistribution, production, and permission claims. It does not block a synthetic schema/design plan.
- Decision: PROCEED_WITH_LIMITS for repository-only design planning and synthetic test specification. No asset use, rights conclusion, or operational permission inferred.

## 3. Exact repository baseline and revision drift

The Stage 9 report was based on older Stage 8 blobs. The current branch contains newer canonical adapter and test revisions that were not the exact revisions listed in the Stage 9 report.

| Artifact | Stage 9 reviewed / Stage 8 reported blob | Current branch blob |
|---|---|---|
| `eligibility_envelope.py` | `b916448ad3eb6b409b99588e39701a8c5cdbc6ef` | `ad9c5583e9271ec6beb15ad5a02b279a2d253017` |
| `test_eligibility_envelope.py` | `790b9d552148a99ad403da54843bb58df3e2385c` | `9615c34e30a5384f88ad08e41ac8657f1c302e61` |
| Stage 9 report | not applicable | `6d3cf1d17713ba78aaecdd709c9e1ed035e07acc` |
| Stage 3 decomposition | — | `010715b92aa4bfb5dc3dee1e0d73295b717988b5` |
| Stage 8 implementation report | — | `0cf94a1331d2631896a96d8ca604fc22f63e9337` |

Current-code observations from exact repository reads (not an independent test run):

- The adapter now contains an evaluation SHA-256 digest over the supplied envelope and policy.
- The component inventory comparison now requires exact equality with the caller-supplied policy set.
- The timestamp helper now appears to require an explicit timezone; evaluation also rejects evidence timestamps later than the evaluation timestamp.
- The UNKNOWN applicability branch now appears to validate a non-None evidence reference's type.
- The adapter now includes caller-supplied evidence status values CURRENT / REVOKED / UNKNOWN, with CURRENT required for T/F and NOT_APPLICABLE.
- The test file now includes digest-change tests for revision, purpose, component, and evidence revision, plus digest order-stability, timezone, future-evidence, exact-component-set, malformed-UNKNOWN, and revoked-evidence cases.
- The earlier weak test `test_result_changes_when_revision_purpose_or_component_set_changes` remains present and should be replaced or made genuinely behavioral.

These are static repository observations only. The newer code/test blobs have not been independently executed in this Stage 1 turn. Do not silently treat F4/F5 as closed until the exact current blobs are tested and fetched back.

## 4. Remediation findings to carry forward

### F1 — Required global predicate dimensions absent (CRITICAL)

Stage 3 defines seven dimensions:

1. Global asset identity/provenance.
2. Per-component license for the requested purpose.
3. Per-component grantor authority.
4. Global platform-access/acquisition permission.
5. Global privacy/publicity/personal-data constraints.
6. Global retention/deletion/copy-lifecycle constraints.
7. Global purpose-scope compatibility.

The current envelope applies one predicate-name set per component and can omit the five global dimensions. The remediation must represent global and per-component scopes separately and require all seven dimensions in the aggregate.

### F2 — Result lacks atomic predicate-to-evidence traceability (CRITICAL)

The current result exposes aggregate eligibility, component IDs, evidence IDs/references, and an evaluation digest, but does not return the atomic predicate states and exact predicate-to-evidence associations. A digest binds inputs but does not make the aggregate independently reproducible.

The result must preserve immutable per-predicate evaluations: scope kind, scope ID, predicate ID/name, T/F/U state, applicability, NOT_APPLICABLE reason where applicable, and exact evidence references. Recompute the aggregate from those returned atomic records.

### F3 — Policy and component-inventory authority remain unbound (HIGH)

An evaluation digest over a caller-supplied policy proves only which policy object was supplied; it does not prove that the policy is authoritative. A caller can construct a weaker policy with the same version label and receive a different valid digest. Exact equality with that policy's component set does not prove the set is complete for the asset revision.

The proposed design must separate:
- policy identity/version/digest;
- the trusted source/registry that resolves that policy identity;
- asset-specific component inventory identity/revision/digest;
- the trusted source/registry that resolves the inventory for the exact asset revision.

A synthetic test registry may be used only as a test fixture. It must not be represented as real-world authority. If a trusted policy or inventory binding is absent, the result must remain U / NOT_EVALUATED or be rejected; caller-supplied completeness cannot become T by assertion.

### F4 — Timezone-naive timestamps (MEDIUM; candidate fix present)

The current code appears to require timezone offsets. Tests must verify rejection of naive timestamps and acceptance of explicit offsets for both evidence observation and evaluation time. Evidence observed after evaluation must reject. Mark resolved only after tests pass on the exact current source/test blobs.

### F5 — Malformed evidence reference for UNKNOWN applicability (MEDIUM; candidate fix present)

The current code appears to reject a non-None evidence reference that is not an EvidenceReference in the UNKNOWN branch. Tests must verify malformed values raise ValueError, None remains allowed, and valid UNKNOWN records remain U. Mark resolved only after tests pass on the exact current blobs.

### F6 — Vacuous substitution test (MEDIUM; partial mitigation present)

The newer tests include digest-change tests with changed fixtures, but the earlier vacuous test remains. Replace it with explicit changed-revision, changed-purpose, changed-component, and changed-evidence tests that assert exact output bindings and atomic predicate/evidence traceability. Do not count a digest difference alone as proof of authoritative policy or inventory trust.

### F7 — Caller-supplied evidence status semantics (NEW REVIEW ITEM)

The newer adapter introduces CURRENT / REVOKED / UNKNOWN status values and requires CURRENT for T/F and NOT_APPLICABLE. Stage 6 deferred freshness/revocation semantics until a separately versioned authoritative policy and evidence state exist. A caller-supplied CURRENT string is not proof of current validity.

Proposed disposition: remove the status field from this synthetic adapter until an authoritative, versioned evidence-status policy exists. Keep T/F/U as the epistemic state. If status metadata is retained for audit, it must be non-authorizing and must not upgrade U to T or be described as verified freshness. Do not invent expiry intervals.

## 5. Recommended design direction (PROPOSED; not approved for implementation)

Use a typed, versioned, offline-only schema with two explicit scopes:

- **Global predicates:** asset identity/provenance, platform access, privacy/publicity, retention, purpose scope.
- **Component predicates:** license and grantor authority for every component in a separately referenced asset inventory.

Use a pinned policy manifest identified by policy ID, version, and canonical digest. The adapter should resolve the policy through a trusted local registry boundary; callers submit a policy ID/digest, not an arbitrary weaker policy object. For synthetic tests, a fixture registry is explicitly synthetic and is not evidence of legal or operational authority.

Use an immutable asset-component-inventory record bound to asset ID and exact asset revision, with inventory ID/revision/digest and provenance reference. The adapter must not infer that a caller's component list is complete. Until an authoritative inventory source exists, the adapter can validate synthetic structure only and must not claim real-asset completeness.

Return immutable atomic predicate result records, preserving exact evidence references and applicability decisions. Aggregate with the existing strong-Kleene conjunction. Include policy and inventory digests in the evaluation digest. Keep authorization explicitly NOT_EVALUATED.

Do not add a network service, external registry dependency, asset ingestion, or product runtime integration in this remediation slice.

## 6. Alternatives and decision criteria

| Option | Description | Assessment |
|---|---|---|
| A | Keep caller-supplied policy and merely hash it | Reject: integrity digest does not establish policy authority or completeness. |
| B | Hard-code global predicates and a component list in the adapter | Partial: enforces schema but cannot represent asset-specific inventory or authoritative policy updates cleanly. |
| C | Pinned policy manifest + trusted local registry interface + asset-revision-bound inventory reference + atomic result records | Recommended for synthetic/offline implementation; trust source remains explicit and test registry is not real authority. |
| D | Remote authority/attestation service | Out of scope; adds network and operational dependencies without a verified authoritative source. |

Decision criterion: no T result may be produced solely because a caller omitted a global predicate, weakened a policy, or supplied an incomplete component inventory.

## 7. Tests-first acceptance matrix for the remediation run

1. Global schema requires all five global predicates; each omission, duplicate, malformed state, or unsupported predicate is rejected or remains U, never T.
2. Each inventory component requires license and grantor-authority records for the explicit purpose.
3. Component inventory must be resolved by exact asset ID/revision and trusted inventory identity/digest; mismatched or incomplete inventory rejects or yields U.
4. Policy ID/version/digest must resolve through the pinned policy registry; same-version weaker policy substitution rejects.
5. Result includes all atomic global and per-component records, states, applicability, reasons, and exact evidence references; independent recomputation equals returned aggregate.
6. Evaluation digest changes for every semantic input change (asset revision, purpose, policy digest, inventory digest, global predicate, component set, component predicate, evidence ID/source/revision/state/reason) and remains stable under irrelevant ordering changes.
7. Timezone-naive evidence/evaluation timestamps reject; explicit offsets pass; evidence later than evaluation rejects.
8. NOT_APPLICABLE requires explicit reason plus evidence reference; UNKNOWN applicability remains U; malformed evidence reference rejects.
9. Evidence freshness/revocation status is absent or explicitly non-authorizing until a separately versioned authoritative policy exists; caller-provided CURRENT cannot upgrade eligibility.
10. Strong-Kleene primitive truth table remains unchanged; seven-input exhaustive coverage remains 2,187 cases.
11. Every result retains `authorization=NOT_EVALUATED`; no API, bridge, device, or live-game operation is connected.
12. Tests and py_compile run against exact fetched Git blobs; record raw command output and environment. Full repository suite/CI is run only if a declared harness is found.

## 8. Scope, exclusions, and approval gates

- Synthetic fixtures only. No real/private asset acquisition, images, weights, annotations, player data, accounts, or external provider data.
- No legal interpretation, rights determination, source-owner authority determination, annotation truth adjudication, or production permission.
- No live game/provider/account/network, process inspection, anti-cheat interaction, Lovense bridge, device discovery, device actuation, inference, training, Colab/GPU, or Windows runtime.
- No performance improvement claim; runtime/memory/latency/storage costs remain NOT_MEASURED.
- No product integration until all synthetic acceptance gates pass and a separate user-authorized review addresses policy, real-source authority, and operational boundaries.
- Explicit user approval of the selected policy/inventory trust model is required before Stage 8 implementation. This plan is not approval.

## 9. Run sequence and next action

- **Stage 1:** COMPLETE — repository state, blocker preflight, current-code drift, F1–F7 remediation scope, and tests-first acceptance plan recorded.
- **Stage 2:** orthogonal concept research on content-addressed policy manifests, trusted configuration registries, attestation/provenance, and asset-inventory completeness; no code.
- **Stage 3:** mathematical decomposition of global/component conjunction, registry binding, and reproducibility invariants.
- **Stage 4:** deterministic synthetic verification plan and exact-current-blob regression execution.
- **Stage 5:** adversarial review of policy substitution, inventory omission, predicate omission, evidence substitution, and authorization confusion.
- **Stage 6:** dialectic synthesis of alternative trust boundaries; retain unresolved external authority gaps.
- **Stage 7:** claim certification; no promotion unless the explicit gate passes.
- **Stage 8:** one smallest additive adapter remediation, only after user approval of the selected design and the tests-first plan.
- **Stage 9:** exact fetchback, queue/handoff reconciliation, recursive checklist audit, and root-footer update.

**Next bounded action:** Stage 2 orthogonal concept research on content-addressed policy manifests and trusted local registry/inventory provenance; no implementation.
