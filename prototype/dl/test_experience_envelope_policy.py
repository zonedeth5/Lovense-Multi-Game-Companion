"""CI-safe unit tests for causal predictive experience envelope policy & CQR."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from experience_envelope_policy import (  # noqa: E402
    NUM_FEATURES,
    WINDOW_LEN,
    ConformalEnvelopeCalibrator,
    build_causal_history_windows,
    compute_oracle_teacher_targets,
    evaluate_envelope_predictions,
)


class ExperienceEnvelopePolicyTests(unittest.TestCase):
    def test_causal_history_windows_zero_future_leakage(self) -> None:
        rng = np.random.default_rng(7)
        x_a = rng.random((40, NUM_FEATURES), dtype=np.float32)
        x_b = x_a.copy()
        cutoff = 18
        x_b[cutoff + 1 :] = 999.0  # Extreme perturbation strictly in the future

        w_a = build_causal_history_windows(x_a, window_len=WINDOW_LEN)
        w_b = build_causal_history_windows(x_b, window_len=WINDOW_LEN)
        self.assertEqual(w_a.shape, (40, WINDOW_LEN, NUM_FEATURES))
        np.testing.assert_array_equal(w_a[: cutoff + 1], w_b[: cutoff + 1])

    def test_oracle_teacher_pre_ramp_and_contrast_trough(self) -> None:
        ts = np.arange(0.0, 12.0, 0.20)
        events = [
            {"video_time_sec": 4.0, "event_type": "elimination", "confidence": 0.95},
            {"video_time_sec": 5.2, "event_type": "multikill", "confidence": 0.95},
        ]
        targets = compute_oracle_teacher_targets(ts, events)
        env = targets["envelope"]
        self.assertEqual(len(env), len(ts))
        self.assertTrue(np.all((env >= 0.0) & (env <= 1.0)))
        # Pre-ramp starts before t=4.0s
        idx_3_4 = int(round(3.4 / 0.20))
        self.assertGreater(float(env[idx_3_4]), 0.02)
        # 3s climax flag active at t=1.6s (2.4s before 4.0s)
        idx_1_6 = int(round(1.6 / 0.20))
        self.assertEqual(float(targets["climax_3s"][idx_1_6]), 1.0)
        self.assertEqual(float(targets["climax_1s"][idx_1_6]), 0.0)

    def test_cqr_conformal_coverage_and_online_eci(self) -> None:
        rng = np.random.default_rng(42)
        n = 1000
        y = rng.normal(0.5, 0.12, size=n).clip(0.0, 1.0)
        q50 = np.full(n, 0.5)
        q10 = q50 - 0.08
        q90 = q50 + 0.08

        cal = ConformalEnvelopeCalibrator.fit(y[:500], q10[:500], q90[:500], alpha=0.15)
        metrics = evaluate_envelope_predictions(
            y_env=y[500:],
            y_1s=np.zeros(500),
            y_3s=np.zeros(500),
            q10=q10[500:],
            q50=q50[500:],
            q90=q90[500:],
            p1s=np.zeros(500),
            p3s=np.zeros(500),
            delta_alpha=cal.delta_alpha,
        )
        self.assertGreaterEqual(metrics["conformal_empirical_coverage"], 0.80)

        # Online ECI widens delta under sudden distribution shift
        delta_before = cal.delta_alpha
        for _ in range(15):
            cal.online_eci_step(y_true_t=0.95, q10_t=0.42, q90_t=0.58)
        self.assertGreater(cal.delta_alpha, delta_before)

    def test_uncertainty_gated_policy_tailoring(self) -> None:
        cal = ConformalEnvelopeCalibrator(delta_alpha=0.05, alpha=0.15)
        tight = cal.tailor_policy_action(q10=0.42, q50=0.50, q90=0.58, climax_prob_1s=0.4, climax_prob_3s=0.8)
        wide = cal.tailor_policy_action(q10=0.05, q50=0.50, q90=0.95, climax_prob_1s=0.4, climax_prob_3s=0.8)
        self.assertTrue(tight.anticipatory_active)
        self.assertFalse(wide.anticipatory_active)
        self.assertGreater(tight.u_policy, wide.u_policy)


if __name__ == "__main__":
    unittest.main()
