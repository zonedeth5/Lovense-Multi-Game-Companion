#!/usr/bin/env python3
"""Deterministic, offline-only reducer for synthetic Overwatch 2 session events.

The reducer produces session state only. It has no bridge, device, network,
provider, or command interface.
"""
from __future__ import annotations

import json
from typing import Any

GAME_ID = "overwatch_2"
SOURCE_CLASS = "LOCAL_SIMULATION"
LIVE_DISPOSITION = "OFFLINE_ONLY"

STATE_TO_STATUS = {
    "MATCH_STARTED": "ACTIVE",
    "MATCH_PAUSED": "PAUSED",
    "MATCH_RESUMED": "ACTIVE",
    "MATCH_ENDED": "ENDED",
    "LOBBY": "NOT_IN_MATCH",
    "MENU": "NOT_IN_MATCH",
}

ALLOWED_TRANSITIONS = {
    "UNKNOWN": {"ACTIVE", "PAUSED", "ENDED", "NOT_IN_MATCH"},
    "ACTIVE": {"PAUSED", "ENDED", "NOT_IN_MATCH"},
    "PAUSED": {"ACTIVE", "ENDED", "NOT_IN_MATCH"},
    "ENDED": {"ACTIVE", "NOT_IN_MATCH"},
    "NOT_IN_MATCH": {"ACTIVE", "NOT_IN_MATCH"},
    # A new explicit state anchor can re-synchronize a degraded reducer.
    "DEGRADED": {"ACTIVE", "ENDED", "NOT_IN_MATCH"},
}

CONTEXT_FIELDS = {"map", "mode", "queue_type"}


def _degrade(state: dict[str, Any], diagnostic: str, unknown_state: str | None = None) -> None:
    state["session_status"] = "DEGRADED"
    state["health"] = "DEGRADED"
    if diagnostic not in state["diagnostics"]:
        state["diagnostics"].append(diagnostic)
    if unknown_state is not None:
        state["unknown_source_state"] = unknown_state


def _validate_envelope(event: Any, index: int) -> None:
    label = f"events[{index}]"
    if not isinstance(event, dict):
        raise ValueError(f"{label} must be an object")
    required = {
        "schema_version", "event_id", "event_type", "source_class",
        "game_id", "live_use_disposition", "sequence", "payload",
    }
    missing = required - event.keys()
    if missing:
        raise ValueError(f"{label} missing fields: {sorted(missing)}")
    if event["schema_version"] != "0.1":
        raise ValueError(f"{label} schema_version must be 0.1")
    if event["source_class"] != SOURCE_CLASS:
        raise ValueError(f"{label} source_class must be LOCAL_SIMULATION")
    if event["live_use_disposition"] != LIVE_DISPOSITION:
        raise ValueError(f"{label} live_use_disposition must be OFFLINE_ONLY")
    if event["game_id"] != GAME_ID:
        raise ValueError(f"{label} game_id must be overwatch_2")
    if not isinstance(event["event_id"], str) or not event["event_id"].strip():
        raise ValueError(f"{label} event_id must be a non-empty string")
    if not isinstance(event["event_type"], str):
        raise ValueError(f"{label} event_type must be a string")
    if type(event["sequence"]) is not int or event["sequence"] < 0:
        raise ValueError(f"{label} sequence must be a non-negative integer")
    if not isinstance(event["payload"], dict):
        raise ValueError(f"{label} payload must be an object")


def reduce_lifecycle(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Reduce ordered normalized simulation envelopes into a session snapshot.

    Unknown event semantics, conflicting IDs, invalid transitions, and sequence
    regressions degrade the result rather than inventing a confident state.
    Non-simulation or non-Overwatch envelopes are rejected outright.
    """
    if not isinstance(events, list):
        raise ValueError("events must be a list")

    state: dict[str, Any] = {
        "result_kind": "SESSION_STATE_ONLY",
        "schema_version": "0.1",
        "game_id": GAME_ID,
        "source_class": SOURCE_CLASS,
        "live_use_disposition": LIVE_DISPOSITION,
        "session_status": "UNKNOWN",
        "health": "UNKNOWN",
        "last_confirmed_session_status": "UNKNOWN",
        "unknown_source_state": None,
        "context": {"map": None, "mode": None, "queue_type": None},
        "last_sequence": None,
        "last_event_id": None,
        "processed_event_count": 0,
        "diagnostics": [],
    }
    seen: dict[str, str] = {}

    for index, event in enumerate(events):
        _validate_envelope(event, index)
        event_id = event["event_id"]
        canonical = json.dumps(event, sort_keys=True, separators=(",", ":"))

        if event_id in seen:
            if seen[event_id] == canonical:
                continue
            _degrade(state, "CONFLICTING_DUPLICATE_EVENT_ID")
            continue

        last_sequence = state["last_sequence"]
        if last_sequence is not None and event["sequence"] <= last_sequence:
            _degrade(state, "SEQUENCE_REGRESSION")
            continue

        seen[event_id] = canonical
        state["last_sequence"] = event["sequence"]
        state["last_event_id"] = event_id
        state["processed_event_count"] += 1

        event_type = event["event_type"]
        payload = event["payload"]

        if event_type == "session.state_changed":
            if set(payload) != {"state"} or not isinstance(payload.get("state"), str) or not payload["state"].strip():
                _degrade(state, "INVALID_SESSION_STATE_PAYLOAD")
                continue

            source_state = payload["state"]
            target = STATE_TO_STATUS.get(source_state)
            if target is None:
                _degrade(state, "UNKNOWN_SESSION_STATE", source_state)
                continue

            current = "DEGRADED" if state["health"] == "DEGRADED" else state["last_confirmed_session_status"]
            if target not in ALLOWED_TRANSITIONS[current]:
                _degrade(state, "INVALID_STATE_TRANSITION")
                continue

            state["session_status"] = target
            state["last_confirmed_session_status"] = target
            state["health"] = "HEALTHY"
            state["unknown_source_state"] = None

        elif event_type == "match.context_updated":
            if not payload or payload.keys() - CONTEXT_FIELDS:
                _degrade(state, "UNSUPPORTED_CONTEXT_FIELDS")
                continue
            if any(not isinstance(value, str) or not value.strip() for value in payload.values()):
                _degrade(state, "INVALID_CONTEXT_VALUE")
                continue
            state["context"].update(payload)

        else:
            _degrade(state, "UNSUPPORTED_EVENT_TYPE")

    return state
