# EXP-OW2-001 — Visual-Effects Database and Backtest Protocol

## 1. Database layout

One immutable snapshot per calendar month, keyed by game build/patch. A month may contain multiple patch snapshots; never merge them into one unlabeled state.

Suggested private asset layout (do not commit proprietary binaries):
`private-media/overwatch-2/YYYY-MM/<patch-id>/<capture-id>/<asset-id>.png`

Public repository stores:
- Monthly index and patch/source references.
- Stable effect IDs, labels, annotation metadata, capture provenance, and SHA-256 hashes.
- Optional cropped/derived thumbnails only when their license and redistribution rights are explicit.
- No account identifiers, BattleTags, chat, session tokens, private captures, or original game files.

## 2. Coverage taxonomy

Each asset may carry multiple labels from these groups:

1. **HUD_AND_UI:** health/armor/overhealth, ammo, ability/cooldown indicators, ultimate meter/activation, reticle/hit marker, kill feed, objective/contest/payload, timers, status icons, critical-health vignette, scoreboard, elimination/post-match UI.
2. **COMBAT_VFX:** projectile, beam, hitscan feedback, impact, explosion, area-of-effect, fire, ice, electricity, smoke/obscuration, barrier/shield, healing, damage, overhealth, invulnerability, cleanse, buff/debuff, disable/stun/sleep, knockback.
3. **HERO_SPECIFIC:** hero ability, ultimate, passive, perk, weapon/projectile, movement/transform, spawn/death/respawn, hero-specific UI indicator.
4. **WORLD_AND_OBJECTIVE:** map hazard, objective state, environmental/weather/light, interactive object, payload, map transition.
5. **SPECTATOR_AND_TRANSITION:** killcam, replay, spectator overlay, spawn-room, round/match transition, victory/defeat.
6. **COSMETIC_ONLY:** skin/weapon cosmetic variants, emote, intro, elimination cosmetic. Do not treat cosmetic-only effects as gameplay events without separate evidence.
7. **ACCESSIBILITY_AND_DISPLAY:** color/contrast/outline/display setting and user-visible accessibility cues.

## 3. Effect record fields

Required fields for every effect record:
- `effect_id`: stable ID; never recycle.
- `snapshot_id`, `month_utc`, `patch_id`, `build_id`: chronological provenance; UNKNOWN allowed.
- `asset_id`, `asset_sha256`, `private_asset_uri`: binary reference and integrity; private URI stays out of public commits.
- `source_url`, `source_owner`, `rights_basis`, `capture_method`, `captured_at_utc`: provenance and permitted-use basis.
- `game_mode`, `platform`, `resolution`, `aspect_ratio`, `ui_scale`, `language`, `graphics_preset`: display context; UNKNOWN allowed.
- `hero_id`, `hero_name`, `ability_id`, `ability_name`, `perk_id`, `skin_id`: character-specific identity; NULL/UNKNOWN is valid.
- `effect_family`, `effect_subtype`, `actor_relation` (self/ally/opponent/environment/unknown), `screen_region`, `start_frame`, `end_frame`, `bbox_xywh`: semantic and temporal annotation.
- `visual_description`, `expected_label`, `annotator_id_pseudonymous`, `annotation_status`, `annotation_confidence`, `adjudication_status`.
- `occlusion_state`, `overlap_count`, `motion_blur`, `compression_level`, `visibility_state`, `unknown_reason`.
- `policy_class`, `live_disposition`, `retention_class`, `schema_version`.

Never infer hero, actor relation, ability, or event timing from weak visual evidence. Use UNKNOWN/ABSTAIN.

## 4. Screenshot/capture unit

A screenshot is one still observation, not necessarily one effect instance. A single screenshot can contain multiple effect records; one effect may span multiple screenshots or a short authorized clip. Use `capture_id` to group related frames and `effect_track_id` to link one effect across frames. Keep original frame timestamps and source frame indices; do not invent exact event times from a still image.

## 5. Monthly snapshot protocol

For each month:
1. Record the official monthly patch-note URL, observed publication dates, explicit patch/build identifiers (or UNKNOWN), mode-specific changes, and retrieval method/date. A search-indexed official page is not equivalent to a complete page fetch.
2. Preserve a frozen snapshot manifest and hash it.
3. Ingest only authorized source media; record rights basis before storage.
4. Annotate global/UI, generic VFX, and every hero-specific ability/ultimate/passive/perk represented by that month's media.
5. Link unchanged effects to their prior stable effect IDs; create a new version record only when visual behavior changes.
6. Mark the month PARTIAL if any source, hero, category, or patch is missing. Never label it exhaustive from patch notes alone.
7. Keep screenshots/private binaries outside public Git unless redistribution rights are documented.

## 6. Chronological walk-forward evaluation (“trading-policy” analogy)

For each test month M:
- Freeze the detector, taxonomy, thresholds, and decision policy using only data dated before M.
- Test on M once. Do not use M labels to tune the same month's results.
- Advance to M+1 only after recording raw results, errors, and model/config hashes for M.
- Keep complete capture sessions/clips in one split; no adjacent frames from one clip may cross train/test.
- Deduplicate perceptually and by hash; prevent near-identical screenshots, same replay, same match, or same patch capture from leaking across splits.
- Reserve the final chronological months as a sealed holdout until all design/threshold choices are frozen.
- Run a separate unseen-hero/ability and patch-shift report. Never average away a catastrophic month or rare-class failure.

Initial comparison set:
A. Deterministic rules/template matching (simple baseline).
B. Static per-frame detector/classifier.
C. Temporal tracklet/association with explicit absent/occluded state and abstention.

Metrics: precision, recall, F1, false positives/minute, false negatives by effect family/hero, event-level detection delay, localization/association quality, calibration (Brier/ECE), abstention coverage-risk, worst-month and worst-class results, and p50/p95 inference latency/resource cost when measured. Retain raw counts and uncertainty. Compare Pareto fronts; do not use one scalar to conceal a safety/policy failure.

A cost-sensitive signal-policy utility may be computed only after false-positive/false-negative costs are declared before the holdout. Report the full trade-off curve as well; do not select the most favorable threshold after seeing test outcomes. This is an engineering reliability analogy, not financial advice or an investment strategy.

## 7. Data quality and leakage checks

- Unique stable effect IDs and asset IDs.
- Hash verification and duplicate/near-duplicate scan.
- Snapshot month and patch chronology monotonicity.
- No future patch metadata in earlier snapshot.
- No same capture/session across train/validation/test.
- No missing labels silently treated as negatives.
- Unknown/occluded/ambiguous examples retained and counted.
- Per-hero and per-effect-family coverage matrix; missing categories explicit.
- Rights/policy gate is hard pass/fail, not a weighted metric.

## 8. Current known baseline and limits

Official Blizzard retail patch notes dated 2026-12-08 ([patch archive](https://overwatch.blizzard.com/en-us/news/patch-notes/live/2026/12/), OW2-SRC-017) describe Season 6: Chasing Shadows, a new Damage Hero (Hudson), a reworked Blizzard World, and numerous 5v5/6v6 hero and ability changes. Patch notes are version chronology, not a substitute for visual capture. The current Overwatch GEP identity/client mapping and provider health remain unresolved in the module's existing source gate; this visual experiment does not resolve them.

No screenshot assets, effect annotations, model results, or project-specific performance measurements were produced in Cycle 48.


## 5.1 Monthly chronology source status

The monthly index may record an official Blizzard retail patch-note archive as INDEXED_PRIMARY_PAGE when the official-domain page and dated retail entries are discoverable but direct page retrieval is unavailable. Preserve that retrieval limitation. Use UNKNOWN for build IDs not explicitly stated in the source; never derive build IDs from dates. This status completes source discovery only, not screenshot/VFX coverage. Patch notes are change logs, not a visual-effects inventory. Keep screenshot counts and effect-record counts at zero until authorized media is ingested and annotated.
