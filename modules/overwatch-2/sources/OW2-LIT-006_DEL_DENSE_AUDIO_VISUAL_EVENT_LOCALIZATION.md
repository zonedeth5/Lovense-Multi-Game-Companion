# OW2-LIT-006 — DEL: Dense Event Localization for Multi-modal Audio-Visual Understanding

## Bibliographic record

- **Authors:** Mona Ahmadian, Amir Shirian, Frank Guerin, Andrew Gilbert.
- **Title:** “DEL: Dense Event Localization for Multi-modal Audio-Visual Understanding.”
- **Identifier/version:** arXiv:2506.23196v1, submitted 2025-06-29.
- **Full text:** https://arxiv.org/pdf/2506.23196
- **Abstract/version page:** https://arxiv.org/abs/2506.23196
- **Retrieval date:** 2026-12-11.
- **Inspection:** complete 14-page PDF, including supplementary experimental details and limitations.
- **Venue / peer review / DOI:** no journal reference, venue, peer-review confirmation, or DOI was found in the inspected arXiv record. Treat as an arXiv preprint; do not call it peer-reviewed.
- **Evidence class:** EXTERNAL.

## Research question and scope

The paper addresses dense temporal localization of multiple overlapping events in long, untrimmed videos. It argues that frame-wise or single-modality methods can miss temporal structure and cross-modal dependencies when events overlap or have different durations.

## Method

DEL combines three major components:

1. **Adaptive attention for audio-visual alignment:** a masked attention mechanism models intra-modal consistency and cross-modal interactions. The mask allows within-modality attention broadly and cross-modal attention at corresponding temporal segments.
2. **Score-based contrastive learning:** inter-sample and intra-sample objectives select matched and hard-negative audio/visual feature pairs using learned scores and event-category predictions.
3. **Path aggregation network:** top-down and bottom-up multi-scale temporal pathways retain short-duration details and longer-range context, with modality-guided adapters and adaptive pooling.

The main experiments use I3D visual features and VGGish audio features; a feature-quality ablation substitutes DINOv2 and MERT-v1. The event formulation predicts class and temporal start/end boundaries.

## Datasets and evaluation

- Benchmarks: THUMOS14, ActivityNet-1.3, EPIC-Kitchens-100, and UnAV-100.
- Metric: mean Average Precision over multiple temporal Intersection-over-Union (tIoU) thresholds.
- The authors report averages over five independent training runs to reduce initialization sensitivity.
- The paper describes UnAV-100 as 30,059 audio-visual events over 100 categories in 10,790 untrimmed videos (more than 126 hours); approximately 60% of videos contain multiple events, averaging 2.8 events per video, and around 25% contain concurrent events.

## Reported findings

- DEL reports average mAP of 71.9 on THUMOS14 over tIoU 0.3–0.7, +2.6 points over TriDet in the comparison presented.
- It reports average mAP 38.0 on ActivityNet-1.3 over the listed thresholds.
- On EPIC-Kitchens-100 it reports average mAP 27.1 for verbs and 25.2 for nouns.
- On UnAV-100 it reports average mAP 51.1, +3.3 points over the prior comparison cited by the authors.
- On UnAV-100, the paper's modality ablation reports 40.6 audio-only, 37.9 video-only, and 51.1 audio-visual average mAP.
- Component ablations report a drop when adaptive attention, score-based contrastive learning, or path aggregation is removed.

These are the paper's benchmark-specific reported results, not independently reproduced here and not Overwatch results.

## Limitations and caveats

- The authors rely on pre-extracted features; they identify end-to-end trainable feature extractors as future work.
- The framework does not explicitly incorporate language-based cues.
- The paper identifies few-shot or self-supervised handling of unseen categories as future work.
- Its benchmark domains (human actions, cooking, and general audio-visual events) do not establish performance on game HUDs, ability effects, killfeed icons, or Overwatch event semantics.
- The paper's reported multimodal gain does not imply that every audio cue in a game recording is synchronized, independent, or informative. Off-screen, silent, occluded, or mixed events can remain modality-specific.
- No result establishes publisher permission, local media rights, real-time performance, or API parity for this project.

## Project relevance and adaptation boundary

The paper supports evaluating temporally aligned audio/visual specialists and multi-scale event localization rather than assuming independent frame-level classifications are sufficient. It also supports an ablation design that compares visual-only, audio-only, and combined evidence.

It does **not** justify immediately implementing the full DEL architecture. The Overwatch project should first audit the 47/48-class dataset, define event labels and source-group splits, and compare small specialist baselines. A lower-complexity late-fusion baseline should be retained as a control. Only measured project-specific gains would justify more coupled cross-modal fusion.

## Project status

- Project implementation: NOT_RUN.
- Overwatch-specific replication: NOT_RUN.
- Claim promotion: NOT_ELIGIBLE.
- Proposed adaptation: ADAPT-OW2-008 in the shared adaptations ledger.
