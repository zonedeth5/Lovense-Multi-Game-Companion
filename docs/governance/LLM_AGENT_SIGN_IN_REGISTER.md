# LLM Agent Sign-In / Sign-Out Register

**Status:** Mandatory append-only operational register  
**Scope:** Every LLM/agent/worker turn on every module and branch in this repository.  
**Purpose:** Make ownership, active work, shared context consumption, and handoff visible across concurrent loops.

## Mandatory protocol

1. **Sign in before substantive work.** Append a row with a unique entry ID, stable agent/worker alias, run/global-cycle/module-cycle/turn, task and pointer, branch and known starting revision, UTC timestamp (or explicitly NOT_RECORDED), and status OPEN.
2. **Read the mandatory shared knowledge document and Atomic Read Map every turn.** Record the exact document revision/blob or state NOT_READ and stop substantive work until it is read.
3. **Record a compliance receipt** in the sign-in entry or linked handoff: constitution, module governance, task acceptance, blocker preflight, applicable safety gates, and one bounded action.
4. **Claim one bounded task.** Check the queue and active claims first. Do not duplicate an unexpired claim. If an active claim conflicts, coordinate through the queue/handoff rather than editing the same objective.
5. **Sign out after the turn.** Append a separate SIGN_OUT row referencing the sign-in ID; record outcome, artifacts/commit, tests actually run, unresolved blockers, next bounded action, and status COMPLETE, BLOCKED, or HANDOFF. Never rewrite the sign-in row.
6. **Interrupted turns remain OPEN.** A later worker may mark them STALE only after checking the queue/handoff and recording the reason. Never silently erase or reuse an entry.
7. **No personal secrets or sensitive personal data.** Use repository worker aliases, not legal names, emails, tokens, or account identifiers.

A sign-in is an ownership/coordination record, not evidence that tests passed, that work was completed, or that a user approved a product or policy decision.

## Append-only entries

| Entry ID | Event | Agent / worker alias | Run / global cycle / module cycle / turn | Task / pointer | Branch / starting revision | Timestamp | Shared knowledge + read-map revision | Compliance / bounded action | Outcome / artifacts / tests | Next action / status |
|---|---|---|---|---|---|---|---|---|---|---|
| SIGNIN-2026-12-16-OW2-GOV-001 | SIGN_IN | ChatGPT / Checklist Worker 03 (MOD-OW2) | Run 3 / Cycle 118 / Module cycle 117 / Turn 1 | GOV-LLM-COORD-001 / governance amendment; no existing pointer | community-development / starting commit UNKNOWN (contents API does not expose branch head) | 2026-12-16; time NOT_RECORDED | Shared knowledge document being initialized; Atomic Read Map revision a0f175e783afa4dfc974e9299385d966f55dc19c | OPENING; required foundation and task reconciliation in progress | NOT_YET_RECORDED | Complete mandatory reads, then implement only the requested sign-in/shared-knowledge governance amendment; OPEN |

## Sign-out entries

Append one row per completed/interrupted turn. Keep the original sign-in entry unchanged.


### Sign-in metadata correction and sign-out — 2026-12-16

| Entry ID | Event | References | Corrected run / global cycle / module cycle / turn | Read receipts | Outcome / artifacts / tests | Next action / status |
|---|---|---|---|---|---|---|
| SIGNIN-CORR-2026-12-16-OW2-GOV-001 | CORRECTION | SIGNIN-2026-12-16-OW2-GOV-001 | Run 3 / Cycle 119 / Module cycle 118 / Turn 1 | Constitution blob `30997c74d967e44928452b6bff6d5010cd786617`; shared knowledge blob `2d29d7153350194658297467be9362f1c6e1526d`; Atomic Read Map blob `396e6f9b7ff7964eac54d8db387843f285ed03ca`; module instructions blob `18fcfa79f28a99daf0bb77af2c3ff0dbeab42be7` | Initial sign-in row inherited stale cycle values from the root footer; corrected here after reconciling the Stage 3 artifact and current branch records. No earlier row rewritten. | Use corrected counters for this turn; CLOSED_METADATA_CORRECTION |
| SIGNOUT-2026-12-16-OW2-GOV-001 | SIGN_OUT | SIGNIN-2026-12-16-OW2-GOV-001 | Run 3 / Cycle 119 / Module cycle 118 / Turn 1 | Shared knowledge fully read; Atomic Read Map fully read; required constitution invariants #2/#3/#4/#12/#14 read; module instructions read. | Created `LLM_AGENT_SIGN_IN_REGISTER.md` and `SHARED_AGENT_KNOWLEDGE.md`; updated Atomic Read Map, OW2 AGENT_INSTRUCTIONS, task queue, handoff, and architecture audit. No product code changed. Tests/CI NOT_RUN. | Recursive checklist audit, then final root YAML update/readback; COMPLETE_PENDING_FINAL_PERSISTENCE |

| SIGNIN-2026-12-16-OW2-SRC005-STAGE4-001 | SIGN_IN | ChatGPT / Checklist Worker 03 (MOD-OW2) | Run 3 / Cycle 120 / Module cycle 119 / Turn 1 | TASK-OW2-SRC-005-REMEDIATION-001 / OW2-PTR-TASK-OW2-SRC-005-REMEDIATION-001 | community-development / starting commit NOT_EXPOSED_BY_FILE_FETCH | 2026-12-16; UTC time NOT_RECORDED | SHARED_AGENT_KNOWLEDGE.md blob 2d29d7153350194658297467be9362f1c6e1526d; ATOMIC_READ_MAP.md blob 396e6f9b7ff7964eac54d8db387843f285ed03ca | OPENING; constitution v1.3, module governance v1.0, current task/handoff/queue, blocker preflight, and safety gates to be reconciled; one bounded action: Stage 4 synthetic technical verification only | NOT_YET_RECORDED | OPEN |
| SIGNIN-2026-12-16-OW2-REPLAY-002-001 | SIGN_IN | ChatGPT / Checklist Worker 03 (MOD-OW2) | Run 3 / Cycle 119 / Module cycle 118 / Turn 1 | TASK-OW2-TEST-001-REPLAY-002 / pointer to be registered after fallback preflight | community-development / 07316af793f65f5941ab21e3626c53c74a750e6a | 2026-12-16; UTC time NOT_RECORDED | Shared knowledge and Atomic Read Map revisions to be read and recorded immediately after sign-in | OPENING; current handoff selects synthetic-only session-lifecycle reducer; fresh issue-specific blocker preflight required before implementation | NOT_YET_RECORDED | OPEN |


| Entry ID | Event | References | Corrected run / global cycle / module cycle / turn | Final status | Final verification |
|---|---|---|---|---|---|
| SIGNOUT-CLOSE-2026-12-16-OW2-GOV-001 | SIGN_OUT_CLOSURE | SIGNOUT-2026-12-16-OW2-GOV-001 | Run 3 / Cycle 119 / Module cycle 118 / Turn 1 | COMPLETE | Queue completion blob `94cb39009a3b095f81e1ccf584a2bb6ded5f2c29` fetched back; all changed governance paths read back; recursive checklist audit and final root footer are the remaining persistence steps. |
| SIGNIN-2026-12-16-OW2-REPLAY-002-001 | SHARED_READ_RECEIPT | ChatGPT / Checklist Worker 03 (MOD-OW2) | Run 3 / Cycle 119 / Module cycle 118 / Turn 1 | TASK-OW2-TEST-001-REPLAY-002 | community-development / starting revision 07316af793f65f5941ab21e3626c53c74a750e6a | 2026-12-16 | Shared knowledge blob 2d29d7153350194658297467be9362f1c6e1526d; Atomic Read Map blob 396e6f9b7ff7964eac54d8db387843f285ed03ca; complete text read after sign-in | PASS; shared knowledge GK-001..GK-005 read; turn-open protocol and nine-stage rules read | READ_COMPLETE | Proceed to task-specific governance, queue, checklist and blocker preflight |
| SHARED_READ_RECEIPT-2026-12-16-OW2-SRC005-STAGE4-001 | SHARED_READ_RECEIPT | SIGNIN-2026-12-16-OW2-SRC005-STAGE4-001 | Run 3 / Cycle 120 / Module cycle 119 / Turn 1 | Constitution v1.3 blob `30997c74d967e44928452b6bff6d5010cd786617`; module governance v1.0 blob `3644d8a5780838f58139512e09662043c1ee7ff8`; agent instructions blob `18fcfa79f28a99daf0bb77af2c3ff0dbeab42be7`; task handoff blob `7295c92c386d6eb446438e17e0021511ec647757`; queue blob `94cb39009a3b095f81e1ccf584a2bb6ded5f2c29`; checklist blob `d22ccf827be82f778f2796341a2c8886e8e2f56c`; blocker register blob `022a6fd9abe208e6c75dd4dc9b5e84ec17819d5a`; Stage 1 plan blob `a62792a5a53f18c9cf55bd4c38df7c7c3263cb59`; Stage 3 derivation blob `1ba3871c38f8cf2a9d7b5b323b2fe8baeb5eee20`; adapter blob `ad9c5583e9271ec6beb15ad5a02b279a2d253017`; tests blob `9615c34e30a5384f88ad08e41ac8657f1c302e61` | Shared knowledge blob `2d29d7153350194658297467be9362f1c6e1526d` and Atomic Read Map blob `396e6f9b7ff7964eac54d8db387843f285ed03ca` fully read. Foundation v1.3; module governance v1.0; nine-stage protocol; TDD skill and writing-good-tests reference read. Blockers: BLK-001/002/004/005 NOT_RELEVANT; BLK-003 RESOLVED; BLK-006 remains external gate. One bounded action: Stage 4 synthetic technical verification only. | READ_COMPLETE; exact branch blobs checked; no implementation or asset use | Proceed with Stage 4 deterministic synthetic verification; no real assets or product integration |

| SIGNOUT-2026-12-16-OW2-REPLAY-002-001 | SIGN_OUT | SIGNIN-2026-12-16-OW2-REPLAY-002-001 | Run 3 / Global Cycle 119 / Module cycle 118 / Turn 1 | Shared knowledge blob 2d29d7153350194658297467be9362f1c6e1526d; Atomic Read Map blob 396e6f9b7ff7964eac54d8db387843f285ed03ca; STATE_CONSTITUTION v1.3 blob 30997c74d967e44928452b6bff6d5010cd786617; module governance v1.0; blocker preflight pointer OW2-PTR-TASK-OW2-TEST-001-REPLAY-002 | Implemented offline session lifecycle reducer; 13 lifecycle + 9 replay tests pass; replay-to-reducer integration passes; py_compile exit 0; exact local/Git blob matches verified. No live game/provider/account/network/bridge/device or real assets. | Next: deterministic read-only session-context snapshot API; COMPLETE_LOCALLY |
