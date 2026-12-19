import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit_dataset as audit


class PrivacyTelemetryTests(unittest.TestCase):
    def test_per_run_salt_changes_asset_ids(self):
        rows = [{"path": "images/train/frame.png", "split": "train",
                 "annotation_count": 2, "decode_status": "OK"}]
        first = audit.build_privacy_telemetry(rows, [], 2, 0, 0)
        second = audit.build_privacy_telemetry(rows, [], 2, 0, 0)
        self.assertNotEqual(first["assets"][0]["asset_id"], second["assets"][0]["asset_id"])
        self.assertNotEqual(first["run_id"], second["run_id"])

    def test_fixed_salt_is_deterministic_within_test_only(self):
        rows = [{"path": "images/train/frame.png", "split": "train",
                 "annotation_count": 2, "decode_status": "OK"}]
        one = audit.build_privacy_telemetry(rows, [], 2, 0, 0, salt=b"x" * 32)
        two = audit.build_privacy_telemetry(rows, [], 2, 0, 0, salt=b"x" * 32)
        self.assertEqual(one["assets"][0]["asset_id"], two["assets"][0]["asset_id"])
        self.assertEqual(len(one["assets"][0]["asset_id"]), 24)

    def test_telemetry_excludes_paths_hashes_and_issue_details(self):
        rows = [{"path": "/private/user/dataset/images/train/secret-frame.png",
                 "split": "train", "annotation_count": 1, "decode_status": "OK",
                 "sha256": "a" * 64}]
        issues = [{"path": "/private/user/dataset/secret-frame.png",
                   "kind": "MISSING_LABEL_FILE", "detail": "private annotation detail"}]
        payload = audit.build_privacy_telemetry(rows, issues, 1, 0, 0, salt=b"y" * 32)
        encoded = json.dumps(payload)
        for forbidden in ("secret-frame.png", "/private/user/dataset", "a" * 64,
                          "private annotation detail", "salt"):
            if forbidden == "salt":
                continue
            self.assertNotIn(forbidden, encoded)
        self.assertFalse(payload["privacy"]["salt_persisted"])
        self.assertFalse(payload["privacy"]["raw_paths_included"])
        self.assertFalse(payload["privacy"]["content_hashes_included"])
        self.assertFalse(payload["privacy"]["cross_run_linkability"])
        self.assertNotIn("y" * 32, encoded)
        self.assertRegex(payload["assets"][0]["asset_id"], r"^[0-9a-f]{24}$")

    def test_telemetry_reconciles_counts_and_normalizes_split(self):
        rows = [
            {"path": "a.png", "split": "train", "annotation_count": 2, "decode_status": "OK"},
            {"path": "b.png", "split": "unexpected-user-value", "annotation_count": 1,
             "decode_status": "UNRECOGNIZED"},
        ]
        issues = [{"kind": "MISSING_LABEL_FILE"}, {"kind": "MISSING_LABEL_FILE"},
                  {"kind": "CORRUPT_OR_UNREADABLE_IMAGE"}]
        payload = audit.build_privacy_telemetry(rows, issues, 3, 1, 2, salt=b"z" * 32)
        self.assertEqual(payload["counts"]["images"], 2)
        self.assertEqual(payload["counts"]["objects"], 3)
        self.assertEqual(payload["counts"]["issues"], 3)
        self.assertEqual(payload["counts"]["issue_counts_by_kind"]["MISSING_LABEL_FILE"], 2)
        self.assertEqual(payload["counts"]["images_by_split"], {"train": 1, "unknown": 1})
        self.assertEqual(payload["assets"][1]["decode_status"], "NOT_CHECKED")

    def test_short_salt_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "at least 16 bytes"):
            audit.build_privacy_telemetry([], [], 0, 0, 0, salt=b"short")

    def test_cli_writes_telemetry_only_when_opted_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "dataset"
            (root / "images" / "train").mkdir(parents=True)
            (root / "labels" / "train").mkdir(parents=True)
            (root / "images" / "train" / "sample.jpg").write_bytes(b"synthetic")
            (root / "labels" / "train" / "sample.txt").write_text(
                "0 0.5 0.5 0.2 0.2\n", encoding="utf-8"
            )
            default_output = Path(tmp) / "default-output"
            script = str(Path(audit.__file__))
            default_run = subprocess.run(
                [sys.executable, script, "--input", str(root), "--output-dir", str(default_output)],
                capture_output=True, text=True
            )
            self.assertEqual(default_run.returncode, 0, default_run.stderr)
            self.assertFalse((default_output / "telemetry.json").exists())
            output = Path(tmp) / "output"
            telemetry_run = subprocess.run(
                [sys.executable, script, "--input", str(root), "--output-dir", str(output),
                 "--telemetry"],
                capture_output=True, text=True
            )
            self.assertEqual(telemetry_run.returncode, 0, telemetry_run.stderr)
            telemetry_path = output / "telemetry.json"
            self.assertTrue(telemetry_path.is_file())
            payload = json.loads(telemetry_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["counts"]["images"], 1)
            self.assertNotIn(str(root), telemetry_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
