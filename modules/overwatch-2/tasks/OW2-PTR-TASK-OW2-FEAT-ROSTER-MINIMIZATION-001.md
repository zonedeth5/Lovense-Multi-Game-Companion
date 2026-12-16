# Task pointer — OW2-FEAT-004.a

- **Task:** TASK-OW2-FEAT-ROSTER-MINIMIZATION-001
- **Feature:** OW2-FEAT-004 — roster handling and identifier minimization
- **Bounded slice:** project only an already-normalized aggregate `player_count` from a synthetic/offline `roster.snapshot` envelope. Never inspect, copy, transform, hash, persist, or emit per-player roster entries or identifiers.
- **Branch:** `ow2/match-session-lifecycle`
- **Contract:** normalized event envelope schema `0.1`; exact field `payload.player_count` is a non-negative integer, excluding booleans. Missing count remains UNKNOWN. Malformed count abstains.
- **Output:** aggregate count/status, minimal source adapter/version/evidence provenance, `LIVE_DISABLED`; no event payload, event ID, timestamp, player name, BattleTag, account ID, player ID, team assignment, or roster-member collection.
- **Policy basis:** module policy assessment says roster/player identifiers are R3 REVIEW_REQUIRED / EXCLUDE_FROM_LIVE and recommends minimizing identifiers in offline schemas. This slice is synthetic-only and makes no live-use or publisher-permission claim.
- **Preflight:** BLK-001/002/004/005 do not govern this bounded privacy projection; BLK-003 is resolved for its separate pipeline traceability scope; BLK-006 remains a hard gate on real/private data, annotation truth, transfer, and production claims. PROCEED_WITH_LIMITS for synthetic-only work.
- **Acceptance:** deterministic tests for valid aggregate count, zero, missing/unknown, boolean rejection, negative/non-integer rejection, unsupported event/schema/game/source/health/live disposition, missing provenance, malformed payload, and proof that identity-bearing roster members are not surfaced or inspected.
- **Evidence class:** SIMULATION + DERIVATION; no empirical validation.
- **Next:** implement pure projection after tests are committed; run focused and full GitHub Actions checks; exact-fetchback all artifacts; keep parent OW2-FEAT-004 open.
