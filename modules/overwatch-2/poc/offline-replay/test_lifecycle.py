import unittest

from lifecycle import reduce_lifecycle
from replay import replay_fixture


def envelope(event_id, event_type, sequence, payload):
    return {
        "schema_version": "0.1",
        "event_id": event_id,
        "event_type": event_type,
        "source_adapter": "synthetic_fixture_replay",
        "source_class": "LOCAL_SIMULATION",
        "game_id": "overwatch_2",
        "game_mode": payload.get("mode"),
        "observed_at": "2026-12-16T00:00:00Z",
        "event_time_estimate": None,
        "sequence": sequence,
        "evidence_reference": f"synthetic://fixture/{event_id}",
        "source_health": "UNKNOWN",
        "live_use_disposition": "OFFLINE_ONLY",
        "payload": payload,
    }


class LifecycleReducerTests(unittest.TestCase):
    def test_known_lifecycle_transitions_and_context_are_reduced(self):
        events = [
            envelope("e1", "session.state_changed", 1, {"state": "MATCH_STARTED"}),
            envelope("e2", "match.context_updated", 2, {"map": "SYNTHETIC_MAP", "mode": "SYNTHETIC_MODE"}),
            envelope("e3", "session.state_changed", 3, {"state": "MATCH_PAUSED"}),
            envelope("e4", "session.state_changed", 4, {"state": "MATCH_RESUMED"}),
            envelope("e5", "session.state_changed", 5, {"state": "MATCH_ENDED"}),
        ]
        result = reduce_lifecycle(events)
        self.assertEqual(result["session_status"], "ENDED")
        self.assertEqual(result["health"], "HEALTHY")
        self.assertEqual(result["context"]["map"], "SYNTHETIC_MAP")
        self.assertEqual(result["context"]["mode"], "SYNTHETIC_MODE")
        self.assertEqual(result["last_sequence"], 5)
        self.assertEqual(result["live_use_disposition"], "OFFLINE_ONLY")

    def test_context_only_does_not_infer_session_state(self):
        result = reduce_lifecycle([
            envelope("e1", "match.context_updated", 1, {"map": "SYNTHETIC_MAP"})
        ])
        self.assertEqual(result["session_status"], "UNKNOWN")
        self.assertEqual(result["health"], "UNKNOWN")

    def test_unknown_session_state_degrades_and_preserves_unknown_value(self):
        result = reduce_lifecycle([
            envelope("e1", "session.state_changed", 1, {"state": "UNRECOGNIZED_STATE"})
        ])
        self.assertEqual(result["session_status"], "DEGRADED")
        self.assertEqual(result["health"], "DEGRADED")
        self.assertEqual(result["unknown_source_state"], "UNRECOGNIZED_STATE")
        self.assertIn("UNKNOWN_SESSION_STATE", result["diagnostics"])

    def test_known_authoritative_state_recovers_from_degraded(self):
        result = reduce_lifecycle([
            envelope("e1", "session.state_changed", 1, {"state": "UNRECOGNIZED_STATE"}),
            envelope("e2", "session.state_changed", 2, {"state": "MATCH_STARTED"}),
        ])
        self.assertEqual(result["session_status"], "ACTIVE")
        self.assertEqual(result["health"], "HEALTHY")
        self.assertIsNone(result["unknown_source_state"])

    def test_invalid_transition_degrades_instead_of_guessing(self):
        result = reduce_lifecycle([
            envelope("e1", "session.state_changed", 1, {"state": "MATCH_ENDED"}),
            envelope("e2", "session.state_changed", 2, {"state": "MATCH_PAUSED"}),
        ])
        self.assertEqual(result["session_status"], "DEGRADED")
        self.assertIn("INVALID_STATE_TRANSITION", result["diagnostics"])

    def test_exact_duplicate_event_is_idempotently_suppressed(self):
        event = envelope("e1", "session.state_changed", 1, {"state": "MATCH_STARTED"})
        result = reduce_lifecycle([event, dict(event)])
        self.assertEqual(result["processed_event_count"], 1)
        self.assertEqual(result["session_status"], "ACTIVE")
        self.assertEqual(result["health"], "HEALTHY")

    def test_conflicting_duplicate_event_id_degrades(self):
        result = reduce_lifecycle([
            envelope("e1", "session.state_changed", 1, {"state": "MATCH_STARTED"}),
            envelope("e1", "session.state_changed", 2, {"state": "MATCH_ENDED"}),
        ])
        self.assertEqual(result["session_status"], "DEGRADED")
        self.assertIn("CONFLICTING_DUPLICATE_EVENT_ID", result["diagnostics"])

    def test_sequence_regression_degrades_and_ignores_regressed_event(self):
        result = reduce_lifecycle([
            envelope("e1", "session.state_changed", 2, {"state": "MATCH_STARTED"}),
            envelope("e2", "session.state_changed", 1, {"state": "MATCH_ENDED"}),
        ])
        self.assertEqual(result["session_status"], "DEGRADED")
        self.assertEqual(result["last_sequence"], 2)
        self.assertIn("SEQUENCE_REGRESSION", result["diagnostics"])

    def test_unsupported_event_type_degrades(self):
        result = reduce_lifecycle([
            envelope("e1", "combat.enemy_position", 1, {"position": "UNKNOWN"})
        ])
        self.assertEqual(result["session_status"], "DEGRADED")
        self.assertIn("UNSUPPORTED_EVENT_TYPE", result["diagnostics"])

    def test_live_or_non_simulated_envelopes_are_rejected(self):
        event = envelope("e1", "session.state_changed", 1, {"state": "MATCH_STARTED"})
        event["source_class"] = "DIRECT_DOCUMENTED"
        with self.assertRaisesRegex(ValueError, "LOCAL_SIMULATION"):
            reduce_lifecycle([event])

    def test_wrong_game_profile_is_rejected(self):
        event = envelope("e1", "session.state_changed", 1, {"state": "MATCH_STARTED"})
        event["game_id"] = "fortnite_zero_build"
        with self.assertRaisesRegex(ValueError, "overwatch_2"):
            reduce_lifecycle([event])

    def test_replay_to_lifecycle_pipeline_is_deterministic(self):
        fixture = {
            "fixture_version": "1.0",
            "game_profile": "overwatch_2",
            "events": [
                {
                    "event_id": "pipe-1",
                    "event_type": "session.state_changed",
                    "sequence": 1,
                    "observed_at": "2026-12-16T00:00:00Z",
                    "payload": {"state": "MATCH_STARTED"},
                },
                {
                    "event_id": "pipe-2",
                    "event_type": "match.context_updated",
                    "sequence": 2,
                    "observed_at": "2026-12-16T00:00:02Z",
                    "payload": {"map": "SYNTHETIC_MAP", "mode": "SYNTHETIC_MODE"},
                },
                {
                    "event_id": "pipe-3",
                    "event_type": "session.state_changed",
                    "sequence": 3,
                    "observed_at": "2026-12-16T00:00:04Z",
                    "payload": {"state": "MATCH_ENDED"},
                },
            ],
        }
        replayed = replay_fixture(fixture)
        result = reduce_lifecycle(replayed)
        self.assertEqual(result["session_status"], "ENDED")
        self.assertEqual(result["context"]["map"], "SYNTHETIC_MAP")
        self.assertEqual(result["processed_event_count"], 3)
        self.assertEqual(result["live_use_disposition"], "OFFLINE_ONLY")

    def test_result_contains_no_device_or_bridge_intent(self):
        result = reduce_lifecycle([
            envelope("e1", "session.state_changed", 1, {"state": "MATCH_STARTED"})
        ])
        self.assertNotIn("commands", result)
        self.assertNotIn("bridge_intents", result)
        self.assertNotIn("device_commands", result)
        self.assertEqual(result["result_kind"], "SESSION_STATE_ONLY")


if __name__ == "__main__":
    unittest.main()
