#!/usr/bin/env python3
"""Offline synthetic prototype for OW2-PAIR-001.a.

This validates the draft envelope only. It is not a production schema, dataset
audit replacement, event classifier, or authorization to use live game data.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

PROTOTYPE_VERSION = "0.1.0"
PROVENANCE_STATES = {"VERIFIED", "PARTIAL", "UNKNOWN", "CONFLICTED", "REJECTED"}
SEMANTIC_STATES = {"UNREVIEWED", "REVIEWED_CONFIRMED", "AMBIGUOUS", "UNKNOWN", "REJECTED"}
TEMPORAL_STATES = {"VALID", "UNCERTAIN", "INVALID"}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def _obj(value: Any, where: str, errors: list[str]) -> dict:
    if not isinstance(value, dict):
        errors.append(f"{where}: expected object")
        return {}
    return value


def _text(value: Any, where: str, errors: list[str], required: bool = True) -> None:
    if value is None and not required:
        return
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{where}: expected non-empty string")


def _nonnegative_number(value: Any, where: str, errors: list[str]) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        errors.append(f"{where}: expected non-negative number")
    elif not math.isfinite(float(value)) or value < 0:
        errors.append(f"{where}: expected finite non-negative number")


def validate_record(record: Any) -> dict:
    errors: list[str] = []
    root = _obj(record, "record", errors)
    if not root:
        return {"valid": False, "eligible_for_temporal_grouping": False, "errors": errors}

    if root.get("schema_version") != "0.1.0":
        errors.append("schema_version: expected draft version 0.1.0")
    _text(root.get("record_id"), "record_id", errors)

    provenance = _obj(root.get("provenance"), "provenance", errors)
    for field in ("dataset_id", "dataset_version", "export_id", "asset_id"):
        _text(provenance.get(field), f"provenance.{field}", errors)
    digest = provenance.get("asset_sha256")
    if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
        errors.append("provenance.asset_sha256: expected 64 lowercase hexadecimal characters")
    status = provenance.get("verification_status")
    if not isinstance(status, str) or status not in PROVENANCE_STATES:
        errors.append("provenance.verification_status: unsupported state")
    group_id = provenance.get("source_group_id")
    if group_id is not None and (not isinstance(group_id, str) or not group_id.strip()):
        errors.append("provenance.source_group_id: expected non-empty string or null")
    split = provenance.get("split_assignment")
    if split is not None and (not isinstance(split, str) or not split.strip()):
        errors.append("provenance.split_assignment: expected non-empty string or null")
    split_evidence = provenance.get("split_evidence")
    if split_evidence is not None and not isinstance(split_evidence, list):
        errors.append("provenance.split_evidence: expected array or null")
    elif isinstance(split_evidence, list) and any(not isinstance(v, str) or not v.strip() for v in split_evidence):
        errors.append("provenance.split_evidence: expected non-empty strings")
    if status == "VERIFIED":
        for field, value in (
            ("source_group_id", group_id),
            ("split_assignment", split),
            ("split_evidence", split_evidence),
        ):
            if value is None or value == []:
                errors.append(f"provenance.{field}: required when verification_status is VERIFIED")

    annotation = _obj(root.get("annotation"), "annotation", errors)
    _text(annotation.get("annotation_id"), "annotation.annotation_id", errors)
    _text(annotation.get("original_label"), "annotation.original_label", errors)
    semantic = annotation.get("semantic_review_status")
    if not isinstance(semantic, str) or semantic not in SEMANTIC_STATES:
        errors.append("annotation.semantic_review_status: unsupported state")
    normalized = annotation.get("normalized_label")
    if normalized is not None:
        _text(normalized, "annotation.normalized_label", errors)

    bounds = annotation.get("spatial_bounds")
    if bounds is not None:
        bounds = _obj(bounds, "annotation.spatial_bounds", errors)
        coords = [bounds.get(k) for k in ("x", "y", "width", "height")]
        for key, value in zip(("x", "y", "width", "height"), coords):
            _nonnegative_number(value, f"annotation.spatial_bounds.{key}", errors)
        if all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v)) for v in coords):
            x, y, width, height = coords
            if x > 1 or y > 1 or width > 1 or height > 1 or x + width > 1 or y + height > 1:
                errors.append("annotation.spatial_bounds: normalized xywh must remain within [0,1]")

    temporal = annotation.get("temporal_reference")
    temporal_valid = False
    if temporal is not None:
        temporal = _obj(temporal, "annotation.temporal_reference", errors)
        _text(temporal.get("timebase"), "annotation.temporal_reference.timebase", errors)
        _text(temporal.get("source_clock"), "annotation.temporal_reference.source_clock", errors)
        temporal_state = temporal.get("validity_state")
        if not isinstance(temporal_state, str) or temporal_state not in TEMPORAL_STATES:
            errors.append("annotation.temporal_reference.validity_state: unsupported state")
        has_frame = "frame_index" in temporal and temporal.get("frame_index") is not None
        has_ms = "timestamp_ms" in temporal and temporal.get("timestamp_ms") is not None
        if not (has_frame or has_ms):
            errors.append("annotation.temporal_reference: requires explicit frame_index or timestamp_ms")
        for key in ("frame_index", "timestamp_ms"):
            value = temporal.get(key)
            if value is not None and (isinstance(value, bool) or not isinstance(value, int) or value < 0):
                errors.append(f"annotation.temporal_reference.{key}: expected non-negative integer")
        if temporal.get("uncertainty_ms") is not None:
            _nonnegative_number(temporal.get("uncertainty_ms"), "annotation.temporal_reference.uncertainty_ms", errors)
        temporal_valid = (
            temporal_state == "VALID"
            and bool(temporal.get("timebase"))
            and bool(temporal.get("source_clock"))
            and (has_frame or has_ms)
            and not any("temporal_reference" in e for e in errors)
        )

    lineage = _obj(root.get("lineage"), "lineage", errors)
    parents = lineage.get("parent_record_ids", [])
    if not isinstance(parents, list) or any(not isinstance(p, str) or not p.strip() for p in parents):
        errors.append("lineage.parent_record_ids: expected array of non-empty strings")
    elif len(parents) != len(set(parents)):
        errors.append("lineage.parent_record_ids: duplicate parent IDs")
    transform_id = lineage.get("transformation_id")
    transform_version = lineage.get("transformation_version")
    if (transform_id is None) != (transform_version is None):
        errors.append("lineage: transformation_id and transformation_version must appear together")
    for key in ("transformation_id", "transformation_version"):
        if lineage.get(key) is not None:
            _text(lineage.get(key), f"lineage.{key}", errors)
    evidence_refs = lineage.get("evidence_refs", [])
    if not isinstance(evidence_refs, list) or any(not isinstance(v, str) or not v.strip() for v in evidence_refs):
        errors.append("lineage.evidence_refs: expected array of non-empty strings")

    valid = not errors
    eligible = bool(
        valid
        and status == "VERIFIED"
        and bool(group_id)
        and semantic == "REVIEWED_CONFIRMED"
        and temporal_valid
    )
    return {
        "valid": valid,
        "eligible_for_temporal_grouping": eligible,
        "errors": errors,
        "record_id": root.get("record_id"),
    }


def validate_document(document: Any) -> dict:
    if isinstance(document, dict):
        records = document.get("records")
    else:
        records = document
    if not isinstance(records, list):
        return {"valid": False, "records_checked": 0, "eligible_records": 0,
                "results": [], "errors": ["document: expected array or object with records array"]}
    results = [validate_record(item) for item in records]
    ids = [r.get("record_id") for r in results if r.get("record_id")]
    duplicate_ids = sorted({item for item in ids if ids.count(item) > 1})
    for duplicate in duplicate_ids:
        for result in results:
            if result.get("record_id") == duplicate:
                result["valid"] = False
                result["eligible_for_temporal_grouping"] = False
                result["errors"].append(f"document: duplicate record_id {duplicate}")
    return {
        "valid": all(r["valid"] for r in results),
        "records_checked": len(results),
        "eligible_records": sum(bool(r["eligible_for_temporal_grouping"]) for r in results),
        "results": results,
        "duplicate_record_ids": duplicate_ids,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--synthetic-only", action="store_true")
    parser.add_argument("--input-json", type=Path)
    parser.add_argument("--report-json", type=Path, required=True)
    args = parser.parse_args(argv)
    if not (args.offline and args.synthetic_only):
        print("BLOCKED: both --offline and --synthetic-only are required", file=sys.stderr)
        return 2
    fixture = Path(__file__).parent / "tests" / "fixtures" / "provenance_contract_smoke.json"
    source = args.input_json or fixture
    try:
        document = json.loads(source.read_text(encoding="utf-8"))
        report = validate_document(document)
    except (OSError, json.JSONDecodeError) as exc:
        report = {"valid": False, "records_checked": 0, "eligible_records": 0,
                  "results": [], "errors": [f"input: {type(exc).__name__}: {exc}"]}
    report.update({
        "prototype": "OW2-PAIR-001.a",
        "prototype_version": PROTOTYPE_VERSION,
        "mode": "OFFLINE_SYNTHETIC_ONLY",
        "source_file": source.name,
        "production_schema_status": "DRAFT_NOT_PROMOTED",
        "live_game_provider_bridge_device": "NOT_ACCESSED",
    })
    args.report_json.parent.mkdir(parents=True, exist_ok=True)
    args.report_json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("valid", "records_checked", "eligible_records", "mode")}, indent=2))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
