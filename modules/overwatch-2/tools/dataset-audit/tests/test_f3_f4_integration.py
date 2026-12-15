"""Synthetic integration tests for the f3 provenance gate -> f4 TEMP-A path.

These tests demonstrate structural behavior and known fixed-gap counterexamples.
They do not establish semantic event truth or real-data accuracy.
"""
import copy
import hashlib
import json
import unittest
from pathlib import Path

from temporal_grouping import group_temporal_observations

FIXTURE = Path(__file__).parent / "fixtures" / "provenance_contract_smoke.json"


def record(record_id, frame, *, source_group="GROUP-A", split="train",
           timebase="FRAME-TICKS", clock="CLOCK-A", label="event_alpha",
           semantic="REVIEWED_CONFIRMED", asset_hash=None, parents=None,
           uncertainty=3):
    item = copy.deepcopy(json.loads(FIXTURE.read_text(encoding="utf-8"))["records"][0])
    item["record_id"] = record_id
    item["provenance"]["asset_id"] = "ASSET-" + record_id
    item["provenance"]["asset_sha256"] = (
        asset_hash or hashlib.sha256(record_id.encode("utf-8")).hexdigest()
    )
    item["provenance"]["source_group_id"] = source_group
    item["provenance"]["split_assignment"] = split
    item["annotation"]["annotation_id"] = "ANN-" + record_id
    item["annotation"]["normalized_label"] = label
    item["annotation"]["semantic_review_status"] = semantic
    item["annotation"]["temporal_reference"] = {
        "timebase": timebase,
        "source_clock": clock,
        "frame_index": frame,
        "validity_state": "VALID",
        "uncertainty_ms": uncertainty,
    }
    item["lineage"]["parent_record_ids"] = list(parents or [])
    item["lineage"]["evidence_refs"] = ["synthetic:" + record_id]
    return item


class F3F4IntegrationTests(unittest.TestCase):
    def test_composed_path_groups_only_validated_confirmed_records(self):
        report = group_temporal_observations([
            record("A", 10), record("B", 11),
            record("UNKNOWN", 10, semantic="UNKNOWN"),
            record("UNREVIEWED", 11, semantic="UNREVIEWED"),
            record("AMBIGUOUS", 12, semantic="AMBIGUOUS"),
            record("REJECTED", 13, semantic="REJECTED"),
        ])
        self.assertTrue(report["valid"], report)
        self.assertEqual(report["eligible_observations_grouped"], 2)
        self.assertEqual(report["groups_emitted"], 1)
        self.assertEqual(
            {item["record_id"] for item in report["abstained_records"]},
            {"UNKNOWN", "UNREVIEWED", "AMBIGUOUS", "REJECTED"},
        )

    def test_source_group_split_leakage_fails_before_temporal_grouping(self):
        a = record("A", 10, source_group="G1", split="train")
        b = record("B", 11, source_group="G1", split="test")
        with self.assertRaisesRegex(ValueError, "source_group_audit"):
            group_temporal_observations([a, b])

    def test_exact_duplicate_bytes_across_source_groups_fail_closed(self):
        digest = hashlib.sha256(b"same synthetic asset bytes").hexdigest()
        a = record("A", 10, source_group="G1", asset_hash=digest)
        b = record("B", 10, source_group="G2", asset_hash=digest)
        with self.assertRaisesRegex(ValueError, "identical asset bytes"):
            group_temporal_observations([a, b])

    def test_distinct_source_groups_never_merge(self):
        report = group_temporal_observations([
            record("A", 10, source_group="G1"),
            record("B", 10, source_group="G2"),
        ])
        self.assertEqual(report["groups_emitted"], 2)
        self.assertEqual({g["source_group_id"] for g in report["groups"]}, {"G1", "G2"})

    def test_timebase_clock_and_label_are_independent_partitions(self):
        report = group_temporal_observations([
            record("A", 10, timebase="TB1", clock="C1", label="kill"),
            record("B", 10, timebase="TB2", clock="C1", label="kill"),
            record("C", 10, timebase="TB1", clock="C2", label="kill"),
            record("D", 10, timebase="TB1", clock="C1", label="assist"),
        ])
        self.assertEqual(report["groups_emitted"], 4)

    def test_false_merge_counterexample_is_explicitly_observed_support_only(self):
        # Synthetic scenario: two independent real-world events were annotated
        # at adjacent frames with the same label. TEMP-A has no event identity
        # signal, so fixed-gap G=1 merges them. This is a known limitation.
        report = group_temporal_observations([
            record("EVENT-1-OBS", 40), record("EVENT-2-OBS", 41),
        ], max_gap_frames=1)
        self.assertEqual(report["groups_emitted"], 1)
        group = report["groups"][0]
        self.assertEqual(group["record_ids"], ["EVENT-1-OBS", "EVENT-2-OBS"])
        self.assertEqual((group["onset_frame"], group["offset_frame_exclusive"]), (40, 42))
        self.assertEqual(
            group["interval_semantics"],
            "OBSERVED_SUPPORT_ENVELOPE_NOT_INFERRED_EVENT_BOUNDARIES",
        )
        self.assertEqual(report["semantic_truth"], "NOT_ESTABLISHED_BY_TEMPORAL_GROUPING")

    def test_fragmentation_counterexample_is_explicitly_observed_support_only(self):
        # Synthetic scenario: one event has sparse observations two frames
        # apart. With G=1 TEMP-A fragments its observed support into two groups.
        report = group_temporal_observations([
            record("SPARSE-1", 50), record("SPARSE-2", 52),
        ], max_gap_frames=1)
        self.assertEqual(report["groups_emitted"], 2)
        self.assertEqual(
            [g["record_ids"] for g in report["groups"]],
            [["SPARSE-1"], ["SPARSE-2"]],
        )

    def test_timestamp_only_and_mixed_coordinates_abstain_without_conversion(self):
        timestamp_only = record("TS-ONLY", 60)
        temporal = timestamp_only["annotation"]["temporal_reference"]
        temporal.pop("frame_index")
        temporal["timestamp_ms"] = 1200
        mixed = record("MIXED", 61)
        mixed["annotation"]["temporal_reference"]["timestamp_ms"] = 1300
        report = group_temporal_observations([timestamp_only, mixed])
        self.assertEqual(report["groups_emitted"], 0)
        self.assertEqual(len(report["abstained_records"]), 2)
        self.assertEqual(report["timestamp_conversion"], "NOT_PERFORMED")

    def test_input_permutation_preserves_full_report_and_group_ids(self):
        records = [record("C", 12), record("A", 10), record("B", 11)]
        self.assertEqual(
            group_temporal_observations(records, max_gap_frames=2),
            group_temporal_observations(list(reversed(records)), max_gap_frames=2),
        )

    def test_uncertainty_evidence_and_parent_lineage_survive_composition(self):
        parent = record("PARENT", 70, uncertainty=8)
        child = record("CHILD", 71, parents=["PARENT"], uncertainty=13)
        report = group_temporal_observations([parent, child])
        self.assertEqual(report["groups_emitted"], 1)
        group = report["groups"][0]
        self.assertEqual(group["record_ids"], ["PARENT", "CHILD"])
        self.assertEqual(
            group["member_uncertainty_ms"],
            [
                {"record_id": "PARENT", "uncertainty_ms": 8},
                {"record_id": "CHILD", "uncertainty_ms": 13},
            ],
        )
        self.assertEqual(group["evidence_refs"], ["synthetic:CHILD", "synthetic:PARENT"])
        self.assertEqual(group["parent_record_ids"], ["PARENT"])


if __name__ == "__main__":
    unittest.main()
