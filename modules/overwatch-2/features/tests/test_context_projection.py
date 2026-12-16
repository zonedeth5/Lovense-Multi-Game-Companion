import unittest

from context_projection import project_match_context


def event(payload, **overrides):
    value = {
        "schema_version": "0.1",
        "source_adapter": "synthetic-gep-fixture",
        "source_class": "LOCAL_SIMULATION",
        "source_version": "fixture-schema-3",
        "game_id": "overwatch_2",
        "source_health": "HEALTHY",
        "live_use_disposition": "OFFLINE_ONLY",
        "evidence_reference": "fixture:context-001",
        "payload": payload,
    }
    value.update(overrides)
    return value


class ContextProjectionTests(unittest.TestCase):
    def test_projects_known_fields_and_preserves_field_provenance(self):
        result = project_match_context(event({
            "map": "ilios", "game_mode": "control", "game_type": "quickplay",
            "game_queue_type": "role_queue",
        }))
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.context.map, "ilios")
        self.assertEqual(result.context.game_mode, "control")
        self.assertEqual(result.context.game_type, "quickplay")
        self.assertEqual(result.context.game_queue_type, "role_queue")
        self.assertEqual(result.context.provenance["map"].source_version, "fixture-schema-3")
        self.assertEqual(result.context.provenance["map"].evidence_reference, "fixture:context-001")

    def test_missing_and_blank_values_remain_explicit_unknown(self):
        result = project_match_context(event({"map": "  ", "game_mode": None}))
        self.assertEqual(result.context.map, "UNKNOWN")
        self.assertEqual(result.context.game_mode, "UNKNOWN")
        self.assertEqual(result.context.game_type, "UNKNOWN")
        self.assertEqual(result.context.game_queue_type, "UNKNOWN")
        self.assertEqual(result.context.provenance["map"].status, "UNKNOWN")

    def test_unrecognized_values_are_preserved_without_claiming_validation(self):
        result = project_match_context(event({"map": "future_map_17", "game_mode": "new_mode"}))
        self.assertEqual(result.context.map, "future_map_17")
        self.assertEqual(result.context.game_mode, "new_mode")
        self.assertEqual(result.context.provenance["map"].status, "PRESENT_UNVALIDATED")

    def test_wrong_game_abstains_without_emitting_context(self):
        result = project_match_context(event({"map": "ilios"}, game_id="fortnite_zero_build"))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertIsNone(result.context)
        self.assertEqual(result.reason, "WRONG_GAME_ID")

    def test_schema_source_health_and_live_policy_gates_fail_closed(self):
        cases = [
            ("schema_version", "9.9", "UNSUPPORTED_SCHEMA_VERSION"),
            ("source_class", "LIVE_PROVIDER", "SOURCE_CLASS_NOT_ALLOWED_OFFLINE"),
            ("source_health", "UNAVAILABLE", "SOURCE_NOT_READY"),
            ("live_use_disposition", "REVIEW_REQUIRED", "LIVE_USE_NOT_ENABLED"),
        ]
        for field, value, reason in cases:
            with self.subTest(field=field):
                result = project_match_context(event({"map": "ilios"}, **{field: value}))
                self.assertEqual(result.disposition, "ABSTAINED")
                self.assertIsNone(result.context)
                self.assertEqual(result.reason, reason)

    def test_non_string_field_is_unknown_not_coerced(self):
        result = project_match_context(event({"map": ["ilios"]}))
        self.assertEqual(result.context.map, "UNKNOWN")
        self.assertEqual(result.context.provenance["map"].status, "INVALID_VALUE")

    def test_non_object_payload_is_rejected(self):
        with self.assertRaises(ValueError):
            project_match_context(event(["ilios"]))

    def test_missing_source_version_is_preserved_as_unknown_provenance(self):
        result = project_match_context(event({"map": "ilios"}, source_version=None))
        self.assertEqual(result.context.provenance["map"].source_version, "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
