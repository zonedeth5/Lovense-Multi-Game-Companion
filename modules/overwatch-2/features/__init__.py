"""Offline-only Overwatch module feature components.

The package exposes pure feature logic. It has no provider, network, bridge,
or device side effects.
"""

from .context_projection import (\n    ContextProjection,\n    FieldProvenance,\n    MatchContext,\n    project_match_context,\n)\nfrom .session_lifecycle import (
    MatchLifecycleState,
    MatchLifecycleTransition,
    reduce_match_lifecycle,
)

__all__ = [
    "ContextProjection",\n    "FieldProvenance",\n    "MatchContext",\n    "project_match_context",\n    "MatchLifecycleState",
    "MatchLifecycleTransition",
    "reduce_match_lifecycle",
]
