# Predictive Experience Envelope Literature & Mathematical Synthesis

**Epistemic Governance (OMNI-SYNTH Ω)**:
- `[EXTERNAL]`: Published 2024–2026 peer-reviewed or preprint findings.
- `[DERIVATION]`: Mathematical formulation derived for this repository's causal haptic-envelope domain.
- `[BENCHMARKED]`: Empirically measured on held-out Overwatch 2 match fixtures (`ENVELOPE_POLICY_BENCHMARK.json`).

---

## 1. Causal Linear State-Space & Dilated-TCN Action Anticipation (`[EXTERNAL]`)
Recent streaming video anticipation literature (*VideoMamba*, ECCV 2024; *BiOMamba*, ACM MM 2025; *Procedural Transformer for Online Action Anticipation*, TCSVT 2025) establishes two key principles for real-time event forecasting:
1. **Strict Causality**: At inference time $t$, an online model must depend only on $x_{\le t}$ (zero future frame leakage), avoiding sliding-window attention that implicitly peeks ahead.
2. **Linear-Time Multi-Scale Context**: Selective state-space / dilated causal convolutional blocks capture both sub-second attack transients and 3–5 second tactical build-up in $O(1)$ per step without $O(N^2)$ attention cost.

**Mapping to LMGC (`Ow2CausalEnvelopePolicyNet`)**:
We extract a 16-dimensional continuous precursor vector at $5\text{ Hz}$ ($\Delta t = 0.20\text{ s}$) over a causal $5.0\text{ s}$ ($T=25$) history window and process it with 3 causal dilated gated convolutional layers (`dilation = 1, 2, 4`, left-padded only). The resulting network flattens to pure static tensor ops in ONNX (`< 100 KB`, `< 0.5 ms` CPU).

---

## 2. Privileged Lookahead Teacher → Flattened Causal Student Distillation (`[EXTERNAL]`, `[DERIVATION]`)
Recent policy distillation work (*On-Policy Distillation / Privileged Lookahead Teachers*, 2024–2026) shows that an offline **privileged teacher** with access to future ground-truth trajectories $y_{t:t+H}$ can construct smooth, optimal target trajectories $E^*(t)$ that a **causal student** $\pi_\theta(x_{t-W+1:t})$ is trained to predict autoregressively without future access at runtime.

**Mapping to LMGC (`compute_oracle_teacher_targets`)**:
Offline, the privileged oracle sees future killfeed and HUD events over $[t, t + 3.0\text{ s}]$ and constructs:
- **Multi-horizon climax indicators**: $y_{\text{1s}}(t)$ and $y_{\text{3s}}(t)$ for upcoming positive events.
- **Anticipatory Pre-Ramp**: quadratic ease-in over $[t_{\text{event}} - 1.2\text{ s}, t_{\text{event}})$ up to $0.38 \cdot s_{\text{peak}}$.
- **Pre-Climax Contrast Micro-Trough**: when habituation $h_t > 0.25$ before a high-salience peak (`multikill`, `ultimate`), a brief $0.2\text{ s}$ dip resets mechanoreceptor adaptation.

---

## 3. Decision-Focused Learning (DFL) vs. MSE Predict-Then-Optimize (`[EXTERNAL]`, `[DERIVATION]`)
Standard *predict-then-optimize* pipelines minimize symmetric MSE, which treats quiet-frame errors and climax attack-transient errors equally (`[EXTERNAL]`, *Decision-Focused Learning*, 2024–2025). Instead, we train `Ow2CausalEnvelopePolicyNet` with a **Decision-Focused Surrogate Loss**:
$$
\mathcal{L}_{\text{DFL}} =
\sum_{q \in \{0.10, 0.50, 0.90\}} w_t \cdot \rho_q\big(E^*_t - \hat{q}_{q,t}\big)
+ \lambda_{\Delta} \big|\Delta \hat{q}_{0.50,t} - \Delta E^*_t\big|
+ \lambda_{\text{quiet}} \cdot \mathbb{I}[E^*_t < 0.05] \cdot \max(0, \hat{q}_{0.50,t} - 0.12)^2
+ \lambda_{\text{cls}} \cdot \text{BCE}(\hat{z}_t, y_t)
$$
where $w_t = 1 + 2.5 \cdot E^*_t$ weights high-novelty climaxes, $|\Delta \hat{q}_{0.50,t} - \Delta E^*_t|$ preserves crisp attack transients, and the quiet-frame regret term prevents false anticipatory buzzes during lobby/walk-back segments.

---

## 4. Conformal Quantile Trajectory Envelopes & Haptic Psychophysics (`[EXTERNAL]`, `[DERIVATION]`)
1. **Split Conformalized Quantile Regression (CQR) + Online ECI** (*ICLR 2025 Error-Quantified Conformal Inference*; *NeurIPS 2024–2025 Feedback-Based Conformal Control*):
   - On a held-out calibration split, compute nonconformity scores $s_i = \max(\hat{q}_{10,i} - E^*_i, E^*_i - \hat{q}_{90,i})$ and take the finite-sample $\lceil (n+1)(1-\alpha) \rceil / n$ quantile $\hat{\delta}_\alpha$.
   - At runtime, the calibrated envelope $[\hat{L}_t, \hat{U}_t] = [\text{clip}(\hat{q}_{10,t} - \hat{\delta}_\alpha, 0, 1), \text{clip}(\hat{q}_{90,t} + \hat{\delta}_\alpha, 0, 1)]$ adapts online via ECI:
     $$\delta_{t+1} = \delta_t + \eta \big(\text{err}_t - \alpha\big)$$
   - **Prescriptive Tailoring**: wide uncertainty $W_t = \hat{U}_t - \hat{L}_t$ dampens the policy output ($\hat{u}_t = \text{clip}(\hat{q}_{50,t} - 0.25 \max(0, W_t - 0.30), 0, 1)$), while high-confidence lower bounds ($\hat{L}_t \ge 0.18$, $p_{\text{3s}} \ge 0.55$) authorize smooth anticipatory ramps.
2. **Stevens' Power Law & Pacinian Habituation**:
   - Subjective vibrotactile magnitude scales as $\psi = k I^a$ ($a \approx 0.85$); inverting $I = \psi^{1/a}$ linearizes perceived intensity, while leaky habituation $h_t = \rho h_{t-1} + (1 - \rho) u_{t-1}$ ($\rho = 0.88$) modulates novelty gain $(1 + \beta \max(0, \psi - h_t))$.
