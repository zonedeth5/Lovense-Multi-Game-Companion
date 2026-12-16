"""Offline correlation of self-scoped combat candidates to an active OW2 round.

This deliberately correlates a combat batch only against the final active
match/round snapshot in a previously built session timeline. Every combat
candidate must have an explicit timeline_order later than the last lifecycle
entry and must carry matching match_id/round_id values. Historical interleaving
is not inferred. No player identity or raw payload is returned.
"""

from dataclasses import dataclass
from typing import Any, Iterable

try:
    from .combat_event_policy import classify_combat_event_candidate
    from .session_timeline import SessionTimeline
except ImportError:  # Supports PYTHONPATH=features test layout.
    from combat_event_policy import classify_combat_event_candidate
    from session_timeline import SessionTimeline

MAX_COMBAT_EVENTS = 10_000


@dataclass(frozen=True)
class CombatCorrelation:
    event_id: str
    event_type: str
    timeline_order: int
    disposition: str
    reason: str | None


@dataclass(frozen=True)
class CombatCorrelationBatch:
    results: tuple[CombatCorrelation, ...]
    disposition: str
    reason: str | None
    policy_status: str = "LIVE_DISABLED"


def _reject(reason: str) -> CombatCorrelationBatch:
    return CombatCorrelationBatch((), "REJECTED", reason)


def correlate_combat_candidates(
    timeline: SessionTimeline,
    events: Iterable[dict[str, Any]],
) -> CombatCorrelationBatch:
    """Correlate bounded self-scoped candidates to the timeline's active round.

    The timeline must have been successfully built and end with both match and
    round ACTIVE. Combat events must follow the timeline's maximum explicit
    order, have unique non-negative orders and event IDs, pass the existing
    offline combat policy gate, and match the active match/round IDs. Candidate
    events are never fed into reducers and cannot change lifecycle state.
    """
    if not isinstance(timeline, SessionTimeline):
        raise TypeError("timeline must be a SessionTimeline")
    if timeline.disposition != "APPLIED":
        return _reject("SESSION_TIMELINE_NOT_APPLIED")
    if timeline.match_state.status != "ACTIVE" or timeline.round_state.status != "ACTIVE":
        return _reject("NO_ACTIVE_MATCH_AND_ROUND")
    if timeline.match_state.match_id is None or timeline.round_state.match_id != timeline.match_state.match_id:
        return _reject("ACTIVE_SESSION_IDENTITY_INCONSISTENT")

    if isinstance(events, (str, bytes, dict)):
        raise TypeError("events must be an iterable of event dictionaries")

    batch: list[dict[str, Any]] = []
    for event in events:
        if len(batch) >= MAX_COMBAT_EVENTS:
            return _reject("COMBAT_EVENT_LIMIT_EXCEEDED")
        if not isinstance(event, dict):
            raise TypeError("each event must be a dictionary")
        batch.append(dict(event))

    if not batch:
        return CombatCorrelationBatch((), "APPLIED", None)

    orders: list[int] = []
    ids: list[str] = []
    last_lifecycle_order = max(
        (entry.timeline_order for entry in timeline.entries), default=-1
    )
    for event in batch:
        order = event.get("timeline_order")
        if isinstance(order, bool) or not isinstance(order, int) or order < 0:
            return _reject("MISSING_OR_INVALID_TIMELINE_ORDER")
        if order <= last_lifecycle_order:
            return _reject("COMBAT_EVENT_NOT_AFTER_SESSION_SNAPSHOT")
        orders.append(order)
        event_id = event.get("event_id")
        if not isinstance(event_id, str) or not event_id.strip():
            return _reject("MISSING_EVENT_ID")
        ids.append(event_id)

    if len(set(orders)) != len(orders):
        return _reject("DUPLICATE_TIMELINE_ORDER")
    if len(set(ids)) != len(ids):
        return _reject("DUPLICATE_EVENT_ID_IN_BATCH")

    results: list[CombatCorrelation] = []
    for event in sorted(batch, key=lambda item: item["timeline_order"]):
        candidate = classify_combat_event_candidate(event)
        reason = candidate.reason
        disposition = candidate.disposition

        payload = event.get("payload")
        if disposition == "OFFLINE_CANDIDATE":
            if not isinstance(payload, dict):
                return _reject("MALFORMED_COMBAT_PAYLOAD")
            if payload.get("match_id") != timeline.match_state.match_id:
                disposition, reason = "ABSTAINED", "COMBAT_MATCH_ID_MISMATCH"
            elif payload.get("round_id") != timeline.round_state.round_id:
                disposition, reason = "ABSTAINED", "COMBAT_ROUND_ID_MISMATCH"
            else:
                disposition, reason = "CORRELATED_OFFLINE", "SELF_SCOPE_AND_ACTIVE_ROUND_CONFIRMED"

        results.append(
            CombatCorrelation(
                event_id=candidate.event_id,
                event_type=candidate.event_type,
                timeline_order=event["timeline_order"],
                disposition=disposition,
                reason=reason,
            )
        )

    return CombatCorrelationBatch(tuple(results), "APPLIED", None)
