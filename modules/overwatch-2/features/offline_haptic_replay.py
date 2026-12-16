"""End-to-end aggregate-only offline OW2 haptic replay pipeline.

This composes existing lifecycle, correlation, mapping, and queue components.
Combat events are correlated only against the final active match/round snapshot;
all combat orders must therefore follow the last lifecycle order. No raw input,
identity, bridge command, network operation, wall-clock schedule, or device
action is returned or performed.
"""

from dataclasses import dataclass
from typing import Any, Iterable

try:
    from .session_timeline import MAX_TIMELINE_EVENTS, build_session_timeline
    from .combat_event_correlation import MAX_COMBAT_EVENTS, correlate_combat_candidates
    from .haptic_intent_mapping import map_correlated_events_to_haptic_intents
    from .intent_queue_simulator import simulate_intent_queue
except ImportError:  # Supports PYTHONPATH=features test layout.
    from session_timeline import MAX_TIMELINE_EVENTS, build_session_timeline
    from combat_event_correlation import MAX_COMBAT_EVENTS, correlate_combat_candidates
    from haptic_intent_mapping import map_correlated_events_to_haptic_intents
    from intent_queue_simulator import simulate_intent_queue

MAX_REPLAY_EVENTS = min(MAX_TIMELINE_EVENTS, MAX_COMBAT_EVENTS)


@dataclass(frozen=True)
class ReplayStage:
    status: str
    reason: str | None


@dataclass(frozen=True)
class OfflineHapticReplayReport:
    """Aggregate-only report; contains no event IDs or input payload values."""

    disposition: str
    reason: str | None
    policy_status: str
    lifecycle: ReplayStage
    correlation: ReplayStage
    mapping: ReplayStage
    queue: ReplayStage
    lifecycle_events_seen: int
    lifecycle_events_applied: int
    lifecycle_events_abstained: int
    combat_events_seen: int
    combat_events_correlated: int
    combat_events_excluded: int
    combat_events_abstained: int
    intents_proposed: int
    intents_simulated: int
    intents_duplicate_ignored: int
    intents_overflowed: int


def _stage(status: str, reason: str | None = None) -> ReplayStage:
    return ReplayStage(status, reason)


def _report(
    *,
    disposition: str,
    reason: str | None,
    lifecycle: ReplayStage,
    correlation: ReplayStage,
    mapping: ReplayStage,
    queue: ReplayStage,
    lifecycle_seen: int = 0,
    lifecycle_applied: int = 0,
    lifecycle_abstained: int = 0,
    combat_seen: int = 0,
    combat_correlated: int = 0,
    combat_excluded: int = 0,
    combat_abstained: int = 0,
    intents_proposed: int = 0,
    intents_simulated: int = 0,
    intents_duplicates: int = 0,
    intents_overflowed: int = 0,
) -> OfflineHapticReplayReport:
    return OfflineHapticReplayReport(
        disposition, reason, "LIVE_DISABLED", lifecycle, correlation, mapping, queue,
        lifecycle_seen, lifecycle_applied, lifecycle_abstained,
        combat_seen, combat_correlated, combat_excluded, combat_abstained,
        intents_proposed, intents_simulated, intents_duplicates, intents_overflowed,
    )


def _materialize(events: Iterable[dict[str, Any]], label: str) -> list[dict[str, Any]]:
    if isinstance(events, (str, bytes, dict)):
        raise TypeError(f"{label} must be an iterable of event dictionaries")
    result: list[dict[str, Any]] = []
    for event in events:
        if len(result) >= MAX_REPLAY_EVENTS:
            raise ValueError("REPLAY_EVENT_LIMIT_EXCEEDED")
        if not isinstance(event, dict):
            raise TypeError(f"each {label} event must be a dictionary")
        result.append(dict(event))
    return result


def run_offline_haptic_replay(
    lifecycle_events: Iterable[dict[str, Any]],
    combat_events: Iterable[dict[str, Any]],
    *,
    queue_capacity: int = 32,
    cooldown_ticks: int = 1,
) -> OfflineHapticReplayReport:
    """Run a bounded offline replay and return only aggregate stage results.

    The lifecycle and combat iterables are consumed once and copied. Their
    combined event count is bounded to 10,000. The lifecycle stage must be
    applied and end with an active match and round for correlation to proceed.
    Per-event correlation exclusions/abstentions are counted, never surfaced.
    """
    lifecycle_batch = _materialize(lifecycle_events, "lifecycle_events")
    combat_batch = _materialize(combat_events, "combat_events")
    if len(lifecycle_batch) + len(combat_batch) > MAX_REPLAY_EVENTS:
        return _report(
            disposition="REJECTED", reason="REPLAY_EVENT_LIMIT_EXCEEDED",
            lifecycle=_stage("NOT_RUN"), correlation=_stage("NOT_RUN"),
            mapping=_stage("NOT_RUN"), queue=_stage("NOT_RUN"),
        )

    timeline = build_session_timeline(lifecycle_batch)
    lifecycle_applied = sum(entry.disposition in {"APPLIED", "DUPLICATE_IGNORED"} for entry in timeline.entries)
    lifecycle_abstained = sum(entry.disposition in {"ABSTAINED", "UNKNOWN"} for entry in timeline.entries)
    lifecycle_stage = _stage(timeline.disposition, timeline.reason)
    if timeline.disposition != "APPLIED":
        return _report(
            disposition="REJECTED", reason="LIFECYCLE_STAGE_FAILED",
            lifecycle=lifecycle_stage, correlation=_stage("NOT_RUN"),
            mapping=_stage("NOT_RUN"), queue=_stage("NOT_RUN"),
            lifecycle_seen=len(lifecycle_batch), lifecycle_applied=lifecycle_applied,
            lifecycle_abstained=lifecycle_abstained, combat_seen=len(combat_batch),
        )

    correlation = correlate_combat_candidates(timeline, combat_batch)
    correlation_stage = _stage(correlation.disposition, correlation.reason)
    if correlation.disposition != "APPLIED":
        return _report(
            disposition="REJECTED", reason="CORRELATION_STAGE_FAILED",
            lifecycle=lifecycle_stage, correlation=correlation_stage,
            mapping=_stage("NOT_RUN"), queue=_stage("NOT_RUN"),
            lifecycle_seen=len(lifecycle_batch), lifecycle_applied=lifecycle_applied,
            lifecycle_abstained=lifecycle_abstained, combat_seen=len(combat_batch),
        )

    correlated = sum(item.disposition == "CORRELATED_OFFLINE" for item in correlation.results)
    excluded = sum(item.disposition == "EXCLUDED" for item in correlation.results)
    abstained = sum(item.disposition == "ABSTAINED" for item in correlation.results)

    intents = map_correlated_events_to_haptic_intents(correlation, combat_batch)
    mapping_stage = _stage(intents.disposition, intents.reason)
    if intents.disposition != "APPLIED":
        return _report(
            disposition="REJECTED", reason="MAPPING_STAGE_FAILED",
            lifecycle=lifecycle_stage, correlation=correlation_stage,
            mapping=mapping_stage, queue=_stage("NOT_RUN"),
            lifecycle_seen=len(lifecycle_batch), lifecycle_applied=lifecycle_applied,
            lifecycle_abstained=lifecycle_abstained, combat_seen=len(combat_batch),
            combat_correlated=correlated, combat_excluded=excluded,
            combat_abstained=abstained,
        )

    try:
        simulation = simulate_intent_queue(
            intents, queue_capacity=queue_capacity, cooldown_ticks=cooldown_ticks
        )
    except (TypeError, ValueError):
        simulation = None
    if simulation is None:
        queue_stage = _stage("REJECTED", "INVALID_QUEUE_CONFIGURATION")
    else:
        queue_stage = _stage(simulation.disposition, simulation.reason)
    if simulation is None or simulation.disposition != "APPLIED":
        return _report(
            disposition="REJECTED", reason="QUEUE_STAGE_FAILED",
            lifecycle=lifecycle_stage, correlation=correlation_stage,
            mapping=mapping_stage, queue=queue_stage,
            lifecycle_seen=len(lifecycle_batch), lifecycle_applied=lifecycle_applied,
            lifecycle_abstained=lifecycle_abstained, combat_seen=len(combat_batch),
            combat_correlated=correlated, combat_excluded=excluded,
            combat_abstained=abstained, intents_proposed=len(intents.intents),
        )

    return _report(
        disposition="APPLIED", reason=None,
        lifecycle=lifecycle_stage, correlation=correlation_stage,
        mapping=mapping_stage, queue=queue_stage,
        lifecycle_seen=len(lifecycle_batch), lifecycle_applied=lifecycle_applied,
        lifecycle_abstained=lifecycle_abstained, combat_seen=len(combat_batch),
        combat_correlated=correlated, combat_excluded=excluded,
        combat_abstained=abstained, intents_proposed=len(intents.intents),
        intents_simulated=simulation.simulated_count,
        intents_duplicates=simulation.duplicate_count,
        intents_overflowed=simulation.overflow_count,
    )
