import unittest

from mask_conditional_conformal import fit_mask_conditional_calibrator, predict_set


class MaskConditionalConformalTests(unittest.TestCase):
    def test_separate_quantiles_for_different_availability_masks(self):
        rows = [
            ("screen+audio", {"A": 0.9, "B": 0.1}, "A"),
            ("screen+audio", {"A": 0.8, "B": 0.2}, "A"),
            ("screen", {"A": 0.6, "B": 0.4}, "A"),
            ("screen", {"A": 0.55, "B": 0.45}, "A"),
        ]
        fitted = fit_mask_conditional_calibrator(rows, alpha=0.25)
        self.assertEqual(2, fitted["counts"]["screen+audio"])
        self.assertEqual(2, fitted["counts"]["screen"])
        self.assertNotEqual(fitted["quantiles"]["screen+audio"], fitted["quantiles"]["screen"])

    def test_unknown_mask_abstains_conservatively(self):
        fitted = fit_mask_conditional_calibrator([
            ("screen", {"A": 0.9, "B": 0.1}, "A"),
            ("screen", {"A": 0.8, "B": 0.2}, "A"),
        ], alpha=0.2)
        result = predict_set(fitted, "audio-only", {"A": 0.99, "B": 0.01})
        self.assertTrue(result["abstain"])
        self.assertEqual("uncalibrated_availability_mask", result["reason"])
        self.assertEqual(["A", "B"], result["prediction_set"])

    def test_too_wide_prediction_set_abstains(self):
        fitted = fit_mask_conditional_calibrator([
            ("screen", {"A": 0.51, "B": 0.49}, "A"),
            ("screen", {"A": 0.52, "B": 0.48}, "B"),
            ("screen", {"A": 0.49, "B": 0.51}, "B"),
        ], alpha=0.5)
        result = predict_set(fitted, "screen", {"A": 0.5, "B": 0.5})
        self.assertTrue(result["abstain"])
        self.assertEqual(2, len(result["prediction_set"]))

    def test_small_stratum_uses_conservative_full_range_quantile(self):
        fitted = fit_mask_conditional_calibrator([
            ("video", {"A": 0.9, "B": 0.1}, "A"),
        ], alpha=0.1)
        self.assertEqual(1.0, fitted["quantiles"]["video"])

    def test_invalid_probabilities_rejected(self):
        with self.assertRaises(ValueError):
            fit_mask_conditional_calibrator([
                ("screen", {"A": 0.8, "B": 0.8}, "A")
            ])


if __name__ == "__main__":
    unittest.main()
