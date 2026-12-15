import copy
import unittest

from validate_source_groups import audit_source_groups


def rec(record_id, group="G1", split="train", digest="a" * 64, version="v1", asset="A1"):
    return {
        "record_id": record_id,
        "provenance": {
            "dataset_id": "D1",
            "dataset_version": version,
            "asset_id": asset,
            "asset_sha256": digest,
            "source_group_id": group,
            "split_assignment": split,
            "verification_status": "VERIFIED",
        },
    }


class SourceGroupAuditTests(unittest.TestCase):
    def test_same_group_may_contain_multiple_annotations_in_same_split(self):
        result = audit_source_groups([rec("R1"), rec("R2")])
        self.assertTrue(result["valid"], result)
        self.assertEqual(result["source_groups_checked"], 1)

    def test_same_source_group_cannot_cross_splits(self):
        result = audit_source_groups([rec("R1", split="train"), rec("R2", split="test", digest="b" * 64)])
        self.assertFalse(result["valid"])
        self.assertEqual(len(result["group_split_conflicts"]), 1)

    def test_identical_bytes_cannot_be_assigned_to_different_groups(self):
        result = audit_source_groups([rec("R1", group="G1"), rec("R2", group="G2")])
        self.assertFalse(result["valid"])
        self.assertEqual(len(result["exact_duplicate_conflicts"]), 1)

    def test_identical_bytes_cannot_cross_splits_even_with_same_group(self):
        result = audit_source_groups([rec("R1", split="train"), rec("R2", split="test")])
        self.assertFalse(result["valid"])

    def test_cross_version_same_asset_and_group_is_reported_not_rejected(self):
        result = audit_source_groups([rec("R1", version="v1"), rec("R2", version="v2")])
        self.assertTrue(result["valid"], result)
        self.assertEqual(result["cross_version_assets_observed"], 1)

    def test_cross_version_asset_group_change_is_rejected(self):
        result = audit_source_groups([rec("R1", group="G1", version="v1"),
                                      rec("R2", group="G2", version="v2", digest="b" * 64)])
        self.assertFalse(result["valid"])
        self.assertTrue(any("changes source_group_id" in e for e in result["errors"]))

    def test_changed_bytes_across_versions_are_warned(self):
        result = audit_source_groups([rec("R1", version="v1", digest="a" * 64),
                                      rec("R2", version="v2", digest="b" * 64)])
        self.assertTrue(result["valid"], result)
        self.assertTrue(any("changed bytes" in w for w in result["warnings"]))

    def test_unverified_provenance_warns_and_is_not_upgraded(self):
        item = rec("R1")
        item["provenance"]["verification_status"] = "UNKNOWN"
        result = audit_source_groups([item])
        self.assertTrue(result["valid"], result)
        self.assertTrue(any("not independently auditable" in w for w in result["warnings"]))

    def test_verified_missing_group_fails(self):
        item = rec("R1", group=None)
        result = audit_source_groups([item])
        self.assertFalse(result["valid"])

    def test_duplicate_record_ids_fail(self):
        result = audit_source_groups([rec("R1"), rec("R1", digest="b" * 64, asset="A2")])
        self.assertFalse(result["valid"])
        self.assertTrue(any("duplicate record_id" in e for e in result["errors"]))

    def test_bad_document_shape_fails_explicitly(self):
        with self.assertRaises(ValueError):
            audit_source_groups({"records": "not-an-array"})

    def test_semantic_duplicates_are_not_claimed(self):
        result = audit_source_groups([rec("R1")])
        self.assertEqual(result["semantic_duplicate_detection"], "NOT_PERFORMED")

    def test_cli_writes_report_from_an_unrelated_working_directory(self):
        import json
        import os
        import subprocess
        import sys
        import tempfile
        from pathlib import Path

        script = Path(__file__).resolve().parents[1] / "validate_source_groups.py"
        with tempfile.TemporaryDirectory() as temp_dir:
            report_path = Path(temp_dir) / "nested" / "source-groups.json"
            result = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--offline",
                    "--synthetic-only",
                    "--report-json",
                    str(report_path),
                ],
                cwd=temp_dir,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue(report_path.is_file(), "CLI did not create its JSON report")
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertTrue(report["valid"], report)
            self.assertEqual(report["records_checked"], 2)
            self.assertEqual(report["mode"], "OFFLINE_SYNTHETIC_ONLY")
            self.assertIn('"valid": true', result.stdout.lower())


if __name__ == "__main__":
    unittest.main()
