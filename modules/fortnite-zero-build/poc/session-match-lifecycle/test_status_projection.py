"""Deterministic offline tests for user-visible lifecycle status projection."""
import unittest
from lifecycle_model import LifecycleModel, MatchState
from status_projection import StatusCode, project_status


def ready_model():
    model = LifecycleModel("app-A")
    model.configure_provider(1, connected=True, healthy=True, subscribed=True)
    model.configure_mode("ZERO_BUILD", generation=1, fresh=True)
    return model


def start(model):
    return model.apply({"observation_id": "start-1", "kind": "matchStart", "generation": model.provider_generation,
                        "provenance_valid": True, "schema_valid": True})


class StatusProjectionTests(unittest.TestCase):
    def test_uninitialized_source_is_connecting(self):
        view = project_status(LifecycleModel("app-A"))
        self.assertEqual(view.code, StatusCode.CONNECTING)
        self.assertFalse(view.match_active)

    def test_disconnected_source_masks_old_match(self):
        model = ready_model(); start(model)
        model.connected = False
        view = project_status(model)
        self.assertEqual(view.code, StatusCode.SOURCE_DISCONNECTED)
        self.assertFalse(view.match_active)

    def test_unhealthy_provider_is_degraded(self):
        model = ready_model(); model.healthy = False
        self.assertEqual(project_status(model).code, StatusCode.SOURCE_DEGRADED)

    def test_missing_subscription_is_unavailable(self):
        model = ready_model(); model.subscribed = False
        self.assertEqual(project_status(model).code, StatusCode.FEATURE_UNAVAILABLE)

    def test_gap_latch_is_visible_and_masks_active_epoch(self):
        model = ready_model(); start(model); model.detect_gap()
        view = project_status(model)
        self.assertEqual(view.code, StatusCode.EVENT_GAP)
        self.assertFalse(view.match_active); self.assertFalse(view.observations_eligible)

    def test_conflicting_mode_is_explicitly_ambiguous(self):
        model = ready_model(); model.configure_mode("ZERO_BUILD", generation=1, fresh=True, conflict=True)
        self.assertEqual(project_status(model).code, StatusCode.MODE_AMBIGUOUS)

    def test_stale_or_missing_mode_is_unconfirmed(self):
        model = ready_model(); model.configure_mode("ZERO_BUILD", generation=1, fresh=False)
        self.assertEqual(project_status(model).code, StatusCode.MODE_UNCONFIRMED)

    def test_non_zero_build_mode_is_not_confirmed(self):
        model = ready_model(); model.configure_mode("NON_ZERO_BUILD", generation=1, fresh=True)
        self.assertEqual(project_status(model).code, StatusCode.MODE_UNCONFIRMED)

    def test_ambiguous_match_epoch_is_visible(self):
        model = ready_model(); model.match_state = MatchState.MATCH_AMBIGUOUS
        self.assertEqual(project_status(model).code, StatusCode.MATCH_AMBIGUOUS)

    def test_active_match_requires_full_admission_predicate(self):
        model = ready_model(); start(model)
        view = project_status(model)
        self.assertEqual(view.code, StatusCode.MATCH_ACTIVE)
        self.assertTrue(view.match_active); self.assertTrue(view.observations_eligible)

    def test_active_state_without_epoch_is_not_reported_active(self):
        model = ready_model(); model.match_state = MatchState.MATCH_ACTIVE; model.active_epoch_id = None
        view = project_status(model)
        self.assertEqual(view.code, StatusCode.MATCH_NOT_CONFIRMED)
        self.assertFalse(view.match_active)

    def test_epoch_with_degraded_provider_is_not_reported_active(self):
        model = ready_model(); start(model); model.healthy = False
        view = project_status(model)
        self.assertEqual(view.code, StatusCode.SOURCE_DEGRADED)
        self.assertFalse(view.match_active)

    def test_match_end_is_visible(self):
        model = ready_model(); start(model)
        model.match_state = MatchState.MATCH_ENDED; model.active_epoch_id = None
        self.assertEqual(project_status(model).code, StatusCode.MATCH_ENDED)

    def test_no_command_target_authorization_or_device_output(self):
        view = project_status(ready_model())
        forbidden = {"command", "target", "authorization", "bridge", "device", "transport"}
        self.assertTrue(forbidden.isdisjoint(view.__dict__))

    def test_every_projection_is_non_actionable(self):
        model = ready_model(); start(model); model.detect_gap()
        view = project_status(model)
        self.assertIsInstance(view.recovery_hint, str)
        self.assertFalse(callable(getattr(view, "execute", None)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
