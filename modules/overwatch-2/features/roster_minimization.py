"""Offline-only aggregate roster projection with identifier minimization.

The projector reads only payload.player_count. It deliberately never accesses
per-player roster collections, names, tags, account IDs, or team assignments.
It does not persist or authorize live use.
"""

from dataclasses import dataclass
from typing import Any

EXPECTED_SCHEMA_VERSION = "0.1"
_ALLOWED_SOURCE_CLASSES = {"LOCAL_SIMULATION", "OFFLINE_ARTIFACT_ANALYSIS"}
_ALLOWED_LIVE_DISPOSITIONS = {"OFFLINE_ONLY", "LIVE_DISABLED"}
_READY_SOURCE_HEALTH = {"HEALTHY", "DEGRADED"}


@dataclass(frozen=True)
class RosterSummary:
    """Minimal aggregate result; no per-player or event identity fields."""

    player_count: int | None
    count_status: str
    disposition: str
    policy_status: str
    source_adapter: str
    source_version: str
    evidence_reference: str
    reason: str | None = None


def _text(value: Any) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    return value


def _abstain(reason: str) -> RosterSummary:
    return RosterSummary(
        player_count=None,
        count_status="UNKNOWN",
        disposition="ABSTAINED",
        policy_status="LIVE_DISABLED",
        source_adapter="UNKNOWN",
        source_version="UNKNOWN",
        evidence_reference="UNKNOWN",
        reason=reason,
    )


def project_roster_summary(event: dict[str, Any]) -> RosterSummary:
    """Project only an aggregate player count from a normalized offline event.

    Missing/null count remains UNKNOWN. Booleans, negative values, floats,
    strings, and other non-integer values abstain rather than being coerced.
    The per-player roster collection, if present, is intentionally never read.
    """
    if not isinstance(event, dict):
        raise TypeError("event must be a dictionary")

    if _text(event.get("event_type")) != "roster.snapshot":
        return _abstain("UNSUPPORTED_EVENT_TYPE")
    if _text(event.get("schema_version")) != EXPECTED_SCHEMA_VERSION:
        return _abstain("UNSUPPORTED_SCHEMA_VERSION")
    if _text(event.get("game_id")) != "overwatch_2":
        return _abstain("WRONG_GAME_ID")

    source_class = _text(event.get("source_class"))
    if source_class not in _ALLOWED_SOURCE_CLASSES:
        return _abstain("SOURCE_CLASS_NOT_ALLOWED_OFFLINE")
    if _text(event.get("source_health")) not in _READY_SOURCE_HEALTH:
        return _abstain("SOURCE_NOT_READY")
    if _text(event.get("live_use_disposition")) not in _ALLOWED_LIVE_DISPOSITIONS:
        return _abstain("LIVE_USE_NOT_ENABLED")

    source_adapter = _text(event.get("source_adapter"))
    evidence_reference = _text(event.get("evidence_reference"))
    if source_adapter is None or evidence_reference is None:
        return _abstain("MISSING_SOURCE_PROVENANCE")

    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise ValueError("payload must be a dictionary")

    # Access only the approved aggregate field; never inspect payload roster
    # arrays, member objects, names, BattleTags, account IDs, or team fields.
    raw_count = payload.get("player_count")
    if raw_count is None:
        count = None
        count_status = "UNKNOWN"
    elif isinstance(raw_count, bool) or not isinstance(raw_count, int) or raw_count < 0:
        return _abstain("INVALID_AGGREGATE_COUNT")
    else:
        count = raw_count
        count_status = "PRESENT"

    return RosterSummary(
        player_count=count,
        count_status=count_status,
        disposition="APPLIED",
        policy_status="LIVE_DISABLED",
        source_adapter=source_adapter,
        source_version=_text(event.get("source_version")) or "UNKNOWN",
        evidence_reference=evidence_reference,
    )
