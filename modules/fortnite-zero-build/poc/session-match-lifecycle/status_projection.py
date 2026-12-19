"""Pure offline user-visible status projection for the Fortnite Zero Build lifecycle."""
from dataclasses import dataclass
from enum import Enum

from lifecycle_model import LifecycleModel, MatchState


class StatusCode(str, Enum):
    CONNECTING = "CONNECTING"
    SOURCE_DISCONNECTED = "SOURCE_DISCONNECTED"
    SOURCE_DEGRADED = "SOURCE_DEGRADED"
    FEATURE_UNAVAILABLE = "FEATURE_UNAVAILABLE"
    EVENT_GAP = "EVENT_GAP"
    MODE_AMBIGUOUS = "MODE_AMBIGUOUS"
    MODE_UNCONFIRMED = "MODE_UNCONFIRMED"
    MATCH_AMBIGUOUS = "MATCH_AMBIGUOUS"
    MATCH_ACTIVE = "MATCH_ACTIVE"
    MATCH_ENDED = "MATCH_ENDED"
    MATCH_NOT_CONFIRMED = "MATCH_NOT_CONFIRMED"


@dataclass(frozen=True)
class StatusView:
    code: StatusCode
    severity: str
    title: str
    detail: str
    recovery_hint: str
    match_active: bool
    observations_eligible: bool


def project_status(model: LifecycleModel) -> StatusView:
    """Project trusted lifecycle state to a concise, non-actionable status view.

    Priority is fail-closed: source and evidence faults mask any apparent match state.
    This function has no UI toolkit, network, bridge, command, target, or device output.
    """
    if model.provider_generation is None:
        return StatusView(StatusCode.CONNECTING, "info", "Connecting to event source",
                          "No provider connection generation has been established.",
                          "Wait for the source connection to initialize.", False, False)
    if not model.connected:
        return StatusView(StatusCode.SOURCE_DISCONNECTED, "warning", "Event source disconnected",
                          "No current provider connection is available.",
                          "Reconnect the event source; the prior match is not considered active.", False, False)
    if not model.healthy:
        return StatusView(StatusCode.SOURCE_DEGRADED, "warning", "Event source degraded",
                          "The provider is connected but not currently healthy.",
                          "Wait for a healthy source state before accepting match observations.", False, False)
    if not model.subscribed:
        return StatusView(StatusCode.FEATURE_UNAVAILABLE, "warning", "Required event feature unavailable",
                          "The required event subscription is not confirmed.",
                          "Restore the required feature subscription before accepting observations.", False, False)
    if model.gap_detected:
        return StatusView(StatusCode.EVENT_GAP, "warning", "Event gap detected — status uncertain",
                          "One or more events may have been missed; the current match cannot be trusted.",
                          "Wait for a new provider generation, fresh mode evidence, configured buffer, and a new match-start event.", False, False)
    if model.mode_conflict:
        return StatusView(StatusCode.MODE_AMBIGUOUS, "warning", "Zero Build mode is ambiguous",
                          "Mode evidence is conflicting or invalid.",
                          "Wait for fresh, unambiguous Zero Build mode evidence.", False, False)
    if model.mode != "ZERO_BUILD" or not model.mode_fresh:
        return StatusView(StatusCode.MODE_UNCONFIRMED, "info", "Zero Build mode not confirmed",
                          "Current mode evidence is missing, stale, or does not identify Zero Build.",
                          "No match observations will be accepted until Zero Build is positively confirmed.", False, False)
    if model.match_state == MatchState.MATCH_AMBIGUOUS:
        return StatusView(StatusCode.MATCH_AMBIGUOUS, "warning", "Match state uncertain",
                          "The previous match epoch was invalidated by ambiguous lifecycle evidence.",
                          "Wait for a new, qualifying match-start event.", False, False)
    if model.observation_eligible:
        return StatusView(StatusCode.MATCH_ACTIVE, "success", "Zero Build match active",
                          "The provider, subscription, mode, match epoch, and gap gates are currently satisfied.",
                          "Status will change if source health, mode evidence, or event continuity is lost.", True, True)
    if model.match_state == MatchState.MATCH_ENDED:
        return StatusView(StatusCode.MATCH_ENDED, "info", "Match ended",
                          "The previous match epoch has been closed.",
                          "Wait for a new qualifying match-start event.", False, False)
    return StatusView(StatusCode.MATCH_NOT_CONFIRMED, "info", "Match not confirmed",
                      "No qualifying active match-start event has been observed.",
                      "The module will remain inactive until the lifecycle contract confirms a match.", False, False)
