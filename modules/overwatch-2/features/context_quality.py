"""Offline-only structural quality classification for projected match context."""

from dataclasses import dataclass
from typing import Any

from context_projection import ContextProjection, FieldProvenance, MatchContext

_CONTEXT_FIELDS = ("map", "game_mode", "game_type", "game_queue_type")


@dataclass(frozen=True)
class ContextQualityAssessment:
    """Structural context quality; COMPLETE never means vocabulary-validated."""

    quality: str
    validation_status: str
    usable_fields: tuple[str, ...]
    missing_fields: tuple[str, ...]
    invalid_fields: tuple[str, ...]
    reason: str | None = None


def _nonblank_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _valid_lineage(provenance: Any) -> bool:
    return (
        isinstance(provenance, FieldProvenance)
        and _nonblank_text(provenance.source_adapter)
        and _nonblank_text(provenance.source_version)
        and _nonblank_text(provenance.evidence_reference)
    )


def classify_context_quality(projection: ContextProjection) -> ContextQualityAssessment:
    """Classify an existing projection without filling or interpreting values.

    COMPLETE_UNVALIDATED means all four fields contain nonblank strings with
    PRESENT_UNVALIDATED status and nonblank source lineage. It deliberately
    does not assert that any map/mode/queue value belongs to a known catalog.
    PARTIAL means at least one field meets those structural conditions.
    UNUSABLE means the projection abstained, is malformed, or no field is usable.
    """
    if not isinstance(projection, ContextProjection):
        raise TypeError("projection must be a ContextProjection")

    if projection.disposition != "APPLIED" or projection.context is None:
        return ContextQualityAssessment(
            quality="UNUSABLE",
            validation_status="NOT_ASSESSED",
            usable_fields=(),
            missing_fields=_CONTEXT_FIELDS,
            invalid_fields=(),
            reason="PROJECTION_ABSTAINED",
        )

    context = projection.context
    if not isinstance(context, MatchContext) or not isinstance(context.provenance, dict):
        return ContextQualityAssessment(
            quality="UNUSABLE",
            validation_status="NOT_ASSESSED",
            usable_fields=(),
            missing_fields=(),
            invalid_fields=_CONTEXT_FIELDS,
            reason="MALFORMED_CONTEXT",
        )

    usable: list[str] = []
    missing: list[str] = []
    invalid: list[str] = []
    for field in _CONTEXT_FIELDS:
        value = getattr(context, field, None)
        provenance = context.provenance.get(field)
        if value == "UNKNOWN" or value is None or (isinstance(value, str) and not value.strip()):
            if isinstance(provenance, FieldProvenance) and provenance.status == "INVALID_VALUE":
                invalid.append(field)
            else:
                missing.append(field)
            continue
        if (
            not _nonblank_text(value)
            or not _valid_lineage(provenance)
            or provenance.status != "PRESENT_UNVALIDATED"
        ):
            invalid.append(field)
            continue
        usable.append(field)

    if len(usable) == len(_CONTEXT_FIELDS):
        return ContextQualityAssessment(
            quality="COMPLETE_UNVALIDATED",
            validation_status="VOCABULARY_UNVALIDATED",
            usable_fields=tuple(usable),
            missing_fields=(),
            invalid_fields=(),
        )
    if usable:
        return ContextQualityAssessment(
            quality="PARTIAL",
            validation_status="INCOMPLETE_OR_INVALID",
            usable_fields=tuple(usable),
            missing_fields=tuple(missing),
            invalid_fields=tuple(invalid),
            reason="ONE_OR_MORE_FIELDS_MISSING_OR_INVALID",
        )
    return ContextQualityAssessment(
        quality="UNUSABLE",
        validation_status="NO_USABLE_FIELDS",
        usable_fields=(),
        missing_fields=tuple(missing),
        invalid_fields=tuple(invalid),
        reason="NO_STRUCTURALLY_USABLE_FIELDS",
    )
