"""Pure synthetic oracle for purpose-scoped, three-valued eligibility checks.

This module evaluates evidence states only. It does not inspect assets, resolve
licenses, or authorize any real-world acquisition or use.
"""

_VALID_STATES = frozenset({"T", "F", "U"})


def _validated_states(predicates):
    values = tuple(predicates)
    if not values:
        raise ValueError("at least one predicate is required")
    if any(not isinstance(value, str) or value not in _VALID_STATES for value in values):
        raise ValueError("predicate values must be exactly 'T', 'F', or 'U'")
    return values


def conjunction(predicates):
    """Return strong-Kleene conjunction: F if any F, else T if all T, else U."""
    values = _validated_states(predicates)
    if "F" in values:
        return "F"
    if all(value == "T" for value in values):
        return "T"
    return "U"


def eligibility_decision(predicates):
    """Evaluate named evidence predicates; only an all-true result is permitted."""
    if not isinstance(predicates, dict) or not predicates:
        raise ValueError("predicates must be a non-empty mapping")
    if any(not isinstance(name, str) or not name.strip() for name in predicates):
        raise ValueError("predicate names must be non-empty strings")

    result = conjunction(predicates.values())
    reason = {
        "T": "ALL_PREDICATES_SUPPORTED",
        "F": "CONTRADICTED",
        "U": "INSUFFICIENT_EVIDENCE",
    }[result]
    return {
        "eligibility": result,
        "permitted": result == "T",
        "reason": reason,
        "predicate_count": len(predicates),
    }
