"""Deterministic offline tests; standard library only."""
import unittest
from lifecycle_model import Decision, LifecycleModel, MatchState

def ready_model():
    m = LifecycleModel("app-A")
    m.configure_provider(1, connected=True, healthy=True, subscribed=True)
    m.configure_mode("ZERO_BUILD", generation=1, fresh=True)
    return m

def event(oid, kind="matchStart", generation=1, **kw):
    e = {"observation_id": oid, "kind": kind, "generation": generation,
         "provenance_valid": True, "schema_valid": True}
    e.update(kw)
    return e

class LifecycleTests(unittest.TestCase):
    def test_valid_start_creates_epoch(self):
        m=ready_model(); self.assertEqual(m.apply(event("s")), Decision.ACCEPTED_START)
        self.assertEqual(m.match_state, MatchState.MATCH_ACTIVE); self.assertTrue(m.observation_eligible)
    def test_unknown_mode_start_is_candidate_not_active(self):
        m=LifecycleModel("a"); m.configure_provider(1,connected=True,healthy=True,subscribed=True)
        self.assertEqual(m.apply(event("s")),Decision.REJECTED_MODE_GATE); self.assertEqual(m.match_state,MatchState.MATCH_CANDIDATE)
    def test_conflicting_mode_suspends_epoch(self):
        m=ready_model(); m.apply(event("s")); m.configure_mode("ZERO_BUILD",generation=1,fresh=True,conflict=True)
        self.assertEqual(m.match_state,MatchState.MATCH_AMBIGUOUS); self.assertFalse(m.observation_eligible)
    def test_generic_playlist_is_not_mode_proof(self):
        m=LifecycleModel("a"); m.configure_provider(1,connected=True,healthy=True,subscribed=True); m.configure_mode("squad",generation=1,fresh=True)
        self.assertEqual(m.apply(event("s")),Decision.REJECTED_MODE_GATE)
    def test_old_generation_start_rejected(self):
        m=ready_model(); self.assertEqual(m.apply(event("old",generation=0)),Decision.REJECTED_STALE_GENERATION)
    def test_unsubscribed_provider_rejects_start(self):
        m=LifecycleModel("a"); m.configure_provider(1,connected=True,healthy=True,subscribed=False); m.configure_mode("ZERO_BUILD",generation=1,fresh=True)
        self.assertEqual(m.apply(event("s")),Decision.REJECTED_PROVIDER_GATE)
    def test_late_startup_without_start_event_is_not_active(self):
        m=ready_model(); m.match_state=MatchState.MATCH_CANDIDATE
        self.assertFalse(m.observation_eligible); self.assertIsNone(m.active_epoch_id)
    def test_valid_end_closes_epoch(self):
        m=ready_model(); m.apply(event("s")); self.assertEqual(m.apply(event("e","matchEnd")),Decision.ACCEPTED_END)
        self.assertEqual(m.match_state,MatchState.MATCH_ENDED); self.assertIsNone(m.active_epoch_id)
    def test_duplicate_observation_id_is_idempotent(self):
        m=ready_model(); e=event("s"); self.assertEqual(m.apply(e),Decision.ACCEPTED_START); self.assertEqual(m.apply(e),Decision.DUPLICATE)
        self.assertEqual(m.epoch_counter,1)
    def test_orphan_end_does_not_create_epoch(self):
        m=ready_model(); self.assertEqual(m.apply(event("e","matchEnd")),Decision.REJECTED_ORPHAN_END); self.assertEqual(m.epoch_counter,0)
    def test_post_end_observation_not_eligible(self):
        m=ready_model(); m.apply(event("s")); m.apply(event("e","matchEnd"))
        self.assertEqual(m.apply(event("o","observation")),Decision.REJECTED_NO_ACTIVE_EPOCH)
    def test_reconnect_invalidates_epoch_and_subscription(self):
        m=ready_model(); m.apply(event("s")); m.configure_provider(2,connected=True,healthy=True,subscribed=False)
        self.assertEqual(m.match_state,MatchState.NO_MATCH); self.assertIsNone(m.active_epoch_id); self.assertFalse(m.observation_eligible)
    def test_old_callback_after_reconnect_cannot_mutate(self):
        m=ready_model(); m.configure_provider(2,connected=True,healthy=True,subscribed=True); m.configure_mode("ZERO_BUILD",generation=2,fresh=True)
        self.assertEqual(m.apply(event("old",generation=1)),Decision.REJECTED_STALE_GENERATION); self.assertEqual(m.match_state,MatchState.NO_MATCH)
    def test_stale_mode_suspends_epoch(self):
        m=ready_model(); m.apply(event("s")); m.configure_mode("ZERO_BUILD",generation=1,fresh=False)
        self.assertEqual(m.match_state,MatchState.MATCH_AMBIGUOUS); self.assertFalse(m.observation_eligible)
    def test_health_degradation_suspends_eligibility(self):
        m=ready_model(); m.apply(event("s")); m.configure_provider(1,connected=True,healthy=False,subscribed=True)
        self.assertFalse(m.observation_eligible)
    def test_gap_latches_even_after_queue_drain(self):
        m=ready_model(); m.apply(event("s")); m.detect_gap(); m.configure_provider(2,connected=True,healthy=True,subscribed=True); m.configure_mode("ZERO_BUILD",generation=2,fresh=True)
        self.assertEqual(m.apply(event("o","observation",generation=2)),Decision.REJECTED_GAP)
        self.assertEqual(m.apply(event("new-s",generation=2)),Decision.REJECTED_GAP)
    def test_gap_recovery_requires_new_generation_fresh_gates_buffer_and_new_start(self):
        m=ready_model(); m.apply(event("s")); m.detect_gap()
        m.configure_provider(2,connected=True,healthy=True,subscribed=True); m.configure_mode("ZERO_BUILD",generation=2,fresh=True)
        self.assertEqual(m.apply(event("new-s-before-buffer",generation=2)),Decision.REJECTED_GAP)
        m.configure_buffer(generation=2,configured=True)
        self.assertEqual(m.apply(event("new-s",generation=2)),Decision.ACCEPTED_START)
        self.assertFalse(m.gap_detected); self.assertTrue(m.observation_eligible)
    def test_restart_does_not_restore_epoch(self):
        m=ready_model(); m.apply(event("s")); m.restart("app-B")
        self.assertEqual(m.match_state,MatchState.NO_MATCH); self.assertIsNone(m.active_epoch_id); self.assertFalse(m.observation_eligible)
    def test_missing_provenance_rejected(self):
        m=ready_model(); self.assertEqual(m.apply({"kind":"matchStart","generation":1}),Decision.REJECTED_INVALID_PROVENANCE)
    def test_invalid_schema_rejected(self):
        m=ready_model(); self.assertEqual(m.apply(event("bad",schema_valid=False)),Decision.REJECTED_INVALID_SCHEMA)
    def test_distinct_ids_are_not_content_deduplicated(self):
        m=ready_model(); m.apply(event("s")); self.assertEqual(m.apply(event("o1","observation")),Decision.ACCEPTED_OBSERVATION)
        self.assertEqual(m.apply(event("o2","observation")),Decision.ACCEPTED_OBSERVATION)
    def test_unknown_future_event_abstains(self):
        m=ready_model(); self.assertEqual(m.apply(event("future","futureState")),Decision.REJECTED_UNKNOWN_EVENT)
    def test_no_command_target_or_grant_output(self):
        m=ready_model(); m.apply(event("s")); self.assertEqual(m.apply(event("o","observation")),Decision.ACCEPTED_OBSERVATION)
        self.assertFalse(hasattr(m,"command")); self.assertFalse(hasattr(m,"target")); self.assertFalse(hasattr(m,"authorization_grant"))

if __name__ == "__main__": unittest.main(verbosity=2)
