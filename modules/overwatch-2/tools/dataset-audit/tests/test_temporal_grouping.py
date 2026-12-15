import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from temporal_grouping import group_temporal_observations

FIXTURE = Path(__file__).parent / "fixtures" / "provenance_contract_smoke.json"


def make_record(record_id, frame, *, group="GROUP-A", clock="CLOCK-A",
                timebase="FRAME-TICKS", label="event_alpha", semantic="REVIEWED_CONFIRMED"):
    base = json.loads(FIXTURE.read_text(encoding="utf-8"))["records"][0]
    item = copy.deepcopy(base)
    item["record_id"] = record_id
    item["provenance"]["asset_id"] = "ASSET-" + record_id
    item["provenance"]["asset_sha256"] = hashlib.sha256(record_id.encode("utf-8")).hexdigest()
    item["provenance"]["source_group_id"] = group
    item["annotation"]["annotation_id"] = "ANN-" + record_id
    item["annotation"]["normalized_label"] = label
    item["annotation"]["semantic_review_status"] = semantic
    item["annotation"]["temporal_reference"] = {
        "timebase": timebase,
        "source_clock": clock,
        "frame_index": frame,
        "validity_state": "VALID",
        "uncertainty_ms": 3,
    }
    item["lineage"]["evidence_refs"] = ["fixture:" + record_id]
    return item


class TemporalGroupingTests(unittest.TestCase):
    def test_adjacent_frames_join_and_interval_is_half_open(self):
        records = [make_record("R1", 10), make_record("R2", 11)]
        report = group_temporal_observations(records, max_gap_frames=1)
        self.assertTrue(report["valid"], report)
        self.assertEqual(report["groups_emitted"], 1)
        group = report["groups"][0]
        self.assertEqual((group["onset_frame"], group["offset_frame_exclusive"]), (10, 12))
        self.assertEqual(group["record_ids"], ["R1", "R2"])
        self.assertEqual(group["interval_semantics"],
                         "OBSERVED_SUPPORT_ENVELOPE_NOT_INFERRED_EVENT_BOUNDARIES")

    def test_gap_above_threshold_splits(self):
        report = group_temporal_observations(
            [make_record("R1", 10), make_record("R2", 12)], max_gap_frames=1
        )
        self.assertEqual(report["groups_emitted"], 2)

    def test_exact_gap_threshold_joins(self):
        report = group_temporal_observations(
            [make_record("R1", 10), make_record("R2", 12)], max_gap_frames=2
        )
        self.assertEqual(report["groups_emitted"], 1)

    def test_zero_gap_joins_equal_frame_observations(self):
        report = group_temporal_observations(
            [make_record("R2", 10), make_record("R1", 10)], max_gap_frames=0
        )
        self.assertEqual(report["groups_emitted"], 1)
        self.assertEqual(report["groups"][0]["record_ids"], ["R1", "R2"])

    def test_input_permutation_does_not_change_report(self):
        records = [make_record("R3", 12), make_record("R1", 10), make_record("R2", 11)]
        a = group_temporal_observations(records, max_gap_frames=2)
        b = group_temporal_observations(list(reversed(records)), max_gap_frames=2)
        self.assertEqual(a, b)

    def test_source_groups_never_merge(self):
        records = [make_record("R1", 10, group="G1"),
                   make_record("R2", 10, group="G2")]
        report = group_temporal_observations(records, max_gap_frames=1)
        self.assertEqual(report["groups_emitted"], 2)
        self.assertEqual({g["source_group_id"] for g in report["groups"]}, {"G1", "G2"})

    def test_source_clocks_never_merge(self):
        records = [make_record("R1", 10, clock="C1"),
                   make_record("R2", 10, clock="C2")]
        report = group_temporal_observations(records, max_gap_frames=1)
        self.assertEqual(report["groups_emitted"], 2)

    def test_timebases_never_merge(self):
        records = [make_record("R1", 10, timebase="TB1"),
                   make_record("R2", 10, timebase="TB2")]
        report = group_temporal_observations(records, max_gap_frames=1)
        self.assertEqual(report["groups_emitted"], 2)

    def test_normalized_labels_never_merge(self):
        records = [make_record("R1", 10, label="kill"),
                   make_record("R2", 10, label="assist")]
        report = group_temporal_observations(records, max_gap_frames=1)
        self.assertEqual(report["groups_emitted"], 2)

    def test_unknown_semantic_state_abstains(self):
        report = group_temporal_observations([
            make_record("R1", 10, semantic="UNKNOWN")
        ])
        self.assertEqual(report["groups_emitted"], 0)
        self.assertEqual(report["abstained_records"][0]["reason"],
                         "NOT_PROVENANCE_AND_REVIEW_ELIGIBLE")

    def test_unreviewed_state_abstains(self):
        report = group_temporal_observations([
            make_record("R1", 10, semantic="UNREVIEWED")
        ])
        self.assertEqual(report["groups_emitted"], 0)
        self.assertEqual(len(report["abstained_records"]), 1)

    def test_timestamp_only_observation_abstains_without_conversion(self):
        item = make_record("R1", 10)
        temporal = item["annotation"]["temporal_reference"]
        temporal.pop("frame_index")
        temporal["timestamp_ms"] = 1200
        report = group_temporal_observations([item])
        self.assertEqual(report["groups_emitted"], 0)
        self.assertIn("FRAME_INDEX_ONLY", report["abstained_records"][0]["reason"])
        self.assertEqual(report["timestamp_conversion"], "NOT_PERFORMED")

    def test_mixed_frame_and_timestamp_abstains(self):
        item = make_record("R1", 10)
        item["annotation"]["temporal_reference"]["timestamp_ms"] = 1200
        report = group_temporal_observations([item])
        self.assertEqual(report["groups_emitted"], 0)
        self.assertEqual(len(report["abstained_records"]), 1)

    def test_invalid_duplicate_record_id_fails_closed(self):
        item = make_record("R1", 10)
        with self.assertRaisesRegex(ValueError, "validation"):
            group_temporal_observations([item, copy.deepcopy(item)])

    def test_invalid_gap_parameter_rejected(self):
        for value in (-1, True, 1.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    group_temporal_observations([make_record("R1", 10)], value)

    def test_uncertainty_and_evidence_lineage_are_preserved(self):
        report = group_temporal_observations([make_record("R1", 10)])
        group = report["groups"][0]
        self.assertEqual(group["member_uncertainty_ms"],
                         [{"record_id": "R1", "uncertainty_ms": 3}])
        self.assertEqual(group["evidence_refs"], ["fixture:R1"])

    def test_cli_writes_report_from_unrelated_working_directory(self):
        script = Path(__file__).resolve().parents[1] / "temporal_grouping.py"
        with tempfile.TemporaryDirectory() as temp_dir:
            report_path = Path(temp_dir) / "nested" / "temporal.json"
            result = subprocess.run(
                [sys.executable, str(script), "--offline", "--synthetic-only",
                 "--report-json", str(report_path)],
                cwd=temp_dir, capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertTrue(report["valid"], report)
            self.assertEqual(report["mode"], "OFFLINE_SYNTHETIC_ONLY")
            self.assertEqual(report["records_checked"], 2)

    def test_cli_requires_offline_and_synthetic_flags(self):
        script = Path(__file__).resolve().parents[1] / "temporal_grouping.py"
        with tempfile.TemporaryDirectory() as temp_dir:
            report_path = Path(temp_dir) / "must-not-exist.json"
            result = subprocess.run(
                [sys.executable, str(script), "--report-json", str(report_path)],
                cwd=temp_dir, capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertFalse(report_path.exists())


if __name__ == "__main__":
    unittest.main()
