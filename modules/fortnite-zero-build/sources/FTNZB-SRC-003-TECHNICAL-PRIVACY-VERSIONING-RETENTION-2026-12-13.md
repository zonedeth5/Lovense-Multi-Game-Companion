# Fortnite Zero Build — Technical Privacy, Versioning, Retention, and Limitations

**Task:** FTNZB-SRC-003-TECH-001  
**Parent:** FTNZB-SRC-003  
**Run / global cycle / turn:** Run 2 / Global Cycle 87 / Turn 1  
**Retrieval date:** 2026-12-13  
**Scope:** Technical assessment only; Fortnite Battle Royale Zero Build and the documented Overwolf GEP interface.  
**Evidence:** EXTERNAL for provider documentation; DERIVATION for project recommendations; no runtime observation or empirical validation.  
**Rights status:** UNKNOWN / DEFERRED per explicit user instruction. No licensing, ownership, permission, or clearance conclusion is made.

## 1. Executive findings

1. Overwolf documents two different data lifecycles: discrete game events are not stored and require an active listener; game-info updates are retained in a provider-side dictionary and can be queried. The documentation does not define a durable retention period for that dictionary. [S1]
2. Overwolf explicitly warns developers not to log GEP data. The module should therefore avoid raw event/game-info payload logging and retain only allow-listed, minimized derived fields needed for a declared feature. [S1]
3. GEP support is rolled out per game and may differ between DEV and PROD. Feature registration is required; late registration can increase missing/unreliable data, and events/features can become temporarily unavailable. [S2]
4. The documented status API has four states (unsupported, green, partial/yellow, unavailable/red) and may lag actual status by approximately ten minutes. Health is a time-bounded provider signal, not proof of event delivery, local runtime mapping, or policy permission. [S3]
5. Fortnite-specific field minimum versions already inventoried are game_info.build_mode since GEP 298.0 and match.match_info.mode examples since GEP 110.0. The installed runtime version and current feature support remain UNKNOWN / NOT_VERIFIED. [S4]
6. No suitable full-text arXiv paper was identified in this turn's narrow search for privacy-preserving telemetry/event logging retention directly applicable to the provider-specific technical question. No paper claim or adaptation is added.

## 2. External technical claims

### 2.1 Data lifecycle and privacy surface

- **Discrete events:** emitted in real time, not stored by GEP, and missed unless a listener is active when they occur. [S1]
- **Game-info updates:** persistent values are retained in a provider-side dictionary, can be queried, and emit updates when relevant values change. The documentation gives examples where unchanged values can leave state stale across a match transition. [S1]
- **Logging:** Overwolf warns against logging GEP data to log files. [S1]
- **Feature subscription:** only registered/required features flow; subscription should occur early. Late registration can increase missing or unreliable data. Registration may fail and require bounded retries. [S1, S2]
- **Availability:** game updates, studio requests, and data reliability issues can make events temporarily unavailable. [S1, S2]
- **Health freshness:** status levels are 0 unsupported, 1 green, 2 partial/yellow, and 3 unavailable/red. Status updates may lag the actual state by about ten minutes. [S3]

These are statements about Overwolf's documented provider behavior. They do not define the companion's own data retention, prove current Fortnite health, or establish local runtime compatibility.

### 2.2 Versioning and source provenance

- Electron GEP support is deployed per game; a game can be supported in DEV without being available in PROD. [S2]
- The Fortnite source inventory records minimum GEP versions for selected fields: game_info.build_mode (298.0+) and match.match_info.mode examples (110.0+). These are documented minimums, not evidence of the installed runtime. [S4]
- Dynamic documentation and mutable source repositories must be treated as versioned inputs. Record retrieval date, canonical URL, source revision/commit where available, and the exact field/feature claim used.
- Every project-normalized event should carry its own schema version and source adapter version. Record provider/runtime version and per-feature minimum version separately; do not substitute one for another.
- If runtime or feature version is unavailable, mark it UNKNOWN and abstain from version-dependent interpretation rather than assuming compatibility.

### 2.3 Retention boundary

**Provider facts:** discrete events are not stored by GEP; game-info values are stored in a provider dictionary, but the cited documentation does not specify its lifetime, persistence across process restart, or deletion semantics. [S1]

**Project design recommendations (DERIVATION, not existing implementation):**
1. Do not persist raw GEP payloads or copy them into application logs.
2. Subscribe only to the minimum features required for the active, user-enabled workflow.
3. Normalize in memory and discard raw payload buffers immediately after extraction where technically possible.
4. Persist only allow-listed, compact derived event records needed for a declared purpose; exclude usernames, player IDs, rosters, party/session identifiers, message-feed text, credentials, and unrelated fields.
5. Default derived-event retention to the active session only. Delete session-scoped records on session end or explicit user clear. Any longer retention requires a separate user-visible purpose, explicit configuration, and a bounded duration.
6. Keep diagnostic metadata (schema/adapter versions, status timestamps, error categories, counts) separate from gameplay payloads and ensure it contains no raw identifiers.
7. Never claim anonymization merely because identifiers were removed; residual event timing and combinations may remain linkable.

These recommendations are not claims about current code behavior. Implementation and deletion tests remain NOT_RUN.

## 3. Proposed versioned record metadata

For any future persisted derived record, require:

- schema_version — companion event-envelope schema.
- adapter_version — module source-adapter build/version.
- game_profile — fortnite_zero_build.
- provider_name and provider_runtime_version — runtime version may be UNKNOWN.
- source_feature and source_field_versions — exact GEP feature/field minimums where documented.
- source_observed_at and source_time_uncertainty — observation time and uncertainty, not merely processing time.
- health_observed_at and health_state — timestamped health snapshot; never silently treat stale health as current.
- evidence_ref and policy_disposition — provenance and separate live-use gate.
- retention_class and expires_at — explicit session-only/default retention boundary.

This is a proposed contract, not an implemented schema. The later raw-observation provenance and normalized-event-envelope checklist items remain open.

## 4. Limitations and unresolved facts

| Topic | Current evidence | Limitation / required handling |
|---|---|---|
| Raw event retention | Provider docs say discrete events are not stored | Events can be missed while listener is absent; no replay guarantee documented |
| Game-info retention | Provider docs describe a queryable dictionary | Lifetime and persistence semantics not specified; values can be stale |
| Provider version | Field minimum versions documented | Installed Fortnite GEP runtime version UNKNOWN |
| DEV/PROD | Per-game rollout documented | Local environment and exact retail-client mapping NOT_VERIFIED |
| Feature health | Aggregate status observed in prior record; exact per-game endpoint blocked | Health can lag; aggregate state is not per-feature health |
| Event completeness | Provider docs disclose timing and availability caveats | No current feature-level delivery or completeness measurement |
| App retention | No implementation inspected in this task | Proposed session-only retention is not yet implemented or tested |
| Privacy behavior | Documentation warns against logging GEP data | No application logging/storage audit or deletion test performed |
| Rights/policy | Explicitly deferred by user | UNKNOWN / DEFERRED; no clearance or live-use permission inferred |

## 5. Falsifiers and acceptance tests for later implementation

1. A synthetic fixture demonstrates that raw provider payloads, player identifiers, message-feed strings, or credentials enter a persistent log or telemetry artifact.
2. A session-close test shows derived records remain after their declared session-only expiry.
3. A schema/adapter upgrade silently changes field meaning without a version change or compatibility rejection.
4. A stale health timestamp is treated as current, or aggregate health is substituted for feature-level health.
5. A late listener or missing event is represented as a confirmed negative event rather than UNKNOWN/INCOMPLETE.
6. A runtime with unknown or insufficient feature version is allowed to assert a version-dependent field as valid.

Required future test classes: allow-list/redaction, no-raw-log assertions, session-expiry deletion, version mismatch/unknown behavior, health staleness, missing-listener event loss, and source provenance completeness. No such tests were run in this documentation-only turn.

## 6. Search and research intake record

- Web search scope: official Overwolf GEP lifecycle, Electron GEP reference, GEP health-status documentation, and arXiv literature on privacy-preserving telemetry/event-log retention.
- Official documentation opened and inspected on 2026-12-13; source URLs below.
- No qualifying complete, inspectable full-text arXiv paper directly relevant to this narrow provider-retention/versioning task was identified in the bounded search. No arXiv paper is represented as reviewed.
- Existing Fortnite source inventory and source register remain the source of record for game-specific fields and policy context; this note supplements them.

## 7. References

- [S1] Overwolf Developers, **Real-time Game Events (GEP)**, https://dev.overwolf.com/ow-native/live-game-data-gep/live-game-data-gep-intro/ — accessed 2026-12-13. Relevant claims: discrete events are not stored; game-info dictionary; stale unchanged values; required listeners/features; avoid logging GEP data; event availability limitations.
- [S2] Overwolf Developers, **Game Events Provider (GEP), Electron reference**, https://dev.overwolf.com/ow-electron/reference/game-events/ — accessed 2026-12-13. Relevant claims: per-game DEV/PROD rollout; feature subscription; event/info lifecycle; event availability.
- [S3] Overwolf Developers, **Verifying game events statuses for your app**, https://dev.overwolf.com/ow-native/live-game-data-gep/verifying-events-for-your-app/ — accessed 2026-12-13. Relevant claims: health levels 0–3, aggregate/per-game status endpoints, approximate ten-minute status lag.
- [S4] Fortnite Zero Build module, **Official Source Inventory Cycle 5**, sections 1–4; and sources/SOURCE_REGISTER.md — existing repository records retrieved from community-development; Fortnite field minimum versions and local-runtime unknowns.
- [S5] Overwolf Developers, **Electron GEP API overview**, https://dev.overwolf.com/ow-electron/reference/Overwolf-electron-APIs/gep/Overview/ — accessed 2026-12-13. Relevant claims: game-detected, game-exit, error, required-feature subscription, and supported event types.

## 8. Disposition

- Technical privacy/versioning/retention/limitations slice: COMPLETE FOR DOCUMENTATION.
- Evidence: EXTERNAL + DERIVATION; repository artifact readback required before acceptance.
- Runtime implementation, local storage audit, deletion tests, provider health, client mapping, bridge/device behavior: NOT_RUN / UNKNOWN.
- Licensing/ownership/rights review: UNKNOWN / DEFERRED per user instruction; excluded from this bounded slice.
- Parent FTNZB-SRC-003 remains unchecked until all required descendants, including the deferred rights-review outcome when resumed, meet their acceptance criteria.
