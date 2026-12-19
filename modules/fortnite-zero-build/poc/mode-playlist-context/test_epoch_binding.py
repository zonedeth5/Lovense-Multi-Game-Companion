"""Synthetic tests for lifecycle/context epoch binding."""
import unittest

from epoch_binding import bind_context_to_lifecycle_epoch


class EpochBindingTests(unittest.TestCase):
    def setUp(self):
        self.context = {"mode_status": "CONFIRMED_ZERO_BUILD", "phase": "AIRCRAFT"}
        self.base = {
            "observation_generation": 7,
            "observation_epoch_id": "app-A:epoch:4",
            "lifecycle_generation": 7,
            "active_epoch_id": "app-A:epoch:4",
            "lifecycle_eligible": True,
        }

    def bind(self, **overrides):
        args = dict(self.base)
        args.update(overrides)
        return bind_context_to_lifecycle_epoch(self.context, **args)

    def test_valid_current_epoch_binds_and_preserves_context(self):
        result = self.bind()
        self.assertTrue(result.accepted)
        self.assertEqual(result.reason, "BOUND_TO_CURRENT_EPOCH")
        self.assertIs(result.context, self.context)

    def test_stale_epoch_is_rejected(self):
        result = self.bind(observation_epoch_id="app-A:epoch:3")
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "EPOCH_MISMATCH")
        self.assertIsNone(result.context)

    def test_missing_observation_epoch_is_rejected(self):
        for value in (None, ""):
            with self.subTest(value=value):
                result = self.bind(observation_epoch_id=value)
                self.assertFalse(result.accepted)
                self.assertEqual(result.reason, "MISSING_OBSERVATION_EPOCH")

    def test_missing_active_epoch_is_rejected(self):
        result = self.bind(active_epoch_id=None)
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "NO_ACTIVE_EPOCH")

    def test_provider_generation_mismatch_is_rejected(self):
        result = self.bind(observation_generation=6)
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "GENERATION_MISMATCH")

    def test_invalid_generation_types_are_not_coerced(self):
        for value in ("7", True, None):
            with self.subTest(value=value):
                result = self.bind(observation_generation=value)
                self.assertFalse(result.accepted)
                self.assertEqual(result.reason, "INVALID_GENERATION")

    def test_ineligible_lifecycle_is_rejected_before_binding(self):
        result = self.bind(lifecycle_eligible=False)
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "LIFECYCLE_NOT_ELIGIBLE")

    def test_epoch_and_generation_both_must_match(self):
        result = self.bind(
            observation_generation=8,
            observation_epoch_id="app-A:epoch:5",
            lifecycle_generation=8,
            active_epoch_id="app-A:epoch:5",
        )
        self.assertTrue(result.accepted)
        result = self.bind(
            observation_generation=8,
            observation_epoch_id="app-A:epoch:4",
            lifecycle_generation=8,
            active_epoch_id="app-A:epoch:5",
        )
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "EPOCH_MISMATCH")

    def test_rejection_never_returns_context(self):
        cases = (
            {"lifecycle_eligible": False},
            {"observation_generation": 6},
            {"observation_epoch_id": None},
            {"active_epoch_id": None},
        )
        for kwargs in cases:
            with self.subTest(kwargs=kwargs):
                self.assertIsNone(self.bind(**kwargs).context)


if __name__ == "__main__":
    unittest.main()
