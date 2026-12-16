"""Aggregate-only replay adapter for synthetic offline roster fixtures.

This adapter deliberately retains neither input events nor per-event summaries.
It is not a live event bus, provider adapter, persistence layer, or actuator.
"""

from dataclasses import asdict, dataclass
from typing import Any, Iterable

from roster_privacy import project_roster_privacy

MAX_FIXTURE_EVENTS = 10_000


@dataclass(frozen=True)
class OfflineRosterReplaySummary:
    """Fixture-level totals; contains no event or participant identifiers."""

    events_seen: int
    events_applied: int
    events_abstained: int
    participant_count: int
    malformed_entry_count: int
    identifier_fields_removed: int
    unrecognized_fields_discarded: int
    live_use_disposition: str = "LIVE_DISABLED"

    def to_dict(self) -> dict[str, Any]:
        """Return a serialization-safe aggregate record."""
        return asdict(self)


def summarize_offline_roster_fixture(
    events: Iterable[dict[str, Any]],
) -> OfflineRosterReplaySummary:
    """Project a finite synthetic fixture stream into aggregate totals only.

    The input iterable is consumed once. Raw events, per-event metadata, and
    participant records are not copied into the returned summary.
    """
    if isinstance(events, (str, bytes, dict)):
        raise TypeError("events must be an iterable of event dictionaries")

    seen = applied = abstained = participants = malformed = identifiers = unknown = 0
    for event in events:
        if seen >= MAX_FIXTURE_EVENTS:
            raise ValueError("fixture exceeds MAX_FIXTURE_EVENTS")
        seen += 1
        projection = project_roster_privacy(event)
        if projection.disposition != "APPLIED":
            abstained += 1
            continue
        applied += 1
        summary = projection.summary
        if summary is None:
            raise RuntimeError("APPLIED roster projection has no summary")
        participants += summary.participant_count
        malformed += summary.malformed_entry_count
        identifiers += summary.identifier_fields_removed
        unknown += summary.unrecognized_fields_discarded

    return OfflineRosterReplaySummary(
        events_seen=seen,
        events_applied=applied,
        events_abstained=abstained,
        participant_count=participants,
        malformed_entry_count=malformed,
        identifier_fields_removed=identifiers,
        unrecognized_fields_discarded=unknown,
    )
