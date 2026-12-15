import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from evaluate_temporal_events import evaluate_temporal_events

SCRIPT = Path(__file__).resolve().parents[1] / "evaluate_temporal_events.py"


def event(identity, start, end, *, group="G1", timebase="FRAME-TICKS",
          clock="C1", label="kill"):
    return {
        "event_id": identity,
        "source_group_id": group,
        "timebase": timebase,
        "source_clock": clock,
        "normalized_label": label,
        "start_frame": start,
        "end_frame_exclusive": end,
    }


def prediction(identity, start, end, *, group="G1", timebase="FRAME-TICKS",
               clock="C1", label="kill"):
    return {
        "group_id": identity,
        "source_group_id": group,
        "timebase": timebase,
        "source_clock": clock,
        "normalized_label": label,
        "onset_frame": start,
        "offset_frame_exclusive": end,
    }


def report(groups, *, records=None, eligible=None, abstained=None):
    if records is None:
        records = len(groups)
    if eligible is None:
        eligible = len(groups)
    if abstained is None:
        abstained = [
            {"record_id": f"ABSTAIN-{index}", "reason": "SYNTHETIC"}
            for index in range(records - eligible)
        ]
    return {
        "valid": True,
        "groups": groups,
        "records_checked": records,
        "eligible_observations_grouped": eligible,
        "abstained_records": abstained,
    }


class TemporalEventEvaluationTests(unittest.TestCase):
    def test_exact_match_reports_perfect_event_metrics(self):
        result = evaluate_temporal_events(
            report([prediction("P1", 10, 20)]), [event("T1", 10, 20)]
        )
        self.assertEqual(result["counts"]["true_positive"], 1)
        self.assertEqual(result["metrics"]["event_precision"], 1.0)
        self.assertEqual(result["metrics"]["event_recall"], 1.0)
        self.assertEqual(result["metrics"]["event_f1"], 1.0)
        self.assertEqual(result["metrics"]["mean_temporal_iou"], 1.0)
        self.assertEqual(result["metrics"]["mean_onset_error_frames_abs"], 0.0)
        self.assertEqual(result["metrics"]["mean_offset_error_frames_abs"], 0.0)

    def test_iou_threshold_is_inclusive_at_exact_boundary(self):
        result = evaluate_temporal_events(
            report([prediction("P1", 11, 14)]), [event("T1", 10, 14)], min_iou=0.75
        )
        self.assertEqual(result["counts"]["true_positive"], 1)
        self.assertEqual(result["matches"][0]["temporal_iou"], 0.75)

    def test_iou_below_threshold_is_false_positive_and_false_negative(self):
        result = evaluate_temporal_events(
            report([prediction("P1", 11, 14)]), [event("T1", 10, 14)], min_iou=0.750001
        )
        self.assertEqual(result["counts"]["true_positive"], 0)
        self.assertEqual(result["unmatched_prediction_ids"], ["P1"])
        self.assertEqual(result["unmatched_ground_truth_ids"], ["T1"])

    def test_duplicate_predictions_match_one_truth_only(self):
        result = evaluate_temporal_events(
            report([prediction("P1", 10, 20), prediction("P2", 10, 20)]),
            [event("T1", 10, 20)],
        )
        self.assertEqual(result["counts"], {
            "true_positive": 1, "false_positive": 1, "false_negative": 0,
            "predictions": 2, "ground_truth_events": 1,
        })
        self.assertEqual(len(result["matches"]), 1)

    def test_partition_mismatch_cannot_match(self):
        result = evaluate_temporal_events(
            report([prediction("P1", 10, 20, group="G1")]),
            [event("T1", 10, 20, group="G2")],
        )
        self.assertEqual(result["counts"]["true_positive"], 0)
        self.assertEqual(result["counts"]["false_positive"], 1)
        self.assertEqual(result["counts"]["false_negative"], 1)

    def test_maximum_cardinality_matching_beats_local_best_edge(self):
        # P1 overlaps both truths; P2 overlaps only T1 above threshold.
        # A greedy highest-IoU edge would strand P2. Augmenting paths recover 2 matches.
        preds = [prediction("P1", 0, 10), prediction("P2", 0, 7)]
        truths = [event("T1", 0, 10), event("T2", 3, 10)]
        result = evaluate_temporal_events(report(preds), truths, min_iou=0.6)
        self.assertEqual(result["counts"]["true_positive"], 2)
        self.assertEqual(
            {(item["prediction_id"], item["truth_id"]) for item in result["matches"]},
            {("P1", "T2"), ("P2", "T1")},
        )

    def test_matching_is_deterministic_under_input_permutation(self):
        preds = [prediction("P2", 0, 10), prediction("P1", 0, 10)]
        truths = [event("T2", 0, 10), event("T1", 0, 10)]
        a = evaluate_temporal_events(report(preds), truths)
        b = evaluate_temporal_events(report(list(reversed(preds))), list(reversed(truths)))
        self.assertEqual(a["matches"], b["matches"])

    def test_empty_denominators_are_explicit_not_scored_as_perfect(self):
        no_predictions = evaluate_temporal_events(report([]), [event("T1", 0, 10)])
        self.assertIsNone(no_predictions["metrics"]["event_precision"])
        self.assertEqual(no_predictions["metrics"]["event_recall"], 0.0)
        self.assertIsNone(no_predictions["metrics"]["event_f1"])
        no_truth = evaluate_temporal_events(report([prediction("P1", 0, 10)]), [])
        self.assertEqual(no_truth["metrics"]["event_precision"], 0.0)
        self.assertIsNone(no_truth["metrics"]["event_recall"])
        self.assertIsNone(no_truth["metrics"]["event_f1"])

    def test_observation_coverage_is_separate_and_fpm_is_not_inferred(self):
        result = evaluate_temporal_events(
            report([prediction("P1", 0, 10)], records=4, eligible=3,
                   abstained=[{"record_id": "R4", "reason": "UNKNOWN"}]),
            [event("T1", 0, 10)],
        )
        self.assertEqual(result["observation_coverage"]["coverage_ratio"], 0.75)
        self.assertEqual(result["observation_coverage"]["abstention_ratio"], 0.25)
        self.assertEqual(result["observation_coverage"]["abstained_record_ids"], ["R4"])
        self.assertIsNone(result["metrics"]["false_events_per_minute"])
        self.assertEqual(
            result["metrics"]["false_events_per_minute_status"],
            "NOT_COMPUTED_NO_VERIFIED_FRAME_RATE_MAPPING",
        )

    def test_inconsistent_observation_accounting_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "coverage counts"):
            evaluate_temporal_events(
                report([prediction("P1", 0, 10)], records=4, eligible=2, abstained=[]),
                [event("T1", 0, 10)],
            )

    def test_invalid_or_duplicate_intervals_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "half-open interval"):
            evaluate_temporal_events(
                report([prediction("P1", 10, 10)]), [event("T1", 10, 20)]
            )
        with self.assertRaisesRegex(ValueError, "duplicate prediction identity"):
            evaluate_temporal_events(
                report([prediction("P1", 0, 10), prediction("P1", 10, 20)]),
                [event("T1", 0, 10)],
            )

    def test_cli_writes_machine_readable_synthetic_report(self):
        grouping = report([prediction("P1", 10, 20)])
        document = {"grouping_report": grouping, "ground_truth_events": [event("T1", 10, 20)]}
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "input.json"
            output_path = Path(directory) / "nested" / "report.json"
            input_path.write_text(json.dumps(document), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--offline", "--synthetic-only",
                 "--input-json", str(input_path), "--report-json", str(output_path)],
                cwd=directory, capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            payload = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["metrics"]["event_f1"], 1.0)
            self.assertEqual(payload["mode"], "OFFLINE_SYNTHETIC_ONLY")


if __name__ == "__main__":
    unittest.main()
