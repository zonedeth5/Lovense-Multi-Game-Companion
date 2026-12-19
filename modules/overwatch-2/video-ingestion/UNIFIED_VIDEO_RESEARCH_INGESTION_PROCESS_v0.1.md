# Unified Overwatch Video Research and Ingestion Operating Process

**Version:** 0.1  
**Date:** 2026-12-18  
**Project:** Lovense Multi-Game Companion — Overwatch 2  
**Task:** `TASK-OW2-VIDEO-INGEST-001`  
**Working branch:** `community-development`  
**Status:** USER-DIRECTED PROCESS UNIFICATION / ADDITIVE DESIGN / NOT A PROTECTED-FOUNDATION AMENDMENT  
**Inputs:** Turn 1 Stage 9 state; current repository governance, formal definitions, catalog, P0-01 candidates, and branch comparison.

## 1. Purpose and authority

This document unifies the Overwatch video-discovery prompt, ingestion mathematics, gameplay annotation boundaries, research-claim intake, PTS experiment requirements, and parallel-branch reconciliation into one operating process.

It is an additive operational layer. It does not replace or amend `STATE_CONSTITUTION.md`, `FOUNDATIONAL_AGENT_INSTRUCTIONS.md`, `MODULE_PRIMARY_GOVERNANCE_v1.2.md`, the Atomic Read Map, the formal definitions register, or the existing video-ingestion change-control charter. Where a conflict exists, preserve it and follow the higher-authority/current explicit user instruction for the bounded task; create a successor governance document before changing protected prose.

Authority order:
1. Current user direction and explicit approvals.
2. Project constitution and foundational instructions.
3. Atomic Read Map and current module governance.
4. Current task queue, issue/blocker pointers, checklist, and latest handoff/footer.
5. Formal definitions register and change-control charter.
6. This unified process.
7. Branch-local proposals, experiments, papers, creator descriptions, and model outputs.

A branch or proposal is evidence to inspect, not authority to merge or promote.

## 2. One execution lifecycle

Every execution follows the seven operational phases below. The nine-stage governance sequence remains the evidence-maturity overlay: one numbered stage and one bounded task slice per governed turn. The seven phases do not authorize skipping or combining the nine stages.

| Phase | Required operation | Completion evidence |
|---|---|---|
| ORIENT | Sign in; read current constitution, Atomic Read Map, complete shared knowledge, module governance/instructions, task queue/pointer, checklist, handoff, root footer, formal definitions, catalog, and relevant blockers. Fetch current branch heads and artifact revisions. | Exact branch/commit/blob receipts; current task, counter, blocker and next candidate resolved. |
| DECOMPOSE | Separate discovery, identity/metadata, duplicate control, quality/coverage, rights, timestamp mapping, ownership chunks, semantic intervals, execution microchunks, research claims, PTS, and persistence. | Workstream map with dependencies and explicit non-goals. |
| INVESTIGATE | Discover direct video/replay pages and qualifying new arXiv papers. Prefer original source metadata. Keep source-page claims separate from full-video observations. | Candidate records and paper records with source/version/provenance. |
| CHALLENGE | Attack novelty, duplicates, metadata, rank/hero claims, quality scores, rights assumptions, temporal continuity, decoder assumptions, and mathematical proposals. | Alternatives, confounders, falsifiers, unresolved fields, and reject/defer reasons. |
| VERIFY | Validate identities, schema, deterministic calculations, synthetic fixtures, branch diffs, and exact readbacks. Never infer playback, media truth, rights, tests, or runtime performance. | PASS/FAIL/NOT_CHECKED receipts tied to exact revisions and raw results. |
| SYNTHESIZE | Reconcile evidence and competing branches without collapsing source claims, adaptations, synthetic claims, or empirical observations. | Bounded conclusions, claim ledger, decision ledger, and explicit shortfalls. |
| COMPILE_STATE | Append artifacts; update the handoff and complete root YAML footer; fetch back exact content and commit identity. | Append-only state, complete footer, exact readback, one next bounded objective. |

Nine-stage overlay:
1. State extraction/governance initialization.
2. Orthogonal concept research.
3. Mathematical decomposition.
4. Technical/synthetic verification.
5. Adversarial review.
6. Dialectic synthesis.
7. Claim certification.
8. Architecture adaptation.
9. Persistence and recursive audit.

The current Turn 1 state is Stage 9, Step 7 P0-01 schema/validator work. Its two candidate schemas remain unselected drafts. The next technical action recorded by the current reconciliation is a versioned successor schema that preserves both candidates and all P01-01..P01-36 identifiers. P0-04 publication durability and OW2-BLK-006 rights/evidence gates remain separate.

## 3. Unified data and processing architecture

Keep the four layers distinct:

### A. Timestamp map
Owns source presentation timestamps, rational timebase, stream identity, decoder-output identity, timestamp-map revision, clock mapping, eligibility, quarantine, equal-PTS groups, and timestamp uncertainty. PTS and DTS are distinct. Decoder output order is not packet order.

### B. Primary ownership chunks
Owns exact, non-overlapping eligible frame ordinals. Intervals are half-open: `[start_ordinal, end_ordinal)`. Every eligible frame has exactly one primary owner. Context overlap is a reference only and never creates duplicate ownership.

### C. Semantic intervals
Owns fight, engagement, event, action, and behavior intervals. They may overlap, must retain clock identity and uncertainty bounds, and never alter primary chunk ownership. Event identity may span multiple chunks.

### D. Execution microchunks
Temporary decode, transfer, batch, and model-execution units. They do not redefine source identity, semantic boundaries, or primary ownership.

The default flow is:

`source reference → metadata snapshot → duplicate/eligibility decision → authority gate → (authorized bytes only) media probe → timestamp map → frame eligibility/quarantine → primary ownership plan → execution microchunks → versioned worker observations → cross-worker reconciliation → separately reviewed semantic annotations → evaluation`.

A public URL alone does not enter the authorized-bytes path.

## 4. Video discovery, candidate identity, and quality

Discover full VODs, coaching/VOD reviews, public replay pages, replay codes with usable source pages, and educational breakdowns. Cover Moira and Kiriko deliberately and measure their representation. Include support survival, positioning, healing/damage balance, cooldown/ultimate use, threat response, disengagement, fight start/progression/end, and ambiguous transitions. Stratify by rank, role, 5v5/6v6, map, mode, patch, composition, and upload year.

Prefer 2026 uploads when quality and relevance are comparable. Do not discard historically useful or lower-ranked examples solely because of upload date. Preserve the distinction between the research/reference catalog and any later training/backtest cohort; cohort inclusion requires explicit, leakage-safe stratification and cannot be inferred from catalog inclusion.

Deduplicate by:
1. Canonical YouTube video ID.
2. Canonical replay-page identity.
3. Replay code plus source context.
4. Content hash only for an authorized local copy.

A multi-hero video remains one source artifact. Do not assign a new candidate ID to a duplicate.

Every candidate records: stable ID; direct URL; platform; artifact type; canonical video/replay identity; exact title/uploader/publication date where verified; hero(s); rank/role where verified; match format; mode/map/patch; duration/outcome; metadata provenance and observed time; playback status; annotation status; acquisition authority; rights state; duplicate key; confidence; unresolved fields; and relevance score.

Quality score (0–100):
- Hero relevance 0–20.
- Gameplay-event usefulness 0–20.
- Metadata completeness 0–15.
- Rank/skill coverage 0–10.
- Source traceability 0–10.
- Temporal continuity 0–10.
- Novelty 0–10.
- Research/annotation usefulness 0–5.

Score components independently. A score never proves rights, playback, annotation quality, or training eligibility. Do not infer rank from title wording or creator reputation. Keep metadata verification, playback, annotation, and acquisition authorization as separate state fields.

Current catalog audit:
- Catalog: `modules/overwatch-2/research/OVERWATCH_VIDEO_INGESTION_CANDIDATES_2026-12-18.md`.
- Revision at audit: `e246e4aea8e3b41ba9741242b45ac0f674df992e`.
- 112 candidate table rows; highest listed ID OWV-114; next sequential candidate ID OWV-115, subject to a final duplicate check.
- 17 rows use an explicit VERIFIED marker. Other rows contain heterogeneous metadata/provenance descriptions; many explicitly state full playback NOT_CHECKED. Do not report 112 or 114 as verified-video count.
- The catalog's current last-column evidence text mixes metadata provenance and verification state. Future additive schema work must separate `metadata_verification_status`, `playback_status`, `annotation_status`, `rights_state`, and `acquisition_authorization`.

## 5. Research claims and PTS

Target two genuinely new, high-signal arXiv claims per execution. Two is a target, not a quota. If fewer than two are verified, record each unfilled slot as NO_NEW_CLAIM with the actual search scope and reason. Do not recycle papers or pad the ledger.

Each paper claim includes title/authors, arXiv ID/version/direct URL, research question, method, exact evaluation context/result, mathematical formulation, assumptions, limitations/confounders, Overwatch-ingestion relevance, concrete adaptation, required telemetry, synthetic/empirical test design, falsifier, evidence class, and verification status. Literature results are EXTERNAL, not Overwatch EMPIRICAL evidence.

Keep source claims, project adaptations, synthetic/math claims, and promoted claims in separate linked ledgers. The research branch `research/signal-fusion-pixel-mapping` remains a separate owner of synthetic/math/simulation claims; do not merge those claims into the external-paper ledger.

PTS is a separate local-model workflow. Do not claim PTS execution on hosted models. A PTS experiment must specify model identity, dataset/revision, prompt/context, expected answer/checker, success/failure, intervention and baseline, sample count, settings/seed, compute/time budget, output fields, confounders, and replication. Separate token probabilities, sentence probabilities, latent readouts, heuristic links, and causal intervention evidence. Do not download models or datasets without explicit authorization.

## 6. Mathematical measurements and missingness

Record source duration; eligible/quarantined frame counts; unique PTS and equal-PTS group counts; timestamp discontinuities; chunk count and duration distribution; target-duration overrun; decode and processing wall time; processed media seconds; throughput; peak memory; queue occupancy; producer/consumer idle time; load imbalance; required-event interval coverage; frames per required interval; annotation yield per processed minute; timestamp uncertainty; and semantic-boundary uncertainty.

Also retain the existing variable registry in `MODULE_PRIMARY_GOVERNANCE_v1.2.md`:
- Source identity/eligibility: source and revision IDs, canonical URL/video ID, catalog ID, creator, publication/upload date, duration, views/likes, description/language, game/version/patch, role/hero/map/mode/category/chapters, discovery query, metadata time/completeness, duplicate key, eligibility, rights/authorization, ingestion/retry/error state.
- Stream/media: container, stream counts, codecs, pixel format, dimensions, nominal/average frame rates, VFR indicator, duration/frame count, rational timebase, audio sample rate/channel layout, keyframe index, stream metadata, probe tool/version/status.
- Timestamp/frame/chunk lineage: timestamp-map revision, frame index, PTS/DTS, timebase numerator/denominator, presentation/decode seconds, uncertainty bounds, monotonicity, equal-PTS group, segment/chunk IDs, ordinal bounds, PTS bounds, keyframe anchor, primary owner, context references, boundary kind, chunk-plan revision, decode/quarantine state.
- Worker/resource telemetry: worker/revision, decoder/encoder and versions, hardware mode/device, job/attempt/lease/retry, queue wait, decode/transfer/processing/wall time, frames decoded/emitted/dropped/duplicated, FPS and media-minutes per wall-minute, peak memory, CPU/GPU usage and memory, input/output/allocated/cache/quota/free-space bytes, sample interval/status.
- Sampling/quality: sampling tier/rate/interval, native FPS, coarse/focused/dense intervals, scene/audio/OCR/visual scores, event candidate recall, frame/mean/max timestamp error, timestamp agreement, decode completeness, processing status.
- Annotation lineage/context: source/timestamp-map/frame/PTS/timebase/chunk refs; match/engagement/event identity and type; actor/target/team/hero/role/map/mode/composition/patch/phase/fight context; event time and uncertainty intervals; player/ally/enemy state and position fields; ability/cooldown/ultimate/support response fields; outcomes, survival, space change, annotation/review/adjudication/abstention and confidence fields.
- Temporal anchors: `t_position_ready`, `t_tank_commit`, `t_support_response`, `t_enemy_response`, `t_space_change`, `t_conversion`; preserve the registered `delta_t_*` relationships, clock mapping, censoring, interval order and uncertainty.
- Evaluation: creator/video/match groups and splits; chronological holdout; hero/role/map/mode/patch/composition strata; event precision/recall/F1; onset/offset error; temporal IoU; interval coverage; timing/relationship accuracy; outcome calibration/Brier; abstention; false events/minute; duplicate rate; review time/video minute; held-out creator/match/rank/hero performance; confidence calibration; baseline and evaluation protocol revisions.

The field registry is not permission to collect every field. Policy-restricted or hidden tactical state remains excluded or quarantined. Annotation must be based on authorized, visible evidence and retain OBSERVED/INFERRED/AMBIGUOUS/MISSING/UNDEFINED/ORDER_UNRESOLVED states. Do not infer enemy health, location, ability readiness, ultimate readiness, or other prohibited competitive intelligence from unavailable/hidden information.

For all measurements:
- Missing is not zero.
- Use the P0-03 metric-local VALUE/UNAVAILABLE union and closed reason codes.
- Propagate unavailable dependencies.
- Never conceal a zero denominator with epsilon.
- Keep raw samples and sample counts for quantiles.
- Distinguish exact source time, decoder time, and mapped/estimated time.

## 7. Decoder and toolchain candidates

- Decord: primary frame-reader benchmark candidate; not declared superior.
- PyAV: timestamp-correctness reference.
- NVIDIA DALI: conditional pending GPU/runtime compatibility evidence.
- Compare only under the same media, timestamp-map, frame selection, hardware, and output workload. Measure throughput, timestamp preservation, frame completeness, memory, queue/load balance, and boundary correctness.

Two dependency-manager branches overlap:
- `feature/shared-media-toolchain`: PowerShell 5.1 module with FFmpeg/FFprobe/FFplay discovery and optional Python/Decord profiles. Its own checklist leaves parser/import, check-only/WhatIf/report, installation, and consumer integration verification open.
- `feature/encoding-dependency-manager`: PowerShell 5.1 read-only-by-default dependency module with opt-in installation and allowlisted Python packages. It uses a different WinGet package ID (`Gyan.FFmpeg.Shared` versus `Gyan.FFmpeg`) and a separate module path.

Treat these as competing implementation candidates, not two components to install. No install, upgrade, package-manager call, GPU setup, or local media operation is authorized by this document. First reconcile package identity, output contracts, path discovery, error semantics, PS 5.1 compatibility, and tests; select one shared interface only after exact static review and user-approved test execution.

## 8. Branch reconciliation and integration policy

`community-development` is the active working branch for this task. `main` is the repository default/stable branch, not the task's current state pointer. At audit opening, community was 2,819 commits ahead of main and main was 7 ahead of community; histories are divergent. Current branch HEAD after the sign-in commit: `8f91b7876f17cfee01ba37e8a61095e8ae14a278`. Main HEAD: `758f8fcc7613a0c3fa89c67989aa2504fd77f192`.

Branch findings (comparison counts are against the previously observed community head `c081b3efad47815897fe5486a1e1d6bf494402a5`; re-fetch before any future merge):
| Branch | Observed ahead/behind | Disposition |
|---|---:|---|
| `main` | community +2819 / main +7 | Diverged. Do not merge wholesale. Stage 3 repository-inspection report is byte-identical across branches; main's F7 certification differs from the corrected community version; main footer has stale counters. |
| `feature/shared-media-toolchain` | +27 / -144 | Preserve as dependency-manager candidate A; runtime tests open. |
| `feature/encoding-dependency-manager` | +5 / -144 | Preserve as dependency-manager candidate B; overlaps candidate A; package ID differs. |
| `work/ow2-offline-replay-event-id-boundary` | +5 / -602 | Downstream synthetic replay comparator/event-ID candidate; branch source differs from community. Review and test separately before any cherry-pick. |
| `research/signal-fusion-pixel-mapping` | +71 / -2502 | Separate research/synthetic claim ledger; no automatic merge into product branch. |
| `ow2-matching-graph-input-boundary` | +37 / -825 | No video-ingestion source delta identified in the inspected comparison; preserve branch. |
| `ow2/map-mode-context` | +32 / -1275 | Separate game-context work; no video-ingestion source delta identified in inspected comparison. |
| `ow2/match-session-lifecycle` | +94 / -1275 | Separate lifecycle work; no video-ingestion source delta identified in inspected comparison. |
| `ow2/roster-privacy-minimization` | +119 / -1275 | Separate privacy work; no video-ingestion source delta identified in inspected comparison. |
| `ow2-src-005-remediation-run3-2026-12-16` | +6 / -1176 | Separate source-remediation task; no video-pipeline merge. |
| `core/immutable-standards` | +1 / -2792 | Protected-core reference; no autonomous merge. |
| `exp/multimodal-conformal-fusion` | +3 / -538 | Experimental research; retain isolated. |
| `exp/ow2-wasapi-audio-cues` | +2 / -538 | Experimental audio cue path; retain isolated. |
| `exp/ow2-workshop-log-tailer` | +3 / -538 | Experimental log-tail path; retain isolated. |
| `exp/windows-graphics-capture-roi` | +2 / -538 | Experimental capture path; retain isolated. |
| `work/game-overwatch2` | +0 / -2794 | Stale work branch; no new delta. |

The repository listed 27 branches. The following were inventoried by name but not fully compared at this audit: `feature/standalone-powershell-deployment`, `integration/lovense-combined-powershell-audit`, `ow2-src-005-stage9-review-2026-12-16`, `prototype/v0.1-desktop-bridge`, `scope-fortnite-zero-build`, `work/experimental-integrations`, `work/game-deadlock`, `work/game-fortnite`, `work/game-league-of-legends`, and `work/shared-lovense-lan`. Do not infer their current heads or contents from branch names.

Branch integration protocol:
1. Fetch current branch HEAD and merge base against current `community-development`.
2. Compare commit graph and changed paths.
3. Fetch exact candidate files from both sides; compare blob/content, not filenames alone.
4. Classify each delta as ADOPT, DEFER, REJECT, DUPLICATE, or NOT_RELEVANT, with provenance and falsifier.
5. Preserve branch and source commit. Never cherry-pick a whole branch merely because it is ahead.
6. For ADOPT, create the smallest patch on an isolated branch, run the exact declared tests, inspect raw results, then fetch back exact blobs and commit identity.
7. Promotion into `community-development` requires the existing fork → evidence → review/promotion → majority-vote/change-control gate. No automatic merge or canonical promotion.

## 9. Rights, safety, and evidence gates

- Discover hyperlinks before proposing acquisition.
- URL accessibility, creator description, and public replay hosting do not establish permission to download, retain, annotate, redistribute, or train.
- Record owner/authority, permitted purpose, restrictions, retention, and review status separately.
- No scraping/circumvention, authentication bypass, paywall bypass, private endpoint, credentials, or undocumented acquisition.
- No device commands, Lovense hardware, game-process inspection, live provider/account/network, or actuation.
- OW2-BLK-006 remains ACTIVE. Rights UNKNOWN/DEFERRED; media bytes NONE_ACQUIRED; playback NOT_CHECKED; annotation adjudication NOT_STARTED; training/real-data backtest/empirical transfer/production/live use NOT_RUN and not authorized.
- Synthetic tests validate mechanics/contracts only. They are not real-video validation.

## 10. Evidence, claim, and output rules

Evidence classes: DEFINITION, INVARIANT, VARIABLE, PATTERN, DERIVATION, OBSERVATION, HYPOTHESIS, SIMULATION, EXTERNAL, EMPIRICAL, DECISION. Preserve epistemic states: OBSERVED, INFERRED, AMBIGUOUS, MISSING, UNDEFINED, ORDER_UNRESOLVED.

Every claim records ID, provenance, assumptions, uncertainty, confounders, alternative explanation, falsifier, and verification status. Every execution reports:
- Execution identity and exact repository/governance/catalog revisions.
- New candidates only; duplicate/rejection records separately.
- Two arXiv claim slots or explicit shortfall.
- Mathematical adaptations and dependencies.
- Coverage audit with unknown strata retained.
- PTS experiment or NO_NEW_PTS_EXPERIMENT.
- Evidence gaps and rights state.
- Repository changes and exact readback, or NO_REPOSITORY_CHANGE.
- One bounded next handoff.
- Valid JSON output and complete YAML footer.

## 11. Process efficiency telemetry

Measure, do not assume:
- Accepted new candidates per research/review minute.
- Verified metadata fields per review minute.
- Duplicate/rejected candidate rate.
- Unique qualifying claims per paper-review minute.
- Shared-source review time versus claim-specific verification time.
- Accepted evidence bytes per review minute.
- Decode/processing throughput and resource cost.
- Annotation yield per processed minute.
- Coverage gain per byte and per human-review minute.
- Rework, failed validation, and branch-integration conflict rates.

A zero-new-video run may be successful if it reduces uncertainty or validates prior records. A process design is not an efficiency improvement until the baseline and post-change measurements support it.

## 12. Current state and next handoff

- Turn 1: Stage 9 Step 7 P0-01 schema/validator draft and parallel candidate reconciliation recorded.
- Candidate A: 9 record types, schema 0.2.0, 36 descriptors; not canonical or tested.
- Candidate B: 11 record types, 36 descriptors; supplemental, not canonical or tested.
- No executable fixtures/generators, JSON Schema engine, independent decoder oracle, or cross-language CBOR conformance run.
- P0-04 publication durability OPEN; no target platform selected.
- OW2-BLK-006 ACTIVE; rights UNKNOWN/DEFERRED.
- No media bytes, playback, annotation adjudication, training, empirical transfer, or live operation.
- Two arXiv claim slots were not filled during this repository/process reconciliation; no literature search was performed in this bounded scope.

**Next bounded objective:** adversarially review the two P0-01 schema candidates and this process's branch mappings, then prepare a versioned successor schema plan that preserves both source candidates and all P01 identifiers. Do not implement validators, merge branches, install dependencies, or access media in that next step without its own acceptance/authorization gate.
