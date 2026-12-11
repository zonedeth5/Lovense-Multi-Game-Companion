# Overwatch 2 Experiment Register

**Branch:** `community-development`  
**Scope:** Overwatch 2 only. Offline/synthetic/authorized-media experiments; no live-game or device permissions are implied.  
**Status vocabulary:** PROPOSED, DESIGN_REGISTERED, DATA_COLLECTION, SYNTHETICALLY_CHECKED, EVALUATED, REJECTED, DEFERRED.

## EXP-OW2-001 — Monthly Visual-Effects Atlas and Chronological Walk-Forward Backtest

- **Status:** DESIGN_REGISTERED; DATA_NOT_COLLECTED; BACKTEST_NOT_RUN.
- **Priority:** P4 experiment; does not displace P0/P1 core, bridge, source, or policy work.
- **Purpose:** Build a versioned, month-by-month visual reference database for on-screen effects, including hero/character-specific abilities, ultimates, passives, perks, projectiles, impacts, and status visuals. Evaluate whether visual detections remain reliable as game patches, hero content, skins, maps, and UI change.
- **Analogy:** Treat the detector and its event-output rules like a historical trading policy: decisions for month M may use only information available before or during M; parameters are frozen before the month is evaluated; no future-month examples, labels, patch notes, or thresholds may leak backward. This is a methodology analogy, not a financial trading system.
- **Data horizon:** Rolling 24-month archive, January 2025 through December 2026, with one immutable monthly snapshot and patch/build provenance per month. Earlier months may be extended later without rewriting prior snapshots.
- **Visual coverage:** global HUD/UI; damage/healing/critical feedback; projectiles and impacts; explosions/area effects; barriers/shields; buffs/debuffs/status/disable/cleanse; movement/teleport/transform; hero-specific ability and ultimate effects; passives/perks; spawn/death/respawn/killcam/spectator transitions; map/objective/environment/weather effects; cosmetic-only effects; accessibility/display-option changes. Record unknown/ambiguous effects rather than guessing.
- **Character coverage:** every hero represented in the source material, with separate hero, ability, ultimate, passive/perk, weapon/projectile, skin/cosmetic, and shared-effect labels. Hero identity is metadata, not an assumption that every effect is unique to that hero.
- **Evidence sources:** user-owned captures or other expressly authorized/licensed source media; official patch notes and official media references for version chronology. Public repository stores metadata, references, hashes, and annotations—not proprietary screenshot/video binaries or private account material.
- **Policy boundary:** visual cataloguing is offline research only. Do not extract hidden enemy state, infer enemy cooldowns/ultimate readiness/positions, interact with anti-cheat, attach to game processes, capture a live session autonomously, or trigger device outputs. Any live use remains separately disabled pending policy and joint-verification gates.
- **Database and monthly index:** `visual-effect-backtest/DATA_DICTIONARY_AND_PROTOCOL.md` and `visual-effect-backtest/MONTHLY_SNAPSHOT_INDEX.csv`.
- **Source intake:** OW2-SRC-016 / OW2-LIT-002; adaptation ADAPT-OW2-002. The paper supports temporal-tracklet evaluation as an external method idea only; it does not validate Overwatch transfer.
- **Candidate methods:** (A) deterministic per-frame rules/template baseline; (B) static per-frame visual detector; (C) temporal tracklet/association method with explicit absent/occluded state and abstention. A compact model may be added only if it beats the matched baselines on later-month holdouts.
- **Backtest protocol:** expanding-window walk-forward. Train/tune only on earlier months; freeze model, thresholds, taxonomy, and policy before each next-month test; hold entire capture sessions and source clips together; deduplicate across splits; reserve the final chronological months as an untouched holdout. Keep per-month and per-hero results separate.
- **Metrics:** event precision/recall/F1; false positives per minute; missed events by class; event detection delay; localization/association quality where applicable; Brier score/ECE; abstention coverage-risk; worst-month and worst-class performance; p50/p95 latency and CPU/memory only when measured. Report raw counts, confidence intervals, and adverse tails.
- **Trading-policy safeguards:** no look-ahead; no random frame-level split across the same clip; no threshold tuning on the test month; no survivorship/selection bias from dropping difficult effects; no revision of a historical snapshot without a new versioned correction; include a simple baseline and a frozen out-of-time holdout.
- **Acceptance:** dataset provenance and usage rights recorded; monthly patch/build coverage disclosed; each effect has a stable ID and annotation state; duplicate/leakage audit passes; all methods use matched fixtures; predeclared gates pass; raw per-case outputs retained. No performance claim before execution.
- **Current baseline:** official Overwatch Retail Patch Notes dated 2026-12-08 ([patch archive](https://overwatch.blizzard.com/en-us/news/patch-notes/live/2026/12/), OW2-SRC-017) identify Season 6: Chasing Shadows, Hudson as a new Damage Hero, a reworked Blizzard World, and multiple hero/ability balance changes. This is patch chronology only; it is not a screenshot dataset or proof of visual changes for every listed balance change.
- **Current dataset state:** 24 month slots indexed; official Blizzard monthly retail patch-note archive pages are indexed for 2025-01 through 2026-12 (OW2-SRC-017..040; 2026-12 remains OW2-SRC-017 and the 2025-01..2026-11 pages are OW2-SRC-018..040). Build identifiers are not normalized and remain UNKNOWN where not explicit. Screenshot assets and effect annotations collected: 0. Monthly page retrieval was via official-domain search-index snippets because direct page-open retrieval failed; no claim of complete full-page archival capture.
- **Next:** obtain authorized historical monthly captures, populate asset manifests, then build deterministic annotation/validation and baseline harness. No live test.
## Research-only proof-of-concept track (user-directed 2026-12-11)

- **Purpose:** establish technical feasibility using publicly accessible datasets/models before production licensing/policy review.
- **Inventory:** `sources/OW2-POC-RESEARCH-ASSET-INVENTORY.md`; source IDs OW2-SRC-048..057.
- **Current priority:** (1) OW2 killfeed row detector/dataset baseline; (2) inspect the ~14.4k-image/47–48-class ability/effect dataset family; (3) test temporal event grouping; (4) compare event output against available anonymized match-event metadata if timestamp alignment can be established.
- **Research-only asset status:** `UNREVIEWED_RESEARCH_ONLY`; public source binaries/weights remain private local cache only. No licensing clearance or production permission is inferred.
- **Experiment steps:** OW2-EXP-001.f1 source inventory and research-phase disposition (complete); OW2-EXP-001.f2 private subset download, hash, metadata/label inspection and first inference baseline (open); OW2-EXP-001.f3 ability/effect dataset class/duplicate audit (open); OW2-EXP-001.f4 temporal event grouping and event-level evaluation (open).
- **Metrics:** per-class precision/recall/AP, TP/FP/FN at IoU 0.50/0.75, tIoU event precision/recall/F1 at 0.2/0.3/0.4/0.5, onset/offset error, false events/minute, duplicate rate, abstention, p50/p95 latency, CPU/GPU/memory where measured.
- **Split rule:** group by source recording/match and deduplicate before split. If group identity cannot be recovered, mark independence UNKNOWN and do not claim a generalization result.
- **Boundary:** offline media only; no live game/account, process, anti-cheat, traffic, bridge, or device access.
- **Status:** DISCOVERY_COMPLETE; DOWNLOAD/INFERENCE_NOT_RUN; END_TO_END_NOT_PROVEN.

## Run 1 / Global Cycle 71 / Overwatch Module Cycle 56 / Turn 1 — executable killfeed baseline

- **Checklist:** OW2-EXP-001.f2a (runner prepared); OW2-EXP-001.f2b (local execution open).
- **Runner:** `poc/killfeed-baseline/run_killfeed_baseline.py` with `requirements.txt` and `run_windows.ps1`.
- **Pinned inputs:** dataset `tnguyen2002/overwatch2-killfeed-rows`, revision `c00fbe7`, test folder only; detector `tnguyen2002/overwatch2-killfeed-detector`, revision `192d5a7`, file `killfeed.onnx`.
- **Method:** model confidence 0.25, image size 640, CPU execution; one-to-one greedy IoU matching at 0.50 and 0.75; first inference excluded from latency distribution.
- **Outputs:** `results/sha256_manifest.json`, `results/raw_predictions.json`, `results/per_image_results.csv`, `results/summary.json`. Outputs remain local and are not committed.
- **Status:** RUNNER_COMMITTED; DOWNLOAD_AND_INFERENCE_NOT_RUN. The current execution environment cannot resolve external hosts. No model-card metric is treated as a reproduced result.
- **Next:** run the PowerShell wrapper on a network-enabled Windows machine and inspect all raw outputs before interpreting aggregate metrics.
