"""Offline-only match lifecycle projection for normalized Overwatch events."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MatchLifecycleState:
    status: str = "UNKNOWN"
    match_id: str | None = None
    processed_event_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class MatchLifecycleTransition:
    state: MatchLifecycleState
    disposition: str
    reason: str | None = None


def reduce_match_lifecycle(
    state: MatchLifecycleState,
    event: dict,
) -> MatchLifecycleTransition:
    """Placeholder API; behavior is specified by test_session_lifecycle.py."""
    return MatchLifecycleTransition(state, "NOT_IMPLEMENTED", "NOT_IMPLEMENTED")
