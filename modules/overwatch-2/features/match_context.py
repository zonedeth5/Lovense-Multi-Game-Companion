"""Offline-only projection of observed Overwatch match context metadata.

Source strings are preserved verbatim. No enum translation, defaults, or
current provider/retail-client compatibility is inferred.
"""
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Mapping

EXPECTED_SCHEMA_VERSION = "0.1"
_ALLOWED_SOURCE_CLASSES = {"LOCAL_SIMULATION", "OFFLINE_ARTIFACT_ANALYSIS"}
_ALLOWED_DISPOSITIONS = {"OFFLINE_ONLY", "LIVE_DISABLED"}
_READY_HEALTH = {"HEALTHY", "DEGRADED"}
_CONTEXT_FIELDS = ("map", "game_mode", "game_type", "game_queue_type")


@dataclass(frozen=True)
class ContextField:
    value: str | None = None
    status: str = "UNKNOWN"
    provenance: Mapping[str, Any] | None = None
    reason: str | None = None


@dataclass(frozen=True)
class MatchContextProjection:
    disposition: str
    fields: Mapping[str, ContextField]
    source_version: str | None
    reason: str | None = None


def _unknown_fields(reason: str) -> Mapping[str, ContextField]:
    return MappingProxyType({name: ContextField(reason=reason) for name in _CONTEXT_FIELDS})


def project_match_context(envelope: dict[str, Any]) -> MatchContextProjection:
    """Project candidate context fields from a normalized offline envelope."""
    if not isinstance(envelope, dict):
        raise TypeError("envelope must be a dictionary")

    gates = (
        (envelope.get("schema_version") == EXPECTED_SCHEMA_VERSION, "UNSUPPORTED_SCHEMA_VERSION"),
        (envelope.get("game_id") == "overwatch_2", "WRONG_GAME_ID"),
        (envelope.get("source_class") in _ALLOWED_SOURCE_CLASSES, "SOURCE_CLASS_NOT_ALLOWED_OFFLINE"),
        (envelope.get("source_health") in _READY_HEALTH, "SOURCE_NOT_READY"),
        (envelope.get("live_use_disposition") in _ALLOWED_DISPOSITIONS, "LIVE_USE_NOT_ENABLED"),
    )
    for passed, reason in gates:
        if not passed:
            return MatchContextProjection("ABSTAINED", _unknown_fields(reason), None, reason)

    payload = envelope.get("payload")
    provenance = envelope.get("field_provenance")
    if not isinstance(payload, dict):
        raise ValueError("payload must be a dictionary")
    if not isinstance(provenance, dict):
        provenance = {}

    projected: dict[str, ContextField] = {}
    for name in _CONTEXT_FIELDS:
        value = payload.get(name)
        source = provenance.get(name)
        if value is None:
            projected[name] = ContextField(reason="MISSING_OR_NULL_VALUE")
        elif not isinstance(value, str):
            projected[name] = ContextField(reason="INVALID_FIELD_TYPE")
        elif not value.strip():
            projected[name] = ContextField(reason="EMPTY_FIELD_VALUE")
        elif not isinstance(source, dict) or not source:
            projected[name] = ContextField(reason="MISSING_FIELD_PROVENANCE")
        else:
            projected[name] = ContextField(
                value=value, status="KNOWN", provenance=MappingProxyType(dict(source))
            )

    disposition = "APPLIED" if any(item.status == "KNOWN" for item in projected.values()) else "ABSTAINED"
    source_version = envelope.get("source_version")
    return MatchContextProjection(
        disposition=disposition,
        fields=MappingProxyType(projected),
        source_version=source_version if isinstance(source_version, str) else None,
        reason=None if disposition == "APPLIED" else "NO_PROVENANCE_BACKED_CONTEXT_FIELDS",
    )
