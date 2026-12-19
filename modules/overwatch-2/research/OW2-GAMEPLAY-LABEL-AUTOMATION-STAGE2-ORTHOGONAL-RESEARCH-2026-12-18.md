# Overwatch Gameplay Label Automation — Stage 2 Orthogonal Research

**Task:** TASK-OW2-GAMEPLAY-TELEMETRY-001 / OW2-GT-001  
**Run/cycle/turn:** Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / Turn 1  
**Stage:** 2 — Orthogonal concept research  
**Branch:** community-development  
**Retrieval date:** 2026-12-18  
**Scope:** Full-text literature intake for automated event labeling and label-review prioritization. This is an independent downstream annotation workstream; it does not alter the video-ingestion/chunking task.

## Source 1 — Gameplay Highlights Generation

- **Authors:** Vignesh Edithal, Le Zhang, Ilia Blank, Imran Junejo (AMD).
- **Identifier/version:** arXiv:2505.07721v1, submitted 2025-05-12; PDF labels itself a preprint dated 2025-05-13. The manuscript first page separately states December 6, 2023. Preserve this date discrepancy; use the arXiv version date for repository intake.
- **Full text:** https://arxiv.org/pdf/2505.07721
- **arXiv record:** https://arxiv.org/abs/2505.07721
- **Venue / peer review / DOI:** No peer-reviewed venue or DOI verified in the inspected full text or arXiv record. Treat as an arXiv preprint, not as peer-reviewed.
- **Methods:** One-second gameplay clips classified into event classes/background; 32 RGB frames sampled per one-second interval for X-CLIP; per-game prompt template includes game name, event name, and event description. VIA was used for human interval annotation. Decord/PyAV/torchvision used for frame extraction and preprocessing. Model finetuned on mixed FPS-game data; ONNX INT8 post-training quantization evaluated.
- **Dataset:** Five FPS titles; 110 GB reported; 4,408 manually annotated positive events and 2,745 sampled background intervals (7,153 total). Overwatch 2 contributes 137 positive events and 99 background examples (236 total): 66 kills, 38 deaths, 33 power-use events. OW2 is therefore a low-resource subset and contains no healer-specific support-response taxonomy.
- **Reported metrics:** Non-quantized X-CLIP OW2 accuracy 89.7%, mean F-score 0.90, OVO AUC 0.99. Quantized OW2 accuracy 76.9%, mean F-score 0.76, OVO AUC 0.95. Overall multi-game test accuracy 94.3%; quantized overall accuracy 92.9%. On an unseen Apex Legends YouTube clip, sliding-window average accuracy 89.2%, with kill accuracy 69.0%, death 100%, background 96.7%. The paper also reports ~0.15 s inference per one-second clip and a 13 FPS gameplay drop in its test setup.
- **Important limitations:** The OW2 subset is small and imbalanced; the study does not evaluate healer responses, ally-threat causal ordering, or the user's YouTube catalog. Its own dataset was captured by testers, not sourced from the user's candidate catalog. The paper reports an 80/20 split but the inspected text does not fully establish whether all correlated footage was separated by creator/video/match; do not assume leakage-safe grouping. The Apex YouTube evaluation is a single 20-minute video and uses a three-second sliding window, so it is not a robust estimate of generalization. Accuracy alone can hide class imbalance and event-boundary error.
- **Direct relevance:** Demonstrates a concrete, game-conditioned, one-second clip classification baseline with human interval labels and explicit background sampling. It also provides an OW2-specific warning: cross-game FPS training did not remove the low-resource OW2 gap, and quantization sharply degraded the OW2 subset. It is not evidence that the same performance transfers to the user's corpus.

## Source 2 — Boundary-Centric Active Learning for Temporal Action Segmentation (B-ACT)

- **Authors:** Halil Ismail Helvaci and Sen-ching Samson Cheung.
- **Identifier/version:** arXiv:2604.15173v1, submitted 2026-04-16.
- **Full text:** https://arxiv.org/abs/2604.15173 (full text inspected in arXiv HTML).
- **Venue / peer review / DOI:** No peer-reviewed venue or DOI verified in the inspected record. Treat as an arXiv preprint.
- **Methods:** Two-stage, clip-budgeted active learning. Stage 1 ranks unlabeled videos by mean frame-level predictive entropy estimated with Monte Carlo dropout. Stage 2 identifies predicted label transitions and selects boundary frames using a score combining neighborhood uncertainty, class ambiguity/margin, and temporal prediction gradient. The annotation request labels selected boundary frames; surrounding context is retained as unlabeled training context. The main configuration uses 10 stochastic passes, a 20-frame context clip, and five queried boundaries per selected video.
- **Datasets:** GTEA, 50Salads, and Breakfast temporal-action-segmentation datasets; not esports or Overwatch footage.
- **Reported annotation budgets and metrics:** Four active-learning rounds; total labeled-frame budgets 0.5% on GTEA and 0.16% on 50Salads and Breakfast. B-ACT reports best results against its listed baselines on all three datasets. Example GTEA results at 0.5% budget: F1@{10,25,50}=70.8/61.2/42.2, Edit=66.6, frame accuracy=61.5; the cited Su et al. baseline has F1@50=27.3 and Edit=57.0. 50Salads at 0.16%: F1=64.7/62.4/52.6, Edit=56.7, accuracy=73.2. Breakfast at 0.16%: F1=67.5/61.5/50.9, Edit=67.5, accuracy=70.5.
- **Important limitations:** Human activity datasets are not Overwatch; labels and action durations differ. Boundary selection depends on a minimally competent initial model. The authors report a cold-start regime where uncertainty/transition proposals can be no better than random at extremely low annotation budgets. A single boundary-frame label may be insufficient for semantically compound game events unless surrounding context is shown to the reviewer. No result establishes label efficiency on the user's corpus.
- **Direct relevance:** A candidate way to reduce annotation effort after a baseline model exists: prioritize uncertain event boundaries for human review rather than labeling every frame or every second uniformly. Retain random/equidistant selection as a cold-start baseline and show contextual clips to reviewers while storing precise frame/time evidence.

## Two source-backed claims

### OW2-KNOW-043 — Game-conditioned one-second clip classification is a viable FPS baseline, but OW2 scarcity and quantization materially constrain expected performance

- **Exact claim:** Edithal et al. describe an X-CLIP pipeline that classifies one-second FPS clips from 32 sampled RGB frames using game-conditioned event prompts and a background class. Their reported Overwatch 2 test subset contains 137 positive events plus 99 background intervals; reported non-quantized performance is 89.7% accuracy / 0.90 mean F-score / 0.99 OVO AUC, while INT8 quantization lowers OW2 accuracy to 76.9% and mean F-score to 0.76. This is source-reported performance on their own captured dataset, not a result on the user's YouTube corpus.
- **Source:** arXiv:2505.07721v1; Edithal, Zhang, Blank, Junejo; retrieved 2026-12-18; full PDF inspected.
- **Evidence class/status:** EXTERNAL; source-reported results; NOT_REPLICATED; UNPROMOTED.
- **Assumptions / uncertainty:** Reported split and metric aggregation are accepted as stated; the precise split grouping is not fully established in the inspected text. The sample is low-resource and class composition differs from this project.
- **Alternative explanation / counterevidence:** Performance may depend on event definitions, capture conditions, prompts, and class mix rather than architecture alone; 89.7% aggregate accuracy can mask rare-class errors.
- **Falsifier / review trigger:** Full paper correction, dataset/split details showing a different OW2 sample definition, or independent reproduction failing to recover the reported table would require revising the source record. Project transfer remains untested until eligible, independently adjudicated OW2 examples exist.
- **Project implication:** Keep a one-second, game-conditioned clip classifier as a simple baseline candidate, but use event-specific precision/recall/F1, boundary error, false events/minute, and creator/video/match-grouped holdouts. Do not quantize or choose a model based on the paper's aggregate accuracy.

### OW2-KNOW-044 — Boundary-focused active review is a candidate label-budget optimizer after a minimally informative baseline exists

- **Exact claim:** B-ACT selects videos using mean frame predictive entropy, then selects candidate transition frames using local uncertainty, class ambiguity, and temporal prediction change; it requests labels at selected boundaries while retaining surrounding unlabeled context. On GTEA/50Salads/Breakfast, the authors report stronger segmentation metrics than listed baselines under 0.16–0.5% labeled-frame budgets, but also report cold-start conditions where uncertainty-based selection is no better than random.
- **Source:** arXiv:2604.15173v1; Helvaci and Cheung; submitted 2026-04-16; retrieved 2026-12-18; full arXiv text inspected.
- **Evidence class/status:** EXTERNAL; source-reported results; NOT_REPLICATED; UNPROMOTED.
- **Assumptions / uncertainty:** The paper's boundary-label protocol assumes the action vocabulary and temporal context make a queried frame reliably labelable. The user corpus contains game events, overlapping abilities, and multi-actor relationships that may need interval/event labels rather than one frame label.
- **Alternative explanation / counterevidence:** Gains may be dataset- and model-specific; a cold-start model can produce noisy label changes and direct annotation to false boundaries. Uniform/random review may outperform early uncertainty selection.
- **Falsifier / review trigger:** In a future eligible OW2 annotation pilot, boundary-prioritized review fails to reduce reviewer time at matched event-level F1/boundary error, or its candidate boundaries are less useful than random/equidistant sampling.
- **Project implication:** Candidate annotation scheduler: begin with random/equidistant seed labels and a simple baseline; after minimum competence is demonstrated, prioritize uncertain boundaries for human review. Preserve reviewer context windows, event interval labels, uncertainty, and exact frame/timebase lineage. This is a proposed adaptation, not a selected or validated algorithm.

## Adaptation boundary and next evaluation design

- Preserve the ingestion/annotation split: ingestion owns source acquisition eligibility, stream probing, decode, timestamp maps, chunk ownership, queue/retry, storage and resource telemetry. The labeling layer consumes immutable source revision, timestamp-map revision, frame ordinal, PTS and timebase references.
- Candidate baseline: per-game one-second clip classifier with explicit background class; compare a deterministic visual/OCR heuristic only if it uses permitted offline evidence and is independently measured.
- Candidate annotation scheduler: random/equidistant seed selection first; boundary-uncertainty active selection only after warm-start criteria are met. Human review sees a context window; the stored label retains exact event start/end intervals and uncertainty.
- Keep the label ontology event-specific: elimination/death, ability/ultimate use, threat, dive initiation, support response, target survival, space change and engagement outcome. The cited FPS paper does not supply healer-response labels.
- Evaluate against adjudicated eligible examples: event precision/recall/F1; onset/offset error; temporal IoU; false events/minute; classwise calibration; abstention quality; reviewer minutes/video-minute; label yield per review minute; duplicate proposals; creator/video/match holdout; and hero/role/map/patch strata.
- No training, media download, rights-dependent annotation, or real-corpus backtest occurred in this turn. OW2-BLK-006 remains active.


### Counter correction — Stage 2 gameplay telemetry literature intake

- **Supersedes:** The provisional Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / Turn 1 labels written in the Stage 2 gameplay-telemetry sign-in, report, pointer preflight, checklist and handoff entries. Those counters were mistakenly borrowed from the separate video-ingestion continuation.
- **Authoritative task-local counters:** The prior gameplay-telemetry handoff (Stage 1 registration) explicitly records its next action as Run 7 / Global Cycle 187 / Overwatch Module Cycle 186 / Turn 1 — Stage 2. The root footer independently records the gameplay-telemetry lane at Stage 1 registration and points to Stage 2 as its next bounded action. The root footer's overall video-ingestion lane remains Run 7 / Global Cycle 189 and is not overwritten or regressed.
- **Effective counters for this gameplay-telemetry turn:** Run 7 / Global Cycle 187 / Overwatch Module Cycle 186 / Turn 1; Stage 2. This correction changes metadata only; it does not alter the two claims, sources, methods, artifacts, or evidence status.
- **Status:** COUNTER_METADATA_CORRECTED; historical entries preserved.