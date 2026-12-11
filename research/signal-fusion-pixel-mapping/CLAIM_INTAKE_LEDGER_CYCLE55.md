# Nondestructive Claim Intake Ledger — Cycle 55

Status: **ADDITIVE CLAIM INGEST / SYNTHESIS / ADAPTATION REGISTER**
Scope: Overwatch 2 and Fortnite Battle Royale Zero Build only. Original source documents and prior ledger entries remain unchanged. This file stores source-linked claim summaries and explicitly bounded adaptations.

## Intake rules

- Assign stable claim IDs; never overwrite source wording or prior records.
- Preserve author, publication venue/date, DOI or stable URL, source type, and access date.
- Separate a paper's reported empirical findings from its theoretical guarantees and our own proposed adaptation.
- Record assumptions, external-validity limits, counterexamples, and falsifiers.
- Adapt only the smallest defensible principle; retain the source claim and adaptation as linked but distinct records.
- A simulation of an idea is not reproduction of the paper or empirical validation in the game domain.
- New claims are additive. Corrections are appended as superseding notes, not destructive edits.

## Claims

### CLM-C55-001 — Availability-mask-specific calibration

**Source:** Ilia Azizi, "Conformal Calibration for Multi-Modal Regression with Missing Modalities," Proceedings of Machine Learning Research 329 (2026), pp. 343–377. DOI/arXiv: 10.48550/arXiv.2608.07795; official proceedings page: https://proceedings.mlr.press/v329/azizi26a.html.

**Source claim (paraphrase):** A single global conformal calibration quantile can mix different modality-presence and disagreement regimes. The paper describes disagreement-scaled and modality-aware/Mondrian calibration approaches under a split-conformal protocol. Its reported experiments cover four multimodal datasets; missing-mask stress tests show that mask-matched recalibration can recover coverage in the hardest fixed-mask regime.

**Evidence classification:** EXTERNAL (published paper and abstract). The mathematical split-conformal guarantee is conditional on its assumptions, including exchangeability and a valid calibration/test split. The reported dataset results are empirical in those datasets only.

**Adaptation hypothesis:** Keep the exact modality-availability mask as a first-class feature. Calibrate prediction-set thresholds separately for each mask using a held-out labelled calibration set. An unseen mask or overly broad prediction set must abstain, not inherit confidence from a different mask.

**Implementation:** `mask_conditional_conformal.py`; tests in `test_mask_conditional_conformal.py`.

**Limitations:** This utility is not yet wired into the signal-fusion simulator or game adapters. Current scalar modality scores are not trained per-modality predictors. No labelled Overwatch/Fortnite calibration corpus exists in this project. Small mask strata naturally produce conservative or uninformative sets. The guarantee does not survive arbitrary distribution shift or non-exchangeable data.

**Falsifiers / acceptance:** With synthetic exchangeable fixtures, verify exact quantile indexing, mask isolation, conservative unknown-mask behavior, and broad-set abstention. For game use, require match/session-separated labelled calibration and held-out evaluation per game and per mask, with empirical coverage intervals and sample counts.

### CLM-C55-002 — Missing-modality robustness and uncertainty are coupled

**Source:** Alireza Moayedikia, "Conformal Fusion Under Missing Modalities," arXiv:2608.07183 (7 Aug 2026), https://arxiv.org/abs/2608.07183.

**Source claim (paraphrase):** The preprint proposes Modality-Conditioned Conformal Fusion, combining modality dropout, per-modality evidential heads, evidence fusion, and modality-mask-conditioned conformal calibration. It reports synthetic and multimodal benchmark experiments.

**Evidence classification:** EXTERNAL (preprint; not peer-reviewed evidence in this ledger). Its architecture and guarantee claims require inspection of the full paper and assumptions before implementation.

**Adaptation hypothesis:** Do not interpret missing modalities as neutral evidence or simply renormalize confidence without tracking which information disappeared. Carry an explicit availability mask into uncertainty and abstention logic.

**Implementation status:** Partially adapted as a mask-aware calibration utility. Evidential heads, Dirichlet fusion, and Dempster-Shafer aggregation are NOT implemented.

**Falsifiers / acceptance:** Construct cases where two inputs have identical fused point scores but different availability masks. The policy must preserve distinct calibration strata and must not claim equal reliability without supporting calibration evidence.

### CLM-C55-003 — Tucker low-rank tensor subspace fusion

**Source:** Yi Zhang et al., "TDSF-Net: Tensor Decomposition-Based Subspace Fusion Network for Multimodal Medical Image Classification," IEEE Transactions on Neural Networks and Learning Systems 36(6), 2025, DOI 10.1109/TNNLS.2025.3541170; PubMed PMID 40031645.

**Source claim (paraphrase):** The paper proposes Tucker low-rank decomposition to map high-dimensional multimodal tensors to a lower-dimensional subspace, followed by cross-tensor attention to model interactions.

**Evidence classification:** EXTERNAL. Published medical-image experiments do not establish usefulness for game event inference.

**Adaptation hypothesis:** Preserve modality, feature, and time axes in any future feature tensor; test whether low-rank compression retains event-relevant information and whether it loses rare, safety-relevant signals.

**Implementation status:** The current five-method harness contains a fixed rank-2 structural proxy only. It is not a trained Tucker model, not a faithful reproduction, and not evidence for the paper's reported results.

**Falsifiers / acceptance:** Compare rank settings against an uncompressed tensor baseline on identical held-out cases; report rare-event recall, abstention, computational cost, and adverse tails. Do not optimize average accuracy while erasing rare-event signals.

### CLM-C55-004 — Missing-modality learning may require preserving fusion-useful unimodal representations

**Source:** Haotian Zheng, Chendi Wang, Peiran Yu, "Fusion-Conditioned Unimodal Learning Improves Multimodal Performance with Missing Modalities," arXiv:2612.05004 (3 Dec 2026), https://arxiv.org/abs/2612.05004.

**Source claim (paraphrase):** The preprint proposes bilevel conditional optimization so unimodal encoders preserve information useful to multimodal fusion while remaining useful when other modalities are absent. It reports results on five multimodal benchmarks.

**Evidence classification:** EXTERNAL (recent preprint; claims not independently reproduced here).

**Adaptation hypothesis:** Avoid assuming independently optimized modality encoders are automatically complementary. If learned encoders are introduced later, compare independent unimodal training against fusion-conditioned training on the same session-separated tasks.

**Implementation status:** No encoder training exists in this repository. This is a future experiment design only.

**Falsifiers / acceptance:** Require improvements on held-out full-modality and missing-modality strata without unacceptable degradation in any one game or modality.

## Synthesis across claims

1. Availability pattern is not incidental metadata; it can define distinct reliability regimes.
2. Missingness handling, score fusion, and uncertainty estimation must be designed together.
3. Low-rank compression can reduce dimensionality but may discard rare discriminative signals; test preservation explicitly.
4. Modality-specific performance does not prove fusion usefulness; evaluate unimodal and joint behavior under matched splits.
5. No cited paper supplies direct evidence of Overwatch 2 or Fortnite Zero Build performance.

## New actionable feature

**Feature C55-F01 — Availability-mask-conditioned prediction sets with conservative abstention.**

The utility accepts labelled calibration rows keyed by a predeclared availability mask and emits a per-mask conformal quantile. Prediction on an unknown mask abstains. A prediction set wider than the configured maximum also abstains. This is an isolated research utility, not yet integrated with the production or simulator path.

## Next ingestion targets

- Tensor methods for temporal alignment and asynchronous multimodal streams.
- Robust dependence modelling where screen and offline video share source frames.
- Conformal risk control / selective prediction with explicit abstention costs.
- Calibration under match/session distribution shift.


### CLM-C55-005 — Temporal misalignment must be modelled rather than hidden by fusion

**Source:** "Target Tracking in Asynchronous Sensor Networks Under Temporal Misalignment," IEEE Transactions on Signal Processing 74 (2026), pp. 1064–1078, DOI 10.1109/TSP.2026.3670489.

**Source claim (paraphrase):** The paper studies fusion when sensor time offsets are uncertain and estimates offsets jointly with fusion using a logarithmic opinion pool in recursive estimation settings.

**Evidence classification:** EXTERNAL (peer-reviewed publication metadata and abstract). Its target-tracking assumptions and results do not transfer automatically to game event detection.

**Adaptation hypothesis:** Every future screen, audio, offline-video, and telemetry feature should carry capture timestamp, event-time estimate, clock domain, and uncertainty/age. A feature with unknown or stale temporal relation should be excluded or force abstention rather than being treated as simultaneous corroboration.

**Implementation status:** Not implemented. The existing stale-source benchmark scenario merely removes channels; it does not model timestamp offsets. This claim therefore opens a new feature: timestamp-aware evidence alignment and stale-evidence rejection.

**Falsifiers / acceptance:** Generate known offset patterns and jitter; compare naive arrival-time fusion, bounded-window alignment, and estimated-offset fusion on identical synthetic streams. Report false corroboration, missed events, delay, and abstention. Never infer actual game timing accuracy from synthetic clocks.

### CLM-C55-006 — Selective prediction should be evaluated by risk among accepted cases and coverage

**Source:** Hyun Kwon and Dae-Jin Kim, "Conformal selective prediction with cost aware deferral for safe clinical triage under distribution shift," Scientific Reports 16, Article 10016 (2026), DOI 10.1038/s41598-026-40637-w.

**Source claim (paraphrase):** The paper combines calibrated probabilities, conformal sets, and a cost-aware deferral threshold, and reports risk/coverage behavior on temporally separated in-distribution and shifted clinical data.

**Evidence classification:** EXTERNAL. The clinical cost matrix and reported effect sizes are not applicable to game-event costs without a separate user-approved utility model.

**Adaptation hypothesis:** Report error among accepted decisions jointly with coverage/abstention and per-game/per-mask slices. A lower accepted-case error rate is not an improvement if coverage collapses or a critical game/event subgroup regresses.

**Implementation status:** The mask-conditional utility can emit a prediction set and abstain on unknown or overly broad sets. No cost-optimized deferral threshold is implemented.

**Falsifiers / acceptance:** Compare methods on identical held-out cases and report accepted-case risk, coverage, wrong-accepted count, abstentions, and adverse tails. Any scalar cost objective requires explicit game-specific costs approved by the user.

### CLM-C55-007 — Online selective conformal methods require selection-aware calibration

**Source:** Yajie Bao, Yuyang Huo, Haojie Ren, Changliang Zou, "CAP: A General Algorithm for Online Selective Conformal Prediction with FCR Control," Journal of Machine Learning Research 26 (2025), Article 287.

**Source claim (paraphrase):** The paper studies conformal inference after online selection and develops calibration procedures intended to control false coverage-statement rate under adaptive selection.

**Evidence classification:** EXTERNAL (peer-reviewed JMLR article).

**Adaptation hypothesis:** If the eventual bridge filters events before emitting predictions, calibration must account for that selection process. A conformal guarantee established before filtering cannot automatically be assumed to survive adaptive selection.

**Implementation status:** Design note only; no online selection-aware calibration code.

**Falsifiers / acceptance:** Simulate selection based on score, modality mask, and recent history; compare naive post-selection coverage with a selection-aware method. Preserve chronological ordering and prevent calibration/test leakage.


## Additive implementation note — CLM-C55-005

The timestamp-alignment hypothesis now has a first bounded implementation in `timestamp_alignment.py`, with tests in `test_timestamp_alignment.py`. It requires an explicit source clock domain, calibrated offset, and offset uncertainty; rejects unknown or uncalibrated clocks, stale/future events, and excessive offset uncertainty; and permits cross-source alignment only when both inputs pass eligibility. This is a deterministic gate, not an offset estimator. The acceptance window and calibration quality remain unvalidated for real sources. This note supplements, and does not replace, the original claim record.
