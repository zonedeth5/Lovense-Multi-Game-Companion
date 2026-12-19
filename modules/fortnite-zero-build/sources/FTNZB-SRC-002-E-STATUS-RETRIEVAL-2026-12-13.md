# FTNZB-SRC-002.e — Production Health Retrieval Record

**Run:** Run 2 / Global Cycle 86 / Turn 1  
**Claim:** FTNZB-SRC-002-E-STATUS-001  
**Worker:** Unified Checklist Worker  
**Retrieval date:** 2026-12-13  
**Evidence classes:** OBSERVATION (retrieved public endpoint response); EXTERNAL (Overwolf endpoint semantics)  
**Disposition:** PARTIAL_RESULT; per-feature endpoint remains NOT_RETRIEVED; checklist parent remains unchecked.

## 1. Target endpoint attempt

- **Documented per-game endpoint:** https://game-events-status.overwolf.com/21216_prod.json
- **Intended scope:** Fortnite game ID 21216 production health, including per-feature states.
- **Attempt time:** 2026-12-13T23:36:52Z (UTC; container retrieval attempt).
- **Result:** DNS resolution failed in the execution environment: `URLError: [Errno -3] Temporary failure in name resolution`.
- **Independent web-reader attempts:** direct URL and a cache-busting query-string variant both returned an inaccessible-endpoint/internal error. No HTTP status, response headers, JSON body, or per-feature values were available.
- **Interpretation:** BLOCKED / NOT_RETRIEVED. No feature-level health is inferred.

## 2. Documented aggregate fallback endpoint

- **Endpoint:** https://game-events-status.overwolf.com/gamestatus_prod.json
- **Retrieval window:** 2026-12-13T23:37:31Z–2026-12-13T23:37:33Z (UTC; retrieval bracket recorded by the execution environment).
- **Source response:** public JSON response read through the web reader; page reported content type `application/json` and crawl date “today”.
- **Fortnite record as returned:**

```json
{
  "game_id": 21216,
  "name": "Fortnite Battle Royale",
  "state": 1,
  "issue_code": 101,
  "issue_reason": "Partial availability",
  "comment": null,
  "disabled": false,
  "disabled_electron": false,
  "is_vgep": false,
  "vgep_prefix": null,
  "min_gep_version": "319.3.4",
  "min_gep_version_electron": "319.3.4"
}
```

- **Source citation:** Overwolf public response, retrieved 2026-12-13; endpoint above.
- **Meaning:** this is an aggregate per-game production record, not a per-feature response. The response simultaneously contains `state=1` and `issue_code=101 / issue_reason=Partial availability`. Preserve the full tuple; do not reduce it to “fully green”. The documented status page defines state 1 as green and state 2 as yellow/partial, but the returned issue fields add an explicit partial-availability qualifier. The exact precedence/semantics of this combination are not explained by the inspected page.
- **Minimum version:** the endpoint lists 319.3.4 for Electron. The locally installed provider/runtime version remains NOT_RUN / UNKNOWN.

## 3. Acceptance and evidence boundary

- Aggregate public status retrieval: OBSERVED for the retrieval window above.
- Per-game endpoint body and per-feature health: NOT_RETRIEVED.
- Provider health for each required Zero Build feature: UNKNOWN.
- Local runtime version/client mapping/event delivery: NOT_RUN / NOT_AUTHORIZED.
- No game, account, Overwolf client, provider subscription, bridge, or device was accessed.
- No live use or device actuation is authorized or implied.
- The aggregate record does not satisfy the full FTNZB-SRC-002.e acceptance criterion. Keep its checkbox unchecked.

## 4. Follow-up questions / falsifiers

1. Retry the exact per-game endpoint from a network path that can resolve the host and preserve the complete response, retrieval time, and headers.
2. Determine from authoritative Overwolf documentation or clarification how `state=1` is to be interpreted when `issue_code=101` and `issue_reason="Partial availability"` are simultaneously present.
3. If the per-game response is available, inspect its feature/key records individually; do not infer a feature's status from the aggregate game record.
4. Compare the endpoint's minimum Electron GEP version 319.3.4 only against a separately authorized local version observation; do not infer local compatibility from the remote minimum.

## 5. Provenance

- Overwolf Developers, “Verifying events for your app”: https://dev.overwolf.com/ow-electron/live-game-data-gep/verifying-events-for-your-app/ (accessed 2026-12-13). Documents state codes, both endpoint patterns, and an approximately 10-minute status-update lag.
- Per-game production endpoint: https://game-events-status.overwolf.com/21216_prod.json (retrieval blocked as detailed above).
- Aggregate production endpoint: https://game-events-status.overwolf.com/gamestatus_prod.json (retrieval window recorded above).

This record is an observation of a public status response at a bounded time. It is not a durable uptime guarantee, per-feature health report, local runtime observation, policy approval, or empirical game-integration test.
