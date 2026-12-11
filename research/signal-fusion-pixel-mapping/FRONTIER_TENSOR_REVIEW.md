# Frontier Tensor Methods for Multimodal Signal Fusion

Status: **LITERATURE INTAKE / METHOD MAPPING; NO REPRODUCTION CLAIM**

Scope: offline signal fusion research for Overwatch 2 and Fortnite Battle Royale Zero Build. No game-process access, capture, bridge integration, driver access, or device actuation is authorized by this review.

## Why tensor methods may matter here

A candidate event can be represented by a modality-feature tensor rather than a single scalar confidence. For event e, modality m, feature coordinate k, and time window t:

    X[e, m, k, t]

The tensor axes should preserve modality identity, feature identity, and temporal alignment. Flattening too early can erase provenance and make correlated sources appear independent. Screen and offline video may be derived from the same frames; their shared ancestry must remain explicit.

The existing simulator only consumes one scalar per event/modality. The methods below are therefore research directions for a richer future feature representation, not direct drop-in replacements for the present score function.

## Five distinct approaches to compare

### A. Full outer-product / Tensor Fusion Network style

Construct augmented modality vectors (for example, append a constant 1) and form their outer product:

    Z = z_screen ⊗ z_audio ⊗ z_video ⊗ z_telemetry

A learned or fixed contraction maps the high-order interaction tensor to event scores.

Potential advantages:
- Represents cross-modal interactions, not only additive evidence.
- Can encode conditional patterns such as an audio cue being meaningful only alongside a visual context.

Costs and failure modes:
- Feature dimension grows multiplicatively.
- Missing modalities require explicit masks or marginalization; zero-filling is not neutral.
- Correlated screen/video channels can be double-counted.
- A small synthetic benchmark cannot justify learned interaction weights.

Simulation proxy: bounded pairwise and higher-order product features over common observed modalities. This is not a reproduction of a trained Tensor Fusion Network.

### B. Tucker low-rank decomposition

Approximate a high-order feature tensor with a compact core and mode-specific factor matrices:

    X ≈ G ×₁ U₁ ×₂ U₂ ... ×ₙ Uₙ

Potential advantages:
- Compresses redundant feature dimensions.
- Retains a structured core that can model interactions among latent factors.
- Rank can be varied to expose accuracy/complexity trade-offs.

Costs and failure modes:
- Rank selection can underfit rare game events or overfit synthetic fixtures.
- Factor identifiability and optimization stability require attention.
- Reconstructing absent modalities is not automatically justified.

Research lead: Zhang et al., “TDSF-Net: Tensor Decomposition-Based Subspace Fusion Network for Multimodal Medical Image Classification,” IEEE TNNLS, 2025, DOI 10.1109/TNNLS.2025.3541170. The abstract describes Tucker low-rank subspace mapping followed by cross-tensor attention. The medical-imaging task differs from game-event detection; only the decomposition pattern is being borrowed.

Simulation proxy: low-rank projection of a small modality-feature tensor with explicit rank and reconstruction residual. Not a reproduction of TDSF-Net.

### C. CP / PARAFAC factorization

Represent the tensor as a sum of rank-one outer products:

    X ≈ Σ(r=1..R) λᵣ aᵣ^(1) ⊗ aᵣ^(2) ⊗ ... ⊗ aᵣ^(N)

Potential advantages:
- Compact parameterization.
- Explicit rank controls interaction capacity.
- Can be compared across rank budgets.

Costs and failure modes:
- CP rank selection and numerical conditioning can be difficult.
- Rank-one components may be unstable or non-unique under weak conditions.
- A low parameter count does not guarantee useful or identifiable factors.

Research lead: Borsoi, Usevich, Brie, and Adalı, “Personalized Coupled Tensor Decomposition for Multimodal Data Fusion: Uniqueness and Algorithms,” IEEE Transactions on Signal Processing 73 (2025), 113–129, DOI 10.1109/TSP.2024.3510680. The work distinguishes common and dataset-specific components and studies uniqueness conditions. This motivates a shared/private-factor comparison, not a claim that its exact algorithm is implemented here.

Simulation proxy: explicit rank-R factor products over a small fixed tensor; report reconstruction error and decision metrics separately.

### D. Coupled shared/private tensor decomposition

Represent each modality or game profile as a shared component plus a modality-specific residual:

    X_m ≈ H_m(S) + P_m

where S is the coupled latent structure and P_m is modality-specific information. This avoids forcing every signal source to express the same event semantics.

Potential advantages:
- Shared structure can capture common event evidence.
- Private factors preserve modality-specific cues.
- Per-game private factors can prevent false assumptions that Overwatch 2 and Fortnite Zero Build event vocabularies are identical.

Costs and failure modes:
- Shared/private separation may be non-identifiable without constraints.
- Over-sharing can erase game-specific distinctions; under-sharing loses useful transfer.
- Must test whether shared factors actually improve held-out task outcomes.

Simulation proxy: a shared low-dimensional score plus modality/game-specific residual, with controlled leakage and domain-shift tests.

### E. Evidence decomposition plus modality-conditioned conformal calibration

This is not itself a tensor decomposition, but it is a distinct reliability architecture for any tensor representation. Keep modality-specific evidence heads, combine only under declared dependence assumptions, then calibrate uncertainty conditional on the observed modality mask.

Relevant research:
- Azizi, “Conformal Calibration for Multi-Modal Regression with Missing Modalities,” PMLR 329 (2026), pp. 343–377. The paper describes disagreement-aware and modality-mask-stratified split conformal calibration under exchangeability assumptions.
- Moayedikia, “Conformal Fusion Under Missing Modalities,” arXiv:2608.07183 (2026 preprint). The abstract proposes modality dropout, modality-decomposed evidential heads, Dempster-Shafer fusion, and modality-mask-conditioned conformal calibration. Treat as a preprint claim until independently assessed.
- Reza, Prater-Bennette, and Asif, “Robust Multimodal Learning With Missing Modalities via Parameter-Efficient Adaptation,” IEEE TPAMI 47(2), 2025, DOI 10.1109/TPAMI.2024.3476487.

Potential advantages:
- Missingness and uncertainty are handled explicitly.
- Calibration can be stratified by modality-availability pattern.
- Abstention can be based on a reliability guarantee rather than an uncalibrated score threshold.

Costs and failure modes:
- Conformal guarantees rely on exchangeability and a valid calibration split.
- Distribution shift, adaptive data reuse, or tiny mask-specific calibration sets can invalidate practical coverage.
- Classification decisions require an appropriate conformal set/score construction; regression interval guarantees do not transfer automatically.

Simulation proxy: synthetic mask-conditioned calibration coverage checks. No formal guarantee is claimed for the present project.

## Five-method benchmark plan

Compare these five approaches on identical generated case IDs and paired seeds:

1. Additive common-basis weighted fusion (reference baseline).
2. Outer-product interaction proxy.
3. Tucker low-rank projection proxy.
4. CP rank-R factorization proxy.
5. Coupled shared/private factor proxy.

A sixth reliability wrapper may be evaluated as an orthogonal ablation: modality-mask-conditioned conformal calibration. Do not silently count it as a sixth tensor decomposition.

Report separately:
- event decision correctness and false acceptance;
- abstention and coverage by modality mask;
- stability under noise, contradiction, stale inputs, and domain shift;
- rank/parameter count and runtime proxy;
- tensor reconstruction error (where applicable);
- screen/video dependence sensitivity;
- per-game results and pooled results.

Use paired seeds, a committed salt, a separately held-out salt, frozen case generators, raw per-case results, and independent repeated batches. No method is preferred before evaluation. Preserve Pareto-nondominated candidates.

## Evidence and transfer limits

- Literature summaries are EXTERNAL descriptions of the cited papers.
- Mathematical forms above are DEFINITION / DERIVATION summaries.
- The proposed small simulators are SIMULATION only.
- None of these papers establishes accuracy, calibration, latency, permission, or benefit for Overwatch 2 or Fortnite Zero Build.
- Synthetic benchmark results do not establish empirical game performance.
- The exact tensor features and labels required by the methods are not yet available; current scalar fixtures are insufficient to reproduce the papers faithfully.

## References

1. Zhang et al. (2025), TDSF-Net, DOI: 10.1109/TNNLS.2025.3541170.
2. Borsoi et al. (2025), Personalized Coupled Tensor Decomposition, DOI: 10.1109/TSP.2024.3510680.
3. Azizi (2026), PMLR 329:343–377, https://proceedings.mlr.press/v329/azizi26a.html.
4. Moayedikia (2026), arXiv:2608.07183, https://arxiv.org/abs/2608.07183.
5. Reza et al. (2025), DOI: 10.1109/TPAMI.2024.3476487.
6. Park et al. (2025), “Layer-Wise Modality Decomposition for Interpretable Multimodal Sensor Fusion,” NeurIPS 2025.
7. Tokcan et al. (2026), “Tensor decompositions for signal processing: Theory, advances, and applications,” Signal Processing, DOI: 10.1016/j.sigpro.2025.110191.
