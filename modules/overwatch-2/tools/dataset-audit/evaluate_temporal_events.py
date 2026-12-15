#!/usr/bin/env python3
"""Offline synthetic event-level evaluation for temporal-grouping candidates.

Ground-truth events are explicitly supplied by synthetic fixtures. This module
does not infer semantic truth, clock calibration, or frame-rate conversion.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

PROTOTYPE = "OW2-PAIR-001.f"
VERSION = "0.1.0"
PARTITION_FIELDS = ("source_group_id", "timebase", "source_clock", "normalized_label")


def _valid_interval(value: Any, start_field: str, end_field: str, identity_field: str) -> dict:
    if not isinstance(value, dict):
        raise ValueError(f"{identity_field}: event must be an object")
    identity = value.get(identity_field)
    if not isinstance(identity, str) or not identity.strip():
        raise ValueError(f"{identity_field}: non-empty identity required")
    result = {"id": identity}
    for field in PARTITION_FIELDS:
        item = value.get(field)
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"{identity}: missing or invalid {field}")
        result[field] = item
    start, end = value.get(start_field), value.get(end_field)
    if (isinstance(start, bool) or not isinstance(start, int) or start < 0
            or isinstance(end, bool) or not isinstance(end, int) or end <= start):
        raise ValueError(f"{identity}: expected non-negative integer half-open interval with end > start")
    result["start"] = start
    result["end"] = end
    return result


def _iou(left: dict, right: dict) -> float:
    intersection = max(0, min(left["end"], right["end"]) - max(left["start"], right["start"]))
    union = max(left["end"], right["end"]) - min(left["start"], right["start"])
    return intersection / union if union else 0.0


def _partition(event: dict) -> tuple[str, str, str, str]:
    return tuple(event[field] for field in PARTITION_FIELDS)


def _maximum_cardinality_matches(predictions: list[dict], truths: list[dict],
                                 min_iou: float) -> list[dict]:
    """Deterministic augmenting-path matching; adjacency prefers higher IoU.

    The objective is maximum match count subject to the IoU threshold, not a
    globally maximum sum of IoUs. Stable IDs break equal-IoU ties.
    """
    adjacency: dict[str, list[tuple[str, float]]] = {}
    truth_by_id = {truth["id"]: truth for truth in truths}
    prediction_by_id = {prediction["id"]: prediction for prediction in predictions}
    for prediction in predictions:
        candidates = []
        for truth in truths:
            if _partition(prediction) != _partition(truth):
                continue
            overlap = _iou(prediction, truth)
            if overlap >= min_iou:
                candidates.append((truth["id"], overlap))
        adjacency[prediction["id"]] = sorted(candidates, key=lambda item: (-item[1], item[0]))

    truth_owner: dict[str, str] = {}

    def augment(prediction_id: str, visited_truths: set[str]) -> bool:
        for truth_id, _ in adjacency[prediction_id]:
            if truth_id in visited_truths:
                continue
            visited_truths.add(truth_id)
            owner = truth_owner.get(truth_id)
            if owner is None or augment(owner, visited_truths):
                truth_owner[truth_id] = prediction_id
                return True
        return False

    for prediction_id in sorted(prediction_by_id):
        augment(prediction_id, set())

    matches = []
    for truth_id, prediction_id in truth_owner.items():
        prediction = prediction_by_id[prediction_id]
        truth = truth_by_id[truth_id]
        overlap = _iou(prediction, truth)
        matches.append({
            "prediction_id": prediction_id,
            "truth_id": truth_id,
            "temporal_iou": overlap,
            "onset_error_frames_abs": abs(prediction["start"] - truth["start"]),
            "offset_error_frames_abs": abs(prediction["end"] - truth["end"]),
            "partition": {field: prediction[field] for field in PARTITION_FIELDS},
        })
    return sorted(matches, key=lambda item: (item["prediction_id"], item["truth_id"]))


def evaluate_temporal_events(grouping_report: dict, ground_truth_events: list,
                             min_iou: float = 0.5) -> dict:
    if not isinstance(grouping_report, dict) or grouping_report.get("valid") is not True:
        raise ValueError("grouping_report must be a valid temporal grouping report")
    if isinstance(min_iou, bool) or not isinstance(min_iou, (int, float)) or not math.isfinite(min_iou) or not 0 <= min_iou <= 1:
        raise ValueError("min_iou must be a finite number in [0, 1]")
    raw_predictions = grouping_report.get("groups")
    raw_abstentions = grouping_report.get("abstained_records", [])
    if not isinstance(raw_predictions, list) or not isinstance(ground_truth_events, list):
        raise ValueError("predicted groups and ground_truth_events must be arrays")
    if not isinstance(raw_abstentions, list):
        raise ValueError("abstained_records must be an array")

    predictions = [
        _valid_interval(item, "onset_frame", "offset_frame_exclusive", "group_id")
        for item in raw_predictions
    ]
    truths = [
        _valid_interval(item, "start_frame", "end_frame_exclusive", "event_id")
        for item in ground_truth_events
    ]
    for label, events in (("prediction", predictions), ("ground truth", truths)):
        ids = [event["id"] for event in events]
        if len(ids) != len(set(ids)):
            raise ValueError(f"duplicate {label} identity")

    matches = _maximum_cardinality_matches(predictions, truths, float(min_iou))
    matched_prediction_ids = {item["prediction_id"] for item in matches}
    matched_truth_ids = {item["truth_id"] for item in matches}
    unmatched_predictions = sorted(event["id"] for event in predictions if event["id"] not in matched_prediction_ids)
    unmatched_truths = sorted(event["id"] for event in truths if event["id"] not in matched_truth_ids)

    tp, fp, fn = len(matches), len(unmatched_predictions), len(unmatched_truths)
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = (2 * precision * recall / (precision + recall)
          if precision is not None and recall is not None and precision + recall else
          (0.0 if precision == 0 and recall == 0 else None))
    mean_iou = sum(item["temporal_iou"] for item in matches) / tp if tp else None
    mean_onset = sum(item["onset_error_frames_abs"] for item in matches) / tp if tp else None
    mean_offset = sum(item["offset_error_frames_abs"] for item in matches) / tp if tp else None

    records_checked = grouping_report.get("records_checked")
    eligible = grouping_report.get("eligible_observations_grouped")
    if (isinstance(records_checked, bool) or not isinstance(records_checked, int) or records_checked < 0
            or isinstance(eligible, bool) or not isinstance(eligible, int) or eligible < 0
            or eligible > records_checked or len(raw_abstentions) > records_checked
            or eligible + len(raw_abstentions) != records_checked):
        raise ValueError("grouping report has invalid observation coverage counts")
    coverage = eligible / records_checked if records_checked else None
    abstention_rate = len(raw_abstentions) / records_checked if records_checked else None

    return {
        "valid": True,
        "prototype": PROTOTYPE,
        "prototype_version": VERSION,
        "mode": "OFFLINE_SYNTHETIC_ONLY",
        "matching_method": "DETERMINISTIC_MAX_CARDINALITY_BIPARTITE_MATCHING",
        "matching_objective": "MAXIMIZE_MATCH_COUNT_SUBJECT_TO_TEMPORAL_IOU_THRESHOLD",
        "tie_break": "PREDICTION_ID_ASC_THEN_CANDIDATE_IOU_DESC_THEN_TRUTH_ID_ASC",
        "min_temporal_iou": float(min_iou),
        "coordinate": "frame_index",
        "interval_convention": "half-open [start_frame, end_frame_exclusive)",
        "counts": {"true_positive": tp, "false_positive": fp, "false_negative": fn,
                   "predictions": len(predictions), "ground_truth_events": len(truths)},
        "metrics": {
            "event_precision": precision,
            "event_recall": recall,
            "event_f1": f1,
            "mean_temporal_iou": mean_iou,
            "mean_onset_error_frames_abs": mean_onset,
            "mean_offset_error_frames_abs": mean_offset,
            "metric_status": "DEFINED" if precision is not None and recall is not None else "PARTIALLY_UNDEFINED_EMPTY_DENOMINATOR",
            "false_events_per_minute": None,
            "false_events_per_minute_status": "NOT_COMPUTED_NO_VERIFIED_FRAME_RATE_MAPPING",
        },
        "matches": matches,
        "unmatched_prediction_ids": unmatched_predictions,
        "unmatched_ground_truth_ids": unmatched_truths,
        "observation_coverage": {
            "records_checked": records_checked,
            "eligible_observations_grouped": eligible,
            "abstained_observations": len(raw_abstentions),
            "coverage_ratio": coverage,
            "abstention_ratio": abstention_rate,
            "abstained_record_ids": sorted(
                item.get("record_id", "") for item in raw_abstentions if isinstance(item, dict)
            ),
            "interpretation": "OBSERVATION_ADMISSION_ONLY_NOT_EVENT_ACCURACY",
        },
        "raw_predictions": raw_predictions,
        "raw_ground_truth_events": ground_truth_events,
        "semantic_truth": "SYNTHETIC_GROUND_TRUTH_ONLY",
        "real_dataset_validation": "NOT_ESTABLISHED_BY_SYNTHETIC_FIXTURES",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", required=True)
    parser.add_argument("--synthetic-only", action="store_true", required=True)
    parser.add_argument("--input-json", type=Path, required=True,
                        help="JSON object with grouping_report and ground_truth_events")
    parser.add_argument("--min-iou", type=float, default=0.5)
    parser.add_argument("--report-json", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        document = json.loads(args.input_json.read_text(encoding="utf-8"))
        report = evaluate_temporal_events(
            document["grouping_report"], document["ground_truth_events"], args.min_iou
        )
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        report = {
            "valid": False, "prototype": PROTOTYPE, "prototype_version": VERSION,
            "mode": "OFFLINE_SYNTHETIC_ONLY",
            "errors": [f"{type(exc).__name__}: {exc}"],
            "live_game_provider_bridge_device": "NOT_ACCESSED",
        }
    try:
        args.report_json.parent.mkdir(parents=True, exist_ok=True)
        args.report_json.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except OSError as exc:
        print(f"unable to write JSON report: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({key: report.get(key) for key in ("valid", "counts", "metrics", "errors")}, indent=2))
    return 0 if report.get("valid") else 1


if __name__ == "__main__":
    raise SystemExit(main())
