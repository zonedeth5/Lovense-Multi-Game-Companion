"""Offline-only aggregate projection for synthetic Overwatch roster fixtures.

The projector never returns participant records or identifier values. It does
not parse a live provider payload, persist input data, or authorize any output.
"""

from dataclasses import dataclass
from typing import Any, Mapping

EXPECTED_SCHEMA_VERSION = "0.1"
MAX_PARTICIPANTS = 64
MAX_FIELDS_PER_PARTICIPANT = 64
_ALLOWED_SOURCE_CLASSES = {"LOCAL_SIMULATION", "OFFLINE_ARTIFACT_ANALYSIS"}
_ALLOWED_LIVE_DISPOSITIONS = {"OFFLINE_ONLY", "LIVE_DISABLED"}
_READY_SOURCE_HEALTH = {"HEALTHY", "DEGRADED"}
_NORMALIZED_IDENTIFIER_KEYS = {
    "battletag", "playername", "displayname", "playerid", "participantid",
    "accountid", "userid", "playerguid", "platformid", "steamid",
    "blizzardid", "name", "id",
}


@dataclass(frozen=True)
class RosterSummary:
    """Aggregate-only result; contains no participant-level data."""

    event_id: str
    source_adapter: str
    evidence_reference: str
    participant_count: int
    malformed_entry_count: int
    identifier_fields_removed: int
    unrecognized_fields_discarded: int
    identifiers_redacted: bool = True
    live_use_disposition: str = "LIVE_DISABLED"


@dataclass(frozen=True)
class RosterProjection:
    summary: RosterSummary | None
    disposition: str
    reason: str | None = None


def _required_text(event: Mapping[str, Any], field: str) -> str:
    value = event.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _normalized_key(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    return "".join(char.lower() for char in value if char.isalnum())


def _abstain(reason: str) -> RosterProjection:
    return RosterProjection(summary=None, disposition="ABSTAINED", reason=reason)


def project_roster_privacy(event: dict[str, Any]) -> RosterProjection:
    """Return counts only from a normalized offline roster event.

    Unknown fields are discarded, not copied. Recognized identity fields are
    counted for diagnostics but their names and values are never returned.
    Nested structures are never traversed or serialized. Input data is not
    retained by the result.
    """
    if not isinstance(event, dict):
        raise TypeError("event must be a dictionary")

    event_id = _required_text(event, "event_id")
    event_type = _required_text(event, "event_type")
    schema_version = _required_text(event, "schema_version")
    game_id = _required_text(event, "game_id")
    source_adapter = _required_text(event, "source_adapter")
    source_class = _required_text(event, "source_class")
    source_health = _required_text(event, "source_health")
    live_disposition = _required_text(event, "live_use_disposition")
    evidence_reference = _required_text(event, "evidence_reference")

    if event_type != "roster.updated":
        return _abstain("UNSUPPORTED_EVENT_TYPE")
    if schema_version != EXPECTED_SCHEMA_VERSION:
        return _abstain("UNSUPPORTED_SCHEMA_VERSION")
    if game_id != "overwatch_2":
        return _abstain("WRONG_GAME_ID")
    if source_class not in _ALLOWED_SOURCE_CLASSES:
        return _abstain("SOURCE_CLASS_NOT_ALLOWED_OFFLINE")
    if source_health not in _READY_SOURCE_HEALTH:
        return _abstain("SOURCE_NOT_READY")
    if live_disposition not in _ALLOWED_LIVE_DISPOSITIONS:
        return _abstain("LIVE_USE_NOT_ENABLED")

    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise ValueError("payload must be a dictionary")
    participants = payload.get("participants")
    if not isinstance(participants, list):
        raise ValueError("payload.participants must be a list")
    if len(participants) > MAX_PARTICIPANTS:
        return _abstain("ROSTER_TOO_LARGE")

    valid_entries = 0
    malformed_entries = 0
    identifier_fields_removed = 0
    unrecognized_fields_discarded = 0

    for participant in participants:
        if not isinstance(participant, dict):
            malformed_entries += 1
            continue
        if len(participant) > MAX_FIELDS_PER_PARTICIPANT:
            malformed_entries += 1
            continue
        valid_entries += 1
        for key in participant:
            if _normalized_key(key) in _NORMALIZED_IDENTIFIER_KEYS:
                identifier_fields_removed += 1
            else:
                unrecognized_fields_discarded += 1

    return RosterProjection(
        summary=RosterSummary(
            event_id=event_id,
            source_adapter=source_adapter,
            evidence_reference=evidence_reference,
            participant_count=valid_entries,
            malformed_entry_count=malformed_entries,
            identifier_fields_removed=identifier_fields_removed,
            unrecognized_fields_discarded=unrecognized_fields_discarded,
        ),
        disposition="APPLIED",
    )
