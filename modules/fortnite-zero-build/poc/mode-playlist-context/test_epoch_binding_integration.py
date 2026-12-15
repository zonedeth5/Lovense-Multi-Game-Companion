"""Synthetic integration checks against the existing lifecycle reference model."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "session-match-lifecycle"))
from lifecycle_model import Decision, LifecycleModel  # noqa: E402
from epoch_binding import bind_context_to_lifecycle_epoch  # noqa: E402


class LifecycleContextPairTests(unittest.TestCase):
    def active_model(self):
        model = LifecycleModel(app_instance_id="app-A")
        model.configure_provider(7, connected=True, healthy=True, subscribed=True)
        model.configure_mode("ZERO_BUILD", generation=7, fresh=True)
        start = {
            "observation_id": "obs-start-1",
            "provenance_valid": True,
            "schema_valid": True,
            "generation": 7,
            "kind": "matchStart",
        }
        self.assertEqual(model.apply(start), Decision.ACCEPTED_START)
        self.assertTrue(model.observation_eligible)
        return model

    def test_context_is_bound_to_lifecycle_models_active_epoch(self):
        model = self.active_model()
        context = {"mode_status": "CONFIRMED_ZERO_BUILD", "phase": "AIRCRAFT"}
        result = bind_context_to_lifecycle_epoch(
            context,
            observation_generation=7,
            observation_epoch_id=model.active_epoch_id,
            lifecycle_generation=model.provider_generation,
            active_epoch_id=model.active_epoch_id,
            lifecycle_eligible=model.observation_eligible,
        )
        self.assertTrue(result.accepted)
        self.assertIs(result.context, context)

    def test_reconnect_invalidates_old_context_epoch(self):
        model = self.active_model()
        old_epoch = model.active_epoch_id
        model.configure_provider(8, connected=True, healthy=True, subscribed=True)
        self.assertIsNone(model.active_epoch_id)
        result = bind_context_to_lifecycle_epoch(
            {"phase": "AIRCRAFT"},
            observation_generation=7,
            observation_epoch_id=old_epoch,
            lifecycle_generation=model.provider_generation,
            active_epoch_id=model.active_epoch_id,
            lifecycle_eligible=model.observation_eligible,
        )
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "LIFECYCLE_NOT_ELIGIBLE")

    def test_new_match_epoch_does_not_accept_prior_epoch_context(self):
        model = self.active_model()
        old_epoch = model.active_epoch_id
        model.configure_provider(8, connected=True, healthy=True, subscribed=True)
        model.configure_mode("ZERO_BUILD", generation=8, fresh=True)
        self.assertEqual(model.apply({
            "observation_id": "obs-start-2", "provenance_valid": True,
            "schema_valid": True, "generation": 8, "kind": "matchStart",
        }), Decision.ACCEPTED_START)
        self.assertNotEqual(model.active_epoch_id, old_epoch)
        result = bind_context_to_lifecycle_epoch(
            {"phase": "AIRCRAFT"},
            observation_generation=8,
            observation_epoch_id=old_epoch,
            lifecycle_generation=model.provider_generation,
            active_epoch_id=model.active_epoch_id,
            lifecycle_eligible=model.observation_eligible,
        )
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "EPOCH_MISMATCH")


if __name__ == "__main__":
    unittest.main()
