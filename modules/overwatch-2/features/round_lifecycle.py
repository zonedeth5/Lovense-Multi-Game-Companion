"""Offline-only reducer for normalized Overwatch round lifecycle events.

The event names and payload keys are a synthetic normalized contract, not a
claim about a current provider payload or retail-client capability.
"""

from dataclasses import dataclass, replace
from typing import Any

EXPECTED_SCHEMA_VERSION = "0.1"
MAX_PROCESSED_EVENT_IDS = 512
_ALLOWED_SOURCE_CLASSES = {"LOCAL_SIMULATION", "OFFLINE_ARTIFACT_ANALYSIS"}
_ALLOWED_LIVE_DISPOSITIONS = {"OFFLINE_ONLY", "LIVE_DISABLED"}
_READY_SOURCE_HEALTH = {"HEALTHY", "DEGRADED"}
_SUPPORTED_EVENT_TYPES = {"round.started", "round.ended"}


@dataclass(frozen=True)
class RoundLifecycleState:
    """Immutable state for one explicitly identified match round."""

    status: str = "UNKNOWN"
    match_id: str | None = None
    round_id: str | None = None
    processed_event_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class RoundLifecycleTransition:
    """Result of applying one normalized offline round event."""

    state: RoundLifecycleState
    disposition: str
    reason: str | None = None


def _required_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _abstain(state: RoundLifecycleState, reason: str) -> RoundLifecycleTransition:
    return RoundLifecycleTransition(state, "ABSTAINED", reason)


def _remember(
    state: RoundLifecycleState,
    event_id: str,
    *,
    status: str,
    match_id: str,
    round_id: str,
) -> RoundLifecycleState:
    ids = (state.processed_event_ids + (event_id,))[-MAX_PROCESSED_EVENT_IDS:]
    return replace(
        state,
        status=status,
        match_id=match_id,
        round_id=round_id,
        processed_event_ids=ids,
    )


def reduce_round_lifecycle(
    state: RoundLifecycleState,
    event: dict[str, Any],
) -> RoundLifecycleTransition:
    """Reduce one round.started/round.ended event in arrival order.

    Both match_id and round_id are required to avoid conflating rounds when a
    source does not provide sufficient identity. Mismatches and orphan ends
    abstain while preserving the prior state. No timestamp or sequence ordering
    is inferred. Recent event IDs are retained for bounded idempotency.
    """
    if not isinstance(state, RoundLifecycleState):
        raise TypeError("state must be a RoundLifecycleState")
    if not isinstance(event, dict):
        raise TypeError("event must be a dictionary")

    event_id = _required_text(event.get("event_id"), "event_id")
    event_type = _required_text(event.get("event_type"), "event_type")
    schema_version = _required_text(event.get("schema_version"), "schema_version")
    game_id = _required_text(event.get("game_id"), "game_id")
    source_class = _required_text(event.get("source_class"), "source_class")
    source_health = _required_text(event.get("source_health"), "source_health")
    disposition = _required_text(event.get("live_use_disposition"), "live_use_disposition")
    _required_text(event.get("source_adapter"), "source_adapter")
    _required_text(event.get("observed_at"), "observed_at")
    _required_text(event.get("evidence_reference"), "evidence_reference")
    _required_text(event.get("tos_risk_class"), "tos_risk_class")

    if event_id in state.processed_event_ids:
        return RoundLifecycleTransition(state, "DUPLICATE_IGNORED", "DUPLICATE_EVENT_ID")
    if schema_version != EXPECTED_SCHEMA_VERSION:
        return _abstain(state, "UNSUPPORTED_SCHEMA_VERSION")
    if game_id != "overwatch_2":
        return _abstain(state, "WRONG_GAME_ID")
    if source_class not in _ALLOWED_SOURCE_CLASSES:
        return _abstain(state, "SOURCE_CLASS_NOT_ALLOWED_OFFLINE")
    if source_health not in _READY_SOURCE_HEALTH:
        return _abstain(state, "SOURCE_NOT_READY")
    if disposition not in _ALLOWED_LIVE_DISPOSITIONS:
        return _abstain(state, "LIVE_USE_NOT_ENABLED")
    if event_type not in _SUPPORTED_EVENT_TYPES:
        return _abstain(state, "UNSUPPORTED_EVENT_TYPE")

    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise ValueError("payload must be a dictionary")
    match_id = _required_text(payload.get("match_id"), "payload.match_id")
    round_id = _required_text(payload.get("round_id"), "payload.round_id")

    if event_type == "round.started":
        if state.status == "ACTIVE":
            if state.match_id == match_id and state.round_id == round_id:
                next_state = replace(
                    state,
                    processed_event_ids=(
                        state.processed_event_ids + (event_id,)
                    )[-MAX_PROCESSED_EVENT_IDS:],
                )
                return RoundLifecycleTransition(
                    next_state, "DUPLICATE_IGNORED", "ROUND_ALREADY_ACTIVE"
                )
            return _abstain(state, "CONFLICTING_ROUND_START")
        if state.status == "ENDED" and state.match_id == match_id and state.round_id == round_id:
            next_state = replace(
                state,
                processed_event_ids=(
                    state.processed_event_ids + (event_id,)
                )[-MAX_PROCESSED_EVENT_IDS:],
            )
            return RoundLifecycleTransition(
                next_state, "DUPLICATE_IGNORED", "ROUND_ALREADY_ENDED"
            )
        next_state = _remember(
            state, event_id, status="ACTIVE", match_id=match_id, round_id=round_id
        )
        return RoundLifecycleTransition(next_state, "APPLIED")

    if state.status != "ACTIVE":
        return _abstain(state, "ORPHAN_ROUND_END")
    if state.match_id != match_id or state.round_id != round_id:
        return _abstain(state, "ROUND_IDENTITY_MISMATCH")

    next_state = _remember(
        state, event_id, status="ENDED", match_id=match_id, round_id=round_id
    )
    return RoundLifecycleTransition(next_state, "APPLIED")
