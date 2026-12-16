import unittest

from offline_haptic_replay import MAX_REPLAY_EVENTS, run_offline_haptic_replay


def lifecycle(order, event_id, event_type, match_id="M1", round_id="R1"):
    payload = {}
    if match_id is not None:
        payload["match_id"] = match_id
    if round_id is not None:
        payload["round_id"] = round_id
    return {
        "timeline_order": order, "schema_version": "0.1",
        "event_id": event_id, "event_type": event_type,
        "source_adapter": "synthetic-fixture",
        "source_class": "LOCAL_SIMULATION", "game_id": "overwatch_2",
        "observed_at": "2026-12-16T00:00:00Z",
        "evidence_reference": "fixture:" + event_id,
        "source_health": "HEALTHY", "tos_risk_class": "R2",
        "live_use_disposition": "OFFLINE_ONLY", "payload": payload,
    }


def combat(order, event_id, event_type="combat.kill", scope="SELF_CONFIRMED",
           match_id="M1", round_id="R1"):
    return {
        "timeline_order": order, "schema_version": "0.1",
        "event_id": event_id, "event_type": event_type,
        "source_adapter": "synthetic-fixture",
        "source_class": "LOCAL_SIMULATION", "game_id": "overwatch_2",
        "observed_at": "2026-12-16T00:01:00Z",
        "evidence_reference": "fixture:" + event_id,
        "source_health": "HEALTHY", "tos_risk_class": "R2",
        "live_use_disposition": "OFFLINE_ONLY",
        "payload": {
            "recipient_scope": scope, "match_id": match_id,
            "round_id": round_id, "player_name": "PRIVATE-IDENTITY-MUST-NOT-ESCAPE",
        },
    }


def lifecycle_fixture():
    return [
        lifecycle(1, "m1", "match.started", round_id=None),
        lifecycle(2, "r1", "round.started"),
    ]


class OfflineHapticReplayTests(unittest.TestCase):
    def test_complete_synthetic_kill_assist_death_pipeline(self):
        events = [
            combat(3, "k1", "combat.kill"),
            combat(4, "a1", "combat.assist"),
            combat(5, "d1", "combat.death"),
        ]
        result = run_offline_haptic_replay(lifecycle_fixture(), events)
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.policy_status, "LIVE_DISABLED")
        self.assertEqual([result.lifecycle.status, result.correlation.status,
                          result.mapping.status, result.queue.status],
                         ["APPLIED"] * 4)
        self.assertEqual(result.combat_events_correlated, 3)
        self.assertEqual(result.intents_proposed, 3)
        self.assertEqual(result.intents_simulated, 3)

    def test_other_and_unknown_scope_are_counted_not_mapped(self):
        events = [combat(3, "o1", scope="OTHER"), combat(4, "u1", scope="UNKNOWN")]
        result = run_offline_haptic_replay(lifecycle_fixture(), events)
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.combat_events_excluded, 1)
        self.assertEqual(result.combat_events_abstained, 1)
        self.assertEqual(result.intents_proposed, 0)

    def test_inactive_round_stops_at_correlation(self):
        life = lifecycle_fixture() + [lifecycle(3, "re", "round.ended")]
        result = run_offline_haptic_replay(life, [combat(4, "k1")])
        self.assertEqual(result.disposition, "REJECTED")
        self.assertEqual(result.reason, "CORRELATION_STAGE_FAILED")
        self.assertEqual(result.correlation.reason, "NO_ACTIVE_MATCH_AND_ROUND")
        self.assertEqual(result.mapping.status, "NOT_RUN")

    def test_ended_match_stops_at_correlation(self):
        life = lifecycle_fixture() + [lifecycle(3, "me", "match.ended", round_id=None)]
        result = run_offline_haptic_replay(life, [combat(4, "k1")])
        self.assertEqual(result.correlation.reason, "NO_ACTIVE_MATCH_AND_ROUND")

    def test_mismatched_match_or_round_is_abstained(self):
        events = [combat(3, "mismatch-match", match_id="M2"),
                  combat(4, "mismatch-round", round_id="R2")]
        result = run_offline_haptic_replay(lifecycle_fixture(), events)
        self.assertEqual(result.combat_events_abstained, 2)
        self.assertEqual(result.intents_proposed, 0)

    def test_lifecycle_rejection_stops_pipeline(self):
        life = [lifecycle(1, "m1", "match.started", round_id=None),
                lifecycle(1, "r1", "round.started")]
        result = run_offline_haptic_replay(life, [combat(3, "k1")])
        self.assertEqual(result.reason, "LIFECYCLE_STAGE_FAILED")
        self.assertEqual(result.correlation.status, "NOT_RUN")

    def test_combat_order_must_follow_final_lifecycle_snapshot(self):
        result = run_offline_haptic_replay(lifecycle_fixture(), [combat(2, "k1")])
        self.assertEqual(result.reason, "CORRELATION_STAGE_FAILED")
        self.assertEqual(result.correlation.reason, "COMBAT_EVENT_NOT_AFTER_SESSION_SNAPSHOT")

    def test_duplicate_combat_ids_reject_correlation(self):
        result = run_offline_haptic_replay(
            lifecycle_fixture(), [combat(3, "same"), combat(4, "same")]
        )
        self.assertEqual(result.correlation.reason, "DUPLICATE_EVENT_ID_IN_BATCH")

    def test_queue_configuration_failure_is_reported_at_queue_stage(self):
        result = run_offline_haptic_replay(
            lifecycle_fixture(), [combat(3, "k1")], queue_capacity=0
        )
        self.assertEqual(result.reason, "QUEUE_STAGE_FAILED")
        self.assertEqual(result.queue.status, "REJECTED")

    def test_input_is_not_mutated_and_identity_never_escapes(self):
        life, events = lifecycle_fixture(), [combat(3, "private-event")]
        life_before, events_before = repr(life), repr(events)
        result = run_offline_haptic_replay(life, events)
        self.assertEqual(repr(life), life_before)
        self.assertEqual(repr(events), events_before)
        rendered = repr(result)
        self.assertNotIn("PRIVATE-IDENTITY", rendered)
        self.assertNotIn("player_name", rendered)
        self.assertNotIn("private-event", rendered)
        self.assertNotIn("M1", rendered)

    def test_iterables_are_consumed_once(self):
        life, events = lifecycle_fixture(), [combat(3, "k1")]
        result = run_offline_haptic_replay(iter(life), iter(events))
        self.assertEqual(result.disposition, "APPLIED")

    def test_empty_combat_batch_is_valid_for_active_snapshot(self):
        result = run_offline_haptic_replay(lifecycle_fixture(), [])
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.intents_proposed, 0)

    def test_combined_event_limit_is_enforced(self):
        life = [lifecycle(1, "m1", "match.started", round_id=None)]
        events = (combat(i + 2, f"c{i}") for i in range(MAX_REPLAY_EVENTS))
        result = run_offline_haptic_replay(life, events)
        self.assertEqual(result.disposition, "REJECTED")
        self.assertEqual(result.reason, "REPLAY_EVENT_LIMIT_EXCEEDED")

    def test_non_dictionary_event_raises_type_error(self):
        with self.assertRaises(TypeError):
            run_offline_haptic_replay(lifecycle_fixture(), ["not-an-event"])


if __name__ == "__main__":
    unittest.main()
