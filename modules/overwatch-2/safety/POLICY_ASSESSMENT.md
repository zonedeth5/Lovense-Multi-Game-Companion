# Overwatch 2 Policy Assessment

**Date:** 2026-12-10  
**Status:** Preliminary; not legal advice and not a publisher authorization.

## Exact proposed behavior under review
A companion app receives game-related events from an external provider or user-directed input, maps selected events to user-configured Lovense outputs through the separate shared bridge, and may operate while Overwatch 2 is running. The exact source, output, timing, and competitive effect must be assessed per feature.

## Evidence
- Blizzard EULA restricts unauthorized cheats, bots, hacks, software that changes/facilitates gameplay, data mining, and unauthorized connections. Source: https://www.blizzard.com/en-us/legal/08b946df-660a-40e4-a072-1fbde65173b1/blizzard-end-user-license-agreement
- Blizzard Overwatch forum statement (2018) says third-party software providing enemy position, health, ability use, or ultimate readiness undermines competitive integrity and is not permitted. Source: https://us.forums.blizzard.com/en/overwatch/en/overwatch/t/unauthorized-third-party-software/213220
- Blizzard Defense Matrix article for Overwatch 2 discusses unapproved peripherals/software and third-party software that reads/processes game information to provide automation or exploitive information for advantage. Source: https://overwatch.blizzard.com/en-us/news/24173281/

## Preliminary classification
- Technical source: DIRECT_DOCUMENTED only if exact GEP support and provider contract are confirmed; otherwise UNKNOWN / USER_DIRECTED / OFFLINE_ARTIFACT_ANALYSIS as applicable.
- ToS risk: R2 REVIEW_REQUIRED for any live game-derived haptic feedback until exact source and output behavior are clarified. Escalate to R3 if it exposes tactical/competitive information or automates gameplay.
- Disposition: OFFLINE_ONLY for current implementation/testing; LIVE_DISABLED.
- Clearly exclude: enemy position, health, ability state, ultimate readiness, hidden/tactical intelligence, automated gameplay, anti-cheat interaction, process memory, injection, traffic interception, unsupported endpoints, and bypasses.
- Do not interpret user ownership of the device, external capture, or passive operation as publisher permission.

## Required before any live-use proposal
1. Exact source and game identity documented.
2. Current policy clauses and any publisher/provider permission mapped to exact event/output behavior.
3. Competitive-integrity review for each mapping.
4. Privacy, data minimization, retention, and logging review.
5. Explicit user approval for a specific bounded joint test, including purpose, expected behavior, risks, stop/rollback procedure.
6. Keep all live validation NOT_RUN / BLOCKED until that gate passes.

This is a conservative engineering classification, not a legal conclusion.

## Current-source review and feature-level disposition — 2026-12-10

**Review status:** Dossier updated from current official Blizzard materials retrieved 2026-12-10. This is an engineering risk assessment, not legal advice or a Blizzard authorization. Live game-derived outputs remain LIVE_DISABLED.

### Policy text established by primary sources

1. **Blizzard EULA — License Limitations, Section 1.C (Cheating).** The current official EULA prohibits unauthorized methods, whether hardware, software, or combined, that influence or facilitate gameplay and thereby grant an advantage. It separately prohibits bots, unauthorized access/modification of platform software, and unauthorized code/software used in connection with the platform that changes or facilitates gameplay or other functionality. The same section's **Data Mining** clause prohibits unauthorized processes/software that intercept, collect, read, or mine information generated or stored by the platform; Blizzard reserves discretion to allow certain third-party user interfaces. The **Unauthorized Connections** clause also restricts unauthorized connections using third-party tools.
   - Source: https://www.blizzard.com/en-us/legal/bfbbb648-bcc6-4b78-a5c7-e2fe20c135df/blizzard-end-user-license-agreement
   - Evidence: EXTERNAL; retrieved 2026-12-10. The accessible source extract did not expose a clear effective/revision date; recheck before any later live-use decision.
2. **Overwatch 2 Defense Matrix article.** Blizzard describes cheat software as third-party software that reads and processes game information and provides automation or exploitive information to gain an upper hand; the article characterizes such use as against the In-Game Code of Conduct and Battle.net EULA.
   - Source: https://overwatch.blizzard.com/en-us/news/24173281/
   - Evidence: EXTERNAL; retrieved 2026-12-10. The article is about cheats/advantage, not a direct ruling on benign haptic feedback.
3. **Blizzard Overwatch forum statement, 2018-09-19.** A Blizzard representative states that third-party applications impeding competitive integrity are not allowed and names enemy position, enemy health, enemy ability usage, and Ultimate readiness as examples of prohibited competitive-information outputs. It also quotes the then-applicable EULA concepts. This is useful Overwatch-specific interpretation but is older and does not answer the present haptic use case.
   - Source: https://us.forums.blizzard.com/en/overwatch/en/overwatch/t/unauthorized-third-party-software/213220
   - Evidence: EXTERNAL; dated 2018-09-19; supporting, not sole current authority.

### Interpretation boundaries

- An Overwolf GEP feature being documented or technically available does **not** by itself prove Blizzard authorization for this product's collection, transformation, or haptic output.
- The EULA's third-party-UI exception is discretionary. No reviewed source confirms that Overwolf GEP, this companion, or the proposed haptic mapping is covered by a Blizzard authorization or exception.
- A haptic output is not automatically an input peripheral, bot, cheat, or competitive advantage. However, if a live output materially facilitates gameplay, supplies otherwise hidden/timely information, or depends on unauthorized collection of platform-generated data, the EULA concerns may apply. The reviewed materials do not define the boundary for user-configured tactile feedback.
- A source that is external to the game process may reduce some technical risks, but does not independently resolve the EULA's collection/reading restriction or authorize the output.
- User ownership, personal/non-commercial use, local processing, and no direct device transport do not themselves establish publisher permission.

### Source-to-output matrix

| Candidate source/event | Proposed output | Policy reading | Technical-method / ToS-risk / disposition |
|---|---|---|---|
| Game/session lifecycle (game_state, match start/end) | User-configured, non-tactical session cue | Not named as prohibited in reviewed Overwatch-specific examples. Still derived from platform/game state; whether this provider collection is authorized and whether the cue facilitates gameplay is unresolved. | External provider / R2 REVIEW_REQUIRED / OFFLINE_ONLY; LIVE_DISABLED |
| Game mode, queue type, map, match metadata | Context-only cue or profile selection | No reviewed Blizzard source specifically prohibits these fields as such. Collection remains subject to Data Mining authorization; map/mode cues could affect player decisions depending on timing/context. | External provider / R2 REVIEW_REQUIRED / OFFLINE_ONLY; LIVE_DISABLED |
| Kill / assist / death | Haptic event for the user's own recorded event | These are not the named enemy-position/health/ability/ultimate examples. Nevertheless, real-time combat feedback may facilitate gameplay or alter attention/timing. No source confirms the exact mapping is allowed. | External provider / R2-R3 REVIEW_REQUIRED / OFFLINE_ONLY; LIVE_DISABLED |
| Roster / player identifiers | Any haptic or display output | Avoid collecting or exposing names, IDs, enemy roster details, or other identifiers unless a necessary, separately reviewed purpose exists. Roster-derived opponent information can become competitive intelligence; privacy risk is independent of ToS risk. | External provider / R3 REVIEW_REQUIRED / EXCLUDE_FROM_LIVE; minimize in offline schemas |
| Enemy position, health, ability use, ultimate readiness, hidden state, tactical recommendations | Any output | Directly overlaps examples Blizzard identified as undermining competitive integrity. | Any source / R3 HIGH / REJECTED_LIVE; do not implement as operational live functionality |
| User-triggered manual event with no game data read | User-selected personal cue | Avoids the specific game-data collection path, but reviewed sources do not expressly authorize gameplay-affecting third-party cues. It must not trigger or automate game actions. | Manual input / R1-R2 REVIEW_REQUIRED / OFFLINE_ONLY until policy review |
| Synthetic events / offline fixtures | No live game output; test-only normalization | No live platform data collection or gameplay effect occurs in the synthetic harness. This is permitted for development under project governance; it does not establish live permission. | Synthetic / NOT_APPLICABLE_TO_LIVE_TOS / OFFLINE_ALLOWED |

**Risk levels are engineering triage labels, not Blizzard classifications:** R1 = lower apparent policy exposure but unresolved; R2 = material unresolved authorization/facilitation question; R3 = high risk or directly conflicts with stated competitive-integrity examples.

### Required implementation gates

1. Keep all live GEP subscriptions and game-derived haptic outputs disabled until the exact Overwatch 2 retail-client mapping, provider authorization, and source-to-output use are clarified.
2. Do not implement or test operational paths for hidden/tactical enemy information, automated gameplay, process access, injection, traffic interception, or anti-cheat interaction.
3. For offline schema work, preserve raw/normalized separation; redact player identifiers; do not log raw GEP payloads or BattleTags; use synthetic fixtures.
4. Any future live proposal must be reviewed per exact event, field, timing, recipient, output, and game mode. The user's joint test approval is necessary but does not substitute for publisher permission.
5. Obtain written Blizzard clarification on whether (a) the proposed third-party GEP source is an authorized interface for Overwatch 2 and (b) user-configured haptic cues for the listed self/match events are allowed, including whether mode/ranked-play distinctions apply.

### Open policy questions / counterevidence

- Does Blizzard explicitly authorize Overwolf's current Overwatch GEP integration for the Overwatch 2 retail client, and does that authorization extend to this companion rather than only Overwolf's own supported UI use?
- Does Blizzard treat non-visual tactile cues for a user's own match/session events as gameplay facilitation or an unfair advantage? No reviewed policy source resolves this.
- Does the answer differ by event class (session metadata vs combat events), competitive vs non-competitive modes, or user accessibility use? No reviewed source resolves this.
- Counterpoint: self-event feedback may merely duplicate information already presented by the game and may not reveal hidden information or automate play. That reduces the apparent competitive-information concern, but it does not answer the EULA collection/authorization clause or prove the output has no gameplay effect.

**Disposition:** OFFLINE_ONLY; LIVE_DISABLED for all game-derived event-to-haptic mappings. Hidden/tactical intelligence remains REJECTED_LIVE. Task is PARTIALLY_COMPLETE until authoritative publisher clarification is obtained or the user explicitly chooses to retain the live-disabled disposition without seeking clarification.
