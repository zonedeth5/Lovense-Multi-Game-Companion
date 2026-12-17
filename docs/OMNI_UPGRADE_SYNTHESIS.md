# OMNI-SYNTH Upgrade Synthesis for Lovense Multi-Game Companion

**Source Folder:** Google Drive `Master_Claim_Ledger_Omni_Synthesis_FORK_TrackD_CarbonHigh_2026_12_09` (`1SBb5F6YjR3UNJ5lFkAoC6rRcKAUHPqQR`)  
**Target Stack:** Lightweight (<1.5 MB ONNX) multi-game predictive envelope companion (`prototype/dl/experience_envelope_policy.py`, `prototype/dl/chunk_decision_model.py`, `prototype/src/lmgc/Governor.java`)  
**Epistemic Tags:** `[EXTERNAL]` (directly verified from Drive ledger documents), `[DERIVATION]` (engineering mapping to this repository's contracts), `[HYPOTHESIS]` (proposed upgrade requiring empirical ablation on local gameplay traces).

---

## 1. Drive Inspection Provenance & Access Boundary

- `[EXTERNAL]` Successfully inspected the folder listing (8 Google Docs) and exported/read the 3 core architectural & claim-ledger head documents:
  1. `Master_Claim_Ledger_Part_255_FORK_D_Claims_18999_to_19001.md` (`1O7nslSgLdPU3X_2-Sl7DByLv0aMdv9VP1AsstRSxkbk`, Turn 132 FORK-D, `UGA-EH v1.59-FORK-D`)
  2. `Unified_Grand_Architecture_and_Execution_Harness_Part_59.md` (`1WQnplvXUOoQce20NSUEeArwVgjupIFGbnCu0DrSRvpg`, Turn 131, `UGA-EH v1.58`)
  3. `Unified_Grand_Architecture_and_Execution_Harness_Part_60_FORK_D.md` (`1r_oT1WnJ088D0VSZaPJhGWv0aQ5MPp5g_Ow9ckemwsU`, Turn 132 FORK-D, `UGA-EH v1.59-FORK-D`)
- `[EXTERNAL]` The remaining 5 companion documents (`Part_254`, `Turn_History` x2, `Upgrade_Adaptation_State_Ledger` x2) returned transient HTTP 403 `RATE_LIMIT_EXCEEDED` (`drive.googleapis.com/default`, per-minute project quota) during batch export; their key promoted rules (`M391..M398-FD` / `U372..U379-FD`) are already summarized in the YAML persistence footers of the 3 exported head documents, and no unverified contents from those 5 files are fabricated here.

---

## 2. Highest-Leverage Upgrades Mapped to Companion Architecture

### 2.1 Fiber Bundle Non-Gram Riemannian Attention + Post-Softmax Rank Guard (`MCL-19001-FD` / `M397-FD` / `U378-FD`, $P=0.97$)
- `[EXTERNAL]` Replacing Euclidean dot-product attention $Q K^T$ (rank $\le d$) with a per-token low-rank Riemannian metric $G_i = I_d + U_i U_i^T$ lifts affinity rank from $d=12$ (or $d+2=14$ for constant-metric squared distance) to full sequence rank $N=64$, while Woodbury inversion $G_i^{-1} = I_d - U_i(I_r + U_i^T U_i)^{-1} U_i^T$ runs in $\mathcal{O}(dr^2)$ ($6.11 \times 10^{-14}$ Frobenius error, $16.87\times$ speedup at $d=256, r=8$). Red-team stress testing proved that **residual skip connections + LayerNorm remain mandatory** to prevent Perron-Frobenius row-stochastic softmax contraction (`eff_rank` preserved at `9.80/10.95` vs. `4.07` un-residualized Riemannian and `1.00` un-residualized Euclidean).
- `[DERIVATION]` `experience_envelope_policy.py` consumes a narrow $D = 16$ causal feature stream over $W = 25$ steps (5.0 s at 5 Hz). A compact temporal encoder in `ow2_predictive_envelope_policy.onnx` (<1.5 MB) is directly bottlenecked by the $\le d$ Euclidean affinity rank ceiling when distinguishing overlapping HUD cues (e.g., `ult_amber_delta` + `kill_momentum_3s` + `low_hp_edge_red`).
- `[HYPOTHESIS]` Adding a single residualized, LayerNorm-stabilized low-rank metric attention block ($r \in \{2, 4\}$) inside the ONNX temporal policy can improve `anticipation_3s_auroc` and `transient_derivative_mae` without violating the <1.5 MB ONNX footprint.

### 2.2 BOWS Constructive Superposition & Weight-Decay Upper Collapse Guard (`MCL-19000-FD` / `M396-FD` / `U377-FD`, $P=0.96$)
- `[EXTERNAL]` In tied ReLU autoencoders on correlated feature blocks, moderate weight decay ($\lambda_{\text{wd}} = 0.015$) amplifies constructive intra-block Gram coherence (`+0.2592` vs. `-0.0170` uncorrelated) and cuts reconstruction MSE by $1.96\times$. However, excessive weight decay ($\lambda_{\text{wd}} = 0.25$) collapses intra-block features into degenerate rank-1 cones (`intra_block_cos = 0.9984`), flips ReLU biases positive, and degrades MSE by $2.33\times$.
- `[DERIVATION]` Our 16-D causal feature vector in `experience_envelope_policy.py` naturally forms correlated blocks: killfeed block (`kf_ally_score`, `kf_crit_ult_score`, `kf_enemy_score`, `kf_row_count_norm`), ult/momentum block (`ult_amber_ratio`, `ult_bright_ratio`, `ult_amber_delta`, `kill_momentum_3s/6s`), and survival/tension block (`low_hp_red_ratio`, `low_hp_edge_red`, `overtime_amber_wick`).
- `[HYPOTHESIS]` Training the compact ONNX policy with moderate weight decay ($\lambda_{\text{wd}} \in [0.005, 0.02]$) plus an automated **upper collapse guard** (fail-fast if intra-block encoder cosine $> 0.92$ or mean hidden ReLU bias flips positive) will pack correlated multi-game HUD cues into fewer parameters without rank-1 feature collapse.

### 2.3 Asymmetric Minimax Precision Allocation & Exact Boundary Indexing (`MCL-18999-FD` / `M395-FD` / `U376-FD`, $P=0.98$; `MCL-18998` / `M393` / `U374`, $P=0.98$)
- `[EXTERNAL]` Asymmetric precision allocation across coupled stages (e.g., $p_{\text{sqrt,frac}}=24$ / 25 total bits + $p_{\text{div,frac}}=25 \implies \text{err} \le 4.47\times 10^{-8} \le 2^{-24}$) achieves minimax error at lower cost than uniform precision, whereas off-by-one bit-width misinterpretation (23 vs. 24 fractional bits) silently breaks the error gate.
- `[DERIVATION]` This maps directly to two boundaries in our stack:
  1. **ONNX Quantization (`experience_envelope_policy.py`):** Keep the final quantile/logit heads (`q10, q50, q90, p1s, p3s`) and `ConformalEnvelopeCalibrator` (`delta_alpha`, `u_policy`) in FP32 while quantizing hidden temporal backbone weights to INT8/FP16 to stay well under 1.5 MB without distorting conformal coverage (`conformal_empirical_coverage`).
  2. **Rational PTS & Integer Clamping (`chunk_decision_model.py`, `Governor.java`):** `chunk_decision_model.py` already uses exact integer ticks on `1/90000` (`TIMEBASE_DEN = 90_000`) and half-open `[start_pts, end_pts)` ownership intervals; preserve this exact rational boundary invariant when adding multi-game frame-rate adapters so off-by-one frame rounding never causes `missing_frames` or `duplicate_frames`.

### 2.4 Dual-DAG Epistemic/Execution Disjointness & Anti-Goodhart Online Adaptation (`UGA-FACT-060-FD`, `M394/U375`, `M391/U372`)
- `[EXTERNAL]` `UGA-EH v1.59-FORK-D` enforces strict **Dual-DAG vertex disjointness** (`vertex_disjoint = true`, `exec_acyclic = true`, `epist_acyclic = true`), **Compositional Sub-Block Factorization** (`M391/U372`), and **Anti-Goodhart Contribution-Share Adaptation** (`M394/U375` — bounding adaptation effort rather than forcing a minimum per-step gain).
- `[DERIVATION]`
  - **Epistemic vs. Execution Disjointness:** Keep the predictive/epistemic plane (`experience_envelope_policy.py` ONNX inference + CQR/ECI uncertainty width) strictly decoupled from the safety/execution plane (`Governor.java`: `HARD_MAX_LEVEL = 5`, `MIN_SECONDS = 2`, `MAX_SECONDS = 3`, `COOLDOWN_MS = 2000`, `DEDUPE_MS = 3000`, `SessionUncertaintyLatch`, E-Stop). The policy may only emit bounded `EnvelopeDecision` proposals; `Governor.java` remains the sole choke point.
  - **Anti-Goodhart ECI (`ConformalEnvelopeCalibrator.online_eci_step`):** The current online ECI update clips `delta_alpha` to `[0.0, 0.50]` with `lr = 0.02`. Pair this with a session-level epistemic uncertainty signal: when `uncertainty_width` exceeds a configurable threshold (e.g., $> 0.45$) across $K$ consecutive steps, attenuate `u_policy` toward safe baseline rather than aggressively chasing transient spikes.

---

## 3. Concrete Next-Step Implementation Recommendations

1. **`prototype/dl/experience_envelope_policy.py` (`[HYPOTHESIS]`):**
   - Add an optional `width_escalation_guard` in `ConformalEnvelopeCalibrator.tailor_policy_action` that suppresses `anticipatory_active` whenever `uncertainty_width > 0.45` (preventing false pre-ramps under distribution shift across new games).
   - During ONNX training/export, add a lightweight post-epoch diagnostic checking intra-block feature cosine (`< 0.92`) and effective rank of temporal attention outputs (requiring residual + LayerNorm per `MCL-19001-FD`), and keep quantile/logit heads in FP32 if INT8 backbone quantization is enabled.
2. **`prototype/dl/chunk_decision_model.py` (`[DERIVATION]`):**
   - Keep `build_temporal_chunks` and `merge_novelty_windows` strictly factored as composable sub-blocks on exact `1/90000` integer PTS ticks; add a regression check ensuring any new game's `EVENT_SALIENCE_WEIGHTS` adapter preserves `validate_frame_coverage` with `missing_frames == 0` and `duplicate_frames == 0`.
3. **`prototype/src/lmgc/Governor.java` (`[DERIVATION]`):**
   - Preserve strict Dual-DAG separation: do **not** embed ML/conformal state inside `Governor.java`. If predictive envelope decisions are bridged into `Governor.submit(GameEvent)`, map `EnvelopeDecision.uncertainty_width` into `GameEvent.confidence()` (e.g., `confidence = 1.0 - uncertainty_width`) so `Governor.java`'s existing `LOW_CONFIDENCE` gate (`e.confidence() < p.minConfidence`) enforces epistemic safety without weakening `HARD_MAX_LEVEL`, `COOLDOWN_MS`, `DEDUPE_MS`, or `SessionUncertaintyLatch`.
