# OW2-LIT-003 — EVISTA: Unified Multimodal Video Search with Evidence-Aware Temporal Path Optimization

- **Authors:** Minh-Huy Tran, Van-Thinh Vo, Duy-Tan Nguyen, Minh-Khoi Nguyen, Anh-Quan Nguyen-Tran, and Loi Nguyen Khanh.
- **Source:** arXiv:2610.14510v1, submitted 2026-10-10; https://arxiv.org/abs/2610.14510; full text: https://arxiv.org/pdf/2610.14510
- **DOI:** https://doi.org/10.48550/arXiv.2610.14510 (arXiv-issued DOI).
- **Venue/publication status:** The inspected arXiv record lists no journal or conference venue. Peer-review and formal publication status are **NOT_ESTABLISHED** from the inspected record; classify this as an arXiv preprint, not a peer-reviewed paper.
- **Retrieval:** 2026-12-11; complete 15-page PDF inspected.
- **Evidence class:** EXTERNAL. No local replication.

## Research question and method

The paper addresses retrieval of multiple ordered events from long videos when event evidence may be visual, on-screen text, or speech. EVISTA indexes keyframes with visual and caption embeddings, OCR, ASR, object annotations, and video metadata. TEMPO-P:
1. Forms candidate videos from the union of per-event visual retrieval and OCR/ASR matches, avoiding the failure mode where one weak event removes an otherwise relevant video.
2. Scores each keyframe for each event using visual-semantic similarity plus graded textual evidence; text-only events can be represented without a visual-description score.
3. Uses a layered monotonic dynamic program to select strictly ordered keyframes, with an optional maximum gap and a compactness penalty.
4. Allocates a bounded result budget across candidate videos.

The temporal recurrence is optimized with a monotone deque, reducing the described alignment cost from a naive quadratic scan to linear work in the number of candidate keyframes per event (paper's stated total order: O(N T_candidate), excluding embedding/scoring costs). The paper reports a shared index keyed by video ID and timestamp/frame identity.

## Data, metrics, and reported findings

- Organizer case study: five TRAKE queries with reference answers; explicitly not the official final-round evaluation. Four queries were visual; one included an OCR-defined event.
- Additional set: 36 self-authored queries on 36 videos, with four ordered events per query. The authors inspected the keyframes and verified OCR cues against reference ranges, so the text-event results are an upper-bound feasibility study rather than an OCR robustness evaluation.
- Index scale: approximately 9.2 × 10^5 keyframes for the reported case study.
- Reported results include R@1 of 0.42 for visual-only queries and 0.38 for queries containing text-only events; conditional on retrieving the target video, 73% of events were localized within ±30 frames. Mean localization error was reported as 2.5 frames in the target-video-returned case analysis.
- Reported compute: dense scoring about 50.5 seconds/query on CPU versus 42.3 seconds for DANTE, and under 10 seconds on an NVIDIA RTX 4050 laptop GPU. These are the paper's environment-specific results, not transferable project benchmarks.
- Ablations suggest candidate-video union plus dense temporal scoring contributes materially; the compactness penalty can help visual queries but harm OCR-cue queries. Graded evidence is supported by a very small case and remains inconclusive.

## Limitations and counterevidence

- The five-query organizer analysis is a small case study and not a final-round evaluation.
- The 36-query set is authored by one author after inspecting the keyframes; OCR cues were verified to be recognized. It does not measure realistic OCR failure, annotation independence, or generalization to Overwatch.
- Reported metrics depend on the TRAKE task, its video sources, keyframe sampling, thresholds, and chosen embedding models. No Overwatch, game HUD, hero-effect, screenshot-rights, or publisher-policy evidence is supplied.
- The proximity penalty is not uniformly beneficial; excessive penalty weight degrades some retrieval categories.
- The system's OCR/ASR and embedding stack adds preprocessing, storage, and compute costs. The paper reports dense scoring as the dominant query cost.
- No independent replication was inspected. Venue and peer-review status remain unverified.

## Project relevance and bounded adaptation

Potential relevance is limited to **offline, authorized media research**. OCR may provide complementary evidence for visible HUD/UI labels; visual evidence remains necessary for effects that have no textual cue. For authorized clips, temporal ordering can help associate an effect across frames and prevent unrelated visually similar moments from being combined. Static screenshots alone do not support temporal-path claims.

Do not import the paper's model stack, weights, thresholds, dataset metrics, or latency claims as project defaults. Keep the deterministic/template baseline and static per-frame detector as explicit comparators. Any temporal/OCR candidate must be evaluated on the same rights-cleared, session-separated, chronological fixtures, with UNKNOWN/ABSTAIN retained for missing or conflicting evidence. No live-game capture, hidden tactical inference, GEP integration, bridge call, or device actuation is authorized by this paper.

## Falsifiers and evaluation requirements

The adaptation is not supported for this project unless matched offline evaluation shows that optional OCR/temporal evidence improves event-level recall or identity continuity without unacceptable false positives/minute, delay, calibration, resource cost, or worst-class regressions. Evaluate OCR errors and absent/occluded frames explicitly. Keep results per month, hero/effect family, and evidence modality; preserve raw case outputs and a sealed chronological holdout.

## Source/adaptation lineage

- Source ID: **OW2-SRC-041**.
- Adaptation ID: **ADAPT-OW2-003**.
- Promotion: **NOT_ELIGIBLE**; no project-specific data, implementation, or acceptance gate has passed.
