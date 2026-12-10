# Command Intent Contract — Draft v0.1

**Status:** PROPOSED; not implemented or tested.  
**Objective:** CORE-CMD-SAFETY.  
**Scope:** Transport-independent contract definition. This draft is an input to TASK-CORE-001-A, not a completed acceptance result.

## Intent shape (conceptual)

- schema_version: explicit supported version
- command_id: unique idempotency key
- kind: one of the declared command kinds, including STOP
- target: exactly one toy identifier
- target_snapshot: discovery generation and observed-at/expiry metadata
- authorization: explicit user action reference bound to command and target
- parameters: command-kind-specific typed values
- created_at: monotonic/wall-clock semantics to be specified by implementation

No wildcard, null, empty, omitted, or all-toys target is valid.

## Target validation

Accept only when target ID is non-empty, not wildcard, present in the current validated discovery snapshot, and snapshot freshness has not expired. Unknown, stale, mismatched-generation, missing, and malformed target records are rejected before queueing or dispatch.

## Stop semantics

General Stop intent maps to Lovense Standard API Function action Stop, timeSec 0, apiVer 1, and explicit toy ID. The zero value is a Stop-only protocol sentinel, not an activation duration. PatternV2 Stop remains a separate operation and is not the generic emergency-stop mapping.

Stop priority pre-empts queued ordinary work and requests cancellation/pre-emption of in-flight ordinary work to the extent supported by the transport. Do not guarantee interruption without empirical evidence. Consent and explicit target validation remain mandatory.

## Result model

Candidate outcomes: REJECTED, ACCEPTED, QUEUED, DISPATCHED, API_ACKNOWLEDGED, UNCERTAIN, FAILED. API_ACKNOWLEDGED means only that the API/transport acknowledged receipt. It does not imply physical stop. Timeout, disconnect, malformed response, or ambiguous delivery becomes UNCERTAIN and activates the fail-closed latch.

## Unresolved design decisions

- Concrete language types and serialization boundary.
- Discovery generation source and expiry policy.
- Authorization token/reference type and replay protection.
- Monotonic clock representation and clock-skew handling.
- Queue pre-emption/cancellation behavior when transport cannot interrupt an in-flight request.
- Recovery UX and exact user intervention required to clear uncertainty.

## Acceptance gate

This draft becomes an accepted contract only after TASK-CORE-001-A review resolves the above decisions and the user/project constraints are represented without weakening safety. Offline validator implementation and tests are a separate task.
