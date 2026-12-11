"""Timestamp-aware evidence eligibility and bounded cross-modal alignment.

This utility does not estimate clock offsets. Offsets and uncertainty bounds must
come from a separately validated source-specific calibration procedure.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class TimedEvidence:
    source: str
    event_time: float | None
    arrival_time: float
    clock_domain: str | None
    offset_to_reference: float | None = None
    offset_uncertainty: float | None = None


@dataclass(frozen=True)
class AlignmentDecision:
    eligible: bool
    corrected_event_time: float | None
    age_seconds: float | None
    reason: str


def assess_evidence(
    item: TimedEvidence,
    *,
    now_reference_time: float,
    max_age_seconds: float,
    max_future_skew_seconds: float,
    max_offset_uncertainty_seconds: float,
) -> AlignmentDecision:
    """Assess freshness after explicit clock-domain correction."""
    numeric = (item.arrival_time, now_reference_time, max_age_seconds,
               max_future_skew_seconds, max_offset_uncertainty_seconds)
    if any(not math.isfinite(value) for value in numeric):
        return AlignmentDecision(False, None, None, "non_finite_time_or_limit")
    if max_age_seconds < 0 or max_future_skew_seconds < 0 or max_offset_uncertainty_seconds < 0:
        return AlignmentDecision(False, None, None, "negative_limit")
    if item.event_time is None or item.clock_domain is None or not item.clock_domain:
        return AlignmentDecision(False, None, None, "unknown_event_clock")
    if not math.isfinite(item.event_time):
        return AlignmentDecision(False, None, None, "non_finite_event_time")
    if item.offset_to_reference is None or item.offset_uncertainty is None:
        return AlignmentDecision(False, None, None, "uncalibrated_clock_offset")
    if not math.isfinite(item.offset_to_reference) or not math.isfinite(item.offset_uncertainty):
        return AlignmentDecision(False, None, None, "non_finite_clock_calibration")
    if item.offset_uncertainty < 0:
        return AlignmentDecision(False, None, None, "negative_clock_uncertainty")
    if item.offset_uncertainty > max_offset_uncertainty_seconds:
        return AlignmentDecision(False, None, None, "clock_uncertainty_too_high")

    corrected = item.event_time + item.offset_to_reference
    age = now_reference_time - corrected
    if age < -max_future_skew_seconds:
        return AlignmentDecision(False, corrected, age, "event_from_future")
    if age > max_age_seconds:
        return AlignmentDecision(False, corrected, age, "stale_event")
    return AlignmentDecision(True, corrected, age, "eligible")


def within_alignment_window(
    left: AlignmentDecision,
    right: AlignmentDecision,
    *,
    tolerance_seconds: float,
) -> bool:
    """Return true only when both inputs are eligible and corrected times align."""
    if not math.isfinite(tolerance_seconds) or tolerance_seconds < 0:
        raise ValueError("tolerance_seconds must be finite and non-negative")
    if not left.eligible or not right.eligible:
        return False
    if left.corrected_event_time is None or right.corrected_event_time is None:
        return False
    return abs(left.corrected_event_time - right.corrected_event_time) <= tolerance_seconds
