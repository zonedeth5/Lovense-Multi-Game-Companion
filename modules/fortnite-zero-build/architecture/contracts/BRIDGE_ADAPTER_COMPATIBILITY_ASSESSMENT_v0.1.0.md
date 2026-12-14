# Fortnite Zero Build — Shared Bridge Adapter Compatibility Gap Assessment

**Record:** FTNZB-ARCH-006.a  
**Version:** 0.1.0  
**Status:** PARTIAL — ARCHITECTURAL BOUNDARIES REVIEWED; SHARED ADAPTER COMPATIBILITY BLOCKED  
**Scope:** Offline contract-to-contract review only; Fortnite Battle Royale Zero Build  
**Evidence:** DEFINITION + DERIVATION + REPOSITORY OBSERVATION  
**Parent:** FTNZB-ARCH-006 — Verify shared bridge adapter compatibility  
**Hard prerequisite:** TASK-CORE-002 — shared versioned bridge adapter boundary

## 1. Executive finding

The current Fortnite observation contracts and core command-intent contract are **architecturally separable**, but end-to-end adapter compatibility is **not established**.

The Fortnite side defines provider observations, lifecycle/provenance, normalized event meaning, and conservative ordering. The available core contract defines a typed, explicitly authorized command intent and a single shared Lovense LAN adapter boundary. These are different semantic layers and must remain separate.

The repository does not yet contain the completed TASK-CORE-002 shared adapter interface, mock adapter, normalized adapter error model, or compatibility tests. The queue still marks TASK-CORE-002 READY with TASK-CORE-001-D as a prerequisite. Therefore this assessment cannot verify method signatures, serialization, capability negotiation, session binding, or adapter result compatibility. No adapter or live compatibility claim is made.

## 2. Inspected contract baseline

| Artifact | Version / repository identity | Responsibility |
|---|---|---|
| `PROVIDER_LIFECYCLE_CONTRACT.md` | v1.0.0; blob `a98d398364416789d782660ed7693f3aa872b912` | Provider availability, feature subscription, transport connection, and observation freshness are independent dimensions. |
| `RAW_OBSERVATION_PROVENANCE_SCHEMA_v1.0.md` | v1.0.0; blob `f584efe32da6cd31bc879146856a42acb5bd8893` | Immutable metadata-only observation provenance; provider and adapter versions distinct; policy/retention separate; raw payload and identifiers excluded. |
| `NORMALIZED_EVENT_ENVELOPE_v1.0.md` | v1.0.0; blob `0724ea6601cf4e5e82ae93cc3cd5fbe4a2810fa4` | Stable normalized observation/event record; policy, consent, authorization, and bridge acceptance remain independent authorities. |
| `ZERO_BUILD_EVENT_TAXONOMY_v1.0.0.md` | v1.0.0; blob `720b688ca1b4607775a518a3170ccf962eda6f52` | Zero Build-only event semantics and abstention; candidates are not automatic bridge commands. |
| `EVENT_ORDERING_DEDUP_BUFFER_CONTRACT_v1.0.0.md` | v1.0.0; blob `7e4de555a356d6432443b6af791ab66e203956ab` | Local ingestion order, identity-based idempotency, timestamp uncertainty, bounded transient buffering, and fail-closed gap handling. |
| Core `COMMAND_INTENT_CONTRACT.md` | v1.0; blob `83ac1aba98792917e055e102050ce4b3537ea147` | Typed command intent, exact target, explicit single-use authorization, scheduler admission, shared adapter boundary, normalized outcomes, and uncertain-delivery recovery. |
| Core `architecture/OVERVIEW.md` | current; blob `0fd3ac6b158c439d35ba95c52cd69cef60d2e638` | Dependency direction from module event source through application service, policy, scheduler, shared adapter, and phone bridge. |

These are repository contract identities, not evidence of runtime implementation or live compatibility.

## 3. Compatibility matrix

| Boundary | Current contract evidence | Assessment | Required invariant / missing proof |
|---|---|---|---|
| Provider observation vs bridge transport | Fortnite lifecycle and source contracts describe provider state and observation metadata only. | COMPATIBLE BY SEPARATION | Provider status must never be treated as bridge-session or device availability. |
| Observation provenance vs command identity | Provenance uses immutable `observation_id`; core intent uses a distinct `command_id` and authorization grant. | COMPATIBLE BY SEPARATION | Never reuse observation IDs as command IDs or authorization tokens. |
| Normalized event vs command intent | Event envelope defines event meaning; core contract defines actionable command intent. | NOT AN EQUIVALENCE | An event cannot be cast directly into an intent. A separate approved application-service mapping is missing. |
| Zero Build event taxonomy vs command kind | Taxonomy explicitly says semantic candidates are not automatic bridge commands. Core v1 command kinds are only `ACTIVATE` and `FUNCTION_STOP`. | PARTIAL / MAPPING UNDEFINED | No implicit event-to-actuation mapping or new command kind is authorized by these documents. |
| Consent and authorization | Event envelope references independent consent/authorization; core requires an exact-intent, exact-target, single-use grant from a trusted user action. | CORE GATE DEFINED; MODULE WIRING UNVERIFIED | Module must not mint, broaden, reuse, or consume grants. Trusted application service owns grant issuance and policy admission. |
| Target selection | Core requires exactly one current target bound to a validated discovery snapshot and bridge generation. Fortnite event records contain no authority to select a device. | COMPATIBLE BY SEPARATION | Game/provider fields must never select, infer, or retarget a Lovense target. |
| Bridge/session lifecycle | Core overview and command contract distinguish bridge session, discovery, queue, transport, and physical observation. Fortnite lifecycle has provider/feature/transport/freshness dimensions. | SEMANTICALLY DISTINCT | Separate state machines; no provider-generation-to-bridge-generation substitution. Explicit cross-boundary binding must be defined by TASK-CORE-002 / application service. |
| Error and health mapping | Fortnite provider health states and observation freshness are source-side. Core command lifecycle includes REJECTED, ACCEPTED, QUEUED, DISPATCHED, API_ACKNOWLEDGED, UNCERTAIN, FAILED, CANCELLED. | UNVERIFIED | Shared adapter must define typed errors and normalized outcomes; provider degradation must not be reported as bridge failure or command rejection without evidence. |
| Ordering and retries | Fortnite ARCH-005 prohibits invented delivery guarantees, event-time ordering, and automatic replay. Core prohibits automatic command replay after uncertain delivery. | COMPATIBLE PRINCIPLE | Preserve each subsystem's independent idempotency and recovery rules; no cross-domain retry/replay assumption. |
| Stop and safety authority | Core contract owns explicit-target Function Stop, priority, authorization, and uncertainty latch. | CORE-OWNED; MODULE MUST NOT BYPASS | No module-owned Stop, direct device transport, broadcast target, or safety override. |
| Adapter interface / mock / compatibility suite | TASK-CORE-002 is READY, dependent on TASK-CORE-001-D COMPLETE; no completed shared adapter contract was found in the inspected handoff/queue baseline. | BLOCKED / NOT_AVAILABLE | No method signatures, transport request/result types, capability contract, mock adapter, or executable compatibility suite available to compare. |

## 4. Required adapter contract inputs before full verification

TASK-CORE-002 must provide a versioned, inspectable contract for at least:

1. Typed adapter request and response types, with strict schema/version behavior.
2. Adapter lifecycle and bridge-session generation ownership.
3. Capability/discovery snapshot binding and target identity handoff.
4. Explicit distinction between admission, dispatch, protocol acknowledgement, uncertain delivery, and physical observation.
5. Stable normalized error/rejection categories, including definitive failure versus ambiguous delivery.
6. Cancellation semantics and explicit statement where in-flight cancellation is unsupported.
7. Mock adapter implementing the same interface as the eventual adapter.
8. Compatibility and fail-closed tests, including unknown versions, stale session/snapshot, malformed result, timeout after possible write, and adapter exceptions.
9. No module-owned transport; the single shared bridge remains the only device communication boundary.

## 5. Required Fortnite-side integration constraints

When TASK-CORE-002 becomes available, re-evaluate the following without weakening current contracts:

- Provider lifecycle, provenance, normalized event, and bridge session remain separate authorities.
- Unknown provider version, stale/unknown mode evidence, invalid provenance, unknown policy, or unsupported event schema abstains before any application-service mapping.
- A normalized event is not authorization and does not itself create a command.
- Any future event-to-intent mapping requires its own versioned contract, explicit user-approved behavior, policy disposition, trusted authorization flow, and offline tests.
- The module never receives direct adapter/device transport access and cannot supply arbitrary target identifiers.
- Only the core scheduler may dispatch typed intents after all current target, grant, safety, queue, and session checks.
- Uncertain delivery is not success, is not retried automatically, and preserves the core fail-closed latch.
- API acknowledgement is not physical completion.

## 6. Acceptance plan for the blocked parent

Full FTNZB-ARCH-006 verification remains blocked until TASK-CORE-002 is complete and its exact artifacts are fetched. Then:

1. Pin the shared adapter contract version and blob identity.
2. Update this matrix against actual interface types and semantics; preserve this v0.1.0 assessment as history.
3. Define a separate versioned Fortnite application-service mapping only if the user-approved feature design requires one.
4. Add mock-based offline contract tests proving accepted/rejected event-to-intent boundaries, target/session separation, exact authorization binding, normalized errors, and uncertain-delivery handling.
5. Retain raw per-case outputs and exact source/test blob identities.
6. Confirm no direct module transport or safety bypass exists by static inspection and tests.
7. Fetch back all artifacts and perform the full recursive checklist audit.
8. Keep all live bridge/device verification NOT_RUN until the specific joint-verification approval gate is satisfied.

## 7. Evidence, limitations, and disposition

- **VERIFIED:** listed source contracts and core overview were fetched from `community-development`; their exact blob identities are recorded above.
- **DEFINITION:** this matrix distinguishes observation semantics from command/transport semantics.
- **DERIVATION:** separation is required by the module taxonomy, event envelope, and core command-intent boundary.
- **NOT_FOUND_IN_INSPECTED_BASELINE:** completed TASK-CORE-002 adapter contract/mock/error model/compatibility suite.
- **NOT_RUN:** adapter implementation, mock invocation, compatibility tests, provider subscription, game/account/network/bridge/device operations, and live verification.
- **UNKNOWN / DEFERRED:** rights and live-use policy remain deferred per user instruction; no clearance or live permission is inferred.
- **Measured overhead:** NOT_MEASURED; this documentation-only assessment adds no runtime stage, copy, queue, network call, bridge hop, or device path.
- **Disposition:** FTNZB-ARCH-006.a may be accepted as a completed gap-assessment child after exact readback. FTNZB-ARCH-006 remains OPEN / BLOCKED pending TASK-CORE-002 and subsequent mock-based compatibility evidence.
