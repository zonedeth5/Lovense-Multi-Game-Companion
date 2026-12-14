import copy
import unittest

from provenance_validator import compare_monotonic, validate_correction, validate_observation


def valid_record():
    return {
        "observation_id": "obs-synthetic-001",
        "provenance": {
            "schema_id": "ftnzb.raw-observation-provenance",
            "schema_version": "1.0.0",
            "provider": {"provider_id": "synthetic-provider", "game_id": "synthetic-game",
                         "feature_id": "synthetic-feature", "provider_version": "1.2.3",
                         "provider_schema_version": "2.0"},
            "adapter": {"adapter_id": "synthetic-adapter", "adapter_version": "0.1.0",
                        "adapter_schema_version": "1.0.0"},
            "connection": {"generation": 7},
            "source_time": {"status": "KNOWN", "value": "2026-12-14T12:00:00Z", "uncertainty_ms": 250},
            "received_time": {"clock_id": "synthetic-clock-A", "monotonic_ns": 918273645001,
                              "wall_time_utc": "2026-12-14T12:00:01Z"},
            "evidence": {"status": "VERIFIED", "reference": "fixture:P01"},
            "lineage": {"supersedes_observation_id": None, "correction_reason_code": None},
        },
        "lifecycle_ref": {"contract_id": "FTNZB-PROVIDER-LIFECYCLE", "contract_version": "1.0.0",
                          "connection_generation": 7},
        "event": None,
        "handling": {"retention_class": "SESSION_ONLY", "retention_policy_ref": "synthetic-policy-v1",
                     "policy_disposition": "ALLOWED"},
    }


class ProvenanceValidatorTests(unittest.TestCase):
    def test_P01_complete_record_accepted(self):
        result = validate_observation(valid_record())
        self.assertTrue(result["structurally_valid"])

    def test_P02_provider_unknown_is_not_adapter_version(self):
        record = valid_record()
        record["provenance"]["provider"]["provider_version"] = "UNKNOWN"
        self.assertTrue(validate_observation(record)["structurally_valid"])
        self.assertNotEqual(record["provenance"]["provider"]["provider_version"],
                            record["provenance"]["adapter"]["adapter_version"])

    def test_P03_unknown_source_time_stays_unknown(self):
        record = valid_record()
        record["provenance"]["source_time"] = {"status": "UNKNOWN", "value": None, "uncertainty_ms": None}
        self.assertTrue(validate_observation(record)["structurally_valid"])
        self.assertIsNone(record["provenance"]["source_time"]["value"])

    def test_P04_uncertainty_is_preserved(self):
        record = valid_record()
        self.assertTrue(validate_observation(record)["structurally_valid"])
        self.assertEqual(record["provenance"]["source_time"]["uncertainty_ms"], 250)

    def test_P05_generation_mismatch_rejected(self):
        record = valid_record()
        record["lifecycle_ref"]["connection_generation"] = 6
        self.assertIn("lifecycle_generation_mismatch", validate_observation(record)["errors"])

    def test_P06_clock_domains_are_incomparable(self):
        a = {"clock_id": "clock-A", "monotonic_ns": 10}
        b = {"clock_id": "clock-B", "monotonic_ns": 10}
        self.assertIsNone(compare_monotonic(a, b))
        self.assertEqual(compare_monotonic(a, {"clock_id": "clock-A", "monotonic_ns": 11}), -1)

    def test_P07_unknown_evidence_does_not_authorize_interpretation(self):
        record = valid_record()
        record["provenance"]["evidence"] = {"status": "UNKNOWN", "reference": None}
        result = validate_observation(record)
        self.assertTrue(result["structurally_valid"])
        self.assertFalse(result["interpretable"])

    def test_P08_unknown_policy_fails_closed(self):
        record = valid_record()
        record["handling"]["policy_disposition"] = "FUTURE_POLICY"
        result = validate_observation(record)
        self.assertEqual(result["effective_policy_disposition"], "UNKNOWN")
        self.assertFalse(result["interpretable"])

    def test_P09_unsupported_major_preserved_opaque(self):
        record = valid_record()
        record["provenance"]["schema_version"] = "2.0.0"
        result = validate_observation(record)
        self.assertEqual(result["status"], "OPAQUE_UNSUPPORTED")
        self.assertTrue(result["preserve_opaque_metadata"])
        self.assertFalse(result["interpretable"])
        private = valid_record()
        private["provenance"]["schema_version"] = "2.0.0"
        private["provenance"]["provider"]["access_token"] = "synthetic-secret"
        blocked = validate_observation(private)
        self.assertEqual(blocked["status"], "REJECTED")
        self.assertIn("sensitive_field_prohibited", blocked["errors"])

    def test_P10_sensitive_fields_rejected(self):
        record = valid_record()
        record["provenance"]["provider"]["player_id"] = "synthetic-player"
        self.assertIn("sensitive_field_prohibited", validate_observation(record)["errors"])

    def test_P11_correction_is_new_linked_record_and_inputs_unchanged(self):
        previous = valid_record()
        corrected = copy.deepcopy(previous)
        corrected["observation_id"] = "obs-synthetic-002"
        corrected["provenance"]["lineage"] = {
            "supersedes_observation_id": previous["observation_id"],
            "correction_reason_code": "SOURCE_TIMESTAMP_CORRECTION"}
        snapshot = copy.deepcopy(previous)
        ok, errors = validate_correction(previous, corrected)
        self.assertTrue(ok, errors)
        self.assertEqual(previous, snapshot)

    def test_P12_unknown_policy_is_not_retention_permission(self):
        record = valid_record()
        record["handling"]["retention_class"] = "SESSION_ONLY"
        record["handling"]["policy_disposition"] = "UNKNOWN"
        self.assertFalse(validate_observation(record)["interpretable"])

    def test_P13_event_may_be_null(self):
        record = valid_record()
        record["event"] = None
        self.assertTrue(validate_observation(record)["structurally_valid"])

    def test_P14_duplicate_id_rejected(self):
        record = valid_record()
        result = validate_observation(record, seen_ids={record["observation_id"]})
        self.assertIn("duplicate_observation_id", result["errors"])

    def test_P15_invalid_monotonic_or_generation_rejected(self):
        record = valid_record()
        record["provenance"]["received_time"]["monotonic_ns"] = -1
        record["provenance"]["connection"]["generation"] = True
        errors = validate_observation(record)["errors"]
        self.assertIn("received_monotonic_ns_invalid", errors)
        self.assertIn("connection_generation_invalid", errors)


if __name__ == "__main__":
    unittest.main(verbosity=2)
