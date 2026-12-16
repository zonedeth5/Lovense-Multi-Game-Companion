"""Offline-only projection of normalized Overwatch match context fields."""

from dataclasses import dataclass
from typing import Any

EXPECTED_SCHEMA_VERSION = "0.1"
_ALLOWED_SOURCE_CLASSES = {"LOCAL_SIMULATION", "OFFLINE_ARTIFACT_ANALYSIS"}
_ALLOWED_LIVE_DISPOSITIONS = {"OFFLINE_ONLY", "LIVE_DISABLED"}
_READY_SOURCE_HEALTH = {"HEALTHY", "DEGRADED"}
_CONTEXT_FIELDS = ("map", "game_mode", "game_type", "game_queue_type")


@dataclass(frozen=True)
class FieldProvenance:
    """Source lineage for one projected context field."""

    status: str
    source_adapter: str
    source_version: str
    evidence_reference: str


@dataclass(frozen=True)
class MatchContext:
    """Normalized context; values are source-preserving, not semantically validated."""

    map: str
    game_mode: str
    game_type: str
    game_queue_type: str
    provenance: dict[str, FieldProvenance]


@dataclass(frozen=True)
class ContextProjection:
    """Projection result with explicit fail-closed disposition."""

    context: MatchContext | None
    disposition: str
    reason: str | None = None


def _required_text(event: dict[str, Any], field: str) -> str | None:
    value = event.get(field)
    if not isinstance(value, str) or not value.strip():
        return None
    return value


def project_match_context(event: dict[str, Any]) -> ContextProjection:
    """Project four known context keys from a normalized offline event envelope.

    Missing/blank values become UNKNOWN. Non-string values become UNKNOWN with
    INVALID_VALUE provenance. Unrecognized non-empty strings are preserved as
    PRESENT_UNVALIDATED; no map/mode/queue catalog or defaults are inferred.
    """
    if not isinstance(event, dict):
        raise TypeError("event must be a dictionary")

    schema_version = _required_text(event, "schema_version")
    source_adapter = _required_text(event, "source_adapter")
    source_class = _required_text(event, "source_class")
    game_id = _required_text(event, "game_id")
    source_health = _required_text(event, "source_health")
    live_disposition = _required_text(event, "live_use_disposition")
    evidence_reference = _required_text(event, "evidence_reference")

    if schema_version != EXPECTED_SCHEMA_VERSION:
        return ContextProjection(None, "ABSTAINED", "UNSUPPORTED_SCHEMA_VERSION")
    if game_id != "overwatch_2":
        return ContextProjection(None, "ABSTAINED", "WRONG_GAME_ID")
    if source_class not in _ALLOWED_SOURCE_CLASSES:
        return ContextProjection(None, "ABSTAINED", "SOURCE_CLASS_NOT_ALLOWED_OFFLINE")
    if live_disposition not in _ALLOWED_LIVE_DISPOSITIONS:
        return ContextProjection(None, "ABSTAINED", "LIVE_USE_NOT_ENABLED")
    if source_health not in _READY_SOURCE_HEALTH:
        return ContextProjection(None, "ABSTAINED", "SOURCE_NOT_READY")
    if source_adapter is None or evidence_reference is None:
        return ContextProjection(None, "ABSTAINED", "MISSING_SOURCE_PROVENANCE")

    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise ValueError("payload must be a dictionary")

    source_version = _required_text(event, "source_version") or "UNKNOWN"
    values: dict[str, str] = {}
    provenance: dict[str, FieldProvenance] = {}
    for field in _CONTEXT_FIELDS:
        raw_value = payload.get(field)
        if raw_value is None or (isinstance(raw_value, str) and not raw_value.strip()):
            values[field] = "UNKNOWN"
            status = "UNKNOWN"
        elif not isinstance(raw_value, str):
            values[field] = "UNKNOWN"
            status = "INVALID_VALUE"
        else:
            values[field] = raw_value
            status = "PRESENT_UNVALIDATED"
        provenance[field] = FieldProvenance(
            status=status,
            source_adapter=source_adapter,
            source_version=source_version,
            evidence_reference=evidence_reference,
        )

    return ContextProjection(
        MatchContext(**values, provenance=provenance),
        "APPLIED",
    )
