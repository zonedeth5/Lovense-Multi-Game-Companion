"""Deterministic offline simulator for abstract haptic intent queues.

The simulator models logical ticks only. It never sleeps, schedules wall-clock
work, calls a bridge, sends a command, or actuates a device.
"""

from collections import deque
from dataclasses import dataclass
from typing import Deque

try:
    from .haptic_intent_mapping import HapticIntent, HapticIntentBatch, MAX_INTENT_EVENTS
except ImportError:  # Supports PYTHONPATH=features test layout.
    from haptic_intent_mapping import HapticIntent, HapticIntentBatch, MAX_INTENT_EVENTS

MAX_QUEUE_CAPACITY = 1_000


@dataclass(frozen=True)
class QueueTraceEntry:
    event_id: str
    profile: str
    timeline_order: int
    simulated_tick: int | None
    disposition: str
    reason: str | None = None


@dataclass(frozen=True)
class IntentQueueSimulation:
    trace: tuple[QueueTraceEntry, ...]
    disposition: str
    reason: str | None
    accepted_count: int
    simulated_count: int
    duplicate_count: int
    overflow_count: int
    policy_status: str = "LIVE_DISABLED"


def _rejected(reason: str) -> IntentQueueSimulation:
    return IntentQueueSimulation((), "REJECTED", reason, 0, 0, 0, 0)


def simulate_intent_queue(
    batch: HapticIntentBatch,
    *,
    queue_capacity: int = 32,
    cooldown_ticks: int = 1,
) -> IntentQueueSimulation:
    """Simulate FIFO admission and execution on deterministic logical ticks.

    Input order is authoritative and must have strictly increasing,
    non-negative timeline_order values. Repeated event IDs with identical
    semantic intent fields are recorded as duplicates and never enqueued
    twice; conflicting reuse of an event ID rejects the whole batch.

    Before each arrival, eligible queued items are drained. An arrival is
    admitted only when pending queue capacity is available. After admission,
    eligible work is drained again. Execution starts are separated by
    cooldown_ticks; zero permits multiple executions at one logical tick.
    Remaining work drains at successive eligible ticks after the final input.

    "SIMULATED_EXECUTION" is trace terminology only. No wall clock, hardware,
    transport, bridge, or actuator is involved.
    """
    if not isinstance(batch, HapticIntentBatch):
        raise TypeError("batch must be an HapticIntentBatch")
    if batch.disposition != "APPLIED":
        return _rejected("INTENT_BATCH_NOT_APPLIED")
    if batch.policy_status != "LIVE_DISABLED":
        return _rejected("INTENT_BATCH_POLICY_NOT_LIVE_DISABLED")
    if isinstance(queue_capacity, bool) or not isinstance(queue_capacity, int):
        raise TypeError("queue_capacity must be an integer")
    if not 1 <= queue_capacity <= MAX_QUEUE_CAPACITY:
        raise ValueError(f"queue_capacity must be between 1 and {MAX_QUEUE_CAPACITY}")
    if isinstance(cooldown_ticks, bool) or not isinstance(cooldown_ticks, int):
        raise TypeError("cooldown_ticks must be an integer")
    if cooldown_ticks < 0:
        raise ValueError("cooldown_ticks must be non-negative")
    if len(batch.intents) > MAX_INTENT_EVENTS:
        return _rejected("INTENT_EVENT_LIMIT_EXCEEDED")

    seen: dict[str, tuple[str, str, str, int, str]] = {}
    last_order = -1
    for intent in batch.intents:
        if not isinstance(intent, HapticIntent):
            raise TypeError("batch intents must contain HapticIntent values")
        order = intent.timeline_order
        if isinstance(order, bool) or not isinstance(order, int) or order < 0:
            return _rejected("MISSING_OR_INVALID_TIMELINE_ORDER")
        if order <= last_order:
            return _rejected("INTENT_ORDER_NOT_STRICTLY_INCREASING")
        last_order = order
        if not isinstance(intent.event_id, str) or not intent.event_id.strip():
            return _rejected("MISSING_EVENT_ID")
        if intent.disposition != "PROPOSED_OFFLINE_ONLY":
            return _rejected("INTENT_NOT_OFFLINE_ONLY")
        if not isinstance(intent.profile, str) or not intent.profile.strip():
            return _rejected("MISSING_INTENT_PROFILE")
        if not isinstance(intent.intensity_class, str) or not intent.intensity_class.strip():
            return _rejected("MISSING_INTENSITY_CLASS")
        if isinstance(intent.duration_ms, bool) or not isinstance(intent.duration_ms, int) or intent.duration_ms <= 0:
            return _rejected("INVALID_INTENT_DURATION")
        semantic = (
            intent.event_type, intent.profile, intent.intensity_class,
            intent.duration_ms, intent.disposition,
        )
        previous = seen.get(intent.event_id)
        if previous is not None and previous != semantic:
            return _rejected("CONFLICTING_DUPLICATE_EVENT_ID")
        seen[intent.event_id] = semantic

    trace: list[QueueTraceEntry] = []
    pending: Deque[HapticIntent] = deque()
    accepted = simulated = duplicates = overflow = 0
    next_execution_tick = 0

    def drain(now: int) -> None:
        nonlocal simulated, next_execution_tick
        while pending and next_execution_tick <= now:
            intent = pending.popleft()
            tick = max(now, next_execution_tick)
            trace.append(QueueTraceEntry(
                event_id=intent.event_id,
                profile=intent.profile,
                timeline_order=intent.timeline_order,
                simulated_tick=tick,
                disposition="SIMULATED_EXECUTION",
                reason="FIFO_AND_COOLDOWN_SATISFIED",
            ))
            simulated += 1
            next_execution_tick = tick + cooldown_ticks

    admitted_ids: set[str] = set()
    for intent in batch.intents:
        tick = intent.timeline_order
        drain(tick)

        if intent.event_id in admitted_ids:
            trace.append(QueueTraceEntry(
                event_id=intent.event_id,
                profile=intent.profile,
                timeline_order=intent.timeline_order,
                simulated_tick=None,
                disposition="DUPLICATE_IGNORED",
                reason="EVENT_ID_ALREADY_ACCEPTED",
            ))
            duplicates += 1
            continue

        if len(pending) >= queue_capacity:
            trace.append(QueueTraceEntry(
                event_id=intent.event_id,
                profile=intent.profile,
                timeline_order=intent.timeline_order,
                simulated_tick=None,
                disposition="QUEUE_OVERFLOW",
                reason="PENDING_QUEUE_AT_CAPACITY",
            ))
            overflow += 1
            continue

        pending.append(intent)
        admitted_ids.add(intent.event_id)
        accepted += 1
        drain(tick)

    while pending:
        drain(max(next_execution_tick, pending[0].timeline_order))

    return IntentQueueSimulation(
        tuple(trace), "APPLIED", None, accepted, simulated, duplicates, overflow
    )
