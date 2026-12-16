import unittest

from match_context import project_match_context


def envelope(payload, **overrides):
    value = {
        "schema_version": "0.1", "game_id": "overwatch_2",
        "source_class": "LOCAL_SIMULATION", "source_health": "HEALTHY",
        "live_use_disposition": "OFFLINE_ONLY", "source_adapter": "synthetic-fixture",
        "source_version": "fixture-v1",
        "field_provenance": {
            key: {"source_field": key, "evidence_reference": "fixture:" + key}
            for key in payload
        },
        "payload": payload,
    }
    value.update(overrides)
    return value


class MatchContextTests(unittest.TestCase):
    def test_projects_known_fields_and_retains_provenance(self):
        result = project_match_context(envelope({
            "map": "KING'S ROW", "game_mode": "CONTROL",
            "game_type": "QUICKPLAY", "game_queue_type": "ROLE_QUEUE"
        }))
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.fields["map"].value, "KING'S ROW")
        self.assertEqual(result.fields["map"].status, "KNOWN")
        self.assertEqual(result.fields["map"].provenance["source_field"], "map")
        self.assertEqual(result.source_version, "fixture-v1")

    def test_missing_and_null_fields_remain_unknown_without_defaults(self):
        result = project_match_context(envelope({"map": None, "game_mode": "CONTROL"}))
        self.assertEqual(result.fields["map"].status, "UNKNOWN")
        self.assertIsNone(result.fields["map"].value)
        self.assertEqual(result.fields["game_queue_type"].status, "UNKNOWN")
        self.assertIsNone(result.fields["game_queue_type"].value)

    def test_wrong_game_fails_closed(self):
        result = project_match_context(envelope({"map": "KING'S ROW"}, game_id="fortnite_zero_build"))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.fields["map"].status, "UNKNOWN")

    def test_review_required_live_disposition_fails_closed(self):
        result = project_match_context(envelope({"map": "KING'S ROW"}, live_use_disposition="REVIEW_REQUIRED"))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.fields["map"].status, "UNKNOWN")

    def test_unrecognized_source_value_is_preserved_verbatim(self):
        result = project_match_context(envelope({"game_mode": "FUTURE_MODE_X"}))
        self.assertEqual(result.fields["game_mode"].status, "KNOWN")
        self.assertEqual(result.fields["game_mode"].value, "FUTURE_MODE_X")

    def test_invalid_field_type_abstains_for_that_field(self):
        result = project_match_context(envelope({"map": ["not", "a", "scalar"]}))
        self.assertEqual(result.fields["map"].status, "UNKNOWN")
        self.assertEqual(result.fields["map"].reason, "INVALID_FIELD_TYPE")

    def test_schema_mismatch_fails_closed(self):
        result = project_match_context(envelope({"map": "KING'S ROW"}, schema_version="9.9"))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.fields["map"].status, "UNKNOWN")

    def test_missing_provenance_prevents_known_field(self):
        fixture = envelope({"map": "KING'S ROW"})
        fixture["field_provenance"] = {}
        result = project_match_context(fixture)
        self.assertEqual(result.fields["map"].status, "UNKNOWN")
        self.assertEqual(result.fields["map"].reason, "MISSING_FIELD_PROVENANCE")


if __name__ == "__main__":
    unittest.main()
