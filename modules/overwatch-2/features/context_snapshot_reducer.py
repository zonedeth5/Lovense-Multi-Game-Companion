"""Deterministic offline reducer for successive projected match-context snapshots."""

from dataclasses import dataclass
from typing import Mapping

from context_projection import ContextProjection, FieldProvenance, MatchContext

_CONTEXT_FIELDS = ("map", "game_mode", "game_type", "game_queue_type")


@dataclass(frozen=True)
class ContextSnapshotState:
    """Latest accepted context snapshot; no clock or ordering is inferred."""

    context: MatchContext


@dataclass(frozen=True)
class FieldChange:
    """Value transition for one context field, including lineage change."""

    status: str
    previous_value: str
    current_value: str
    provenance_changed: bool
    previous_provenance: FieldProvenance | None
    current_provenance: FieldProvenance


@dataclass(frozen=True)
class ContextSnapshotReduction:
    """Immutable result of applying one projected snapshot."""

    state: ContextSnapshotState | None
    disposition: str
    field_changes: Mapping[str, FieldChange]
    reason: str | None = None


def _field_status(previous: str, current: str, had_previous: bool) -> str:
    if not had_previous:
        return "UNKNOWN" if current == "UNKNOWN" else "INITIALIZED"
    if previous == "UNKNOWN" and current == "UNKNOWN":
        return "UNKNOWN"
    if previous == "UNKNOWN":
        return "BECAME_KNOWN"
    if current == "UNKNOWN":
        return "BECAME_UNKNOWN"
    if previous == current:
        return "UNCHANGED"
    return "CHANGED"


def reduce_context_snapshot(
    previous_state: ContextSnapshotState | None,
    projection: ContextProjection,
) -> ContextSnapshotReduction:
    """Apply one projection without inferring event ordering or filling unknowns.

    An abstained projection is a no-op and preserves the exact prior state object.
    A valid projection replaces the current snapshot, even when values are
    unchanged, so the latest source provenance remains available.
    """
    if not isinstance(projection, ContextProjection):
        raise TypeError("projection must be a ContextProjection")
    if previous_state is not None and not isinstance(previous_state, ContextSnapshotState):
        raise TypeError("previous_state must be ContextSnapshotState or None")

    if projection.disposition != "APPLIED" or projection.context is None:
        return ContextSnapshotReduction(
            state=previous_state,
            disposition="ABSTAINED",
            field_changes={},
            reason="INPUT_PROJECTION_ABSTAINED",
        )

    current = projection.context
    changes: dict[str, FieldChange] = {}
    for field in _CONTEXT_FIELDS:
        current_value = getattr(current, field)
        current_provenance = current.provenance[field]
        if previous_state is None:
            previous_value = "UNKNOWN"
            previous_provenance = None
        else:
            previous_value = getattr(previous_state.context, field)
            previous_provenance = previous_state.context.provenance[field]
        changes[field] = FieldChange(
            status=_field_status(previous_value, current_value, previous_state is not None),
            previous_value=previous_value,
            current_value=current_value,
            provenance_changed=(
                previous_provenance != current_provenance
                if previous_state is not None
                else True
            ),
            previous_provenance=previous_provenance,
            current_provenance=current_provenance,
        )

    return ContextSnapshotReduction(
        state=ContextSnapshotState(context=current),
        disposition="APPLIED",
        field_changes=changes,
    )
