"""Offline-only Overwatch module feature components.

The package exposes pure feature logic. It has no provider, network, bridge,
or device side effects.
"""

from .context_quality import ContextQualityAssessment, classify_context_quality
from .context_snapshot_reducer import (
    ContextSnapshotReduction,
    ContextSnapshotState,
    FieldChange,
    reduce_context_snapshot,
)
from .context_projection import (
    ContextProjection,
    FieldProvenance,
    MatchContext,
    project_match_context,
)
from .session_lifecycle import (
    MatchLifecycleState,
    MatchLifecycleTransition,
    reduce_match_lifecycle,
)

__all__ = [
    "ContextQualityAssessment",
    "classify_context_quality",
    "ContextSnapshotReduction",
    "ContextSnapshotState",
    "FieldChange",
    "reduce_context_snapshot",
    "ContextProjection",
    "FieldProvenance",
    "MatchContext",
    "project_match_context",
    "MatchLifecycleState",
    "MatchLifecycleTransition",
    "reduce_match_lifecycle",
]
