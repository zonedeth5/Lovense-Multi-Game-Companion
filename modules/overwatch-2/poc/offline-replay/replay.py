#!/usr/bin/env python3
"""Replay strictly synthetic Overwatch 2 event fixtures offline.

This module does not connect to a game, provider, network, bridge, or device.
Its output is a local simulation envelope and is permanently OFFLINE_ONLY.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

FIXTURE_VERSION = "1.0"
GAME_PROFILE = "overwatch_2"
EVENT_FIELDS = {
    "session.state_changed": {"state"},
    "match.context_updated": {"map", "mode", "queue_type"},
}


def _require_exact_keys(value: dict[str, Any], expected: set[str], label: str) -> None:
    missing = expected - value.keys()
    extra = value.keys() - expected
    if missing or extra:
        details = []
        if missing:
            details.append(f"missing {sorted(missing)}")
        if extra:
            details.append(f"unexpected {sorted(extra)}")
        raise ValueError(f"{label} has invalid fields: {', '.join(details)}")


def _validate_event(event: Any, index: int) -> None:
    label = f"events[{index}]"
    if not isinstance(event, dict):
        raise ValueError(f"{label} must be an object")
    _require_exact_keys(
        event,
        {"event_id", "event_type", "sequence", "observed_at", "payload"},
        label,
    )
    if not isinstance(event["event_id"], str) or not event["event_id"].strip():
        raise ValueError(f"{label}.event_id must be a non-empty string")
    if not isinstance(event["event_type"], str):
        raise ValueError(f"{label}.event_type must be a string")
    if event["event_type"] not in EVENT_FIELDS:
        raise ValueError(f"unsupported event_type: {event['event_type']!r}")
    if type(event["sequence"]) is not int or event["sequence"] < 0:
        raise ValueError(f"{label}.sequence must be a non-negative integer")
    if not isinstance(event["observed_at"], str):
        raise ValueError(f"{label}.observed_at must be an ISO-8601 string")
    try:
        observed = datetime.fromisoformat(event["observed_at"].replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{label}.observed_at must be a valid ISO-8601 timestamp") from exc
    if observed.tzinfo is None or observed.utcoffset() is None:
        raise ValueError(f"{label}.observed_at must be timezone-aware")
    payload = event["payload"]
    if not isinstance(payload, dict):
        raise ValueError(f"{label}.payload must be an object")
    allowed = EVENT_FIELDS[event["event_type"]]
    extra = payload.keys() - allowed
    if extra:
        raise ValueError(f"unsupported payload fields: {sorted(extra)}")
    if not payload:
        raise ValueError(f"{label}.payload must not be empty")
    if any(not isinstance(key, str) or not isinstance(value, str) or not value.strip()
           for key, value in payload.items()):
        raise ValueError(f"{label}.payload values must be non-empty strings")


def replay_fixture(fixture: dict[str, Any]) -> list[dict[str, Any]]:
    """Validate and normalize a synthetic fixture into deterministic envelopes."""
    if not isinstance(fixture, dict):
        raise ValueError("fixture must be an object")
    _require_exact_keys(fixture, {"fixture_version", "game_profile", "events"}, "fixture")
    if fixture["fixture_version"] != FIXTURE_VERSION:
        raise ValueError(f"fixture_version must be {FIXTURE_VERSION}")
    if fixture["game_profile"] != GAME_PROFILE:
        raise ValueError(f"game_profile must be {GAME_PROFILE}")
    if not isinstance(fixture["events"], list):
        raise ValueError("events must be a list")

    emitted: list[dict[str, Any]] = []
    seen: dict[str, str] = {}
    last_sequence = -1
    for index, event in enumerate(fixture["events"]):
        _validate_event(event, index)
        event_id = event["event_id"]
        canonical = json.dumps(event, sort_keys=True, separators=(",", ":"))
        if event_id in seen:
            if seen[event_id] != canonical:
                raise ValueError(f"conflicting duplicate event_id: {event_id}")
            continue
        if event["sequence"] <= last_sequence:
            raise ValueError("sequence must increase across unique events")
        seen[event_id] = canonical
        last_sequence = event["sequence"]
        payload = dict(event["payload"])
        emitted.append({
            "schema_version": "0.1",
            "event_id": event_id,
            "event_type": event["event_type"],
            "source_adapter": "synthetic_fixture_replay",
            "source_class": "LOCAL_SIMULATION",
            "game_id": GAME_PROFILE,
            "game_mode": payload.get("mode"),
            "observed_at": event["observed_at"],
            "event_time_estimate": None,
            "sequence": event["sequence"],
            "evidence_reference": f"synthetic://fixture/{event_id}",
            "source_health": "UNKNOWN",
            "live_use_disposition": "OFFLINE_ONLY",
            "payload": payload,
        })
    return emitted


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path, help="path to a synthetic fixture JSON file")
    args = parser.parse_args(argv)
    try:
        fixture = json.loads(args.fixture.read_text(encoding="utf-8"))
        result = replay_fixture(fixture)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"replay error: {exc}", file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
