import unittest

from context_projection import project_match_context
from context_snapshot_reducer import reduce_context_snapshot


def event(payload, evidence="fixture:context-reducer", source_version="fixture-v1", **overrides):
    value = {
        "schema_version": "0.1",
        "source_adapter": "synthetic-context-fixture",
        "source_class": "LOCAL_SIMULATION",
        "source_version": source_version,
        "game_id": "overwatch_2",
        "source_health": "HEALTHY",
        "live_use_disposition": "OFFLINE_ONLY",
        "evidence_reference": evidence,
        "payload": payload,
    }
    value.update(overrides)
    return value


def snapshot(evidence="fixture:context-reducer", source_version="fixture-v1", **fields):
    payload = {
        "map": "ilios",
        "game_mode": "control",
        "game_type": "quickplay",
        "game_queue_type": "role_queue",
    }
    payload.update(fields)
    return project_match_context(event(payload, evidence=evidence, source_version=source_version))


class ContextSnapshotReducerTests(unittest.TestCase):
    def test_first_snapshot_initializes_known_and_unknown_fields(self):
        result = reduce_context_snapshot(None, snapshot(map="ilios", game_mode=None))
        self.assertEqual(result.disposition, "APPLIED")
        self.assertIsNotNone(result.state)
        self.assertEqual(result.field_changes["map"].status, "INITIALIZED")
        self.assertEqual(result.field_changes["game_mode"].status, "UNKNOWN")
        self.assertEqual(result.state.context.map, "ilios")
        self.assertEqual(result.state.context.game_mode, "UNKNOWN")

    def test_equal_values_are_unchanged(self):
        first = reduce_context_snapshot(None, snapshot())
        second = reduce_context_snapshot(first.state, snapshot())
        self.assertEqual(second.field_changes["map"].status, "UNCHANGED")
        self.assertEqual(second.field_changes["game_mode"].status, "UNCHANGED")

    def test_changed_value_is_reported_and_snapshot_advances(self):
        first = reduce_context_snapshot(None, snapshot(map="ilios"))
        second = reduce_context_snapshot(first.state, snapshot(map="oasis"))
        self.assertEqual(second.field_changes["map"].status, "CHANGED")
        self.assertEqual(second.state.context.map, "oasis")

    def test_known_value_becoming_unknown_is_explicit(self):
        first = reduce_context_snapshot(None, snapshot(map="ilios"))
        second = reduce_context_snapshot(first.state, snapshot(map=None))
        self.assertEqual(second.field_changes["map"].status, "BECAME_UNKNOWN")
        self.assertEqual(second.state.context.map, "UNKNOWN")

    def test_unknown_becoming_known_is_explicit(self):
        first = reduce_context_snapshot(None, snapshot(map=None))
        second = reduce_context_snapshot(first.state, snapshot(map="ilios"))
        self.assertEqual(second.field_changes["map"].status, "BECAME_KNOWN")
        self.assertEqual(second.state.context.map, "ilios")

    def test_unknown_remaining_unknown_is_not_misreported_as_change(self):
        first = reduce_context_snapshot(None, snapshot(map=None, evidence="fixture:first"))
        second = reduce_context_snapshot(first.state, snapshot(map=None, evidence="fixture:second"))
        self.assertEqual(second.field_changes["map"].status, "UNKNOWN")
        self.assertTrue(second.field_changes["map"].provenance_changed)

    def test_abstained_projection_preserves_prior_state(self):
        first = reduce_context_snapshot(None, snapshot(map="ilios"))
        rejected = project_match_context(event({"map": "oasis"}, game_id="not_overwatch"))
        second = reduce_context_snapshot(first.state, rejected)
        self.assertEqual(second.disposition, "ABSTAINED")
        self.assertEqual(second.reason, "INPUT_PROJECTION_ABSTAINED")
        self.assertIs(second.state, first.state)

    def test_reducer_does_not_mutate_prior_state(self):
        first = reduce_context_snapshot(None, snapshot(map="ilios"))
        old_state = first.state
        second = reduce_context_snapshot(old_state, snapshot(map="oasis"))
        self.assertEqual(old_state.context.map, "ilios")
        self.assertEqual(second.state.context.map, "oasis")

    def test_equal_value_with_new_provenance_is_unchanged_but_provenance_changed(self):
        first = reduce_context_snapshot(None, snapshot(map="ilios", evidence="fixture:first"))
        second = reduce_context_snapshot(first.state, snapshot(map="ilios", evidence="fixture:second"))
        self.assertEqual(second.field_changes["map"].status, "UNCHANGED")
        self.assertTrue(second.field_changes["map"].provenance_changed)
        self.assertEqual(second.state.context.provenance["map"].evidence_reference, "fixture:second")

    def test_non_projection_input_is_rejected(self):
        with self.assertRaises(TypeError):
            reduce_context_snapshot(None, {"map": "ilios"})


if __name__ == "__main__":
    unittest.main()
