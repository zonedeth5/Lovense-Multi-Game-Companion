"""Test-only, synthetic oracle for the OW2-SRC-005 eligibility predicate.

This module is deliberately isolated under research/. It is not imported by
application code and does not inspect or authorize real assets.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

TRUTH_VALUES = ("T", "F", "U")
PREDICATES = (
    "asset_identity",
    "component_license_scope",
    "grantor_authority",
    "platform_access",
    "privacy_publicity",
    "retention_deletion",
    "purpose_compatibility",
)

_GATE_LABELS = {
    "T": "PREDICATE_GATE_PASS",
    "F": "BLOCKED",
    "U": "HOLD",
}


def kleene_and(values: tuple[str, ...] | list[str]) -> str:
    """Return strong-Kleene conjunction for T/F/U values."""
    if not values:
        raise ValueError("at least one required predicate is needed")
    invalid = [value for value in values if value not in TRUTH_VALUES]
    if invalid:
        raise ValueError(f"invalid truth value(s): {invalid!r}")
    if "F" in values:
        return "F"
    if all(value == "T" for value in values):
        return "T"
    return "U"


def resolve_not_applicable(
    *, marked_not_applicable: bool, reason: str | None, evidence_ref: str | None
) -> str:
    """Map justified non-applicability to T; otherwise keep it unknown.

    The caller must preserve the reason and evidence reference in its audit
    record. A bare NOT_APPLICABLE flag cannot satisfy a required predicate.
    """
    if not marked_not_applicable:
        raise ValueError("this resolver only handles NOT_APPLICABLE entries")
    if isinstance(reason, str) and reason.strip() and isinstance(evidence_ref, str) and evidence_ref.strip():
        return "T"
    return "U"


def evaluate_asset_purpose_gate(predicates: Mapping[str, Any]) -> dict[str, Any]:
    """Evaluate the seven synthetic predicate groups without truth coercion.

    Missing required predicate keys become U. Unknown extra keys and invalid
    values are rejected, preventing misspellings from silently disappearing.
    """
    if not isinstance(predicates, Mapping):
        raise TypeError("predicates must be a mapping")

    extra = sorted(set(predicates) - set(PREDICATES))
    if extra:
        raise ValueError(f"unexpected predicate key(s): {extra!r}")

    normalized: dict[str, str] = {}
    for name in PREDICATES:
        value = predicates.get(name, "U")
        if not isinstance(value, str) or value not in TRUTH_VALUES:
            raise ValueError(f"{name}: expected one of {TRUTH_VALUES!r}")
        normalized[name] = value

    aggregate = kleene_and(list(normalized.values()))
    return {
        "aggregate": aggregate,
        "gate_status": _GATE_LABELS[aggregate],
        "predicate_values": normalized,
        "false_predicates": [name for name, value in normalized.items() if value == "F"],
        "unknown_predicates": [name for name, value in normalized.items() if value == "U"],
        "permission_granted": False,
        "disclaimer": (
            "PREDICATE_GATE_PASS is not legal clearance, publisher approval, "
            "or authorization for acquisition, training, redistribution, "
            "production, live use, or device actuation."
        ),
    }
