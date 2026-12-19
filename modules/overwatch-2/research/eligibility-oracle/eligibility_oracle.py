"""Pure synthetic oracle for three-valued predicate aggregation.

This primitive evaluates supplied evidence states only. It does not resolve
rights, inspect assets, or authorize any real-world operation.
"""
_VALID_STATES = frozenset({"T", "F", "U"})


def _validated_states(predicates):
    if isinstance(predicates, (str, bytes)):
        raise ValueError("predicates must be an iterable of state values, not str or bytes")
    try:
        values = tuple(predicates)
    except TypeError as exc:
        raise ValueError("predicates must be an iterable of state values") from exc
    if not values:
        raise ValueError("at least one predicate is required")
    if any(not isinstance(value, str) or value not in _VALID_STATES for value in values):
        raise ValueError("predicate values must be exactly 'T', 'F', or 'U'")
    return values


def conjunction(predicates):
    """Return F if any input is F, T if all are T, otherwise U."""
    values = _validated_states(predicates)
    if "F" in values:
        return "F"
    if all(value == "T" for value in values):
        return "T"
    return "U"


def eligibility_decision(predicates):
    """Summarize supplied synthetic evidence; this is not an authorization."""
    if not isinstance(predicates, dict) or not predicates:
        raise ValueError("predicates must be a non-empty mapping")
    if any(not isinstance(name, str) or not name.strip() for name in predicates):
        raise ValueError("predicate names must be non-empty strings")
    result = conjunction(predicates.values())
    reason = {
        "T": "ALL_SUPPLIED_PREDICATES_TRUE",
        "F": "CONTRADICTED",
        "U": "INSUFFICIENT_EVIDENCE",
    }[result]
    return {
        "eligibility": result,
        "all_supplied_predicates_true": result == "T",
        "reason": reason,
        "predicate_count": len(predicates),
        "authorization": "NOT_EVALUATED",
    }
