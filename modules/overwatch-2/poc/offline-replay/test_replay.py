import unittest

from replay import replay_fixture


class ReplayFixtureTests(unittest.TestCase):
    def fixture(self):
        return {
            "fixture_version": "1.0",
            "game_profile": "overwatch_2",
            "events": [
                {
                    "event_id": "evt-001",
                    "event_type": "session.state_changed",
                    "sequence": 1,
                    "observed_at": "2026-12-16T00:00:00Z",
                    "payload": {"state": "MATCH_STARTED"},
                },
                {
                    "event_id": "evt-002",
                    "event_type": "match.context_updated",
                    "sequence": 2,
                    "observed_at": "2026-12-16T00:00:02Z",
                    "payload": {"map": "SYNTHETIC_MAP", "mode": "SYNTHETIC_MODE"},
                },
            ],
        }

    def test_replay_emits_normalized_offline_envelopes_in_sequence(self):
        result = replay_fixture(self.fixture())
        self.assertEqual([e["event_id"] for e in result], ["evt-001", "evt-002"])
        self.assertEqual(result[0]["event_type"], "session.state_changed")
        self.assertEqual(result[0]["source_class"], "LOCAL_SIMULATION")
        self.assertEqual(result[0]["live_use_disposition"], "OFFLINE_ONLY")
        self.assertEqual(result[0]["payload"], {"state": "MATCH_STARTED"})

    def test_replay_suppresses_exact_duplicate_event_ids(self):
        fixture = self.fixture()
        fixture["events"].append(dict(fixture["events"][0]))
        self.assertEqual(len(replay_fixture(fixture)), 2)

    def test_replay_rejects_conflicting_duplicate_event_ids(self):
        fixture = self.fixture()
        duplicate = dict(fixture["events"][0], payload={"state": "MATCH_ENDED"})
        fixture["events"].append(duplicate)
        with self.assertRaisesRegex(ValueError, "conflicting duplicate event_id"):
            replay_fixture(fixture)

    def test_replay_rejects_sequence_regression(self):
        fixture = self.fixture()
        fixture["events"][1]["sequence"] = 0
        with self.assertRaisesRegex(ValueError, "sequence must increase"):
            replay_fixture(fixture)

    def test_replay_rejects_unknown_event_type(self):
        fixture = self.fixture()
        fixture["events"][0]["event_type"] = "combat.enemy_position"
        with self.assertRaisesRegex(ValueError, "unsupported event_type"):
            replay_fixture(fixture)

    def test_replay_rejects_non_string_event_type(self):
        fixture = self.fixture()
        fixture["events"][0]["event_type"] = ["session.state_changed"]
        with self.assertRaisesRegex(ValueError, "event_type must be a string"):
            replay_fixture(fixture)

    def test_replay_rejects_naive_observed_timestamp(self):
        fixture = self.fixture()
        fixture["events"][0]["observed_at"] = "2026-12-16T00:00:00"
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            replay_fixture(fixture)

    def test_replay_rejects_unknown_payload_fields(self):
        fixture = self.fixture()
        fixture["events"][0]["payload"]["battle_tag"] = "Synthetic#0001"
        with self.assertRaisesRegex(ValueError, "unsupported payload fields"):
            replay_fixture(fixture)

    def test_replay_rejects_wrong_fixture_profile(self):
        fixture = self.fixture()
        fixture["game_profile"] = "fortnite_zero_build"
        with self.assertRaisesRegex(ValueError, "game_profile must be overwatch_2"):
            replay_fixture(fixture)


if __name__ == "__main__":
    unittest.main()
