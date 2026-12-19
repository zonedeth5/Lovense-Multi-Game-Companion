# Fortnite Zero Build — Session and Match Lifecycle Contract

**Contract ID:** FTNZB-SESSION-MATCH-LIFECYCLE  
**Version:** 0.1.0  
**Checklist:** FTNZB-FEAT-001  
**Status:** DEFINED_FOR_OFFLINE_ARCHITECTURE; IMPLEMENTATION_AND_TESTS_NOT_RUN  
**Evidence:** DEFINITION + DERIVATION + EXTERNAL  
**Scope:** Fortnite Battle Royale Zero Build module lifecycle only.  
**Dependencies:** Provider lifecycle v1.0.0; provenance schema v1.0; normalized event envelope v1.0; Zero Build taxonomy v1.0.0; ordering/dedup/buffer contract v1.0.0.

## 1. Purpose and authority boundaries

This contract separates application lifetime, provider connection generation, feature subscription, Zero Build mode evidence, and match epoch. They are related but are not interchangeable identities.

- Provider lifecycle controls connection, feature subscription, provider health, and observation freshness.
- This contract controls the module's interpretation of match-session state and the eligibility of observations within a match epoch.
- The Zero Build taxonomy controls which provider fields/events have recognized semantics.
- The normalized envelope and provenance contracts control identity, evidence, and schema.
- Core command-intent/bridge contracts retain all target selection, authorization, safety, scheduling, transport, and device authority.

A game event is never a command, authorization, target selection, or permission grant. No event-to-command mapping is defined here.

## 2. Independent identifiers and epochs

Maintain distinct opaque identifiers:

1. `app_instance_id`: one process/application lifetime.
2. `provider_connection_generation`: incremented for each new provider transport/session generation.
3. `feature_subscription_generation`: scoped to the provider generation and exact registered feature set; a fresh positive acknowledgement is required after reconnect.
4. `mode_evidence_generation`: the current provider generation and evidence revision supporting Zero Build classification.
5. `match_epoch_id`: locally generated when a qualifying `matchStart` is accepted; unique within the app instance and never inferred from provider IDs.
6. `observation_id` / `event_id`: identities governed by the provenance and normalized-envelope contracts.

Do not equate provider `sessionID`, `matchID`, or `pseudo_match_id` fields with these local identifiers. The current taxonomy excludes provider/user/session identifiers from normalized payloads. If a future task proposes using one for correlation, require a source-backed privacy review and a versioned contract change.

A match epoch is subordinate to one provider connection generation. A reconnect always invalidates the active match epoch. A match start never increments or replaces the provider connection generation.

## 3. State model

The module lifecycle is the tuple:

`(provider_state, feature_state, mode_state, match_state, gap_state)`

Where:

- `provider_state` is imported from ARCH-001 and retains its independent health, subscription, connection, and freshness dimensions.
- `feature_state` is READY only when every required feature has a positive current-generation subscription acknowledgement.
- `mode_state` is `UNKNOWN`, `ZERO_BUILD_CONFIRMED`, or `REJECTED_NON_ZERO_BUILD`. It follows ARCH-004 precedence and freshness rules; conflicts, unknown playlist values, stale evidence, or old-generation evidence yield UNKNOWN/ABSTAIN.
- `match_state` is one of `NO_MATCH`, `MATCH_CANDIDATE`, `MATCH_ACTIVE`, `MATCH_ENDED`, `MATCH_AMBIGUOUS`.
- `gap_state` is `CLEAR` or the latched `GAP_DETECTED` state from ARCH-005.

The derived observation eligibility predicate is true only if all of the following hold simultaneously:

- provider connection is CONNECTED in the current generation;
- required feature subscription is SUBSCRIBED in that generation;
- provider health is AVAILABLE for the relevant feature;
- required observation is FRESH under ARCH-001/005;
- mode is positively confirmed as Zero Build using current-generation, non-conflicting, fresh evidence;
- match state is MATCH_ACTIVE with a current `match_epoch_id`;
- observation belongs to the current provider generation and match epoch;
- provenance and event schema validate; and
- all separate policy, consent, core authorization, target, and safety gates pass.

This predicate is an offline definition. It does not authorize live use or prove that any downstream action is currently permitted.

## 4. Mode confirmation and match admission

### 4.1 Mode evidence

Use ARCH-004 only:

- `game_info.build_mode = Zero` positively confirms Zero Build.
- `game_info.build_mode = Build` rejects the Zero Build profile.
- If build_mode is absent, only an exact currently allowlisted no-build playlist may confirm mode.
- If build_mode conflicts with playlist, mode is UNKNOWN/ABSTAIN.
- Generic `solo`, `duo`, or `squad` values are not mode proof.
- Unknown, malformed, stale, or prior-generation evidence is UNKNOWN/ABSTAIN.

Mode confirmation must be current for the active provider generation and within the configured freshness bound. This contract does not invent a numeric freshness TTL.

### 4.2 Match start

A `matchStart` observation may open a match epoch only when:

1. its source game identity is the documented Fortnite provider ID;
2. provider generation and required `match` feature subscription are current and valid;
3. Zero Build mode is positively confirmed and not contradicted;
4. provenance and event schema validate;
5. no gap, stale-generation, or unresolved lifecycle conflict is latched; and
6. the observation is admitted after the current generation's listener/subscription setup.

On acceptance, create a new opaque `match_epoch_id`, set `match_state = MATCH_ACTIVE`, and bind subsequent eligible observations to that epoch.

A `matchStart` event alone is insufficient. If the module starts after gameplay has already begun, the provider may have missed discrete events; a current match-info snapshot cannot reconstruct missing events. Until a fresh qualifying lifecycle start is observed, use `MATCH_CANDIDATE` or `MATCH_AMBIGUOUS` and abstain from event routing.

### 4.3 Match end

A `matchEnd` observation belonging to the current provider generation and active epoch closes that epoch:

- set `match_state = MATCH_ENDED`;
- record the local monotonic admission barrier and event provenance;
- invalidate all future routing eligibility for that epoch;
- do not backdate or reorder later-arriving observations across the barrier without validated source event-time evidence; and
- retain the epoch as historical state only.

A duplicate end event is idempotent for the same observation identity. A second distinct end event with no active epoch is an orphan lifecycle observation and does not create or close another epoch.

## 5. Transition table

| Current state | Input | Next state | Required behavior |
|---|---|---|---|
| NO_MATCH | valid Zero Build evidence only | NO_MATCH | Mode may be confirmed; no match epoch yet. |
| NO_MATCH | qualifying matchStart | MATCH_ACTIVE | Create new match epoch. |
| MATCH_CANDIDATE | qualifying matchStart | MATCH_ACTIVE | Create new epoch; earlier missing events remain unknown. |
| Any non-ended state | mode evidence becomes unknown/conflicting/stale | MATCH_AMBIGUOUS | Suspend routing; preserve epoch as non-routable. |
| MATCH_ACTIVE | valid current-epoch matchEnd | MATCH_ENDED | Close epoch and establish local admission barrier. |
| MATCH_ACTIVE | provider disconnect/reconnect/generation change | NO_MATCH | Invalidate match epoch; new generation requires fresh setup and matchStart. |
| Any state | old-generation event | unchanged | Reject from current state; optional minimized diagnostic only. |
| MATCH_ENDED | duplicate same observation ID | MATCH_ENDED | Idempotent no-op. |
| MATCH_ENDED | distinct local event without new matchStart | MATCH_ENDED | Non-routable orphan; do not reopen epoch. |
| Any state | ordering/buffer gap detected | same match state + GAP_DETECTED | Suspend routing until ARCH-005 recovery gates are satisfied; do not resume same epoch. |
| GAP_DETECTED | queue drains only | GAP_DETECTED | No automatic recovery. |
| GAP_DETECTED | new provider generation + healthy subscriptions + fresh mode + new matchStart + configured buffer | MATCH_ACTIVE / CLEAR | New epoch only; prior epoch remains closed. |
| Any state | app restart | NO_MATCH | New app/provider generation; no match or event replay assumed. |

## 6. Ordering, duplicate, and ambiguity rules

- Preserve ARCH-005's separation of source event time, monotonic receive time, and wall-clock diagnostic time.
- Collector ordinal records local admission order only; it is not source occurrence order.
- A `matchEnd` admission barrier is a conservative local boundary. An event received after it cannot be assigned to the prior epoch merely because its payload appears related.
- Events with old provider generation, missing epoch binding, ambiguous order around a lifecycle barrier, or uncertain correlation are non-routable.
- Deduplicate only by stable observation identity. Content/time similarity is diagnostic and cannot suppress an event.
- Match lifecycle aliases or repeated callbacks do not create new epochs without a new qualifying `matchStart`.
- No source match identifier is used to infer continuity across reconnects or app restarts.

## 7. Late startup and missing-event handling

Overwolf documents that discrete game events are not stored and require an active listener; required features should be registered early. It warns that late registration, especially after a game has started, can cause missing or unreliable events. Therefore:

- late application/provider startup during a running match is a degraded observation window;
- do not synthesize missed `matchStart`, kill, death, or other discrete events from persistent game-info values;
- current game-info may inform mode/context only within the taxonomy's explicit field allowlist;
- missing lifecycle evidence produces UNKNOWN/ABSTAIN, not an inferred active match; and
- UI/diagnostic representation is deferred to the UI checklist items.

## 8. Recovery and shutdown

On provider disconnect, feature unsubscription, app shutdown, stale mode evidence, or gap detection:

1. stop admitting observations to the current match epoch;
2. mark the epoch non-routable and preserve its terminal reason;
3. invalidate provider-generation-bound subscriptions and match eligibility;
4. reject old-generation callbacks;
5. do not replay missing events or resume the old epoch after reconnect; and
6. require fresh current-generation feature registration, health, mode confirmation, and a new qualifying matchStart before a new epoch can become active.

No retry policy, provider subscription implementation, UI operation, bridge call, device command, or physical action is defined here.

## 9. Privacy and data minimization

- Store only local opaque epoch identifiers, provider/game/feature/schema versions, coarse lifecycle state, monotonic barrier references, and minimized diagnostic categories.
- Do not retain provider session IDs, match IDs, player/user IDs, party IDs, roster, message-feed text, location, or raw payloads for lifecycle bookkeeping.
- Preserve evidence references and hashes only where the provenance contract requires them; redact user-facing diagnostics.
- Retention and deletion enforcement remain governed by the separate privacy/retention task.

## 10. Deterministic acceptance and falsifier specifications

These are future offline test specifications; NOT_RUN.

1. A valid current-generation Zero Build `matchStart` creates exactly one new epoch.
2. A `matchStart` with unknown mode does not create an active epoch.
3. A `matchStart` with conflicting build_mode and playlist abstains.
4. A generic `squad` playlist does not confirm Zero Build.
5. A `matchStart` from an old provider generation is rejected.
6. A `matchStart` before positive feature subscription acknowledgement does not create an active epoch.
7. Late module startup with no observed `matchStart` remains MATCH_CANDIDATE/AMBIGUOUS.
8. A valid current-epoch `matchEnd` closes the epoch and establishes a local barrier.
9. A repeated same-observation `matchEnd` is idempotent.
10. A distinct `matchEnd` with no active epoch is an orphan and does not create state.
11. A local event admitted after the end barrier is not routed into the ended epoch.
12. A reconnect invalidates the prior match epoch and subscription knowledge.
13. An old-generation callback after reconnect cannot change current state.
14. A stale or conflicting mode update moves the match to MATCH_AMBIGUOUS and suspends routing.
15. A provider-health degradation suspends eligibility without fabricating disconnect.
16. A buffer gap latches abstention even if the queue later drains.
17. Recovery after a gap requires new generation, current subscription, healthy provider, fresh Zero Build evidence, configured buffer limits, and a new matchStart.
18. App restart creates a new app/provider generation and does not restore the prior active epoch.
19. An event without a valid observation identity or provenance is rejected.
20. Two different observation IDs with identical payloads remain distinct; content-only dedup is forbidden.
21. Wall-clock regression does not reopen, extend, or reorder a match epoch.
22. Unknown future lifecycle enum values abstain and preserve raw provenance.
23. No lifecycle transition can create a target, authorization grant, command intent, or bridge invocation.
24. A valid match lifecycle with denied policy/consent/authorization remains non-routable.

**Falsifiers:** authoritative provider documentation proving a stronger lifecycle/replay guarantee; a current fixture showing a qualifying event can safely be assigned across the local match-end barrier without source-time/correlation proof; a stale-generation callback changing current match state; a match becoming routable without current mode/subscription/provenance; or any lifecycle event directly creating a command or bypassing core authorization.

## 11. Research provenance and evidence boundary

Official Overwolf sources retrieved 2026-12-14:

- Fortnite supported-game event catalog: https://dev.overwolf.com/ow-native/live-game-data-gep/supported-games/fortnite/ — documents Fortnite game ID, `matchStart`/`matchEnd`, Zero Build mode fields and playlist examples, with provider version caveats.
- Real-time Game Events (GEP): https://dev.overwolf.com/ow-native/live-game-data-gep/live-game-data-gep-intro/ — discrete events are not stored; a listener is required; Game Info is persistent/current-state data; required features must be registered before events flow; late registration can lead to missing/unreliable events.

No suitable full-text arXiv paper specifically addressing this provider-specific match lifecycle contract was identified in this bounded source pass. No new external research claim is promoted. The official provider docs are dynamic and have no pinned revision.

- **DEFINITION:** state tuple, epoch identifiers, transition rules, admission predicate, and abstention behavior.
- **DERIVATION:** local epoch and late-start handling are conservative adaptations of the provider's ephemeral-event and reconnect constraints.
- **EXTERNAL:** current Overwolf GEP documentation.
- **VERIFIED:** source contracts and new contract were fetched from the repository; exact artifact readback to be recorded in handoff.
- **NOT_RUN:** offline validator/fixtures, runtime provider lifecycle, game/account/network/bridge/device operation, and live verification.
- **UNKNOWN / DEFERRED:** rights/live-use policy; no clearance or permission inferred.
