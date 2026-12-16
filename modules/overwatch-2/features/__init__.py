"""Offline-only Overwatch module feature components.

The package exposes pure feature logic. It has no provider, network, bridge,
or device side effects.
"""

from .match_context import ContextField, MatchContextProjection, project_match_context

from .session_lifecycle import (
    MatchLifecycleState,
    MatchLifecycleTransition,
    reduce_match_lifecycle,
)

__all__ = [
    "ContextField",
    "MatchContextProjection",
    "project_match_context",
    "MatchLifecycleState",
    "MatchLifecycleTransition",
    "reduce_match_lifecycle",
]
