"""Offline-only Overwatch module feature components.

The package exposes pure feature logic. It has no provider, network, bridge,
or device side effects.
"""

from .session_lifecycle import (
    MatchLifecycleState,
    MatchLifecycleTransition,
    reduce_match_lifecycle,
)

__all__ = [
    "MatchLifecycleState",
    "MatchLifecycleTransition",
    "reduce_match_lifecycle",
]
