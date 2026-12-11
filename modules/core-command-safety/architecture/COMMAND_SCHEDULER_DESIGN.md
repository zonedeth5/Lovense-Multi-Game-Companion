# Command Scheduler Design — v1.0

**Status:** DESIGN_DEFINED; implementation and tests NOT_RUN.  
**Task:** TASK-CORE-001-D.  
**Scope:** Shared transport-independent scheduler, including Stop admission and dispatch gates. Documentation only; no device commands are enabled.

## Responsibility and placement

`UI / game module → application service → typed intent → policy admission → bounded scheduler → shared adapter interface → Lovense LAN adapter`

The scheduler is the single bridge-session authority for queue capacity, ordering, command-ID deduplication, dispatch-time checks, cancellation, and uncertain-delivery state. Game modules and UI code never receive the adapter reference. The scheduler does not own transport, discovery, consent issuance, or physical-state claims.

## Admission and authorization

Only immutable v1 `ACTIVATE` and `FUNCTION_STOP` intents are accepted. Admission order: validate schema/kind/parameters; validate one explicit current target; validate and atomically consume the exact-action grant; validate session/fail-closed state and safety limits; apply duplicate/cooldown policy; apply Stop pre-emption and queue capacity; return a stable result and immutable admission receipt.

The receipt binds command ID, exact command binding, grant ID/digest, target snapshot identity/generation, and grant expiry. It is an internal admission record, not an authorization token or proof of human consent.

**Important:** consume the grant once at admission. Do not call `validateAndConsume` again at dispatch. Immediately before dispatch, revalidate the receipt against the immutable intent, grant expiry, current target snapshot/generation/freshness, bridge-session generation, and uncertainty latch. If any check fails, cancel without adapter invocation. Never silently retarget or reauthorize.

## Queue and priority

- Pending capacity is at most 32; in-flight work is tracked separately.
- Serialize dispatch: at most one adapter invocation per bridge session until cancellation/parallelism is independently established.
- Stop has highest scheduling priority at the next transport-safe opportunity.
- Stop may pre-empt queued ordinary work for the same exact target. Every pre-empted command gets terminal `CANCELLED / PREEMPTED_BY_STOP`.
- Stop never retargets another command and never bypasses target, authorization, schema, or fail-closed gates.
- If pre-emption does not make safe capacity, reject with `QUEUE_FULL`; never exceed the bound.
- FIFO within priority uses a monotonic enqueue sequence.
- Duplicate command IDs remain reserved for the bridge session, including terminal commands.
- Reconnect never restores or replays pending work.

Cooldown scope (global/per-target), Stop's interaction with activation cooldown, and duplicate-retention bound remain unresolved. Do not guess or change protected safety rules.

## Dispatch and outcomes

Select and mark the next item under synchronization, release the scheduler lock, revalidate receipt/target/session/expiry/latch immediately before adapter invocation, then call the typed adapter interface. Never hold a scheduler lock across network I/O. Normalize results as definitive pre-delivery failure, API acknowledgement, or ambiguous delivery.

A valid API acknowledgement is not physical completion. Timeout after a possible write, disconnect after dispatch, malformed/partial response, or any ambiguous outcome is `UNCERTAIN`. An adapter exception after invocation begins is ambiguous unless it proves no bytes could have been sent. Do not assume an in-flight HTTP request can be interrupted; Stop overtakes queued work only.

## Fail-closed recovery

`UNCERTAIN` sets a bridge-session-wide latch and blocks ordinary activation across all targets. No automatic retry, replay, or reconnect restoration is allowed. A new explicit user Stop action may create a new command with a new ID, exact-target grant, and fresh target validation; this is not a retry. Clearing the latch requires explicit user recovery, a re-established bridge session, fresh discovery, stale-queue cancellation, and presentation of the unresolved outcome. Reconnect alone does not clear it. The scheduler never reports `PHYSICALLY_STOPPED`.

## Time and session

Use monotonic time for target age, grant expiry, queue deadlines, cooldown, and elapsed time. Wall time is audit-only. Receipts and monotonic instants are process/session scoped; a new bridge session invalidates old receipts and pending intents. Queue-wait and adapter deadlines must be finite and centrally configured, but values remain unresolved until justified and tested.

## Required offline acceptance tests

1. Invalid/missing/unknown/stale/wildcard target and invalid/missing/mismatched/replayed grant rejection before adapter.
2. Grant consumed once at admission; dispatch revalidates receipt without consuming again.
3. Grant expiry or discovery-generation change while queued cancels without adapter invocation or retargeting.
4. Stop requires its own target and grant; Stop priority and same-target pre-emption yield explicit cancellation outcomes.
5. Queue capacity 32 never exceeded; FIFO within priority; duplicate IDs rejected across queued/dispatched/terminal states.
6. Activation bounds and Stop-only `timeSec=0` mapping.
7. Cooldown/deadline boundaries after policy scope/values are resolved.
8. API acknowledgement remains transport-level only.
9. Timeout/disconnect/malformed response after possible delivery sets uncertainty latch and blocks ordinary activation.
10. Reconnect never replays work or clears the latch; recovery requires explicit user action.
11. Concurrent submissions cannot exceed capacity or create multiple in-flight dispatches.
12. Adapter exceptions and shutdown fail closed.

Use synthetic fixtures and a mock adapter only. Retain exact commands, JDK, stdout/stderr, exit status, and source/test identities.

## Unresolved implementation gates

Cooldown scope and Stop interaction; finite queue/transport deadlines; adapter ability to prove pre-delivery failure; transport cancellation; command-ID retention bound; trusted UI/service grant issuer; durable/multi-process replay; actual mobile endpoint/TLS/pairing; physical Stop behavior.

## Evidence boundary

DEFINITION/DERIVATION only. This document does not prove implementation, concurrency correctness, transport behavior, or physical-device behavior.


## Implementation status — Run 1 / Global Cycle 68

- **Admission:** implemented in CORE-POL-007; exact target and single-use grant checked at admission; grant is not re-consumed at dispatch.
- **Dispatch gate:** CORE-POL-008.a implemented. The service's public dispatchNext method removes one queued command and routes it through CommandDispatchGate before invoking the typed adapter. pollNext is package-private.
- **Receipt:** includes a full-intent domain-separated length-prefixed SHA-256 binding digest. This is an unkeyed integrity checksum, not authentication or proof of human consent.
- **Dispatch validation order:** validate receipt structure and full-intent binding; retrieve and validate current target snapshot/freshness; re-read current bridge-session generation; check grant expiry at the exclusive boundary; invoke adapter. Provider/clock failures fail closed.
- **Offline evidence:** exact-commit CI run 48833476239, commit aabbbbe4abeb92120816e6522a8e749c2191376d, SUCCESS; 50 assertions / 8 dispatch scenarios. See tests/results/dispatch-revalidation-cycle68.txt.
- **Residual TOCTOU:** final session-generation read and adapter entry are not atomic. Live transport remains disabled until a shared lifecycle lock or adapter-side session-epoch check is designed and tested.
- **Outcome gap:** adapter exceptions and missing outcomes map to UNCERTAIN without retry; session-wide uncertainty latch, reconnect behavior, and explicit recovery are not yet implemented (CORE-POL-009).
- **Unresolved policy:** cooldown scope/values and queue/transport deadlines remain unresolved; do not infer defaults. One-in-flight concurrency and broader state-machine tests remain open.
- **Evidence class:** DEFINITION + UNIT_VERIFICATION on synthetic/offline fixtures. No live transport, bridge, game/account, or device behavior.
