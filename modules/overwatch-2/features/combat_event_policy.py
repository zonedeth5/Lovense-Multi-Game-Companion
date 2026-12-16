"""Offline-only policy classification for normalized combat-event candidates.

This module does not identify players, parse provider payloads, authorize live
collection, map events to haptics, or call a bridge/device. It accepts only an
already-normalized envelope and emits a minimal classification record.
"""

from dataclasses import dataclass
from typing import Any

EXPECTED_SCHEMA_VERSION = "0.1"
_SUPPORTED_EVENTS = {"combat.kill", "combat.assist", "combat.death"}
_ALLOWED_SOURCE_CLASSES = {"LOCAL_SIMULATION", "OFFLINE_ARTIFACT_ANALYSIS"}
_ALLOWED_LIVE_DISPOSITIONS = {"OFFLINE_ONLY", "LIVE_DISABLED"}
_READY_SOURCE_HEALTH = {"HEALTHY", "DEGRADED"}
_ALLOWED_RECIPIENT_SCOPES = {"SELF_CONFIRMED", "OTHER", "UNKNOWN"}


@dataclass(frozen=True)
class CombatEventCandidate:
    """Minimal policy result; intentionally contains no player identifiers."""

    event_id: str
    event_type: str
    disposition: str
    policy_status: str
    reason: str | None = None
    evidence_reference: str | None = None


def _required_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _abstain(event_id: str, event_type: str, reason: str) -> CombatEventCandidate:
    return CombatEventCandidate(
        event_id=event_id,
        event_type=event_type,
        disposition="ABSTAINED",
        policy_status="LIVE_DISABLED",
        reason=reason,
    )


def classify_combat_event_candidate(event: dict[str, Any]) -> CombatEventCandidate:
    """Classify a normalized combat event as an offline candidate or abstain.

    Only kill/assist/death events explicitly scoped to SELF_CONFIRMED can
    become OFFLINE_CANDIDATE. OTHER is excluded; UNKNOWN abstains. Every
    outcome remains LIVE_DISABLED. This is not publisher permission, source
    authorization, truth validation, or an output/actuation authorization.
    """
    if not isinstance(event, dict):
        raise TypeError("event must be a dictionary")

    event_id = _required_text(event.get("event_id"), "event_id")
    event_type = _required_text(event.get("event_type"), "event_type")
    schema_version = _required_text(event.get("schema_version"), "schema_version")
    game_id = _required_text(event.get("game_id"), "game_id")
    source_adapter = _required_text(event.get("source_adapter"), "source_adapter")
    source_class = _required_text(event.get("source_class"), "source_class")
    source_health = _required_text(event.get("source_health"), "source_health")
    live_disposition = _required_text(event.get("live_use_disposition"), "live_use_disposition")
    evidence_reference = event.get("evidence_reference")

    if event_type not in _SUPPORTED_EVENTS:
        return _abstain(event_id, event_type, "UNSUPPORTED_COMBAT_EVENT")
    if schema_version != EXPECTED_SCHEMA_VERSION:
        return _abstain(event_id, event_type, "UNSUPPORTED_SCHEMA_VERSION")
    if game_id != "overwatch_2":
        return _abstain(event_id, event_type, "WRONG_GAME_ID")
    if source_class not in _ALLOWED_SOURCE_CLASSES:
        return _abstain(event_id, event_type, "SOURCE_CLASS_NOT_ALLOWED_OFFLINE")
    if source_health not in _READY_SOURCE_HEALTH:
        return _abstain(event_id, event_type, "SOURCE_NOT_READY")
    if live_disposition not in _ALLOWED_LIVE_DISPOSITIONS:
        return _abstain(event_id, event_type, "LIVE_USE_NOT_ENABLED")
    if not isinstance(evidence_reference, str) or not evidence_reference.strip():
        return _abstain(event_id, event_type, "MISSING_EVIDENCE_REFERENCE")

    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise ValueError("payload must be a dictionary")
    recipient_scope = payload.get("recipient_scope")
    if not isinstance(recipient_scope, str) or not recipient_scope.strip():
        raise ValueError("payload.recipient_scope must be a non-empty string")
    if recipient_scope not in _ALLOWED_RECIPIENT_SCOPES:
        return _abstain(event_id, event_type, "UNRECOGNIZED_RECIPIENT_SCOPE")
    if recipient_scope == "OTHER":
        return CombatEventCandidate(
            event_id=event_id,
            event_type=event_type,
            disposition="EXCLUDED",
            policy_status="LIVE_DISABLED",
            reason="NOT_SELF_EVENT",
            evidence_reference=evidence_reference,
        )
    if recipient_scope == "UNKNOWN":
        return _abstain(event_id, event_type, "RECIPIENT_SCOPE_UNKNOWN")

    return CombatEventCandidate(
        event_id=event_id,
        event_type=event_type,
        disposition="OFFLINE_CANDIDATE",
        policy_status="LIVE_DISABLED",
        reason="SELF_SCOPE_EXPLICIT; OFFLINE_ONLY; NO_OUTPUT_AUTHORIZATION",
        evidence_reference=evidence_reference,
    )
