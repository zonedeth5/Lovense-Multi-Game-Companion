import unittest
from stage4_oracle import (
    ContractError,
    algorithm_projection,
    dependency_components,
    validate_split_closure,
    fit_train_mean,
    map_manifest_field,
    convert_unit,
    preserve_label_state,
    canonical_digest,
    result_binding,
    reproducibility_status,
)


class CanonicalFeatureIOStage4Tests(unittest.TestCase):
    def test_projection_contains_only_allowlisted_input_fields(self):
        record = {
            "input_values": {"f:position": [2, 4], "f:velocity": 3.5, "f:target": "hidden"},
            "target": {"label": "kill"},
            "source_evidence": {"private_ref": "source-9"},
            "context": {"split": "TRAIN", "group_id": "match-1"},
        }
        self.assertEqual(
            algorithm_projection(record, ["f:position", "f:velocity"]),
            {"f:position": [2, 4], "f:velocity": 3.5},
        )

    def test_target_only_change_cannot_change_inference_projection(self):
        base = {"input_values": {"f:x": 7, "f:y": 11}, "target": {"label": "A"}}
        changed = {"input_values": {"f:x": 7, "f:y": 11}, "target": {"label": "B", "confidence": 0.1}}
        expected = {"f:x": 7, "f:y": 11}
        self.assertEqual(algorithm_projection(base, ["f:x", "f:y"]), expected)
        self.assertEqual(algorithm_projection(changed, ["f:x", "f:y"]), expected)

    def test_dependency_components_include_transitive_links(self):
        records = [
            {"id": "A", "dependency_keys": [("session", "S1")], "split": "TRAIN"},
            {"id": "B", "dependency_keys": [("session", "S1"), ("recording_family", "F1")], "split": "TRAIN"},
            {"id": "C", "dependency_keys": [("recording_family", "F1")], "split": "TRAIN"},
        ]
        self.assertEqual(dependency_components(records), [["A", "B", "C"]])

    def test_transitive_component_cannot_cross_splits(self):
        records = [
            {"id": "A", "dependency_keys": [("session", "S1")], "split": "TRAIN"},
            {"id": "B", "dependency_keys": [("session", "S1"), ("recording_family", "F1")], "split": "TRAIN"},
            {"id": "C", "dependency_keys": [("recording_family", "F1")], "split": "TEST"},
        ]
        with self.assertRaises(ContractError) as caught:
            validate_split_closure(records)
        self.assertEqual(caught.exception.args[0], "SPLIT_COMPONENT_CROSSING")

    def test_unknown_dependency_identity_prevents_leakage_safe_certification(self):
        records = [{"id": "A", "dependency_keys": None, "split": "TRAIN"}]
        with self.assertRaises(ContractError) as caught:
            validate_split_closure(records)
        self.assertEqual(caught.exception.args[0], "DEPENDENCY_IDENTITY_UNKNOWN")

    def test_learned_mean_uses_training_records_only(self):
        records = [
            {"split": "TRAIN", "x": 1},
            {"split": "TRAIN", "x": 3},
            {"split": "VALIDATION", "x": 1000},
            {"split": "TEST", "x": -1000},
        ]
        self.assertEqual(fit_train_mean(records, "x"), 2)

    def test_manifest_field_mapping_uses_stable_field_id(self):
        bindings = {"field-id-17": {"canonical_field_id": "feature.position", "source_type": "array<float32>"}}
        self.assertEqual(map_manifest_field("field-id-17", bindings), "feature.position")

    def test_missing_manifest_field_binding_fails_closed(self):
        with self.assertRaises(ContractError) as caught:
            map_manifest_field("field-id-missing", {})
        self.assertEqual(caught.exception.args[0], "FIELD_MAPPING_MISSING")

    def test_unit_conversion_requires_explicit_version_and_preserves_exact_value(self):
        self.assertEqual(convert_unit(2, "s", "ms", "unit-convert-v1"), 2000)

    def test_unsupported_unit_conversion_fails_closed(self):
        with self.assertRaises(ContractError) as caught:
            convert_unit(2, "s", "frames", "unit-convert-v1")
        self.assertEqual(caught.exception.args[0], "UNIT_CONVERSION_UNSUPPORTED")

    def test_unknown_label_states_remain_distinct(self):
        states = ["KNOWN", "UNKNOWN", "AMBIGUOUS", "MISSING", "REJECTED", "NOT_APPLICABLE"]
        self.assertEqual([preserve_label_state(s) for s in states], states)

    def test_canonical_digest_ignores_mapping_insertion_order(self):
        first = {"schema_version": "0.1.0", "input": {"x": 1, "y": 2}}
        second = {"input": {"y": 2, "x": 1}, "schema_version": "0.1.0"}
        first_digest = canonical_digest(first, "json-c14n-v1")
        second_digest = canonical_digest(second, "json-c14n-v1")
        self.assertIsInstance(first_digest, str)
        self.assertRegex(first_digest, r"^[0-9a-f]{64}$")
        self.assertEqual(first_digest, second_digest)

    def test_result_binding_changes_when_algorithm_configuration_changes(self):
        first = result_binding("input-digest", "algo", "1", "adapter-1", "config-A", "runtime-1", 7, True)
        second = result_binding("input-digest", "algo", "1", "adapter-1", "config-B", "runtime-1", 7, True)
        self.assertNotEqual(first, second)
        self.assertEqual(first["input_digest"], "input-digest")

    def test_nondeterministic_algorithm_is_not_declared_bitwise_reproducible(self):
        self.assertEqual(reproducibility_status(False, None), "DECLARED_NONDETERMINISTIC")


if __name__ == "__main__":
    unittest.main(verbosity=2)
