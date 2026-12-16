"""Hypothesis H4: Multimodal Timestamp-Aligned Conformal Fusion Gate.

Adapts timestamp_alignment.py and mask_conditional_conformal.py from
origin/research/signal-fusion-pixel-mapping into a runtime decision gate between:
  - Visual detector (H1 ONNX killfeed row)
  - Audio detector  (H3 WASAPI elimination chime)

Also implements OMNI-SYNTH Omega Section VII conditional layer-emergence check:
  E_l = I(Y; h_2 | h_1),  R_l = I(Y; h_1 | h_2),  I(Y; h_2) - I(Y; h_1) = E_l - R_l
so we can empirically verify whether audio actually adds net mutual information
about self_elimination over vision alone on paired clips before promoting fusion.
"""
from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Hashable, Iterable, Mapping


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
    numeric = (
        item.arrival_time,
        now_reference_time,
        max_age_seconds,
        max_future_skew_seconds,
        max_offset_uncertainty_seconds,
    )
    if any(not math.isfinite(v) for v in numeric):
        return AlignmentDecision(False, None, None, "non_finite_time_or_limit")
    if max_age_seconds < 0 or max_future_skew_seconds < 0 or max_offset_uncertainty_seconds < 0:
        return AlignmentDecision(False, None, None, "negative_limit")
    if item.event_time is None or not item.clock_domain:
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
    if not math.isfinite(tolerance_seconds) or tolerance_seconds < 0:
        raise ValueError("tolerance_seconds must be finite and non-negative")
    if not left.eligible or not right.eligible:
        return False
    if left.corrected_event_time is None or right.corrected_event_time is None:
        return False
    return abs(left.corrected_event_time - right.corrected_event_time) <= tolerance_seconds


def _validate_distribution(probabilities: Mapping[str, float]) -> None:
    if not probabilities:
        raise ValueError("probabilities must contain at least one class")
    values = list(probabilities.values())
    if any(not isinstance(v, (int, float)) or not math.isfinite(v) for v in values):
        raise ValueError("probabilities must be finite numbers")
    if any(v < 0.0 or v > 1.0 for v in values):
        raise ValueError("probabilities must lie in [0, 1]")
    if not math.isclose(sum(values), 1.0, rel_tol=1e-7, abs_tol=1e-7):
        raise ValueError("probabilities must sum to one")


def fit_mask_conditional_calibrator(
    calibration_rows: Iterable[tuple[str, Mapping[str, float], str]],
    alpha: float = 0.10,
) -> dict[str, object]:
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha must lie strictly between zero and one")
    scores: dict[str, list[float]] = defaultdict(list)
    class_universe: set[str] = set()
    row_count = 0
    for mask, probabilities, true_label in calibration_rows:
        if not isinstance(mask, str) or not mask:
            raise ValueError("availability mask must be a non-empty string")
        _validate_distribution(probabilities)
        if true_label not in probabilities:
            raise ValueError("true label must be present in the class distribution")
        class_universe.update(probabilities)
        scores[mask].append(1.0 - float(probabilities[true_label]))
        row_count += 1
    if row_count == 0:
        raise ValueError("calibration data must not be empty")

    quantiles: dict[str, float] = {}
    counts: dict[str, int] = {}
    for mask, mask_scores in scores.items():
        ordered = sorted(mask_scores)
        n = len(ordered)
        rank = math.ceil((n + 1) * (1.0 - alpha))
        quantiles[mask] = 1.0 if rank > n else ordered[rank - 1]
        counts[mask] = n
    return {
        "alpha": alpha,
        "quantiles": quantiles,
        "counts": counts,
        "classes": sorted(class_universe),
        "calibration_rows": row_count,
    }


def predict_set(
    calibrator: Mapping[str, object],
    availability_mask: str,
    probabilities: Mapping[str, float],
    max_set_size: int = 1,
) -> dict[str, object]:
    if max_set_size < 1:
        raise ValueError("max_set_size must be at least one")
    _validate_distribution(probabilities)
    quantiles = calibrator.get("quantiles")
    if not isinstance(quantiles, dict):
        raise ValueError("invalid calibrator: missing quantiles")
    if availability_mask not in quantiles:
        return {"prediction_set": sorted(probabilities), "abstain": True, "reason": "uncalibrated_availability_mask"}
    threshold = float(quantiles[availability_mask])
    selected = sorted(label for label, p in probabilities.items() if 1.0 - float(p) <= threshold)
    if not selected:
        selected = sorted(probabilities)
    abstain = len(selected) > max_set_size
    return {
        "prediction_set": selected,
        "abstain": abstain,
        "reason": "prediction_set_too_wide" if abstain else None,
        "availability_mask": availability_mask,
    }


def _mutual_information(pairs: Iterable[tuple[Hashable, Hashable]]) -> float:
    counts = Counter(pairs)
    total = sum(counts.values())
    if total == 0:
        return 0.0
    px = Counter()
    py = Counter()
    for (x, y), c in counts.items():
        px[x] += c
        py[y] += c
    mi = 0.0
    for (x, y), c in counts.items():
        pxy = c / total
        mi += pxy * math.log2((pxy * total * total) / (px[x] * py[y]))
    return mi


def _conditional_mi(triples: Iterable[tuple[Hashable, Hashable, Hashable]]) -> float:
    """Empirical I(A; B | C) in bits."""
    by_c: dict[Hashable, list[tuple[Hashable, Hashable]]] = defaultdict(list)
    total = 0
    for a, b, c in triples:
        by_c[c].append((a, b))
        total += 1
    if total == 0:
        return 0.0
    return sum((len(rows) / total) * _mutual_information(rows) for rows in by_c.values())


@dataclass(frozen=True)
class EmergenceReport:
    mi_h1: float
    mi_h2: float
    e_l: float
    r_l: float
    net_gain: float


def compute_conditional_emergence(
    targets: Iterable[Hashable],
    h_prev: Iterable[Hashable],
    h_curr: Iterable[Hashable],
) -> EmergenceReport:
    """OMNI-SYNTH Omega Section VII: E_l = I(Y; h_curr | h_prev), R_l = I(Y; h_prev | h_curr)."""
    rows = list(zip(targets, h_prev, h_curr, strict=True))
    mi1 = _mutual_information((y, h1) for y, h1, _ in rows)
    mi2 = _mutual_information((y, h2) for y, _, h2 in rows)
    e_l = _conditional_mi((y, h2, h1) for y, h1, h2 in rows)
    r_l = _conditional_mi((y, h1, h2) for y, h1, h2 in rows)
    return EmergenceReport(mi_h1=mi1, mi_h2=mi2, e_l=e_l, r_l=r_l, net_gain=e_l - r_l)


@dataclass(frozen=True)
class FusionOutcome:
    emit_event: bool
    label: str
    availability_mask: str
    reason: str
    confidence: float


class MultimodalFusionGate:
    """Fuses aligned visual + audio evidence through a mask-conditional conformal gate."""

    def __init__(self, calibrator: Mapping[str, object], alignment_tolerance_sec: float = 0.65):
        self.calibrator = calibrator
        self.alignment_tolerance_sec = alignment_tolerance_sec

    def decide(
        self,
        *,
        now_sec: float,
        vis_evidence: TimedEvidence | None,
        vis_prob_elim: float | None,
        aud_evidence: TimedEvidence | None,
        aud_prob_self: float | None,
    ) -> FusionOutcome:
        vis_ok = False
        aud_ok = False
        vis_dec = None
        aud_dec = None

        if vis_evidence is not None and vis_prob_elim is not None:
            vis_dec = assess_evidence(
                vis_evidence,
                now_reference_time=now_sec,
                max_age_seconds=1.5,
                max_future_skew_seconds=0.1,
                max_offset_uncertainty_seconds=0.05,
            )
            vis_ok = vis_dec.eligible

        if aud_evidence is not None and aud_prob_self is not None:
            aud_dec = assess_evidence(
                aud_evidence,
                now_reference_time=now_sec,
                max_age_seconds=1.5,
                max_future_skew_seconds=0.1,
                max_offset_uncertainty_seconds=0.05,
            )
            aud_ok = aud_dec.eligible

        if vis_ok and aud_ok:
            assert vis_dec is not None and aud_dec is not None
            if not within_alignment_window(vis_dec, aud_dec, tolerance_seconds=self.alignment_tolerance_sec):
                return FusionOutcome(False, "UNKNOWN", "vis+aud", "temporal_misalignment", 0.0)
            mask = "vis+aud"
            assert vis_prob_elim is not None and aud_prob_self is not None
            p_self = max(0.0, min(1.0, 0.45 * vis_prob_elim + 0.55 * aud_prob_self))
        elif vis_ok:
            mask = "vis_only"
            assert vis_prob_elim is not None
            # Vision alone sees teammate kills too, so p_self is bounded conservatively.
            p_self = max(0.0, min(1.0, 0.50 * vis_prob_elim))
        elif aud_ok:
            mask = "aud_only"
            assert aud_prob_self is not None
            p_self = max(0.0, min(1.0, 0.85 * aud_prob_self))
        else:
            return FusionOutcome(False, "UNKNOWN", "none", "no_eligible_evidence", 0.0)

        probs = {"self_elimination": p_self, "teammate_or_none": 1.0 - p_self}
        res = predict_set(self.calibrator, mask, probs, max_set_size=1)
        if res["abstain"]:
            return FusionOutcome(False, "UNKNOWN", mask, str(res["reason"]), p_self)
        label = str(res["prediction_set"][0])
        return FusionOutcome(label == "self_elimination", label, mask, "accepted", p_self)
