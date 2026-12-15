"""Strict, offline Fortnite Zero Build context projection.

This module consumes already-admitted synthetic/provider-shaped values. It does
not collect data, validate provider freshness, subscribe to GEP, or route events.
Lifecycle admission remains an upstream responsibility.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Optional

FORTNITE_GEP_GAME_ID = 21216
NO_BUILD_PLAYLISTS = {
    "playlist_nobuildbr_solo": "ZERO_BUILD_SOLO",
    "playlist_nobuildbr_squad": "ZERO_BUILD_SQUAD",
}
PHASES = {
    "lobby": "LOBBY",
    "loading_screen": "LOADING_SCREEN",
    "airfield": "AIRFIELD",
    "aircraft": "AIRCRAFT",
    "freefly": "FREEFLY",
    "landed": "LANDED",
    "replay": "REPLAY",
}


@dataclass(frozen=True)
class ContextProjection:
    mode_status: str
    mode_evidence_kind: str
    playlist_class: str
    phase: str
    ranked: Optional[bool]
    diagnostic: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _exact_string(value: Any) -> bool:
    return isinstance(value, str) and value != ""


def project_context(
    *,
    game_id: Any,
    build_mode: Any = None,
    playlist_mode: Any = None,
    phase: Any = None,
    ranked: Any = None,
    evidence_current: bool = True,
    evidence_fresh: bool = True,
) -> ContextProjection:
    """Project minimal context; unknown/conflicting evidence fails closed.

    `evidence_current` and `evidence_fresh` are admission facts supplied by
    existing lifecycle/provenance authorities. This function invents no
    freshness threshold and never treats absent evidence as fresh by itself.
    """
    if type(game_id) is not int or game_id != FORTNITE_GEP_GAME_ID:
        return ContextProjection(
            "UNKNOWN", "NONE", "UNKNOWN", _phase(phase), _ranked(ranked),
            "INVALID_GAME_ID",
        )

    if evidence_current is not True or evidence_fresh is not True:
        return ContextProjection(
            "UNKNOWN", "NONE", "UNKNOWN", _phase(phase), _ranked(ranked),
            "LIFECYCLE_OR_FRESHNESS_NOT_ADMITTED",
        )

    playlist_class = (
        NO_BUILD_PLAYLISTS.get(playlist_mode, "UNKNOWN")
        if _exact_string(playlist_mode) else "UNKNOWN"
    )
    playlist_is_no_build = playlist_class != "UNKNOWN"

    # Exact documented values only: no trimming, case-folding, or mnemonic inference.
    if build_mode is not None:
        if build_mode == "Zero" and type(build_mode) is str:
            mode_status = "CONFIRMED_ZERO_BUILD"
            evidence_kind = "BUILD_MODE"
            diagnostic = None
        elif build_mode == "Build" and type(build_mode) is str:
            if playlist_is_no_build:
                mode_status = "UNKNOWN"
                evidence_kind = "NONE"
                diagnostic = "CONFLICTING_SIGNALS"
            else:
                mode_status = "REJECTED_BUILD_MODE"
                evidence_kind = "BUILD_MODE"
                diagnostic = None
                playlist_class = "UNKNOWN"
        else:
            mode_status = "UNKNOWN"
            evidence_kind = "NONE"
            diagnostic = "UNRECOGNIZED_BUILD_MODE"
            playlist_class = "UNKNOWN"
    elif playlist_is_no_build:
        mode_status = "CONFIRMED_ZERO_BUILD"
        evidence_kind = "ALLOWLISTED_PLAYLIST"
        diagnostic = None
    else:
        mode_status = "UNKNOWN"
        evidence_kind = "NONE"
        diagnostic = "INSUFFICIENT_MODE_EVIDENCE"

    return ContextProjection(
        mode_status,
        evidence_kind,
        playlist_class,
        _phase(phase),
        _ranked(ranked),
        diagnostic,
    )


def _phase(value: Any) -> str:
    return PHASES.get(value, "UNKNOWN") if _exact_string(value) else "UNKNOWN"


def _ranked(value: Any) -> Optional[bool]:
    return value if type(value) is bool else None
