# Overwatch 2 Blocker Register

Status: ACTIVE REGISTER — Run 2 / Global Cycle 96 / Turn 22.
Purpose: make unresolved dependencies visible, owned, evidence-linked, and independently processable. A blocker is not cleared by elapsed time, adjacent progress, or an unverified status report.

## Processing contract

For each blocker, preserve a stable ID and record: scope, severity/priority, affected acceptance criteria, dependency, owner, evidence required, next bounded action, status, resolution evidence, and closure reviewer.
Process one blocker per dedicated bounded turn. A blocker may be RESOLVED, DEFERRED_WITH_REASON, or REJECTED_AS_NOT_A_BLOCKER; never silently delete it. Re-open if new evidence invalidates closure.
Do not block independent safe work merely because a separate decision is pending. Do not bypass a blocker to claim completion.

## Active blockers

| ID | Blocker | Priority | Status | Evidence required | Next bounded action |
|---|---|---:|---|---|---|
| OW2-BLK-001 | Corrected MatchingGraphInputBoundary implementation plan lacks explicit user approval. | P1 | USER_DECISION_PENDING | Explicit user approval or requested revisions; exact plan blob remains ab0d597b620a5126808423bf6b9a7fb0ec8424c8. | Ask for/record plan decision; no implementation before approval. |
| OW2-BLK-002 | Proposed 6×6 exhaustive-search cap lacks explicit user approval and performance evidence. | P1 | USER_DECISION_PENDING | Explicit decision on cap or alternative; combinatorial count is not a runtime bound. | Obtain separate cap decision; retain alternatives until resolved. |
| OW2-BLK-003 | OW2-PAIR-001.c/.d/.e prerequisite traceability is not reconciled against the active f3/f4 work. | P1 | OPEN | Exact source checklist rows, artifact IDs, dependency links, and acceptance evidence. | Reconcile one prerequisite chain and update checklist/handoff. |
| OW2-BLK-004 | User-reported read-only script execution has no captured command, output, exit code, or artifact identity in the repository record. | P2 | EVIDENCE_PENDING | User-provided or repository-stored read-only run result; do not infer write capability or implementation. | Request/import the exact read-only result and classify what it verified. |
| OW2-BLK-005 | Committed matching-oracle script execution and exact committed-revision test evidence remain unverified. | P1 | NOT_RUN_OR_NOT_RECORDED | Exact commit/file identity, raw case results, test command, exit status, environment, and reproducible fetchback. | Inspect test harness and run only the authorized offline/synthetic verification after plan gate is satisfied. |
| OW2-BLK-006 | Annotation truth / metric policy and real-data transfer remain unestablished. | P1 | EXTERNAL_EVIDENCE_GATE | Authorized annotation policy, provenance, truth adjudication, and predeclared evaluation protocol. | Keep project/production promotion blocked; document exact evidence needed without using real/private data. |

## Closure rules

- User-decision blockers require an explicit user decision; a worker cannot self-approve them.
- Evidence blockers require inspectable artifacts and exact identities, not narrative claims.
- Safety/rights status remains UNKNOWN / DEFERRED unless independently established; this register grants no rights or live-use authorization.
- Stage 9 recursive audit must verify blocker IDs, status transitions, evidence links, and absence of orphaned/open blockers marked complete.

## Turn 22 disposition

- Inventory created from the current root footer and Turn 21 handoff.
- No blocker resolved by this inventory.
- Read-only script execution is recorded as USER_REPORTED / EVIDENCE_PENDING; no repository write or implementation is inferred.
- Next dedicated blocker-processing turn: OW2-BLK-003 prerequisite traceability, unless a higher-priority user decision or new evidence changes the queue.
