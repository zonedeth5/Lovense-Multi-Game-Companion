"""Deterministic offline timeline for normalized Overwatch match/round events.

The caller supplies a unique non-negative timeline_order for every event.
This is an explicit fixture/replay ordering contract, not a claim that a live
provider exposes a trustworthy sequence. Missing or duplicate order values
reject the entire batch rather than guessing from timestamps or input order.
"""

from dataclasses import dataclass
from typing import Any, Iterable

try:
    from .round_lifecycle import RoundLifecycleState, reduce_round_lifecycle
    from .session_lifecycle import MatchLifecycleState, reduce_match_lifecycle
except ImportError:  # Supports the repository's PYTHONPATH=features test layout.
    from round_lifecycle import RoundLifecycleState, reduce_round_lifecycle
    from session_lifecycle import MatchLifecycleState, reduce_match_lifecycle

MAX_TIMELINE_EVENTS = 10_000
_SUPPORTED_EVENT_TYPES = {
    "match.started", "match.ended", "round.started", "round.ended"
}


@dataclass(frozen=True)
class TimelineEntry:
    """Minimal per-event outcome; raw event payloads are never retained."""

    timeline_order: int
    event_id: str
    event_type: str
    disposition: str
    reason: str | None
    match_status: str
    round_status: str


@dataclass(frozen=True)
class SessionTimeline:
    """Aggregate result of replaying one explicitly ordered offline batch."""

    entries: tuple[TimelineEntry, ...]
    match_state: MatchLifecycleState
    round_state: RoundLifecycleState
    disposition: str
    reason: str | None
    policy_status: str = "LIVE_DISABLED"


def _reject(reason: str) -> SessionTimeline:
    return SessionTimeline(
        entries=(),
        match_state=MatchLifecycleState(),
        round_state=RoundLifecycleState(),
        disposition="REJECTED",
        reason=reason,
    )


def build_session_timeline(events: Iterable[dict[str, Any]]) -> SessionTimeline:
    """Replay bounded normalized events in caller-declared timeline order.

    The batch is validated before reducers run. Events must carry a unique,
    non-negative integer timeline_order. The value is defined by this offline
    replay contract; timestamps and source sequence fields are ignored. Round
    events are accepted only while their identified match is active. A match
    boundary resets round state. Any unsupported event rejects the batch.
    Reducer-level abstentions are retained as timeline entries.
    """
    if isinstance(events, (str, bytes, dict)):
        raise TypeError("events must be an iterable of event dictionaries")

    batch: list[dict[str, Any]] = []
    for event in events:
        if len(batch) >= MAX_TIMELINE_EVENTS:
            return _reject("TIMELINE_EVENT_LIMIT_EXCEEDED")
        if not isinstance(event, dict):
            raise TypeError("each event must be a dictionary")
        batch.append(dict(event))

    if not batch:
        return SessionTimeline(
            entries=(),
            match_state=MatchLifecycleState(),
            round_state=RoundLifecycleState(),
            disposition="APPLIED",
            reason=None,
        )

    orders: list[int] = []
    for event in batch:
        order = event.get("timeline_order")
        if isinstance(order, bool) or not isinstance(order, int) or order < 0:
            return _reject("MISSING_OR_INVALID_TIMELINE_ORDER")
        orders.append(order)
        event_type = event.get("event_type")
        if not isinstance(event_type, str) or event_type not in _SUPPORTED_EVENT_TYPES:
            return _reject("UNSUPPORTED_EVENT_TYPE")
        event_id = event.get("event_id")
        if not isinstance(event_id, str) or not event_id.strip():
            return _reject("MISSING_EVENT_ID")

    if len(set(orders)) != len(orders):
        return _reject("DUPLICATE_TIMELINE_ORDER")
    event_ids = [event["event_id"] for event in batch]
    if len(set(event_ids)) != len(event_ids):
        return _reject("DUPLICATE_EVENT_ID_IN_BATCH")

    ordered = sorted(batch, key=lambda item: item["timeline_order"])
    match_state = MatchLifecycleState()
    round_state = RoundLifecycleState()
    entries: list[TimelineEntry] = []

    for event in ordered:
        event_type = event["event_type"]
        if event_type in {"match.started", "match.ended"}:
            previous_match_id = match_state.match_id
            transition = reduce_match_lifecycle(match_state, event)
            match_state = transition.state

            if event_type == "match.started":
                payload = event.get("payload")
                incoming = payload.get("match_id") if isinstance(payload, dict) else None
                if match_state.status == "ACTIVE" and incoming != previous_match_id:
                    round_state = RoundLifecycleState()
            elif event_type == "match.ended" and match_state.status == "ENDED":
                round_state = RoundLifecycleState()

            disposition, reason = transition.disposition, transition.reason
        else:
            payload = event.get("payload")
            incoming_match_id = payload.get("match_id") if isinstance(payload, dict) else None
            if match_state.status != "ACTIVE":
                disposition, reason = "ABSTAINED", "ROUND_WITHOUT_ACTIVE_MATCH"
            elif match_state.match_id is None or incoming_match_id != match_state.match_id:
                disposition, reason = "ABSTAINED", "ROUND_MATCH_ID_MISMATCH"
            else:
                transition = reduce_round_lifecycle(round_state, event)
                round_state = transition.state
                disposition, reason = transition.disposition, transition.reason

        entries.append(
            TimelineEntry(
                timeline_order=event["timeline_order"],
                event_id=event["event_id"],
                event_type=event_type,
                disposition=disposition,
                reason=reason,
                match_status=match_state.status,
                round_status=round_state.status,
            )
        )

    return SessionTimeline(
        entries=tuple(entries),
        match_state=match_state,
        round_state=round_state,
        disposition="APPLIED",
        reason=None,
    )
