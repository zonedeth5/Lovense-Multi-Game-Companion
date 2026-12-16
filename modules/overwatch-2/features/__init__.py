"""Offline-only Overwatch module feature components.

The package exposes pure feature logic. It has no provider, network, bridge,
or device side effects.
"""

from .context_snapshot_reducer import (\n    ContextSnapshotReduction,\n    ContextSnapshotState,\n    FieldChange,\n    reduce_context_snapshot,\n)\nfrom .context_projection import (\n    ContextProjection,\n    FieldProvenance,\n    MatchContext,\n    project_match_context,\n)\nfrom .session_lifecycle import (
    MatchLifecycleState,
    MatchLifecycleTransition,
    reduce_match_lifecycle,
)

__all__ = [
    "ContextSnapshotReduction",\n    "ContextSnapshotState",\n    "FieldChange",\n    "reduce_context_snapshot",\n    "ContextProjection",\n    "FieldProvenance",\n    "MatchContext",\n    "project_match_context",\n    "MatchLifecycleState",
    "MatchLifecycleTransition",
    "reduce_match_lifecycle",
]
