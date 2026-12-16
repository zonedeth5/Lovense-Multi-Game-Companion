"""Offline-only Overwatch module feature components.

The package exposes pure feature logic. It has no provider, network, bridge,
or device side effects.
"""

from .combat_event_policy import CombatEventCandidate, classify_combat_event_candidate
from .intent_queue_simulator import (
    IntentQueueSimulation,
    QueueTraceEntry,
    simulate_intent_queue,
)
from .haptic_intent_mapping import (
    HapticIntent,
    HapticIntentBatch,
    map_correlated_events_to_haptic_intents,
)
from .combat_event_correlation import (
    CombatCorrelation,
    CombatCorrelationBatch,
    correlate_combat_candidates,
)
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
from .session_timeline import SessionTimeline, TimelineEntry, build_session_timeline
from .offline_haptic_replay import OfflineHapticReplayReport, ReplayStage, run_offline_haptic_replay
from .session_lifecycle import (
    MatchLifecycleState,
    MatchLifecycleTransition,
    reduce_match_lifecycle,
)

__all__ = [
    "CombatEventCandidate",
    "classify_combat_event_candidate",
    "CombatCorrelation",
    "CombatCorrelationBatch",
    "correlate_combat_candidates",
    "HapticIntent",
    "HapticIntentBatch",
    "map_correlated_events_to_haptic_intents",
    "IntentQueueSimulation",
    "QueueTraceEntry",
    "simulate_intent_queue",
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
    "SessionTimeline",
    "TimelineEntry",
    "build_session_timeline",
    "OfflineHapticReplayReport",
    "ReplayStage",
    "run_offline_haptic_replay",
]
