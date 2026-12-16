import unittest

from roster_minimization import project_roster_summary


def event(player_count=5, **overrides):
    value = {
        "schema_version": "0.1",
        "event_type": "roster.snapshot",
        "source_adapter": "synthetic-roster-fixture",
        "source_class": "LOCAL_SIMULATION",
        "source_version": "fixture-schema-1",
        "game_id": "overwatch_2",
        "source_health": "HEALTHY",
        "live_use_disposition": "OFFLINE_ONLY",
        "evidence_reference": "fixture:roster-001",
        "payload": {"player_count": player_count},
    }
    value.update(overrides)
    return value


class NeverIterate:
    def __iter__(self):
        raise AssertionError("per-player roster collection must not be inspected")


class RosterMinimizationTests(unittest.TestCase):
    def test_projects_only_aggregate_count_and_minimal_provenance(self):
        result = project_roster_summary(event())
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.player_count, 5)
        self.assertEqual(result.count_status, "PRESENT")
        self.assertEqual(result.policy_status, "LIVE_DISABLED")
        self.assertEqual(result.source_adapter, "synthetic-roster-fixture")
        self.assertEqual(result.source_version, "fixture-schema-1")
        self.assertEqual(result.evidence_reference, "fixture:roster-001")

    def test_zero_is_a_valid_aggregate_count(self):
        result = project_roster_summary(event(0))
        self.assertEqual(result.player_count, 0)
        self.assertEqual(result.count_status, "PRESENT")

    def test_missing_count_remains_unknown(self):
        fixture = event()
        fixture["payload"].pop("player_count")
        result = project_roster_summary(fixture)
        self.assertEqual(result.disposition, "APPLIED")
        self.assertIsNone(result.player_count)
        self.assertEqual(result.count_status, "UNKNOWN")

    def test_boolean_is_not_accepted_as_integer(self):
        result = project_roster_summary(event(True))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "INVALID_AGGREGATE_COUNT")

    def test_negative_count_abstains(self):
        result = project_roster_summary(event(-1))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "INVALID_AGGREGATE_COUNT")

    def test_non_integer_count_abstains_without_coercion(self):
        for value in ("5", 5.0, {"value": 5}, [5]):
            with self.subTest(value=value):
                result = project_roster_summary(event(value))
                self.assertEqual(result.disposition, "ABSTAINED")
                self.assertEqual(result.reason, "INVALID_AGGREGATE_COUNT")

    def test_wrong_event_schema_game_and_source_fail_closed(self):
        cases = [
            ({"event_type": "roster.updated"}, "UNSUPPORTED_EVENT_TYPE"),
            ({"schema_version": "9.9"}, "UNSUPPORTED_SCHEMA_VERSION"),
            ({"game_id": "fortnite_zero_build"}, "WRONG_GAME_ID"),
            ({"source_class": "LIVE_PROVIDER"}, "SOURCE_CLASS_NOT_ALLOWED_OFFLINE"),
            ({"source_health": "UNAVAILABLE"}, "SOURCE_NOT_READY"),
            ({"live_use_disposition": "REVIEW_REQUIRED"}, "LIVE_USE_NOT_ENABLED"),
        ]
        for overrides, reason in cases:
            with self.subTest(overrides=overrides):
                result = project_roster_summary(event(**overrides))
                self.assertEqual(result.disposition, "ABSTAINED")
                self.assertEqual(result.reason, reason)

    def test_missing_provenance_abstains(self):
        result = project_roster_summary(event(evidence_reference=""))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "MISSING_SOURCE_PROVENANCE")

    def test_non_object_payload_is_rejected(self):
        with self.assertRaises(ValueError):
            project_roster_summary(event(payload=[]))

    def test_roster_members_are_never_iterated_or_emitted(self):
        fixture = event()
        fixture["payload"]["roster"] = NeverIterate()
        fixture["payload"]["players"] = [{"name": "PRIVATE", "battle_tag": "PRIVATE#1234"}]
        result = project_roster_summary(fixture)
        self.assertEqual(result.player_count, 5)
        self.assertFalse(hasattr(result, "roster"))
        self.assertFalse(hasattr(result, "players"))
        self.assertFalse(hasattr(result, "player_name"))
        self.assertFalse(hasattr(result, "battle_tag"))

    def test_source_version_missing_is_unknown(self):
        result = project_roster_summary(event(source_version=None))
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.source_version, "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
