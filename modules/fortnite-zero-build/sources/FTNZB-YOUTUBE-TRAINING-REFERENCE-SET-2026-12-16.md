# Fortnite Zero Build — YouTube Training Reference Set

- **Intake date:** 2026-12-16
- **Module:** Fortnite Battle Royale Zero Build (issue #4)
- **Purpose:** Curate public instructional video references for human/agent domain familiarization and later annotation planning.
- **Intake type:** Metadata-only reference catalog. These videos have **not** been downloaded, copied, transcribed, or ingested into an ML training corpus.
- **Rights:** Copyright/licence and creator permission for reuse or ML training are UNKNOWN. Public availability is not permission to download, reproduce, or train on the media. Obtain explicit permission or verify a suitable licence before any media extraction or model-training use.
- **Evidence boundary:** Search-result metadata and descriptions only. Full videos and transcripts were not inspected; no gameplay events were independently labeled or verified.

## Curated references

### YT-FTNZB-001 — General Zero Build improvement and decision-making
- **Title:** How To Actually Get Better At Fortnite Zero Build
- **Creator/channel:** Evolve Jake (verified channel in YouTube search result)
- **Published:** 2026-10-29
- **Video:** https://www.youtube.com/watch?v=LyvYIXf59iQ
- **Metadata observed:** approximately 50,463 views and 937 likes at retrieval; counts are mutable.
- **Description-level relevance:** general improvement mindset and decision-making, rather than a season-specific weapon tier list.
- **Potential review tags:** decision quality, repeatable habits, learning loop, error review.
- **Limit:** No transcript or frame-level content inspected; treat creator description as a topic statement, not a verified event annotation.

### YT-FTNZB-002 — Advanced positioning, cover, rotations, and endgame
- **Title:** The ONLY Zero Build Guide You’ll Ever Need... (Advanced Fortnite)
- **Creator/channel:** TobyWanShinobi
- **Published:** 2026-05-07
- **Video:** https://www.youtube.com/watch?v=Hvi62E6awo8
- **Metadata observed:** approximately 73,167 views and 2,400 likes at retrieval; counts are mutable.
- **Description-level chapter markers:**
  - 00:00 Zero Build concepts
  - 01:16 Positioning and cover
  - 09:36 Controlled engagements
  - 14:41 Combat movement
  - 21:05 Utility as a force multiplier
  - 26:08 Rotations and map control
  - 29:44 Endgame control
- **Potential review tags:** cover availability, exposure, engagement choice, movement, utility, rotation, endgame.
- **Limit:** Chapter labels are creator-supplied metadata, not independently validated gameplay labels. Season/item context may be stale.

### YT-FTNZB-003 — Endgame analysis and decision sequences
- **Title:** How to PLAY the END GAMES in Fortnite ZERO BUILD | Analysis and Decisions
- **Creator/channel:** AstoMijas
- **Published:** 2026-02-01
- **Video:** https://www.youtube.com/watch?v=S_GWwZ7nqtQ
- **Metadata observed:** approximately 6,076 views and 238 likes at retrieval; counts are mutable.
- **Description-level chapter markers:**
  - 00:00 Endgame thinking
  - 00:29 Information in the endgame
  - 02:57 Weapon roles
  - 05:10 Resource management
  - 08:32 Locating enemies before rotating
  - 10:03 Third-party timing
  - 11:20 Positioning and rotations
  - 14:57 Storm-aware rotation
  - 16:33 Endgame timing
- **Potential review tags:** information advantage, resource state, enemy location uncertainty, third-party risk, zone timing, rotation choice.
- **Limit:** Description and chapter markers only; no video or transcript review. Creator's use of “real-world situations” is descriptive copy, not a provenance guarantee for training labels.

## Proposed annotation taxonomy (not yet applied)

1. **Situation/context:** early/mid/late match; current zone pressure; available cover; mobility/utility state.
2. **Observation:** visible threat, sound/visual cue, zone movement, teammate status, available resources.
3. **Decision:** hold, rotate, disengage, engage, reposition, recover, or use utility.
4. **Rationale stated by creator:** information, exposure, timing, cover, resource trade-off, third-party risk.
5. **Outcome:** survival, damage, elimination, improved position, resource loss, or uncertain.
6. **Confidence/provenance:** direct video observation vs creator commentary vs inferred label; timestamp and reviewer required.
7. **Version context:** season/chapter, mode, playlist, platform/input if known; unknown values remain null.

## Important separation from the companion adapter

These videos may help a human reviewer understand Zero Build strategy vocabulary. They do **not** establish the fields, event timing, or guarantees of the Overwolf Fortnite GEP contract, and they are not evidence that the companion can observe positioning, enemy locations, resources, or combat outcomes. Do not derive provider events from creator commentary. Keep adapter inputs limited to supported, consented provider observations and the existing provenance/privacy rules.

## Next bounded step

If media reuse rights are obtained, select a small authorized subset and create timestamped human-reviewed annotations with source/version and uncertainty. Until then, keep this as a link-and-metadata reference list only. Do not download media or create model-training artifacts.
