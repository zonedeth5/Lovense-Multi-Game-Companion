"""Synthetic tests for direct context binding to the lifecycle model."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "session-match-lifecycle"))

from epoch_binding import bind_context_to_lifecycle_model
from lifecycle_model import Decision, LifecycleModel


def active_model(generation=7):
    model = LifecycleModel("app-A")
    model.configure_provider(generation, connected=True, healthy=True, subscribed=True)
    model.configure_mode("ZERO_BUILD", generation=generation, fresh=True)
    result = model.apply({
        "observation_id": "start-1",
        "kind": "matchStart",
        "generation": generation,
        "provenance_valid": True,
        "schema_valid": True,
    })
    assert result is Decision.ACCEPTED_START
    return model


class LifecycleModelBindingTests(unittest.TestCase):
    def test_direct_model_binding_accepts_current_context(self):
        model = active_model()
        context = {"mode_status": "CONFIRMED_ZERO_BUILD", "phase": "AIRCRAFT"}
        result = bind_context_to_lifecycle_model(
            context, observation_generation=7,
            observation_epoch_id=model.active_epoch_id, lifecycle_model=model,
        )
        self.assertTrue(result.accepted)
        self.assertIs(result.context, context)

    def test_model_generation_is_read_directly(self):
        model = active_model(generation=8)
        result = bind_context_to_lifecycle_model(
            {"mode_status": "CONFIRMED_ZERO_BUILD"},
            observation_generation=7, observation_epoch_id=model.active_epoch_id,
            lifecycle_model=model,
        )
        self.assertEqual(result.reason, "GENERATION_MISMATCH")
        self.assertIsNone(result.context)

    def test_reconnect_invalidates_old_context(self):
        model = active_model()
        old_epoch = model.active_epoch_id
        model.configure_provider(8, connected=True, healthy=True, subscribed=True)
        result = bind_context_to_lifecycle_model(
            {"mode_status": "CONFIRMED_ZERO_BUILD"},
            observation_generation=7, observation_epoch_id=old_epoch,
            lifecycle_model=model,
        )
        self.assertEqual(result.reason, "LIFECYCLE_NOT_ELIGIBLE")
        self.assertIsNone(result.context)

    def test_new_match_rejects_prior_epoch_context(self):
        model = active_model()
        old_epoch = model.active_epoch_id
        model.configure_provider(8, connected=True, healthy=True, subscribed=True)
        model.configure_mode("ZERO_BUILD", generation=8, fresh=True)
        self.assertEqual(model.apply({
            "observation_id": "start-2", "kind": "matchStart", "generation": 8,
            "provenance_valid": True, "schema_valid": True,
        }), Decision.ACCEPTED_START)
        result = bind_context_to_lifecycle_model(
            {"mode_status": "CONFIRMED_ZERO_BUILD"},
            observation_generation=8, observation_epoch_id=old_epoch,
            lifecycle_model=model,
        )
        self.assertEqual(result.reason, "EPOCH_MISMATCH")
        self.assertIsNone(result.context)

    def test_context_mode_must_be_confirmed(self):
        model = active_model()
        for context in (
            {"mode_status": "UNKNOWN"},
            {"mode_status": "REJECTED_BUILD_MODE"},
            {},
            None,
        ):
            with self.subTest(context=context):
                result = bind_context_to_lifecycle_model(
                    context, observation_generation=7,
                    observation_epoch_id=model.active_epoch_id, lifecycle_model=model,
                )
                expected = "MISSING_CONTEXT" if context is None else "CONTEXT_MODE_NOT_CONFIRMED"
                self.assertEqual(result.reason, expected)
                self.assertIsNone(result.context)

    def test_invalid_model_fails_closed(self):
        result = bind_context_to_lifecycle_model(
            {"mode_status": "CONFIRMED_ZERO_BUILD"},
            observation_generation=7, observation_epoch_id="epoch-1",
            lifecycle_model=object(),
        )
        self.assertEqual(result.reason, "INVALID_LIFECYCLE_MODEL")
        self.assertIsNone(result.context)

    def test_ineligible_model_fails_closed_after_end(self):
        model = active_model()
        model.apply({
            "observation_id": "end-1", "kind": "matchEnd", "generation": 7,
            "provenance_valid": True, "schema_valid": True,
        })
        result = bind_context_to_lifecycle_model(
            {"mode_status": "CONFIRMED_ZERO_BUILD"},
            observation_generation=7, observation_epoch_id="app-A:epoch:1",
            lifecycle_model=model,
        )
        self.assertFalse(result.accepted)
        self.assertIsNone(result.context)


if __name__ == "__main__":
    unittest.main(verbosity=2)
