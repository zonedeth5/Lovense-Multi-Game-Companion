import unittest

from simulator import infer


class SignalFusionTests(unittest.TestCase):
    def test_fuses_consistent_screen_and_audio_evidence(self):
        result = infer({"combat_alert": {"screen": 0.95, "audio": 0.90}, "objective_event": {"screen": 0.10, "audio": 0.10}})
        self.assertTrue(result.accepted)
        self.assertEqual("combat_alert", result.event)
        self.assertEqual("accepted_synthetic_hypothesis", result.reason)

    def test_abstains_when_modalities_are_ambiguous(self):
        result = infer({"combat_alert": {"screen": 0.80, "audio": 0.80}, "objective_event": {"screen": 0.78, "audio": 0.78}})
        self.assertFalse(result.accepted)
        self.assertEqual("ambiguous_margin", result.reason)

    def test_missing_modalities_are_not_counted_as_negative_evidence(self):
        result = infer({"combat_alert": {"audio": 0.95}, "objective_event": {"audio": 0.05}})
        self.assertFalse(result.accepted)
        self.assertEqual("insufficient_common_coverage", result.reason)

    def test_invalid_nan_score_fails_closed(self):
        result = infer({"combat_alert": {"screen": float("nan"), "audio": 0.9}})
        self.assertFalse(result.accepted)
        self.assertEqual("invalid_score", result.reason)

    def test_unmapped_event_fails_closed(self):
        result = infer({"unreviewed_event": {"screen": 0.99, "audio": 0.99}})
        self.assertFalse(result.accepted)
        self.assertEqual("unmapped_event", result.reason)

    def test_accepted_color_is_bounded_and_confidence_scaled(self):
        result = infer({"success_event": {"screen": 1.0, "audio": 1.0}})
        self.assertTrue(result.accepted)
        self.assertTrue(all(0 <= channel <= 255 for channel in result.rgb))
        self.assertEqual((48, 220, 96), result.rgb)

    def test_uneven_candidate_modalities_use_only_the_intersection(self):
        result = infer({
            "combat_alert": {"screen": 0.91, "audio": 0.95, "video": 0.99},
            "objective_event": {"screen": 0.10, "audio": None, "video": 0.01},
        })
        self.assertTrue(result.accepted)
        self.assertEqual("combat_alert", result.event)
        self.assertAlmostEqual(0.65, result.coverage)
        self.assertAlmostEqual((0.91 * 0.45 + 0.99 * 0.20) / 0.65, result.confidence)

    def test_empty_common_modality_set_abstains(self):
        result = infer({
            "combat_alert": {"screen": 0.9, "audio": None},
            "objective_event": {"screen": None, "audio": 0.9},
        })
        self.assertFalse(result.accepted)
        self.assertEqual("no_common_modalities", result.reason)

    def test_insufficient_common_coverage_abstains(self):
        result = infer({
            "combat_alert": {"audio": 0.95, "screen": None},
            "objective_event": {"audio": 0.05, "screen": None},
        })
        self.assertFalse(result.accepted)
        self.assertEqual("insufficient_common_coverage", result.reason)
        self.assertAlmostEqual(0.25, result.coverage)


if __name__ == "__main__":
    unittest.main()
