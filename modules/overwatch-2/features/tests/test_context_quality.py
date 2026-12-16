import unittest

from context_projection import project_match_context
from context_quality import classify_context_quality


def event(payload, **overrides):
    value = {
        "schema_version": "0.1",
        "source_adapter": "synthetic-quality-fixture",
        "source_class": "LOCAL_SIMULATION",
        "source_version": "fixture-v1",
        "game_id": "overwatch_2",
        "source_health": "HEALTHY",
        "live_use_disposition": "OFFLINE_ONLY",
        "evidence_reference": "fixture:context-quality",
        "payload": payload,
    }
    value.update(overrides)
    return value


def projection(**fields):
    payload = {
        "map": "ilios",
        "game_mode": "control",
        "game_type": "quickplay",
        "game_queue_type": "role_queue",
    }
    payload.update(fields)
    return project_match_context(event(payload))


class ContextQualityTests(unittest.TestCase):
    def test_all_four_populated_fields_are_complete_but_unvalidated(self):
        result = classify_context_quality(projection())
        self.assertEqual(result.quality, "COMPLETE_UNVALIDATED")
        self.assertEqual(result.validation_status, "VOCABULARY_UNVALIDATED")
        self.assertEqual(result.usable_fields, ("map", "game_mode", "game_type", "game_queue_type"))
        self.assertEqual(result.missing_fields, ())

    def test_some_populated_fields_are_partial(self):
        result = classify_context_quality(projection(map="ilios", game_mode=None, game_type=None, game_queue_type=None))
        self.assertEqual(result.quality, "PARTIAL")
        self.assertEqual(result.usable_fields, ("map",))
        self.assertEqual(set(result.missing_fields), {"game_mode", "game_type", "game_queue_type"})

    def test_no_populated_fields_are_unusable(self):
        result = classify_context_quality(projection(map=None, game_mode=None, game_type=None, game_queue_type=None))
        self.assertEqual(result.quality, "UNUSABLE")
        self.assertEqual(result.usable_fields, ())

    def test_invalid_value_does_not_count_as_usable(self):
        result = classify_context_quality(projection(map=42, game_mode=None, game_type="quickplay", game_queue_type=None))
        self.assertEqual(result.quality, "PARTIAL")
        self.assertEqual(result.invalid_fields, ("map",))
        self.assertEqual(result.usable_fields, ("game_type",))

    def test_abstained_projection_is_unusable(self):
        rejected = project_match_context(event({"map": "ilios"}, game_id="other"))
        result = classify_context_quality(rejected)
        self.assertEqual(result.quality, "UNUSABLE")
        self.assertEqual(result.reason, "PROJECTION_ABSTAINED")

    def test_missing_or_blank_source_lineage_prevents_complete_classification(self):
        projected = projection()
        provenance = dict(projected.context.provenance)
        original = provenance["map"]
        provenance["map"] = type(original)(original.status, " ", original.source_version, original.evidence_reference)
        altered_context = type(projected.context)(
            projected.context.map, projected.context.game_mode,
            projected.context.game_type, projected.context.game_queue_type, provenance
        )
        altered = type(projected)(altered_context, "APPLIED")
        result = classify_context_quality(altered)
        self.assertEqual(result.quality, "PARTIAL")
        self.assertIn("map", result.invalid_fields)

    def test_unknown_source_version_is_explicit_but_does_not_erase_values(self):
        projected = project_match_context(event({
            "map": "ilios", "game_mode": "control", "game_type": "quickplay", "game_queue_type": "role_queue"
        }, source_version=""))
        result = classify_context_quality(projected)
        self.assertEqual(result.quality, "COMPLETE_UNVALIDATED")
        self.assertEqual(result.validation_status, "VOCABULARY_UNVALIDATED")

    def test_non_projection_input_is_rejected(self):
        with self.assertRaises(TypeError):
            classify_context_quality({"map": "ilios"})


if __name__ == "__main__":
    unittest.main()
