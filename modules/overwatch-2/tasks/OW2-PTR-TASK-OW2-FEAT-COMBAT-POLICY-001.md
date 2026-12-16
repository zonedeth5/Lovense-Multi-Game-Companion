# Task pointer — OW2-FEAT-003.a

- **Task:** TASK-OW2-FEAT-COMBAT-POLICY-001
- **Feature:** OW2-FEAT-003 — kill/assist/death candidates, policy-gated
- **Bounded slice:** classify already-normalized combat-event candidates for offline-only use; do not parse provider payloads or produce haptic/device intents.
- **Branch:** `ow2/match-session-lifecycle`
- **Source contract:** normalized event envelope v0.1 as consumed by existing offline feature reducers.
- **Accepted event types:** `combat.kill`, `combat.assist`, `combat.death`.
- **Recipient contract:** explicit `SELF_CONFIRMED` only can become `OFFLINE_CANDIDATE`; `OTHER` is excluded; `UNKNOWN` abstains.
- **Policy:** all outcomes retain `LIVE_DISABLED`; no source permission, publisher permission, event truth, output authorization, or actuation is inferred.
- **Privacy:** no player name, BattleTag, roster identity, or raw provider payload is accepted or emitted.
- **Preflight:** inherited six-blocker register review for this isolated synthetic contract — BLK-001 through BLK-005 NOT_RELEVANT to offline normalized classification; BLK-006 remains a hard gate on real/private data, annotation truth, live/provider transfer, and production claims. Decision: PROCEED_WITH_LIMITS. This pointer does not resolve any live-use gate.
- **Acceptance:** deterministic tests cover each supported event, other/unknown recipient, unsupported event, wrong game, schema/source/health/policy failure, missing evidence reference, malformed recipient scope, and identity-field non-emission.
- **Evidence class:** SIMULATION + DERIVATION; no empirical validation.
- **Dependencies:** exact GEP combat payload mapping and publisher policy clarification remain unresolved; neither is needed to implement this offline normalized classifier.
- **Next:** run exact branch GitHub Actions suite and verify all changed files by fetchback. Keep OW2-FEAT-003 parent open.
