#!/usr/bin/env python3
"""Offline synthetic TEMP-A fixed-gap grouping for reviewed OW2 observations.

This tool groups only provenance- and semantic-state-eligible frame-index
observations. Its intervals describe observed support, not inferred event
truth or independently established event onset/offset.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from validate_semantic_status import audit_semantic_status

PROTOTYPE = "OW2-PAIR-001.d"
VERSION = "0.1.0"


def _records(document: Any) -> list:
    records = document.get("records") if isinstance(document, dict) else document
    if not isinstance(records, list):
        raise ValueError("document must be an array or contain a records array")
    return records


def group_temporal_observations(document: Any, max_gap_frames: int = 1) -> dict:
    if isinstance(max_gap_frames, bool) or not isinstance(max_gap_frames, int) or max_gap_frames < 0:
        raise ValueError("max_gap_frames must be a non-negative integer")

    records = _records(document)
    audit = audit_semantic_status(records)
    if not audit.get("valid"):
        raise ValueError("input failed provenance/semantic/lineage validation: " +
                         "; ".join(audit.get("errors", [])))

    by_id = {record.get("record_id"): record for record in records if isinstance(record, dict)}
    eligible_ids = {
        result["record_id"]
        for result in audit.get("results", [])
        if result.get("eligible_for_positive_event_ground_truth")
    }

    partitions: dict[tuple[str, str, str, str], list[dict]] = {}
    abstained: list[dict] = []
    for record_id, record in by_id.items():
        if record_id not in eligible_ids:
            abstained.append({
                "record_id": record_id,
                "reason": "NOT_PROVENANCE_AND_REVIEW_ELIGIBLE",
            })
            continue

        provenance = record["provenance"]
        annotation = record["annotation"]
        temporal = annotation.get("temporal_reference") or {}
        frame_index = temporal.get("frame_index")
        timestamp_ms = temporal.get("timestamp_ms")

        # TEMP-A v0.1 deliberately supports one coordinate system only.
        # No frame-rate or frame-to-ms conversion is assumed.
        if (isinstance(frame_index, bool) or not isinstance(frame_index, int)
                or frame_index < 0 or timestamp_ms is not None):
            abstained.append({
                "record_id": record_id,
                "reason": "UNSUPPORTED_OR_MIXED_TEMPORAL_COORDINATE; FRAME_INDEX_ONLY",
            })
            continue

        group_id = provenance.get("source_group_id")
        timebase = temporal.get("timebase")
        source_clock = temporal.get("source_clock")
        label = annotation.get("normalized_label")
        if not all(isinstance(value, str) and value.strip()
                   for value in (group_id, timebase, source_clock, label)):
            abstained.append({
                "record_id": record_id,
                "reason": "MISSING_GROUP_CLOCK_TIMEBASE_OR_NORMALIZED_LABEL",
            })
            continue

        key = (group_id, timebase, source_clock, label)
        partitions.setdefault(key, []).append({
            "record_id": record_id,
            "frame_index": frame_index,
            "uncertainty_ms": temporal.get("uncertainty_ms"),
            "evidence_refs": list(record.get("lineage", {}).get("evidence_refs", [])),
            "parent_record_ids": list(record.get("lineage", {}).get("parent_record_ids", [])),
        })

    groups: list[dict] = []
    for key in sorted(partitions):
        observations = sorted(
            partitions[key],
            key=lambda item: (item["frame_index"], item["record_id"]),
        )
        current: list[dict] = []
        for observation in observations:
            if current and observation["frame_index"] - current[-1]["frame_index"] > max_gap_frames:
                groups.append(_emit_group(key, current, max_gap_frames))
                current = []
            current.append(observation)
        if current:
            groups.append(_emit_group(key, current, max_gap_frames))

    groups.sort(key=lambda group: (
        group["source_group_id"], group["timebase"], group["source_clock"],
        group["normalized_label"], group["onset_frame"], group["group_id"],
    ))
    abstained.sort(key=lambda item: item["record_id"])
    return {
        "valid": True,
        "prototype": PROTOTYPE,
        "prototype_version": VERSION,
        "mode": "OFFLINE_SYNTHETIC_ONLY",
        "method": "TEMP_A_FIXED_GAP_CONNECTED_COMPONENTS",
        "parameters": {
            "coordinate": "frame_index",
            "max_gap_frames": max_gap_frames,
            "gap_rule": "join when adjacent frame-index delta <= max_gap_frames",
            "interval_convention": "half-open [onset_frame, offset_frame_exclusive)",
        },
        "records_checked": len(records),
        "eligible_observations_grouped": sum(len(group["record_ids"]) for group in groups),
        "groups_emitted": len(groups),
        "groups": groups,
        "abstained_records": abstained,
        "semantic_truth": "NOT_ESTABLISHED_BY_TEMPORAL_GROUPING",
        "interval_semantics": "OBSERVED_SUPPORT_ENVELOPE_NOT_INFERRED_EVENT_BOUNDARIES",
        "timestamp_conversion": "NOT_PERFORMED",
        "real_dataset_validation": "NOT_ESTABLISHED_BY_SYNTHETIC_FIXTURES",
        "errors": [],
    }


def _emit_group(key: tuple[str, str, str, str], observations: list[dict],
                max_gap_frames: int) -> dict:
    source_group_id, timebase, source_clock, label = key
    record_ids = [item["record_id"] for item in observations]
    identity_payload = json.dumps(
        [key, record_ids, max_gap_frames], separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    group_id = "TG-" + hashlib.sha256(identity_payload).hexdigest()[:20]
    evidence_refs = sorted({
        reference
        for item in observations
        for reference in item["evidence_refs"]
    })
    parent_ids = sorted({
        parent
        for item in observations
        for parent in item["parent_record_ids"]
    })
    return {
        "group_id": group_id,
        "source_group_id": source_group_id,
        "timebase": timebase,
        "source_clock": source_clock,
        "normalized_label": label,
        "onset_frame": observations[0]["frame_index"],
        "offset_frame_exclusive": observations[-1]["frame_index"] + 1,
        "record_ids": record_ids,
        "member_uncertainty_ms": [
            {"record_id": item["record_id"], "uncertainty_ms": item["uncertainty_ms"]}
            for item in observations
        ],
        "evidence_refs": evidence_refs,
        "parent_record_ids": parent_ids,
        "max_gap_frames": max_gap_frames,
        "interval_semantics": "OBSERVED_SUPPORT_ENVELOPE_NOT_INFERRED_EVENT_BOUNDARIES",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", required=True)
    parser.add_argument("--synthetic-only", action="store_true", required=True)
    parser.add_argument("--input-json", type=Path)
    parser.add_argument("--max-gap-frames", type=int, default=1)
    parser.add_argument("--report-json", type=Path, required=True)
    args = parser.parse_args(argv)

    fixture = Path(__file__).resolve().parent / "tests" / "fixtures" / "provenance_contract_smoke.json"
    source = args.input_json or fixture
    try:
        document = json.loads(source.read_text(encoding="utf-8"))
        report = group_temporal_observations(document, args.max_gap_frames)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        report = {
            "valid": False,
            "prototype": PROTOTYPE,
            "prototype_version": VERSION,
            "mode": "OFFLINE_SYNTHETIC_ONLY",
            "records_checked": 0,
            "eligible_observations_grouped": 0,
            "groups_emitted": 0,
            "groups": [],
            "abstained_records": [],
            "errors": [f"{type(exc).__name__}: {exc}"],
            "real_dataset_validation": "NOT_ESTABLISHED_BY_SYNTHETIC_FIXTURES",
            "live_game_provider_bridge_device": "NOT_ACCESSED",
        }

    report["source_file"] = source.name
    report["live_game_provider_bridge_device"] = "NOT_ACCESSED"
    args.report_json.parent.mkdir(parents=True, exist_ok=True)
    args.report_json.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        key: report.get(key)
        for key in ("valid", "records_checked", "eligible_observations_grouped",
                    "groups_emitted", "mode", "errors")
    }, indent=2))
    return 0 if report.get("valid") else 1


if __name__ == "__main__":
    raise SystemExit(main())
