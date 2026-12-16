# CANONICAL-FEATURE-IO-001 — Stage 6 Dialectic Synthesis

Date: 2026-12-15
Run: 2 / Global Cycle 105 / Overwatch Module Cycle 104 / Turn 1
Worker: Checklist Worker 03 / MOD-OW2
Status: SYNTHESIS_COMPLETE; DESIGN_ONLY; NO_IMPLEMENTATION_OR_TESTS

## 1. Scope and preflight

One bounded objective: resolve the Stage 5 design tension between strict fail-closed validation and permissive partial-record handling. This is a continuation of CANONICAL-FEATURE-IO-001, not a new feature.

Atomic pointer: OW2-PTR-CANONICAL-FEATURE-IO-001 (registered in ISSUE_BLOCKER_POINTERS.md during this turn).
Blocker review:
- OW2-BLK-001 USER_DECISION_PENDING — NOT_RELEVANT to abstract contract synthesis; still blocks the separate MatchingGraphInputBoundary plan.
- OW2-BLK-002 USER_DECISION_PENDING — NOT_RELEVANT to this synthesis; still blocks the separate exhaustive-search cap.
- OW2-BLK-003 RESOLVED — prerequisite traceability; no further action required here.
- OW2-BLK-004 EVIDENCE_PENDING — NOT_RELEVANT; no user-run script evidence is used.
- OW2-BLK-005 NOT_RUN_OR_NOT_RECORDED — NOT_RELEVANT to this non-execution design turn; no test or CI claim is made.
- OW2-BLK-006 EXTERNAL_EVIDENCE_GATE — CONSTRAINS real/private data, annotation truth, training, empirical transfer, and production claims; none are asserted.
Decision: PROCEED_WITH_LIMITS for design synthesis only.

Inputs reviewed:
- Stage 3 formal decomposition (blob 4a655a2ba7a110e8c89437c190c23e4fefc4ff7f).
- Stage 4 test-only oracle and focused tests (blobs 2e38f5513e916e544c5b1b42d27ec557e38d435b and a4008a9427b817ccd05d8535711bbd972cbde596).
- Stage 5 adversarial review (blob 59f7b743380567cb89d6d0da4033cbe2b09eb8cf).
- Single-Feature Development and Canonical I/O Standard v0.1 (blob 5c99d873d3637edadfc733d88131f0e2cb3dd555).
- Current blocker register (blob 022a6fd9abe208e6c75dd4dc9b5e84ec17819d5a).

## 2. Competing positions

### Position A — strict fail-closed validation

Advantages:
- Simple safety invariant: malformed, unsupported, ambiguous, or incomplete records do not proceed.
- Reduces accidental promotion of unknowns into features, labels, splits, or evaluation truth.
- Easier to reason about for training and evaluation eligibility.

Costs:
- Can discard useful observations that are adequate for audit, provenance review, or debugging.
- Conflates “not safe for model use” with “not representable or inspectable.”
- Makes ingestion brittle when optional metadata is absent even though raw evidence can be preserved.

### Position B — permissive partial-record acceptance

Advantages:
- Preserves useful incomplete observations and their provenance.
- Supports source diagnostics, annotation review, missingness analysis, and audit displays.
- Avoids losing evidence solely because downstream eligibility has not been established.

Costs:
- A permissive record can become dangerous if a downstream consumer mistakes “parsed” for “eligible.”
- A boolean such as partial=true is not a strong enough boundary if the same object is accepted by every adapter.
- Missing dependency coverage, unresolved labels, or undeclared splits cannot be treated as harmless defaults.

## 3. Synthesis: separate representability from eligibility

The positions are not mutually exclusive when they govern different transitions. Adopt a typed, monotonic eligibility pipeline:

1. **RAW_EVIDENCE** — immutable source payload/reference plus retrieval context. No algorithm eligibility.
2. **AUDIT_RECORD** — safely parsed partial record with explicit missing/unknown/conflict states, provenance, and warnings. It may be inspected, displayed, searched, and used for audit/missingness analysis. It is never implicitly a model input.
3. **FEATURE_ELIGIBLE_RECORD** — a fully validated, version-supported, type/shape/unit-consistent record with a complete enough dependency/provenance envelope for its declared feature-processing purpose. Only this type may enter the algorithm projection.
4. **TRAIN_ELIGIBLE_RECORD** — feature-eligible record plus adjudicated/eligible target, declared split enum and assignment provenance, complete leakage-dependency coverage, and policy/authorization gates appropriate to the dataset. Training transforms are fit only on TRAIN records.
5. **EVAL_ELIGIBLE_RECORD** — feature-eligible held-out record plus independently established evaluation target/truth, frozen transform/model/config identities, predeclared metric policy, and valid evaluation provenance.

A record may advance only when the evidence required by the next transition is supplied and validated. No default, coercion, elapsed time, or successful parse can upgrade eligibility. Downgrades remain possible when new contradictory evidence appears.

## 4. Strict versus permissive decision table

| Condition | Audit representation | Feature projection | Training | Evaluation |
|---|---|---|---|---|
| Unknown optional field, raw value preserved | ACCEPT_WITH_WARNING | Ignore unless explicitly mapped | No automatic inclusion | No automatic inclusion |
| Missing required field / unsupported schema version | QUARANTINE or REJECT | REJECT | REJECT | REJECT |
| Ambiguous or type-incompatible Field-ID mapping | PRESERVE_CONFLICT | REJECT | REJECT | REJECT |
| Dependency coverage UNKNOWN/INCOMPLETE | ACCEPT_AS_AUDIT_ONLY | NOT_CERTIFIED where grouping is required | REJECT | REJECT |
| Empty dependency list with explicit complete-coverage attestation | ACCEPT | May proceed subject to other gates | May proceed subject to other gates | May proceed subject to other gates |
| Label UNKNOWN/MISSING/AMBIGUOUS/REJECTED | PRESERVE_EXACT_STATE | Input features only if target noninterference holds | REJECT as target | REJECT as ground truth |
| Label KNOWN but value/source/status inconsistent | PRESERVE_CONFLICT | Input projection must exclude target channel | REJECT | REJECT |
| Split absent/undeclared or assignment provenance missing | ACCEPT_AS_AUDIT_ONLY | Feature-only processing may be possible outside split-dependent workflows | REJECT | REJECT |
| Non-finite, malformed, out-of-range, or semantically incompatible typed value | PRESERVE_RAW + QUARANTINE | REJECT affected field/record per schema policy | REJECT | REJECT |
| Result lineage incomplete | Preserve result as unverified audit artifact | Not a certified result | Not applicable | Not a certified evaluation result |

An explicitly complete empty dependency inventory is distinct from an empty list whose completeness is unknown. The former can mean “no declared dependencies”; the latter means “independence not established.”

## 5. Required structural controls

- Use distinct schema/type variants or separate APIs for AUDIT_RECORD and FEATURE_ELIGIBLE_RECORD; do not rely only on a mutable eligibility boolean.
- The algorithm adapter accepts only FEATURE_ELIGIBLE_RECORD (or a narrower typed projection), never a generic audit record.
- Training and evaluation interfaces accept only their respective eligible record types.
- The audit/display path is read-only with respect to training labels, split assignment, and model-facing projections.
- Keep target/label values in a separate typed channel. Target-only mutation must not alter inference projection bytes or tensors.
- Dependency coverage must carry an explicit completeness state and provenance. A zero-edge graph is meaningful only when coverage is KNOWN_COMPLETE.
- Split assignment must use a declared enum and retain assignment method/version/provenance; equality of arbitrary strings is insufficient.
- Eligibility transitions must emit reason codes and evidence references; preserve prior states in append-only transition history.
- Result certification requires input digest, schema/feature version, algorithm/model artifact, code revision, dataset snapshot, adapter/configuration, runtime/environment, output digest, decision status, and determinism declaration.
- Canonical serialization must pin supported key/value types, numeric representation, Unicode handling, ordering, and rejection behavior before cross-language digest equality is claimed.

## 6. Decision and retained alternatives

**Selected design:** permissive ingestion for safe audit preservation, strict typed gates at every model-facing boundary.

This is not “permissive training.” Partial records are useful evidence but are not eligible examples. Strict rejection remains mandatory for unsupported schema versions, malformed required values, ambiguous mappings, semantic conflicts, and any attempt to cross an eligibility boundary without evidence.

Retained alternatives:
- A single strict record type may be acceptable for a narrowly scoped feature if no audit-only use case exists; it is not the default for this module.
- A feature-specific typed extension may replace a generic field when generic normalization would erase domain meaning.
- Quarantine may be implemented as a storage disposition or a distinct type, but must not be model-projectable.

## 7. Claim, limits, and falsifiers

### OW2-KNOW-023 — Representability and model eligibility must be separate typed boundaries

Claim: A robust canonical feature I/O pipeline can preserve safely parsed incomplete observations for audit without weakening training/evaluation validation, provided audit-only and model-eligible records are structurally separated and eligibility advances monotonically only on explicit evidence. Strict fail-closed behavior should govern model-facing transitions, while permissive partial acceptance is limited to non-model audit/display use.

Evidence class: DERIVATION + SYNTHESIS, grounded in Stage 3 contract definitions, Stage 5 static adversarial observations, and the project operating standard. No external empirical claim is made.

Assumptions: The implementation language/schema can enforce distinct record variants or adapter signatures; audit consumers can be kept separate from training/evaluation consumers; provenance and dependency-coverage status can be represented.

Counterevidence: If audit-only records can reach the algorithm adapter through an untyped path, if eligibility booleans can be forged or silently upgraded, or if the proposed types duplicate state without enforceable boundaries, the synthesis fails.

Falsifiers:
1. A partial AUDIT_RECORD can be passed to the training or inference adapter without an explicit validated conversion.
2. A missing/unknown dependency inventory is accepted as leakage-safe.
3. A label with UNKNOWN/AMBIGUOUS/REJECTED status becomes a training target by default.
4. An undeclared split string is accepted as a valid partition.
5. A target-only mutation changes the inference projection.
6. An eligibility upgrade occurs without a new evidence reference and transition reason.
7. Typed separation introduces semantic loss or material overhead without measurable benefit compared with a narrower feature-specific contract.

Status: UNPROMOTED; design synthesis only.

## 8. Next stage

Stage 7 — claim certification. Independently check whether this narrow claim is logically supported by the preceding artifacts, whether its scope is minimal, and whether the falsifiers are decisive. No production schema or adapter implementation in Stage 7. Stage 8 may then propose one smallest additive implementation adaptation, subject to the implementation gates and explicit scope.

## 9. Execution boundary

No code changed. No tests, CI, benchmark, Colab, GPU, dataset ingestion, training, Windows, game, account, provider, network, bridge, device, or actuation was used. No rights or real-data transfer is inferred.