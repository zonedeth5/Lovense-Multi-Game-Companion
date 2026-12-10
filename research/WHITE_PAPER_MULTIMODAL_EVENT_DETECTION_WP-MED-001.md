# Research Ingestion: Multimodal Event Detection and Data Fusion

**Record ID:** WP-MED-001  
**Project:** Lovense-Multi-Game-Companion  
**Ingested:** 2026-12-10  
**Evidence class:** EXTERNAL  
**Status:** SUPPORTED as a methodology reference; no product-specific performance claim established.

## Source

Manuel Mondal, Mourad Khayati, Hông-Ân Sandlin, and Philippe Cudré-Mauroux, “A survey of multimodal event detection based on data fusion,” *The VLDB Journal* 34, article 9 (2025). Published online 13 December 2024. DOI: https://doi.org/10.1007/s00778-024-00878-5

Open-access article: https://link.springer.com/article/10.1007/s00778-024-00878-5  
Open PDF: https://folia.unifr.ch/documents/330939/files/s00778-024-00878-5.pdf

## What the paper contributes

The survey organizes multimodal event detection along two useful axes:

1. **Temporal orientation:** retrospective detection from historical data, real-time detection, and forecasting.
2. **Fusion position/mechanism:**
   - **Data-characterization / feature-level fusion:** extract features from each modality and combine them into a common representation.
   - **Transformation / representation-level fusion:** encode modalities into learned latent representations and combine those representations.
   - **Decision-level fusion:** run modality-specific detectors and aggregate their scores or decisions.

It distinguishes anomaly identification, event classification/clustering, and event retrieval. It also emphasizes that published comparisons are difficult because datasets, subsets, modalities, and metrics differ. The authors recommend more reproducible benchmarks, including synthetic data generation, and identify hardware-level acceleration as a possible direction for latency-sensitive systems.

## Project translation

For this project, the paper supports building several independent offline candidates against one event contract rather than selecting a single sensor or model prematurely.

Candidate families to compare:
- Manual/user-directed event input as a deterministic baseline.
- Audio-only classifier on prerecorded or synthetic audio.
- Visual-only classifier on prerecorded or synthetic video/images.
- OCR/UI-text extraction on offline captures where legally and technically appropriate.
- Peripheral/sensor-derived events from synthetic or explicitly exported offline records.
- Local application instrumentation against our own test application.
- Feature-level audio/visual fusion.
- Representation-level audio/visual fusion.
- Decision-level fusion of independent detector outputs.
- Simulator/synthetic event injection as ground-truth control.

Each candidate remains isolated and offline-only. No paper taxonomy or benchmark result establishes permission to run a candidate against a live game. The project constitution's per-game policy gate and joint live-confirmation requirement remain controlling.

## Proposed offline evaluation contract

Define event ground truth before evaluation. Use a shared event record containing at least: event ID, event type, source/modality, event timestamp, observation window, confidence, evidence reference, detector/version, missing-modality flags, and risk/disposition labels.

Report raw TP, FP, FN, and TN counts where the task definition permits, plus:
- Event precision = TP / (TP + FP)
- Event recall = TP / (TP + FN)
- F1 = 2PR / (P + R)
- False alarms per minute/hour and missed events per class
- Detection delay from ground-truth event onset
- Brier score or expected calibration error for confidence quality
- Temporal alignment error between modalities and ground truth
- p50/p95 processing latency and CPU/GPU/memory use
- Performance under noise, occlusion, dropped frames, missing modalities, and distribution shift

Use group/time-separated train, validation, and held-out test fixtures to reduce leakage. Keep a fixed baseline and identical fixtures across candidate methods. Include ablations: each modality alone, each fusion mechanism, and degraded/missing modality conditions. Record uncertainty intervals and raw case results; do not report aggregate scores without denominators.

## Proposed project scorecard (design proposal, not measured result)

A 100-point offline engineering score can be used to compare candidates after hard gates:

| Dimension | Weight | Suggested measures |
|---|---:|---|
| Event quality | 30 | F1, false alarms, misses, per-class precision/recall |
| Calibration and abstention | 15 | Brier/ECE, confidence intervals, safe unknown output |
| Robustness | 15 | Noise, occlusion, missing-modality and shift tests |
| Latency | 10 | p50/p95 end-to-end event delay |
| Modality/fusion resilience | 10 | Ablations, synchronization error, graceful degradation |
| Resource cost | 5 | CPU/GPU, memory, power where measurable |
| Privacy/data minimization | 5 | Collection scope, retention, redaction |
| Reproducibility | 5 | Fixed fixtures, pinned versions, raw results |
| Maintenance/licensing | 5 | Dependency health, license compatibility, provenance |

**Hard gates outside the score:** per-game ToS disposition, user authorization, privacy constraints, and the offline-only development boundary. A high technical score cannot compensate for a failed policy or authorization gate.

The weights are proposed engineering priorities, not values reported by the paper. They must be reviewed against actual use cases before being treated as stable. No candidate has been benchmarked by this ingestion record.

## Limitations and counterpoints

- The survey is cross-domain; it does not study this game's event semantics, Lovense hardware, or publisher policy.
- Reported results across the surveyed literature are not directly comparable in general because datasets and evaluation setups vary.
- Multimodal fusion can increase complexity, synchronization burden, compute cost, and correlated failure modes. Fusion is not presumed superior to a strong unimodal baseline.
- Synthetic fixtures validate implementation behavior under the simulator's assumptions. They do not establish live-game accuracy or permission.
- The article is a research survey, not a product white paper or implementation specification.

## Actionable conclusions

1. Build a common offline fixture set and event schema before optimizing detectors.
2. Implement modality-specific baselines before fusion.
3. Compare feature-, representation-, and decision-level fusion using the same held-out cases.
4. Measure calibration, false alarms, latency, and missing-modality behavior, not F1 alone.
5. Preserve per-game risk and implementation disposition independently of technical performance.
6. Keep all candidates offline until a separate joint confirmation test is explicitly authorized.

## Provenance and verification

- Bibliographic metadata and abstract were checked against the publisher's article page.
- The open PDF is linked above; this note is a structured synthesis, not a verbatim copy.
- No benchmark, code execution, or product experiment was performed for this ingestion.
- Claim status: EXTERNAL / SUPPORTED as a general methodology reference; product-specific effectiveness: NOT_TESTED.
