# Experiment H4: Timestamp-Aligned Conformal Multimodal Fusion

Ported and extended from `origin/research/signal-fusion-pixel-mapping`:
- Validates clock-domain alignment & freshness (`assess_evidence`, `within_alignment_window`).
- Applies mask-conditional split-conformal prediction sets (`fit_mask_conditional_calibrator`, `predict_set`) across `vis+aud`, `vis_only`, `aud_only`.
- Verifies the OMNI-SYNTH Ω Section VII conditional information emergence identity $I(Y; h_2) - I(Y; h_1) = E_l - R_l$ so audio self-attribution is only promoted when empirical mutual information increases ($E_l - R_l > 0$).
