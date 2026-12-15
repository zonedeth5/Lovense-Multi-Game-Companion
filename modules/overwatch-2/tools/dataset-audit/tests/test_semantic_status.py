import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from validate_semantic_status import audit_semantic_status

FIXTURE = Path(__file__).parent / "fixtures" / "provenance_contract_smoke.json"


class SemanticStatusAuditTests(unittest.TestCase):
    def setUp(self):
        self.document = json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.records = copy.deepcopy(self.document["records"])
        self.confirmed = self.records[0]

    def test_fixture_retains_unknown_record_as_abstention(self):
        result = audit_semantic_status(self.document)
        self.assertTrue(result["valid"], result)
        self.assertEqual(result["eligible_positive_records"], 1)
        self.assertEqual(result["abstained_records"], 1)

    def test_unknown_status_never_becomes_positive(self):
        item = copy.deepcopy(self.confirmed)
        item["annotation"]["semantic_review_status"] = "UNKNOWN"
        result = audit_semantic_status([item])
        self.assertTrue(result["valid"], result)
        self.assertEqual(result["eligible_positive_records"], 0)

    def test_ambiguous_status_never_becomes_positive(self):
        item = copy.deepcopy(self.confirmed)
        item["annotation"]["semantic_review_status"] = "AMBIGUOUS"
        result = audit_semantic_status([item])
        self.assertTrue(result["valid"], result)
        self.assertEqual(result["eligible_positive_records"], 0)

    def test_unreviewed_status_never_becomes_positive(self):
        item = copy.deepcopy(self.confirmed)
        item["annotation"]["semantic_review_status"] = "UNREVIEWED"
        result = audit_semantic_status([item])
        self.assertTrue(result["valid"], result)
        self.assertEqual(result["eligible_positive_records"], 0)

    def test_rejected_status_never_becomes_positive(self):
        item = copy.deepcopy(self.confirmed)
        item["annotation"]["semantic_review_status"] = "REJECTED"
        result = audit_semantic_status([item])
        self.assertTrue(result["valid"], result)
        self.assertEqual(result["eligible_positive_records"], 0)

    def test_unknown_normalized_label_is_preserved_but_suppressed(self):
        item = copy.deepcopy(self.confirmed)
        item["annotation"]["semantic_review_status"] = "UNKNOWN"
        result = audit_semantic_status([item])
        self.assertTrue(any("suppressed from positive ground truth" in w for w in result["warnings"]))
        self.assertFalse(result["results"][0]["eligible_for_positive_event_ground_truth"])

    def test_confirmed_without_normalized_label_is_not_positive(self):
        item = copy.deepcopy(self.confirmed)
        item["annotation"].pop("normalized_label")
        result = audit_semantic_status([item])
        self.assertEqual(result["eligible_positive_records"], 0)
        self.assertTrue(any("lacks normalized_label" in w for w in result["warnings"]))

    def test_confirmed_without_review_evidence_is_not_positive(self):
        item = copy.deepcopy(self.confirmed)
        item["lineage"]["evidence_refs"] = []
        result = audit_semantic_status([item])
        self.assertEqual(result["eligible_positive_records"], 0)
        self.assertTrue(any("lacks lineage evidence" in w for w in result["warnings"]))

    def test_dangling_parent_reference_fails(self):
        item = copy.deepcopy(self.confirmed)
        item["lineage"]["parent_record_ids"] = ["MISSING"]
        result = audit_semantic_status([item])
        self.assertFalse(result["valid"])
        self.assertTrue(any("dangling parent" in e for e in result["errors"]))

    def test_self_parent_reference_fails(self):
        item = copy.deepcopy(self.confirmed)
        item["lineage"]["parent_record_ids"] = [item["record_id"]]
        result = audit_semantic_status([item])
        self.assertFalse(result["valid"])
        self.assertTrue(any("own parent" in e for e in result["errors"]))

    def test_parent_source_group_conflict_fails(self):
        parent = copy.deepcopy(self.confirmed)
        parent["record_id"] = "PARENT"
        parent["annotation"]["annotation_id"] = "ANN-PARENT"
        child = copy.deepcopy(self.confirmed)
        child["record_id"] = "CHILD"
        child["annotation"]["annotation_id"] = "ANN-CHILD"
        child["lineage"]["parent_record_ids"] = ["PARENT"]
        child["provenance"]["source_group_id"] = "GROUP-CHANGED"
        result = audit_semantic_status([parent, child])
        self.assertFalse(result["valid"])
        self.assertTrue(any("conflicts on provenance.source_group_id" in e for e in result["errors"]))

    def test_parent_cycle_fails(self):
        a = copy.deepcopy(self.confirmed)
        b = copy.deepcopy(self.confirmed)
        a["record_id"], b["record_id"] = "A", "B"
        a["annotation"]["annotation_id"], b["annotation"]["annotation_id"] = "ANN-A", "ANN-B"
        a["lineage"]["parent_record_ids"] = ["B"]
        b["lineage"]["parent_record_ids"] = ["A"]
        result = audit_semantic_status([a, b])
        self.assertFalse(result["valid"])
        self.assertTrue(any("lineage cycle" in e for e in result["errors"]))

    def test_duplicate_annotation_ids_fail(self):
        a = copy.deepcopy(self.confirmed)
        b = copy.deepcopy(self.confirmed)
        b["record_id"] = "OTHER"
        b["provenance"]["asset_id"] = "OTHER-ASSET"
        b["provenance"]["asset_sha256"] = "c" * 64
        result = audit_semantic_status([a, b])
        self.assertFalse(result["valid"])
        self.assertTrue(any("duplicate annotation_id" in e for e in result["errors"]))

    def test_duplicate_evidence_references_fail(self):
        item = copy.deepcopy(self.confirmed)
        item["lineage"]["evidence_refs"] = ["same", "same"]
        result = audit_semantic_status([item])
        self.assertFalse(result["valid"])
        self.assertTrue(any("duplicate evidence_refs" in e for e in result["errors"]))

    def test_source_group_leakage_fails_composed_audit(self):
        a = copy.deepcopy(self.confirmed)
        b = copy.deepcopy(self.confirmed)
        b["record_id"] = "OTHER"
        b["annotation"]["annotation_id"] = "ANN-OTHER"
        b["provenance"]["asset_id"] = "OTHER-ASSET"
        b["provenance"]["asset_sha256"] = "d" * 64
        b["provenance"]["split_assignment"] = "test"
        result = audit_semantic_status([a, b])
        self.assertFalse(result["valid"])
        self.assertEqual(result["eligible_positive_records"], 0)

    def test_cli_writes_machine_readable_report(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "semantic-report.json"
            script = Path(__file__).resolve().parents[1] / "validate_semantic_status.py"
            completed = subprocess.run(
                [sys.executable, str(script), "--offline", "--synthetic-only", "--report-json", str(report)],
                capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            payload = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(payload["mode"], "OFFLINE_SYNTHETIC_ONLY")
            self.assertEqual(payload["eligible_positive_records"], 1)


if __name__ == "__main__":
    unittest.main()
