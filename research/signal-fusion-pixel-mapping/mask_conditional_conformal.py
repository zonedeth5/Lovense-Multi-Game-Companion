"""Mask-conditional split-conformal prediction-set utility.

Research-only helper. Requires a labelled calibration split and exchangeability
within each fixed modality-availability mask. It does not calibrate the current
heuristic simulator or establish game performance.
"""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Iterable, Mapping, Sequence


def _validate_distribution(probabilities: Mapping[str, float]) -> None:
    if not probabilities:
        raise ValueError("probabilities must contain at least one class")
    values = list(probabilities.values())
    if any(not isinstance(value, (int, float)) or not math.isfinite(value) for value in values):
        raise ValueError("probabilities must be finite numbers")
    if any(value < 0.0 or value > 1.0 for value in values):
        raise ValueError("probabilities must lie in [0, 1]")
    if not math.isclose(sum(values), 1.0, rel_tol=1e-7, abs_tol=1e-7):
        raise ValueError("probabilities must sum to one")


def fit_mask_conditional_calibrator(
    calibration_rows: Iterable[tuple[str, Mapping[str, float], str]],
    alpha: float = 0.10,
) -> dict[str, object]:
    """Fit one split-conformal quantile per fixed availability mask.

    Each row is (availability_mask, class_probabilities, true_label).
    The mask must be fixed before calibration and use a stable canonical key.
    """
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
        # Finite-sample split-conformal order statistic, using 1-based indexing.
        rank = math.ceil((n + 1) * (1.0 - alpha))
        quantiles[mask] = 1.0 if rank > n else ordered[rank - 1]
        counts[mask] = n
    return {
        "alpha": alpha,
        "quantiles": quantiles,
        "counts": counts,
        "classes": sorted(class_universe),
        "calibration_rows": row_count,
        "method": "mask-conditional split conformal",
        "evidence_class": "DERIVATION; requires empirical calibration data for coverage assessment",
    }


def predict_set(
    calibrator: Mapping[str, object],
    availability_mask: str,
    probabilities: Mapping[str, float],
    max_set_size: int = 1,
) -> dict[str, object]:
    """Return a conformal prediction set; broad/unknown sets trigger abstention."""
    if max_set_size < 1:
        raise ValueError("max_set_size must be at least one")
    _validate_distribution(probabilities)
    quantiles = calibrator.get("quantiles")
    if not isinstance(quantiles, dict):
        raise ValueError("invalid calibrator: missing quantiles")
    if availability_mask not in quantiles:
        # Unknown masks have no supported calibration stratum: conservative set.
        selected = sorted(probabilities)
        return {"prediction_set": selected, "abstain": True, "reason": "uncalibrated_availability_mask"}
    threshold = float(quantiles[availability_mask])
    selected = sorted(
        label for label, probability in probabilities.items()
        if 1.0 - float(probability) <= threshold
    )
    if not selected:
        selected = sorted(probabilities)
    abstain = len(selected) > max_set_size
    return {
        "prediction_set": selected,
        "abstain": abstain,
        "reason": "prediction_set_too_wide" if abstain else None,
        "availability_mask": availability_mask,
        "calibration_count": calibrator["counts"][availability_mask],
    }
