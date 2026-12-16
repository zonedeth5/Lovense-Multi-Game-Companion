# CANONICAL-FEATURE-IO-001 — Stage 7 Claim Certification

Date: 2026-12-15
Run: 2 / Global Cycle 106 / Overwatch Module Cycle 105 / Turn 1
Worker: Checklist Worker 03 / MOD-OW2
Stage: 7 of 9 — Claim certification
Status: CERTIFICATION_REVIEW_COMPLETE; CLAIM_NARROWED; UNPROMOTED; NO_IMPLEMENTATION

## 1. Turn-open compliance and preflight

- Constitution: `STATE_CONSTITUTION.md` v1.3, blob `30997c74d967e44928452b6bff6d5010cd786617`; Sections 2–4, 7–9, 12 and 14 inspected.
- Atomic read map: `docs/governance/ATOMIC_READ_MAP.md`, blob `a0f175e783afa4dfc974e9299385d966f55dc19c`; nine-stage protocol and blocker/promotion overlays inspected.
- Module governance: `MODULE_PRIMARY_GOVERNANCE.md` v1.0, blob `3644d8a5780838f58139512e09662043c1ee7ff8`; protected.
- Agent instructions: blob `7e15054490893e5cfe1e0eef229c37f41e037069`.
- Operating standard: `docs/governance/SINGLE_FEATURE_IO_OPERATING_STANDARD_v0.1.md`, blob `5c99d873d3637edadfc733d88131f0e2cb3dd555`.
- Stage 6 synthesis: `research/CANONICAL-FEATURE-IO-STAGE6-DIALECTIC-SYNTHESIS-2026-12-15.md`; Stage 5 adversarial review and Stage 3/4 references retained.
- Blocker register: `modules/overwatch-2/ledgers/BLOCKER_REGISTER.md`, blob `022a6fd9abe208e6c75dd4dc9b5e84ec17819d5a`.
- Atomic pointer: `OW2-PTR-CANONICAL-FEATURE-IO-001`; blocker status rechecked: BLK-003 RESOLVED; BLK-006 remains an external-evidence gate. BLK-001/002 user decisions concern separate matching work; BLK-004 read-only evidence and BLK-005 matching-oracle execution are not relevant to this static certification.
- Decision: PROCEED_WITH_LIMITS for repository-based logical certification only. No implementation, tests, or real-data inference.

## 2. Claim under review

`OW2-KNOW-023` says that a robust pipeline can preserve safely parsed incomplete observations for audit without weakening training/evaluation validation, if audit-only and model-eligible records are structurally separated and eligibility advances monotonically only on explicit evidence; strict fail-closed rules apply to model-facing transitions.

## 3. Independent challenge

### Supported core

The narrow separation principle is logically supported as a design invariant by:
- Stage 3's separation of source evidence, canonical records, targets, algorithm projections, and results;
- Stage 5's identified false-certification paths involving incomplete dependency coverage, undeclared splits, inconsistent label state/value, and incomplete result lineage;
- Stage 6's comparison of audit preservation against strict model-facing admission; and
- the operating standard's requirements to preserve raw source evidence, keep targets separate, preserve unknown states, and fail closed on malformed/unsupported input.

A partial record can be valuable for provenance, missingness, and audit without being valid model input. The critical property is not the label assigned to the record, but whether every consumer boundary enforces the permitted use.

### Necessary correction 1 — “monotonic eligibility” is imprecise

Eligibility cannot be assumed to increase monotonically over the record's lifetime. New contradictory evidence, revoked authorization, discovered leakage, or a corrected label may require downgrading or revoking eligibility.

Correct invariant: eligibility grants require explicit evidence and a reasoned transition; revocations/downgrades must also be explicit, append-only, and auditable. Historical transition records are monotonic in history preservation, not necessarily in eligibility level.

### Necessary correction 2 — five states are not necessarily a linear chain

`TRAIN_ELIGIBLE_RECORD` and `EVAL_ELIGIBLE_RECORD` are purpose-specific branches from a feature-eligible representation, not necessarily successive states in a single pipeline. A record may be eligible for feature inspection/inference but not training; training and evaluation eligibility have different target/split requirements. The proposed five names are useful conceptual categories, not a required universal serialized enum or five distinct heap objects.

### Necessary correction 3 — structural separation need not mean one implementation technique

Distinct types or APIs are a strong option, but the claim should not require nominal types in every language. Enforced capability boundaries, immutable wrappers, validated constructors, separate adapters, or equivalent controls can satisfy the invariant if unauthorized flows are demonstrably rejected. A mutable boolean by itself is insufficient.

### Necessary correction 4 — “safely parsed” requires a narrow definition

Parsing success alone is not enough. Audit representation must preserve raw evidence/reference, parser/schema version, field-level unknown/missing/conflict states, and parse warnings. Unsupported encodings or unsafe payloads may require quarantine rather than normal audit display.

## 4. Minimal corrected claim

**OW2-KNOW-023-CERTIFIED-SCOPE (rewording for future use; original entry preserved):**

A canonical feature I/O system should distinguish records retained for audit from records admitted to model-facing processing. Audit retention may preserve incomplete observations with explicit provenance and uncertainty, but every model-facing boundary must enforce an explicit, purpose-specific eligibility decision based on validated schema/semantics, dependency coverage, target/split requirements where applicable, and evidence lineage. Eligibility grants and revocations must be reasoned and auditable. The implementation may use distinct types, APIs, constructors, or equivalent enforceable controls; no single five-state linear representation is mandated.

## 5. Falsifier review

The original falsifiers are directionally appropriate. Refine the decisive checks:

1. **Audit-to-model escape:** A partial/audit-only record reaches an algorithm, training, or evaluation adapter without an explicit validated admission.
2. **Incomplete dependency certification:** UNKNOWN/INCOMPLETE dependency coverage is treated as proof of independence or leakage safety.
3. **Target-state collapse:** UNKNOWN, AMBIGUOUS, MISSING, or REJECTED target state is silently converted into an eligible target.
4. **Split ambiguity:** Undeclared, conflicting, or provenance-free split assignment is accepted in a split-dependent operation.
5. **Target noninterference failure:** Changing target-only information changes the inference projection.
6. **Untraceable eligibility:** Grant or revocation has no evidence reference, policy/version, actor/process, or reason code.
7. **Revocation failure:** A previously eligible record remains usable after contradictory evidence invalidates a prerequisite.
8. **Audit path side effect:** Merely inspecting/displaying an audit record mutates training labels, split assignment, or model-facing projections.
9. **Unjustified complexity:** The selected enforcement mechanism adds semantic duplication or material overhead without improving rejection guarantees over a simpler enforceable boundary.

## 6. Certification disposition

| Gate | Assessment |
|---|---|
| Provenance / lineage | PASS for repository derivation scope |
| Claim class / method | PASS — DERIVATION + SYNTHESIS |
| Scope minimality | CONDITIONAL — original wording too prescriptive; narrowed wording above is preferable |
| Assumptions | PASS when enforcement and consumer isolation are explicit |
| Counterevidence | Addressed by correction to revocation and branch semantics |
| Falsifiers | PASS after refinement |
| Reproducibility | NOT_APPLICABLE to this logical review; no experiment performed |
| Empirical validation | NOT_ESTABLISHED |
| Safety / rights / transfer | NOT_ESTABLISHED; existing gates remain |
| Promotion gate | NOT_PASSED |

**Disposition:** CERTIFIED FOR BOUNDED DESIGN USE ONLY AFTER THE NARROWING ABOVE; original wording retained as historical, UNPROMOTED. This is not a universal theorem that nominal types are always required, nor evidence of a production implementation's safety. Do not add to the promoted-claims ledger.

## 7. Knowledge accounting

- One existing claim assessed: `OW2-KNOW-023`.
- New claim this turn: `NO_NEW_CLAIM`; this turn certifies/narrows an existing claim rather than introducing a second scientific claim.
- Adaptation `ADAPT-OW2-028`: remains PROPOSED; revise its language to reflect purpose-specific branches and explicit revocation. No implementation authorization is created.

## 8. Architecture overhead

Static inference only: separate consumer gates and explicit transition history add schema/API and validation complexity, but may prevent audit data from being accidentally consumed as model input. A five-state linear enum could add unnecessary coupling; prefer purpose-specific predicates at adapter boundaries. Runtime, memory, latency, and maintenance overhead are NOT_MEASURED. No runtime hop is proposed.

## 9. Next stage

Stage 8 — Architecture adaptation. Propose the smallest additive design-only adaptation for one representative canonical record/adapter, reflecting the narrowed claim. Do not implement unless the exact task and implementation gates independently authorize it. No production code or tests in this certification turn.

## 10. Execution boundary

No code changed; no tests, CI, benchmarks, Colab, GPU, real/private dataset, annotation adjudication, training, or live game/provider/account/network/bridge/device operation. Rights remain UNKNOWN / DEFERRED.
