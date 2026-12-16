#!/usr/bin/env python3
"""Compare two normalized, synthetic Overwatch 2 replay outputs offline."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "0.1"
GAME_ID = "overwatch_2"
SOURCE_CLASS = "LOCAL_SIMULATION"
LIVE_DISPOSITION = "OFFLINE_ONLY"
ALLOWED_EVENT_TYPES = {"session.state_changed", "match.context_updated"}
ALLOWED_FIELDS = {
    "schema_version", "event_id", "event_type", "source_adapter",
    "source_class", "game_id", "game_mode", "observed_at",
    "event_time_estimate", "sequence", "evidence_reference",
    "source_health", "live_use_disposition", "payload",
}


def _validate_envelope(record: Any, index: int, label: str) -> None:
    prefix = f"{label}[{index}]"
    if not isinstance(record, dict):
        raise ValueError(f"{prefix} must be an object")
    missing = ALLOWED_FIELDS - record.keys()
    extra = record.keys() - ALLOWED_FIELDS
    if missing:
        raise ValueError(f"{prefix} missing fields: {sorted(missing)}")
    if extra:
        raise ValueError(f"{prefix} has unsupported fields: {sorted(extra)}")
    if record["schema_version"] != SCHEMA_VERSION:
        raise ValueError(f"{prefix}.schema_version must be {SCHEMA_VERSION}")
    if record["game_id"] != GAME_ID:
        raise ValueError(f"{prefix}.game_id must be {GAME_ID}")
    if record["source_class"] != SOURCE_CLASS:
        raise ValueError(f"{prefix}.source_class must be {SOURCE_CLASS}")
    if record["live_use_disposition"] != LIVE_DISPOSITION:
        raise ValueError(f"{prefix}.live_use_disposition must be {LIVE_DISPOSITION}")
    if record["source_adapter"] != "synthetic_fixture_replay":
        raise ValueError(f"{prefix}.source_adapter must be synthetic_fixture_replay")
    if record["source_health"] != "UNKNOWN":
        raise ValueError(f"{prefix}.source_health must remain UNKNOWN")
    if type(record["event_id"]) is not str or not record["event_id"].strip():
        raise ValueError(f"{prefix}.event_id must be a non-empty string")
    if not isinstance(record["event_type"], str) or record["event_type"] not in ALLOWED_EVENT_TYPES:
        raise ValueError(f"{prefix}.event_type is unsupported")
    if type(record["sequence"]) is not int or record["sequence"] < 0:
        raise ValueError(f"{prefix}.sequence must be a non-negative integer")
    if not isinstance(record["observed_at"], str):
        raise ValueError(f"{prefix}.observed_at must be a timezone-aware ISO-8601 string")
    try:
        observed = datetime.fromisoformat(record["observed_at"].replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{prefix}.observed_at must be valid ISO-8601") from exc
    if observed.tzinfo is None or observed.utcoffset() is None:
        raise ValueError(f"{prefix}.observed_at must be timezone-aware")
    if record["game_mode"] is not None and not isinstance(record["game_mode"], str):
        raise ValueError(f"{prefix}.game_mode must be a string or null")
    if record["event_time_estimate"] is not None and not isinstance(record["event_time_estimate"], str):
        raise ValueError(f"{prefix}.event_time_estimate must be a string or null")
    if not isinstance(record["evidence_reference"], str) or not record["evidence_reference"]:
        raise ValueError(f"{prefix}.evidence_reference must be a non-empty string")
    if not isinstance(record["payload"], dict) or not record["payload"]:
        raise ValueError(f"{prefix}.payload must be a non-empty object")


def _index_records(records: Any, label: str) -> dict[str, dict[str, Any]]:
    if not isinstance(records, list):
        raise ValueError(f"{label} replay must be a JSON array")
    indexed: dict[str, dict[str, Any]] = {}
    for index, record in enumerate(records):
        _validate_envelope(record, index, label)
        event_id = record["event_id"]
        if event_id in indexed:
            raise ValueError(f"{label} replay contains duplicate event_id: {event_id}")
        indexed[event_id] = record
    return indexed



def _payload_diff(before: dict[str, Any], after: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """Return deterministic JSON-Pointer-style payload key differences.

    Dictionaries are traversed recursively. Lists and scalar values are
    compared atomically at their containing path.
    """
    differences: dict[str, list[dict[str, Any]]] = {
        "added": [], "removed": [], "changed": [],
    }

    def escape(token: str) -> str:
        return token.replace("~", "~0").replace("/", "~1")

    def walk(old_value: Any, new_value: Any, path: str) -> None:
        if isinstance(old_value, dict) and isinstance(new_value, dict):
            old_keys, new_keys = set(old_value), set(new_value)
            for key in sorted(old_keys - new_keys):
                differences["removed"].append({
                    "path": f"{path}/{escape(key)}", "before": old_value[key],
                })
            for key in sorted(new_keys - old_keys):
                differences["added"].append({
                    "path": f"{path}/{escape(key)}", "after": new_value[key],
                })
            for key in sorted(old_keys & new_keys):
                walk(old_value[key], new_value[key], f"{path}/{escape(key)}")
            return
        if json.dumps(old_value, sort_keys=True, separators=(",", ":")) != json.dumps(
            new_value, sort_keys=True, separators=(",", ":")
        ):
            differences["changed"].append({
                "path": path or "/", "before": old_value, "after": new_value,
            })

    walk(before, after, "")
    for entries in differences.values():
        entries.sort(key=lambda item: item["path"])
    return differences

def compare_replays(before: list[dict[str, Any]], after: list[dict[str, Any]]) -> dict[str, Any]:
    """Return a deterministic event-ID keyed diff for two offline replay outputs."""
    old = _index_records(before, "before")
    new = _index_records(after, "after")
    old_ids, new_ids = set(old), set(new)
    shared_ids = old_ids & new_ids

    unchanged = []
    changed = []
    changed_field_counts: dict[str, int] = {}
    for event_id in sorted(shared_ids):
        old_record, new_record = old[event_id], new[event_id]
        if json.dumps(old_record, sort_keys=True, separators=(",", ":")) == json.dumps(
            new_record, sort_keys=True, separators=(",", ":")
        ):
            unchanged.append(event_id)
        else:
            changed_fields = [
                field for field in sorted(ALLOWED_FIELDS)
                if json.dumps(old_record[field], sort_keys=True, separators=(",", ":"))
                != json.dumps(new_record[field], sort_keys=True, separators=(",", ":"))
            ]
            for field in changed_fields:
                changed_field_counts[field] = changed_field_counts.get(field, 0) + 1
            changed.append({
                "event_id": event_id,
                "before": old_record,
                "after": new_record,
                "changed_fields": changed_fields,
                "payload_changes": _payload_diff(
                    old_record["payload"], new_record["payload"]
                ),
            })

    added_ids = sorted(new_ids - old_ids)
    removed_ids = sorted(old_ids - new_ids)
    return {
        "schema_version": "1.0",
        "result_kind": "OFFLINE_REPLAY_DIFF",
        "game_id": GAME_ID,
        "source_class": SOURCE_CLASS,
        "live_use_disposition": LIVE_DISPOSITION,
        "counts": {
            "before": len(old),
            "after": len(new),
            "unchanged": len(unchanged),
            "added": len(added_ids),
            "removed": len(removed_ids),
            "changed": len(changed),
        },
        "unchanged_event_ids": unchanged,
        "changed_field_counts": dict(sorted(changed_field_counts.items())),
        "added": [new[event_id] for event_id in added_ids],
        "removed": [old[event_id] for event_id in removed_ids],
        "changed": changed,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path, help="first normalized replay JSON array")
    parser.add_argument("after", type=Path, help="second normalized replay JSON array")
    parser.add_argument(
        "--fail-on-change",
        action="store_true",
        help="exit with status 1 when any events are added, removed, or changed",
    )
    args = parser.parse_args(argv)
    try:
        before = json.loads(args.before.read_text(encoding="utf-8"))
        after = json.loads(args.after.read_text(encoding="utf-8"))
        result = compare_replays(before, after)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"comparison error: {exc}", file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    if args.fail_on_change and any(
        result["counts"][category] for category in ("added", "removed", "changed")
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
