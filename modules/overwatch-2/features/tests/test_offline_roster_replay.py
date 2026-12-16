import json
import unittest
from copy import deepcopy

from offline_roster_replay import summarize_offline_roster_fixture


def event(event_id, participants, **overrides):
    value = {
        "schema_version": "0.1",
        "event_id": event_id,
        "event_type": "roster.updated",
        "source_adapter": "synthetic-roster-fixture",
        "source_class": "LOCAL_SIMULATION",
        "game_id": "overwatch_2",
        "observed_at": "2026-12-16T12:00:00Z",
        "evidence_reference": "fixture:" + event_id,
        "source_health": "HEALTHY",
        "live_use_disposition": "OFFLINE_ONLY",
        "payload": {"participants": participants},
    }
    value.update(overrides)
    return value


class OfflineRosterReplayTests(unittest.TestCase):
    def test_fixture_replay_returns_combined_aggregate_counts(self):
        fixture = [
            event("FIXTURE-1", [
                {"battle_tag": "PRIVATE#1111", "hero": "HERO-A"},
                {"player_id": "PRIVATE-ID", "role": "ROLE-A"},
            ]),
            event("FIXTURE-2", [None, {"account_id": "PRIVATE-ACCOUNT"}]),
            event("FIXTURE-3", [], game_id="fortnite_zero_build"),
        ]
        result = summarize_offline_roster_fixture(fixture)
        self.assertEqual(result.to_dict(), {
            "events_seen": 3,
            "events_applied": 2,
            "events_abstained": 1,
            "participant_count": 3,
            "malformed_entry_count": 1,
            "identifier_fields_removed": 3,
            "unrecognized_fields_discarded": 2,
            "live_use_disposition": "LIVE_DISABLED",
        })

    def test_serialized_result_contains_no_fixture_or_identity_values(self):
        fixture = [event("PRIVATE-EVENT-ID", [{
            "battle_tag": "PRIVATE#1234",
            "player_name": "PRIVATE-NAME",
            "account_id": "PRIVATE-ACCOUNT",
            "unmapped": "PRIVATE-UNKNOWN-VALUE",
        }])]
        rendered = json.dumps(summarize_offline_roster_fixture(fixture).to_dict())
        for private_value in (
            "PRIVATE-EVENT-ID", "PRIVATE#1234", "PRIVATE-NAME",
            "PRIVATE-ACCOUNT", "PRIVATE-UNKNOWN-VALUE",
        ):
            self.assertNotIn(private_value, rendered)

    def test_fixture_input_is_not_mutated(self):
        fixture = [event("FIXTURE-IMMUTABLE", [{"battle_tag": "PRIVATE", "hero": "H"}])]
        original = deepcopy(fixture)
        summarize_offline_roster_fixture(fixture)
        self.assertEqual(fixture, original)

    def test_generator_input_is_consumed_once(self):
        consumed = []

        def fixture_stream():
            for item in [event("ONE", []), event("TWO", [])]:
                consumed.append(item["event_id"])
                yield item

        result = summarize_offline_roster_fixture(fixture_stream())
        self.assertEqual(result.events_seen, 2)
        self.assertEqual(consumed, ["ONE", "TWO"])

    def test_empty_fixture_returns_zero_totals(self):
        result = summarize_offline_roster_fixture([])
        self.assertEqual(result.events_seen, 0)
        self.assertEqual(result.events_applied, 0)
        self.assertEqual(result.events_abstained, 0)
        self.assertEqual(result.participant_count, 0)

    def test_non_iterable_event_container_is_rejected(self):
        for invalid in ("not-events", b"not-events", {"event_id": "ONE"}):
            with self.subTest(invalid=type(invalid).__name__):
                with self.assertRaises(TypeError):
                    summarize_offline_roster_fixture(invalid)

    def test_malformed_event_fails_closed_with_validation_error(self):
        with self.assertRaisesRegex(ValueError, "payload"):
            summarize_offline_roster_fixture([event("BAD", [], payload=None)])


if __name__ == "__main__":
    unittest.main()
