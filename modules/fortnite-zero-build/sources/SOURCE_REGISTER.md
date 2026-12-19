# Fortnite Zero Build — Source Register

**Module:** MOD-FTN-ZB  
**Record date:** 2026-12-10  
**Status:** SOURCE IDENTITY DOCUMENTED; LIVE SOURCE HEALTH NOT RETRIEVED; LIVE-USE POLICY UNKNOWN/BLOCKED  
**Scope:** Fortnite Battle Royale Zero Build only. No standard-build or other-mode inference.

## Source identity

| Field | Finding | Evidence/status |
|---|---|---|
| Provider | Overwolf Game Events Provider (GEP) | EXTERNAL: official Overwolf developer documentation |
| Fortnite GEP game ID | `21216` | EXTERNAL: official Overwolf Electron supported-game page and official `ow-electron-packages-types/gep-supported-games.d.ts` enum identify Fortnite as 21216; official Fortnite sample-app manifest targets 21216 |
| Mode signal | `game_info.build_mode` | Documented field; since GEP 298.0; documented values `Zero` and `Build` |
| Additional mode signal | `match.mode` | Official page examples include `playlist_nobuildbr_solo` and `playlist_nobuildbr_squad`; generic `solo`, `duo`, or `squad` are not sufficient to distinguish Build from Zero Build |
| Context fields | `game_info.game_type`, `game_info.game_title`, `game_info.title_mnemonic`, `game_info.is_ranked` | Documented, but not independently sufficient to assert active Zero Build match state |
| Feature groups | `game_info`, `match`, `match_info`, `kill`, `killed`, `killer`, `revived`, `death`, `assist`, `rank`, `me`, `phase`, `location`, `team`, `items`, `counters`, `map`, `gep_internal` | Official Fortnite GEP supported-game page |
| Current GEP runtime version | UNKNOWN | Documentation gives per-feature minimum versions; no local runtime version observed |
| Current production feature health | UNKNOWN / NOT RETRIEVED | Official endpoint documented; direct retrieval of `https://game-events-status.overwolf.com/21216_prod.json` was unavailable in this research session. Documentation's state=1 example is illustrative, not a current measurement. |
| Exact Fortnite retail-client mapping | Provider identity is documented; local runtime mapping NOT VERIFIED | No game launch, provider discovery, or local client test performed |

## Event and lifecycle semantics

- GEP distinguishes discrete game events from persistent game-info updates.
- Discrete events are not stored; a listener must be active to receive them.
- Game-info values are retained in a dictionary and can be queried, but updates may be missed or stale if subscription begins late or values do not change.
- Required features must be registered before event capture. Registration may fail and require bounded retries.
- Overwolf exposes per-game and per-feature health states: 0 unsupported, 1 green, 2 yellow/partial, 3 red/unavailable. Health data may lag the provider's live state.
- Event availability can change after game updates, studio requests, or reliability issues. Treat provider health as runtime input, not a permanent guarantee.
- Overwolf documentation warns against logging raw GEP data.

## Minimal Zero Build classification contract

1. Require provider game ID `21216`.
2. Classify Zero Build only when `game_info.build_mode=Zero` or `match.mode` is exactly one of the documented `playlist_nobuildbr_solo` / `playlist_nobuildbr_squad` examples.
3. Classify Build only when `game_info.build_mode=Build`.
4. Generic playlist labels, `title_mnemonic=set_nobuild_playlists`, creative modes, missing fields, unknown values, conflicting signals, wrong game IDs, or stale/uncertain context produce UNKNOWN/ABSTAIN.
5. Do not infer mode from kills, map, player roster, message feed, or other unrelated signals.
6. Retain only the minimum classification inputs and result needed for local operation. Do not persist player names, IDs, roster, message-feed strings, party/session IDs, or raw payloads in the minimal path.

The one-click offline classifier is at `poc/zero-build-profile-check/run_poc.py`. Run:

```bash
python poc/zero-build-profile-check/run_poc.py --self-test
```

It tests documented mode signals and fail-closed cases only. It does not connect to Overwolf, Fortnite, an account, the bridge, or a device.

## Source/output policy disposition

| Source/output pair | Disposition | Reason |
|---|---|---|
| Documented Overwolf GEP fields -> local offline Zero Build classifier | ALLOWED FOR OFFLINE/SYNTHETIC DEVELOPMENT | Uses documented provider fields and synthetic fixtures only; no live access |
| Live Overwolf GEP observation -> local classification | NOT AUTHORIZED / NOT VERIFIED | Provider identity is documented, but current endpoint health, local retail-client mapping, runtime availability, and user permission have not been verified |
| Live GEP observation -> external haptic/device output | UNKNOWN / BLOCKED | Epic says Fortnite does not officially support third-party software and advises use at own risk. Epic's current Terms prohibit cheats, tampering, circumvention, and bot automation, but do not specifically resolve this read-only event-to-external-haptic use case. No written Epic clarification has been obtained. |
| Overwolf platform distribution | NOT IN SCOPE / NOT ASSESSED FOR RELEASE | If the app is submitted/distributed through Overwolf, the current developer terms, privacy, disclosure, review, and monetization requirements apply; no distribution submission is planned or claimed here. |

### Exact policy blockers

- Epic Support does not determine or disclose whether a specific third-party program can lead to a Fortnite ban; its public guidance says third-party software is not officially supported and is used at the user's risk.
- Epic Terms of Service (effective 2026-09-10) prohibit cheats, tampering with or circumventing Gameplay Integrity Tools, and bot automation. The cited text does not expressly classify the proposed read-only GEP + external haptic output.
- No written Epic approval or clarification for this exact source/output combination is recorded.
- Therefore live use and device actuation remain disabled. No safety conclusion is inferred from Overwolf listing Fortnite as a supported GEP game.

## Provenance and limitations

1. Overwolf, **Fortnite — Supported Game Events**: https://dev.overwolf.com/ow-electron/live-game-data-gep/supported-games/fortnite/  
   Accessed 2026-12-10. Dynamic documentation; `build_mode` is listed since GEP 298.0. Exact current runtime version not observed.
2. Overwolf, **GEP Supported Game IDs**: https://github.com/overwolf/ow-electron-packages-types/blob/main/gep-supported-games.d.ts  
   Accessed 2026-12-10. Source enum identifies `Fortnite = 21216`.
3. Overwolf, **Fortnite Game Events Sample App manifest**: https://github.com/overwolf/events-sample-apps/blob/master/fortnite-sample-app/manifest.json  
   Accessed 2026-12-10. Sample manifest targets game ID 21216; this corroborates provider identity, not live client health.
4. Overwolf, **Real-time Game Events (GEP)**: https://dev.overwolf.com/ow-native/live-game-data-gep/live-game-data-gep-intro/  
   Accessed 2026-12-10. Event/info lifecycle, subscription, and raw-data logging guidance.
5. Overwolf, **Verifying Game Events Statuses**: https://dev.overwolf.com/ow-native/live-game-data-gep/verifying-events-for-your-app/  
   Accessed 2026-12-10. Defines health states and status endpoints; sample JSON is not treated as a current health measurement.
6. Epic Games Support, **Will I be banned if I use third-party software with Fortnite?** https://www.epicgames.com/help/c-34254770/c-40491939/a15028164?lang=en-US  
   Accessed 2026-12-10. Epic says third-party software is not officially supported and use is at the user's risk; it does not rule on this application.
7. Epic Games, **Terms of Service**: https://legal.epicgames.com/epicgames/tos  
   Accessed 2026-12-10; page states last updated/effective 2026-09-10. Sections 3–4 cover license/use restrictions and gameplay integrity.
8. Overwolf, **Developer Terms and Conditions**: https://legal.overwolf.com/docs/overwolf/developers/developer-terms/  
   Accessed 2026-12-10; page states last updated 2026-11-15. API usage must follow documentation; undocumented API access is restricted. Platform distribution obligations are conditional on using/distributing through Overwolf.

## Verification boundary

- External documentation review: COMPLETED for the fields and policy statements above.
- Offline POC: 8 deterministic fixtures passed in an isolated Python 3 run; exact committed-file rerun pending fetch-back.
- Current endpoint health: NOT_RETRIEVED.
- Local game/provider discovery: NOT_RUN.
- Live game/account access: NOT_RUN.
- Bridge/device test or actuation: NOT_RUN.
- Policy permission for live haptic output: UNKNOWN / BLOCKED pending authoritative written clarification.


## Cycle 5 official source inventory supplement

The expanded official-source inventory, version/date metadata, deployment/health caveats, conditional Overwolf distribution terms, source/output boundaries, and unresolved questions are recorded additively in [OFFICIAL_SOURCE_INVENTORY_CYCLE5.md](OFFICIAL_SOURCE_INVENTORY_CYCLE5.md). This supplement does not replace the historical source entries or change the live-use disposition: current provider health and local client mapping remain UNKNOWN/NOT_VERIFIED; live GEP-to-haptic output remains UNKNOWN/BLOCKED.


## Cycle 5 — source identity and field verification

- Official identity cross-check: Overwolf Electron Fortnite GEP documentation, official `kGepSupportedGameIds.Fortnite=21216` enum, and official Fortnite sample manifest all independently identify game ID `21216`. The fetched enum and sample manifest blob identities are recorded in [SOURCE_IDENTITY_VERIFICATION_CYCLE5.md](SOURCE_IDENTITY_VERIFICATION_CYCLE5.md).
- The Electron page lists 17 feature groups. The Zero Build-relevant field contract is `game_info.build_mode` (GEP 298.0; examples `Zero` / `Build`), `match.match_info.mode` (GEP 110.0; documented no-build examples), and `matchStart` / `matchEnd` (GEP 110.0; lifecycle only). Context-only fields and deprecated/irrelevant events are explicitly excluded from mode proof.
- Current PROD and per-feature health remain UNKNOWN / NOT_RETRIEVED: the documented Fortnite status endpoint could not be retrieved in this session. No JSON health observation was obtained. Local provider version, retail-client mapping, and live event delivery remain NOT_RUN / NOT_AUTHORIZED.
- See [SOURCE_IDENTITY_VERIFICATION_CYCLE5.md](SOURCE_IDENTITY_VERIFICATION_CYCLE5.md) for provenance, field semantics, source-version caveats, and acceptance boundaries.


## 2026-12-13 — Fortnite production GEP health retrieval supplement

- **Record:** [FTNZB-SRC-002-E-STATUS-RETRIEVAL-2026-12-13.md](FTNZB-SRC-002-E-STATUS-RETRIEVAL-2026-12-13.md).
- **Exact per-game endpoint:** `https://game-events-status.overwolf.com/21216_prod.json`; direct retrieval failed with DNS resolution error; web-reader direct and cache-busting attempts also inaccessible. No per-feature response was obtained.
- **Aggregate fallback:** `https://game-events-status.overwolf.com/gamestatus_prod.json`; retrieved 2026-12-13T23:37:31Z–23:37:33Z. Fortnite record: `game_id=21216`, `state=1`, `issue_code=101`, `issue_reason="Partial availability"`, Electron minimum `319.3.4`.
- **Interpretation:** aggregate response only. Preserve the mixed state/issue fields without collapsing to “fully green”; exact precedence is undocumented in the inspected status page. No per-feature health, local runtime version, client mapping, or live event delivery is established.
- **Checklist:** FTNZB-SRC-002.e remains unchecked. Additive children .e.a (aggregate fallback) checked; .e.b (exact per-feature payload and state/issue interpretation) remains open.
- **Evidence:** OBSERVATION + EXTERNAL. Public endpoint retrieval only; no client/game/account/bridge/device operation.


## 2026-12-13 — Technical privacy, versioning, retention, and limitations supplement

- **Record:** [FTNZB-SRC-003-TECHNICAL-PRIVACY-VERSIONING-RETENTION-2026-12-13.md](FTNZB-SRC-003-TECHNICAL-PRIVACY-VERSIONING-RETENTION-2026-12-13.md).
- **External findings:** GEP discrete events are not stored and require active listeners; game-info updates are held in a provider dictionary and may be stale; Overwolf warns against logging GEP data; feature support/availability is variable; status endpoints may lag actual health by approximately ten minutes.
- **Version boundary:** Fortnite field minimums remain as recorded in Cycle 5 inventory; installed runtime version, current feature support, and local client mapping remain UNKNOWN / NOT_VERIFIED.
- **Project design recommendations (DERIVATION only):** minimize required subscriptions; avoid raw payload persistence/logging; retain only allow-listed derived fields; default derived-event retention to active-session scope; attach schema, adapter, provider-version, health-time, provenance, and expiry metadata.
- **Limitations:** provider-side dictionary lifetime is undocumented; no app storage/logging audit, deletion test, runtime test, or feature-health measurement was performed.
- **Rights:** UNKNOWN / DEFERRED per user instruction; this technical supplement does not assess licensing, ownership, clearance, or live-use permission.
- **Evidence:** EXTERNAL + DERIVATION; documentation-only.


## 2026-12-14 — Full-text research intake for normalized event schema evolution

- **Record:** [FTNZB-LIT-001-EVENT-SCHEMA-EVOLUTION-2026-12-14.md](FTNZB-LIT-001-EVENT-SCHEMA-EVOLUTION-2026-12-14.md).
- **Source:** Overeem et al. (2021), arXiv:2104.01146v1; subsequently published in *Journal of Systems and Software*, 178, article 110970; DOI 10.1016/j.jss.2021.110970.
- **Scope:** complete 20-page PDF inspected; methods, 19 systems, 25 interviewed engineers, five schema-evolution techniques, tradeoffs, privacy discussion, and validity limits captured.
- **Use:** informs explicit schema/type versioning and immutable historical lineage only. Event-sourcing implementation, replay, upcasting, and performance transfer are not adopted.
- **Evidence:** EXTERNAL full-text intake; project adaptation is separate DERIVATION in ../../docs/governance/CLAIM_ADAPTATIONS_LEDGER.md (FTNZB-ADAPT-2026-12-14-001). No promoted claim or local replication.
- **Source/intake ledger gap:** a dedicated module source-claim intake ledger is not present; bootstrap is queued as FTNZB-CLAIM-LEDGER-BOOTSTRAP-001. This note is a source-intake artifact, not a claim that the consolidated ledger already exists.


## 2026-12-14 — Full-text research intake for event ordering and buffering

- **Record:** [FTNZB-LIT-002-STREAM-ORDERING-2026-12-14.md](FTNZB-LIT-002-STREAM-ORDERING-2026-12-14.md).
- **Source:** Fragkoulis, Carbone, Kalavri, et al. (2024), *A survey on the evolution of stream processing systems*, The VLDB Journal 33, 507–541; DOI 10.1007/s00778-023-00819-8; version of record 2023-11-22.
- **Scope:** full article text inspected; time domains, disorder sources, in-order/out-of-order architectures, slack/heartbeats/watermarks/low-watermarks, revision/replay, state and load-management tradeoffs, open problems, and source limitations recorded.
- **Use:** informs explicit separation of event/ingestion/processing time, partial ordering, and bounded buffering. No source watermark, event-time reorder, replay, exactly-once, or numeric queue threshold is imported into the GEP contract.
- **Evidence:** EXTERNAL full-text intake; project adaptation is separate DERIVATION in ../../docs/governance/CLAIM_ADAPTATIONS_LEDGER.md (FTNZB-ADAPT-2026-12-14-002). No promotion.


## 2026-12-14 — Full-text research intake for prioritized FSM test paths

- **Record:** [FTNZB-LIT-003-FSM-TEST-PATHS-2026-12-14.md](FTNZB-LIT-003-FSM-TEST-PATHS-2026-12-14.md).
- **Source:** Rechtberger, Bures, Ahmed, Belkhier, Nema, and Schvach, “Prioritized Variable-length Test Cases Generation for Finite State Machines,” arXiv:2203.09596v1; submitted 2022-03-17. The paper states acceptance at the 6th ITEQS workshop associated with IEEE ICST 2022; exact peer-review status/proceedings metadata was not independently confirmed.
- **Scope:** complete arXiv full text inspected; FSM test-path model, six reduction variants, Basic/Extended coverage, 180 problem instances, metrics, results, and limits recorded.
- **Use:** informs a proposed prioritized state/transition path-coverage matrix and bounded test sequences. The source study's results are not transferred to this module; no project-specific generator or coverage experiment was run.
- **Evidence:** EXTERNAL full-text intake; adaptation FTNZB-ADAPT-2026-12-14-004 is DERIVATION/PROPOSED. No promotion or replication.

## 2026-12-14 — Full-text research intake for human trust/workload and transparency

- **Record:** [FTNZB-LIT-004-HUMAN-TRUST-TRANSPARENCY-2026-12-14.md](FTNZB-LIT-004-HUMAN-TRUST-TRANSPARENCY-2026-12-14.md).
- **Source:** Akash, McMahon, Reid, and Jain, “Human Trust-based Feedback Control: Dynamically varying automation transparency to optimize human-machine interactions,” arXiv:2006.16353v1, 2020-06-29. The preprint states accepted for IEEE Control Systems Magazine; final issue/DOI not independently confirmed.
- **Inspection:** complete 1016-line extracted PDF text, including POMDP model, 221-participant simulated study, estimation, control design, results, caveats, and appendices.
- **Finding:** more information is not universally better; transparency trades decision quality against workload and depends on context. Authors identify model-independence assumptions and ecological-validity limits.
- **Use:** informs concise, explicit status/reason/recovery text. No trust/workload inference or adaptive transparency controller is transferred to this module.
- **Evidence:** EXTERNAL full-text intake; project adaptation is separate DERIVATION/PROPOSED. No promotion.

## 2026-12-14 — Mode, playlist, and map context field inventory

- **Record:** [FTNZB-FEAT-002-CONTEXT-FIELD-INVENTORY-2026-12-14.md](FTNZB-FEAT-002-CONTEXT-FIELD-INVENTORY-2026-12-14.md), child FTNZB-FEAT-002.a.
- **Primary external sources:** Overwolf Developers, [Fortnite — Supported Game Events](https://dev.overwolf.com/ow-electron/live-game-data-gep/supported-games/fortnite/) and [Electron GEP Overview](https://dev.overwolf.com/ow-electron/reference/Overwolf-electron-APIs/gep/Overview/), both retrieved 2026-12-14. The Fortnite page is dynamic and exposes no immutable revision.
- **Source facts:** game_info.build_mode documents Zero / Build since GEP 298.0; match.match_info.mode includes exact no-build playlist examples but the provider warns playlist values rotate; game_info.phase, game_info.game_type, title_mnemonic, is_ranked, and map fields provide optional descriptive context, not authoritative mode proof. creative_map is Creative-oriented. Provider examples do not establish current Zero Build Battle Royale map availability.
- **Project handling:** reuse existing ARCH-004 mode precedence/allowlist; retain optional fields as context-only; exclude identifiers, roster/player/party data, spatial/tactical fields, free text, and Creative-only metadata; unknown/stale/conflicting mode evidence abstains.
- **Evidence:** EXTERNAL provider documentation + OBSERVATION of the dated project catalog mirror + DERIVATION of source authority/privacy boundaries. No runtime subscription, payload capture, or BR map availability observation.
- **Literature:** bounded arXiv search found no relevant full-text paper that can establish these provider-specific API field semantics; no literature claim or adaptation was added.
- **Status:** source inventory complete; implementation, UI, provider/runtime, policy, and live validation NOT_RUN. Rights UNKNOWN / DEFERRED.


## FTNZB-LIT-005 — Event-sourced schema evolution and privacy

- **Source:** Overeem, Spoor, Jansen, Brinkkemper, “An Empirical Characterization of Event Sourced Systems and Their Schema Evolution — Lessons from Industry,” arXiv:2104.01146v1 (2021-04-02); *Journal of Systems and Software* 178 (2021); DOI 10.1016/j.jss.2021.110970.
- **Full text:** https://arxiv.org/pdf/2104.01146; metadata: https://arxiv.org/abs/2104.01146; inspected 2026-12-14.
- **Method/data:** constructivist grounded theory; 22 interviews with 25 engineers; 19 event-sourced systems discussed in detail; qualitative, no quantitative benchmark metrics.
- **Claim used:** schema evolution and privacy are recurring engineering challenges; authors report versioned events and weak schemas among schema-evolution tactics.
- **Limits:** voluntary/pragmatic sample; saturation not reached; mainly enterprise event-sourced systems; no Fortnite/Overwolf/provider metadata study; not direct evidence for transient context projections.
- **Disposition:** EXTERNAL source intake only; no project-specific adaptation or promotion. See `sources/FTNZB-LIT-005-EVENT-SCHEMA-EVOLUTION-2026-12-14.md`.


## 2026-12-14 — Epic game-state and game-phase semantics
- **Record:** [FTNZB-LIT-006-EPIC-GAME-STATE-AND-PHASE-SEMANTICS-2026-12-14.md](FTNZB-LIT-006-EPIC-GAME-STATE-AND-PHASE-SEMANTICS-2026-12-14.md).
- **Sources:** Epic Games Fortnite Documentation, game states and game phase pages; retrieved 2026-12-14.
- **Finding:** Epic documents phases as a subset of broader game states; pre-game, warm-up, and gameplay are named phases. The game-states page search excerpt provides a wider state vocabulary, but its opened page body was not readable in this retrieval.
- **Scope limit:** UEFN/Fortnite documentation semantics only; no direct provider/BR field equivalence inferred.
- **Disposition:** EXTERNAL source intake and FTNZB-KNOW-003 recorded. No code adaptation or promotion.


## 2026-12-14 — Epic public documentation and licensed-source repository discovery

- **Official documentation hub:** https://dev.epicgames.com/documentation/ — Epic's developer documentation home for Fortnite, Unreal Engine, Epic Online Services and related products.
- **Fortnite documentation:** https://dev.epicgames.com/documentation/fortnite/fortnite-documentation — official Fortnite/UEFN documentation; its stated scope is creating and developing Fortnite islands.
- **General EOS sessions reference:** https://dev.epicgames.com/docs/epic-online-services/multiplayer/lobbies-and-sessions/sessions-interface/sessions-intro — describes EOS session concepts and start/end-play operations. This is a general EOS API contract, not evidence that Fortnite BR or its external provider exposes the same lifecycle.
- **Repository discovery:** GitHub public repository search scoped to the EpicGames organization for Fortnite returned no matching repository. Connected GitHub installed-repository searches for Fortnite, UEFN, UnrealEngine, Epic Online Services, and EpicGames returned no matches.
- **Interpretation:** No exact Epic developer repository, revision, or licensed source tree was surfaced in this search. This does not disprove the user's reported invitation or establish that a private repository does not exist.
- **Transfer boundary:** Continue using public official docs for documented semantics; do not treat UEFN island state/phase concepts or general EOS session examples as Fortnite Battle Royale provider contracts without an explicit mapping source.
- **Evidence:** EXTERNAL official documentation + bounded GitHub search OBSERVATION. No repository permission audit, license review, private-source inspection, code changes, provider/runtime tests, or live validation.
- **Related process candidate:** docs/governance/PROCESS_IMPROVEMENT_LEDGER.md, PI-2026-12-14-002. Status PROPOSED.

## 2026-12-14 — Epic / Overwolf lifecycle and context crosswalk

- **Record:** FTNZB-PAIR-001.b; [FTNZB-PAIR-001-B-EPIC-OVERWOLF-CROSSWALK-2026-12-14.md](FTNZB-PAIR-001-B-EPIC-OVERWOLF-CROSSWALK-2026-12-14.md).
- **Finding:** Epic's inspected game-state/phase material is UEFN/island documentation and does not establish a one-to-one mapping to the Fortnite BR Overwolf GEP contract. GEP's own game_info.phase, matchStart/matchEnd, build_mode, and exact match.match_info.mode values retain provider-specific meanings.
- **Classification:** GEP event/field existence VERIFIED from the inventoried provider contract; phase concept overlap PARTIAL; broad game-state, playlist, and Epic-to-GEP semantic equivalence UNKNOWN.
- **Adapter rule:** No Epic enum translation or cross-provider normalization without exact source-backed equivalence. GEP matchStart/matchEnd remain lifecycle inputs; phase/ranked remain context only. Context must be admitted by the authoritative lifecycle model and bound to current provider generation plus local match epoch.
- **Limits:** No live GEP, Fortnite client, account, bridge, device, policy, or rights validation. Current runtime support and live delivery remain NOT_RUN / UNKNOWN; rights UNKNOWN / DEFERRED.


## 2026-12-16 — YouTube Zero Build training-reference intake (metadata only)

- **Record:** [FTNZB-YOUTUBE-TRAINING-REFERENCE-SET-2026-12-16.md](FTNZB-YOUTUBE-TRAINING-REFERENCE-SET-2026-12-16.md).
- **References:** Evolve Jake, “How To Actually Get Better At Fortnite Zero Build” (2026-10-29); TobyWanShinobi, “The ONLY Zero Build Guide You’ll Ever Need... (Advanced Fortnite)” (2026-05-07); AstoMijas, “How to PLAY the END GAMES in Fortnite ZERO BUILD | Analysis and Decisions” (2026-02-01).
- **Intake:** Public YouTube search metadata and creator descriptions/chapter markers only. Full videos and transcripts were not inspected. No downloads, copies, scraping, or ML training ingestion.
- **Potential use:** Human-review vocabulary for positioning, cover, engagement choice, movement, utility, rotations, information, resource trade-offs, and endgame timing.
- **Boundary:** Creator commentary and gameplay video are not the Overwolf GEP contract and do not establish adapter-observable fields/events. Do not infer hidden telemetry, enemy state, or event guarantees from video content.
- **Rights:** Copyright/licence and ML-training permission UNKNOWN. Public availability is not a reuse licence. Any future media extraction or training requires explicit permission or a verified suitable licence.
- **Evidence:** EXTERNAL metadata observations; no video-content inspection, annotation validation, model training, provider/runtime access, or live testing.
- **Status:** Reference catalog created; not a training dataset; no project claim promoted.
