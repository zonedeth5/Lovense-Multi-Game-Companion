import copy
import subprocess
import sys
import tempfile
import json
import tempfile
import unittest
from pathlib import Path

from validate_provenance_contract import validate_document, validate_record


FIXTURE = Path(__file__).parent / "fixtures" / "provenance_contract_smoke.json"


class ProvenanceContractPrototypeTests(unittest.TestCase):
    def setUp(self):
        self.document = json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.valid = copy.deepcopy(self.document["records"][0])

    def test_cli_writes_machine_readable_report(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / 'report.json'
            script = Path(__file__).resolve().parents[1] / 'validate_provenance_contract.py'
            completed = subprocess.run([sys.executable, str(script), '--offline', '--synthetic-only', '--report-json', str(report)], capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            payload = json.loads(report.read_text(encoding='utf-8'))
            self.assertEqual(payload['records_checked'], 2)
            self.assertEqual(payload['eligible_records'], 1)
            self.assertEqual(payload['mode'], 'OFFLINE_SYNTHETIC_ONLY')

    def test_unhashable_status_values_fail_closed(self):
        record = copy.deepcopy(self.valid)
        record['provenance']['verification_status'] = {'unexpected': 'object'}
        result = validate_record(record)
        self.assertFalse(result['valid'])
        record = copy.deepcopy(self.valid)
        record['annotation']['semantic_review_status'] = ['unexpected']
        self.assertFalse(validate_record(record)['valid'])

    def test_smoke_fixture_has_two_valid_records_and_one_eligible(self):
        result = validate_document(self.document)
        self.assertTrue(result["valid"], result)
        self.assertEqual(result["records_checked"], 2)
        self.assertEqual(result["eligible_records"], 1)

    def test_verified_reviewed_temporal_record_is_eligible(self):
        result = validate_record(self.valid)
        self.assertTrue(result["valid"], result)
        self.assertTrue(result["eligible_for_temporal_grouping"])

    def test_unknown_provenance_never_becomes_eligible(self):
        record = copy.deepcopy(self.valid)
        record["provenance"]["verification_status"] = "UNKNOWN"
        result = validate_record(record)
        self.assertTrue(result["valid"], result)
        self.assertFalse(result["eligible_for_temporal_grouping"])

    def test_unreviewed_label_never_becomes_eligible(self):
        record = copy.deepcopy(self.valid)
        record["annotation"]["semantic_review_status"] = "UNREVIEWED"
        result = validate_record(record)
        self.assertTrue(result["valid"], result)
        self.assertFalse(result["eligible_for_temporal_grouping"])

    def test_missing_temporal_reference_is_valid_but_not_eligible(self):
        record = copy.deepcopy(self.valid)
        record["annotation"]["temporal_reference"] = None
        result = validate_record(record)
        self.assertTrue(result["valid"], result)
        self.assertFalse(result["eligible_for_temporal_grouping"])

    def test_verified_requires_source_group_and_split_evidence(self):
        record = copy.deepcopy(self.valid)
        record["provenance"]["source_group_id"] = None
        result = validate_record(record)
        self.assertFalse(result["valid"])
        self.assertTrue(any("source_group_id" in e for e in result["errors"]))

    def test_invalid_hash_is_rejected(self):
        record = copy.deepcopy(self.valid)
        record["provenance"]["asset_sha256"] = "not-a-hash"
        self.assertFalse(validate_record(record)["valid"])

    def test_out_of_bounds_box_is_rejected(self):
        record = copy.deepcopy(self.valid)
        record["annotation"]["spatial_bounds"]["x"] = 0.9
        self.assertFalse(validate_record(record)["valid"])

    def test_timestamp_without_source_clock_is_rejected(self):
        record = copy.deepcopy(self.valid)
        record["annotation"]["temporal_reference"].pop("source_clock")
        self.assertFalse(validate_record(record)["valid"])

    def test_negative_frame_index_is_rejected(self):
        record = copy.deepcopy(self.valid)
        record["annotation"]["temporal_reference"]["frame_index"] = -1
        self.assertFalse(validate_record(record)["valid"])

    def test_duplicate_parent_ids_are_rejected(self):
        record = copy.deepcopy(self.valid)
        record["lineage"]["parent_record_ids"] = ["PARENT-1", "PARENT-1"]
        self.assertFalse(validate_record(record)["valid"])

    def test_duplicate_record_ids_fail_document(self):
        record = copy.deepcopy(self.valid)
        result = validate_document({"records": [record, copy.deepcopy(record)]})
        self.assertFalse(result["valid"])
        self.assertEqual(result["duplicate_record_ids"], ["SYN-REC-001"])
        self.assertEqual(result["eligible_records"], 0)

    def test_unknown_semantic_state_is_rejected_not_coerced(self):
        record = copy.deepcopy(self.valid)
        record["annotation"]["semantic_review_status"] = "PROBABLY_TRUE"
        result = validate_record(record)
        self.assertFalse(result["valid"])
        self.assertFalse(result["eligible_for_temporal_grouping"])


if __name__ == "__main__":
    unittest.main()
