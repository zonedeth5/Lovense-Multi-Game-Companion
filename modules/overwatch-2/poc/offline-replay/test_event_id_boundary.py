"""Adversarial event-ID type-boundary tests for offline replay components."""
import unittest

from compare_replays import compare_replays
from lifecycle import reduce_lifecycle
from replay import replay_fixture


class AdversarialEventId(str):
    """String subclass with hostile hash/order behavior for boundary tests."""

    def __hash__(self):
        return str.__hash__(self) + 1

    def __lt__(self, other):
        return True


def source_event(event_id):
    return {
        "event_id": event_id,
        "event_type": "session.state_changed",
        "sequence": 1,
        "observed_at": "2026-12-16T00:00:00Z",
        "payload": {"state": "MATCH_STARTED"},
    }


def envelope(event_id):
    return {
        "schema_version": "0.1",
        "event_id": event_id,
        "event_type": "session.state_changed",
        "source_adapter": "synthetic_fixture_replay",
        "source_class": "LOCAL_SIMULATION",
        "game_id": "overwatch_2",
        "game_mode": None,
        "observed_at": "2026-12-16T00:00:00Z",
        "event_time_estimate": None,
        "sequence": 1,
        "evidence_reference": "synthetic://fixture/evt-1",
        "source_health": "UNKNOWN",
        "live_use_disposition": "OFFLINE_ONLY",
        "payload": {"state": "MATCH_STARTED"},
    }


class EventIdBoundaryTests(unittest.TestCase):
    def test_replay_rejects_str_subclass_event_id(self):
        fixture = {
            "fixture_version": "1.0",
            "game_profile": "overwatch_2",
            "events": [source_event(AdversarialEventId("evt-1"))],
        }
        with self.assertRaisesRegex(ValueError, "event_id"):
            replay_fixture(fixture)

    def test_lifecycle_rejects_str_subclass_event_id(self):
        with self.assertRaisesRegex(ValueError, "event_id"):
            reduce_lifecycle([envelope(AdversarialEventId("evt-1"))])

    def test_comparator_rejects_str_subclass_event_id(self):
        with self.assertRaisesRegex(ValueError, "event_id"):
            compare_replays([envelope(AdversarialEventId("evt-1"))], [])


if __name__ == "__main__":
    unittest.main()
