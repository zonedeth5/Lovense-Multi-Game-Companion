"""Offline-only projection of normalized Overwatch match lifecycle events.

This reducer does not connect to Overwolf, a game, the Lovense bridge, or
physical devices. It consumes only already-normalized offline events.

Event order is arrival order only. An optional source sequence is deliberately
not interpreted until a producer defines its monotonicity and scope.
"""

from dataclasses import dataclass, replace
from typing import Any

EXPECTED_SCHEMA_VERSION = "0.1"
MAX_PROCESSED_EVENT_IDS = 512
_ALLOWED_SOURCE_CLASSES = {"LOCAL_SIMULATION", "OFFLINE_ARTIFACT_ANALYSIS"}
_ALLOWED_LIVE_DISPOSITIONS = {"OFFLINE_ONLY", "LIVE_DISABLED"}
_READY_SOURCE_HEALTH = {"HEALTHY", "DEGRADED"}
_SUPPORTED_EVENT_TYPES = {"match.started", "match.ended"}


@dataclass(frozen=True)
class MatchLifecycleState:
    """Immutable state for one normalized Overwatch match stream."""

    status: str = "UNKNOWN"
    match_id: str | None = None
    processed_event_ids: tuple[str, ...] = ()
    last_event_id: str | None = None
    last_observed_at: str | None = None
    ordering_basis: str = "ARRIVAL_ORDER_ONLY"


@dataclass(frozen=True)
class MatchLifecycleTransition:
    """Result of reducing one event into a lifecycle state."""

    state: MatchLifecycleState
    disposition: str
    reason: str | None = None


def _remember_event(
    state: MatchLifecycleState,
    event_id: str,
    observed_at: str,
    *,
    status: str | None = None,
    match_id: str | None | object = ...,
) -> MatchLifecycleState:
    event_ids = (state.processed_event_ids + (event_id,))[-MAX_PROCESSED_EVENT_IDS:]
    changes: dict[str, Any] = {
        "processed_event_ids": event_ids,
        "last_event_id": event_id,
        "last_observed_at": observed_at,
    }
    if status is not None:
        changes["status"] = status
    if match_id is not ...:
        changes["match_id"] = match_id
    return replace(state, **changes)


def _abstain(state: MatchLifecycleState, reason: str) -> MatchLifecycleTransition:
    return MatchLifecycleTransition(state=state, disposition="ABSTAINED", reason=reason)


def _required_text(event: dict[str, Any], field: str) -> str:
    value = event.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _validate_event(
    state: MatchLifecycleState,
    event: dict[str, Any],
) -> tuple[str, str, str | None, str, str] | MatchLifecycleTransition:
    if not isinstance(state, MatchLifecycleState):
        raise TypeError("state must be a MatchLifecycleState")
    if not isinstance(event, dict):
        raise TypeError("event must be a dictionary")

    event_id = _required_text(event, "event_id")
    event_type = _required_text(event, "event_type")
    schema_version = _required_text(event, "schema_version")
    game_id = _required_text(event, "game_id")
    observed_at = _required_text(event, "observed_at")
    _required_text(event, "source_adapter")
    source_class = _required_text(event, "source_class")
    source_health = _required_text(event, "source_health")
    disposition = _required_text(event, "live_use_disposition")
    _required_text(event, "tos_risk_class")
    _required_text(event, "evidence_reference")

    if event_id in state.processed_event_ids:
        return MatchLifecycleTransition(state, "DUPLICATE_IGNORED", "DUPLICATE_EVENT_ID")
    if schema_version != EXPECTED_SCHEMA_VERSION:
        return _abstain(state, "UNSUPPORTED_SCHEMA_VERSION")
    if game_id != "overwatch_2":
        return _abstain(state, "WRONG_GAME_ID")
    if source_class not in _ALLOWED_SOURCE_CLASSES:
        return _abstain(state, "SOURCE_CLASS_NOT_ALLOWED_OFFLINE")
    if disposition not in _ALLOWED_LIVE_DISPOSITIONS:
        return _abstain(state, "LIVE_USE_NOT_ENABLED")
    if source_health not in _READY_SOURCE_HEALTH:
        return _abstain(state, "SOURCE_NOT_READY")
    if event_type not in _SUPPORTED_EVENT_TYPES:
        return _abstain(state, "UNSUPPORTED_EVENT_TYPE")

    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise ValueError("payload must be a dictionary")
    match_id_value = payload.get("match_id")
    if match_id_value is not None:
        if not isinstance(match_id_value, str) or not match_id_value.strip():
            raise ValueError("payload.match_id must be a non-empty string or null")
    return event_id, event_type, match_id_value, observed_at, source_health


def reduce_match_lifecycle(
    state: MatchLifecycleState,
    event: dict[str, Any],
) -> MatchLifecycleTransition:
    """Apply one normalized offline match event.

    Supported events are ``match.started`` and ``match.ended``. The function
    preserves UNKNOWN when source/game/policy gates are not satisfied or when
    match identity conflicts. Events without a match ID can form one initial
    start/end pair, but cannot distinguish a later match from a replay after
    that ID-less match has ended.
    """

    validated = _validate_event(state, event)
    if isinstance(validated, MatchLifecycleTransition):
        return validated

    event_id, event_type, incoming_match_id, observed_at, _source_health = validated

    if event_type == "match.started":
        if state.status == "ACTIVE":
            if state.match_id is not None and incoming_match_id == state.match_id:
                next_state = _remember_event(state, event_id, observed_at)
                return MatchLifecycleTransition(next_state, "DUPLICATE_IGNORED", "MATCH_ALREADY_ACTIVE")
            next_state = _remember_event(
                state, event_id, observed_at, status="UNKNOWN", match_id=None
            )
            return MatchLifecycleTransition(next_state, "ABSTAINED", "CONFLICTING_MATCH_START")

        if state.status == "ENDED":
            if state.match_id is not None and incoming_match_id == state.match_id:
                next_state = _remember_event(state, event_id, observed_at)
                return MatchLifecycleTransition(next_state, "DUPLICATE_IGNORED", "MATCH_ALREADY_ENDED")
            if state.match_id is None or incoming_match_id is None:
                next_state = _remember_event(
                    state, event_id, observed_at, status="UNKNOWN", match_id=None
                )
                return MatchLifecycleTransition(next_state, "ABSTAINED", "AMBIGUOUS_MATCH_ID")

        next_state = _remember_event(
            state, event_id, observed_at, status="ACTIVE", match_id=incoming_match_id
        )
        return MatchLifecycleTransition(next_state, "APPLIED")

    # match.ended
    if state.status == "ACTIVE":
        if state.match_id != incoming_match_id:
            next_state = _remember_event(
                state, event_id, observed_at, status="UNKNOWN", match_id=None
            )
            return MatchLifecycleTransition(next_state, "ABSTAINED", "MATCH_ID_MISMATCH")
        next_state = _remember_event(
            state, event_id, observed_at, status="ENDED", match_id=state.match_id
        )
        return MatchLifecycleTransition(next_state, "APPLIED")

    if state.status == "ENDED" and state.match_id == incoming_match_id:
        next_state = _remember_event(state, event_id, observed_at)
        return MatchLifecycleTransition(next_state, "DUPLICATE_IGNORED", "MATCH_ALREADY_ENDED")

    next_state = _remember_event(
        state, event_id, observed_at, status="UNKNOWN", match_id=None
    )
    return MatchLifecycleTransition(next_state, "ABSTAINED", "ORPHAN_MATCH_END")
