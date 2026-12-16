"""Offline mapping from correlated self-events to abstract haptic intents.

This module emits declarative, non-executable intent tokens only. It has no
device, bridge, network, timing loop, or actuator dependency. It accepts only
events that were already correlated to an active offline match/round and
re-validates the normalized event's self-scope policy before mapping.
"""

from dataclasses import dataclass
from typing import Any, Iterable

try:
    from .combat_event_policy import classify_combat_event_candidate
    from .combat_event_correlation import CombatCorrelationBatch
except ImportError:  # Supports PYTHONPATH=features test layout.
    from combat_event_policy import classify_combat_event_candidate
    from combat_event_correlation import CombatCorrelationBatch

MAX_INTENT_EVENTS = 10_000

# Abstract profile identifiers, not device commands or hardware parameters.
_INTENT_PROFILES = {
    "combat.kill": ("OW2_KILL_CONFIRM", "MEDIUM", 180),
    "combat.assist": ("OW2_ASSIST_CONFIRM", "LOW", 120),
    "combat.death": ("OW2_DEATH_NOTICE", "LOW", 240),
}


@dataclass(frozen=True)
class HapticIntent:
    """A non-executable abstract intent; contains no recipient/device address."""

    event_id: str
    event_type: str
    timeline_order: int
    profile: str
    intensity_class: str
    duration_ms: int
    disposition: str = "PROPOSED_OFFLINE_ONLY"


@dataclass(frozen=True)
class HapticIntentBatch:
    """Bounded output of the offline event-to-intent mapping stage."""

    intents: tuple[HapticIntent, ...]
    disposition: str
    reason: str | None
    policy_status: str = "LIVE_DISABLED"


def _reject(reason: str) -> HapticIntentBatch:
    return HapticIntentBatch((), "REJECTED", reason)


def map_correlated_events_to_haptic_intents(
    correlation: CombatCorrelationBatch,
    events: Iterable[dict[str, Any]],
) -> HapticIntentBatch:
    """Map correlated self-events to fixed abstract profiles.

    The event batch must correspond exactly to the correlation result by
    event_id, event_type, and timeline_order. Only CORRELATED_OFFLINE outcomes
    produce intents. Any changed/missing/duplicate event metadata rejects the
    whole batch. Other or abstained candidates are safely skipped. This
    function never schedules, transmits, or executes an intent.
    """
    if not isinstance(correlation, CombatCorrelationBatch):
        raise TypeError("correlation must be a CombatCorrelationBatch")
    if correlation.disposition != "APPLIED":
        return _reject("COMBAT_CORRELATION_NOT_APPLIED")
    if correlation.policy_status != "LIVE_DISABLED":
        return _reject("CORRELATION_POLICY_STATUS_NOT_LIVE_DISABLED")

    if isinstance(events, (str, bytes, dict)):
        raise TypeError("events must be an iterable of event dictionaries")

    batch: list[dict[str, Any]] = []
    for event in events:
        if len(batch) >= MAX_INTENT_EVENTS:
            return _reject("HAPTIC_INTENT_EVENT_LIMIT_EXCEEDED")
        if not isinstance(event, dict):
            raise TypeError("each event must be a dictionary")
        batch.append(dict(event))

    if len(batch) != len(correlation.results):
        return _reject("CORRELATION_EVENT_COUNT_MISMATCH")

    event_ids = [event.get("event_id") for event in batch]
    if any(not isinstance(value, str) or not value.strip() for value in event_ids):
        return _reject("MISSING_EVENT_ID")
    if len(set(event_ids)) != len(event_ids):
        return _reject("DUPLICATE_EVENT_ID_IN_BATCH")

    by_id = {event["event_id"]: event for event in batch}
    if len(by_id) != len(correlation.results):
        return _reject("CORRELATION_EVENT_ID_MISMATCH")

    intents: list[HapticIntent] = []
    for result in correlation.results:
        event = by_id.get(result.event_id)
        if event is None:
            return _reject("CORRELATION_EVENT_ID_MISMATCH")
        if event.get("event_type") != result.event_type:
            return _reject("CORRELATION_EVENT_TYPE_MISMATCH")
        if event.get("timeline_order") != result.timeline_order:
            return _reject("CORRELATION_EVENT_ORDER_MISMATCH")

        if result.disposition != "CORRELATED_OFFLINE":
            continue

        candidate = classify_combat_event_candidate(event)
        if candidate.disposition != "OFFLINE_CANDIDATE":
            return _reject("SELF_SCOPE_POLICY_REVALIDATION_FAILED")

        profile = _INTENT_PROFILES.get(result.event_type)
        if profile is None:
            return _reject("NO_ABSTRACT_PROFILE_FOR_EVENT")
        profile_id, intensity_class, duration_ms = profile
        intents.append(
            HapticIntent(
                event_id=result.event_id,
                event_type=result.event_type,
                timeline_order=result.timeline_order,
                profile=profile_id,
                intensity_class=intensity_class,
                duration_ms=duration_ms,
            )
        )

    return HapticIntentBatch(tuple(intents), "APPLIED", None)
