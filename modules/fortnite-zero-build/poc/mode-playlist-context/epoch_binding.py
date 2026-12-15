"""Pure offline binding gate between lifecycle epochs and context projections.

This module does not create lifecycle state, collect provider data, or grant
command/bridge/device authority. It only decides whether a context projection
is bound to the currently admitted local match epoch.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional


@dataclass(frozen=True)
class EpochBindingResult:
    accepted: bool
    reason: str
    context: Optional[Any] = None


def bind_context_to_lifecycle_epoch(
    context: Any,
    *,
    observation_generation: Any,
    observation_epoch_id: Any,
    lifecycle_generation: Any,
    active_epoch_id: Any,
    lifecycle_eligible: Any,
) -> EpochBindingResult:
    """Return context only when provider generation and match epoch both match.

    All identifiers are opaque and compared exactly. No coercion, inference,
    fallback, or epoch creation is performed. A caller supplies the lifecycle
    model's already-derived eligibility predicate.
    """
    if lifecycle_eligible is not True:
        return EpochBindingResult(False, "LIFECYCLE_NOT_ELIGIBLE")

    if type(observation_generation) is not int or type(lifecycle_generation) is not int:
        return EpochBindingResult(False, "INVALID_GENERATION")

    if observation_generation != lifecycle_generation:
        return EpochBindingResult(False, "GENERATION_MISMATCH")

    if not isinstance(observation_epoch_id, str) or not observation_epoch_id:
        return EpochBindingResult(False, "MISSING_OBSERVATION_EPOCH")

    if not isinstance(active_epoch_id, str) or not active_epoch_id:
        return EpochBindingResult(False, "NO_ACTIVE_EPOCH")

    if observation_epoch_id != active_epoch_id:
        return EpochBindingResult(False, "EPOCH_MISMATCH")

    return EpochBindingResult(True, "BOUND_TO_CURRENT_EPOCH", context)
