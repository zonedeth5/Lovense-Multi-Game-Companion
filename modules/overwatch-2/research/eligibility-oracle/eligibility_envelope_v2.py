"""Additive, offline-only v2 eligibility envelope.

This module validates synthetic input structure and binds atomic predicate
records to a deterministic digest. It does not authenticate policies or
inventories, verify evidence truth or rights, or authorize any operation.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import re
from typing import Tuple

from eligibility_oracle import conjunction


GLOBAL_PREDICATE_NAMES = (
    "asset_identity",
    "platform_permission",
    "privacy_subject_constraints",
    "retention_deletion",
    "purpose_scope",
)
COMPONENT_PREDICATE_NAMES = (
    "license_permission",
    "grantor_authority",
)
SCHEMA_ID = "ow2-eligibility-envelope-v2"
PREDICATE_BASELINE_ID = "ow2-eligibility-predicate-baseline-v1"
_STATES = frozenset({"T", "F", "U"})
_APPLICABILITY = frozenset({"APPLICABLE", "NOT_APPLICABLE", "UNKNOWN"})
_EVIDENCE_STATUSES = frozenset({"CURRENT", "REVOKED", "UNKNOWN"})


def _required_text(value, field):
    if type(value) is not str or not value.strip():
        raise ValueError(f"{field} must be a non-empty built-in str")
    return value


def _timestamp(value, field):
    _required_text(value, field)
    # Accept one explicit RFC-3339-like profile only: uppercase T, seconds,
    # optional 1-6 digit decimal fraction, and Z or ±HH:MM timezone.
    # datetime.fromisoformat is not the grammar authority because it accepts
    # alternate separators, comma fractions, and second-resolution offsets.
    if not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}"
        r"(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})",
        value,
    ):
        raise ValueError(
            f"{field} must use YYYY-MM-DDTHH:MM:SS[.ffffff](Z|±HH:MM)"
        )
    # RFC 3339 uses -00:00 to mean the local offset is unknown, not UTC.
    # Reject it because canonical UTC normalization would erase that distinction.
    if value.endswith("-00:00"):
        raise ValueError(f"{field} cannot use the unknown local offset -00:00")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed


@dataclass(frozen=True)
class EvidenceReference:
    evidence_id: str
    source_id: str
    source_revision: str
    observed_at: str
    status: str = "UNKNOWN"

    def __post_init__(self):
        _required_text(self.evidence_id, "evidence_id")
        _required_text(self.source_id, "source_id")
        _required_text(self.source_revision, "source_revision")
        _timestamp(self.observed_at, "observed_at")
        if not isinstance(self.status, str) or self.status not in _EVIDENCE_STATUSES:
            raise ValueError("status must be CURRENT, REVOKED, or UNKNOWN")


@dataclass(frozen=True)
class PredicateInput:
    predicate_name: str
    state: str
    applicability: str = "APPLICABLE"
    not_applicable_reason: str = None
    evidence_references: Tuple[EvidenceReference, ...] = ()

    def __post_init__(self):
        _required_text(self.predicate_name, "predicate_name")
        if not isinstance(self.state, str) or self.state not in _STATES:
            raise ValueError("state must be exactly T, F, or U")
        if not isinstance(self.applicability, str) or self.applicability not in _APPLICABILITY:
            raise ValueError("unsupported applicability")
        if isinstance(self.evidence_references, (str, bytes)):
            raise ValueError("evidence_references must be a sequence")
        try:
            refs = tuple(self.evidence_references)
        except TypeError as exc:
            raise ValueError("evidence_references must be a sequence") from exc
        if any(not isinstance(ref, EvidenceReference) for ref in refs):
            raise ValueError("every evidence reference must be an EvidenceReference")
        object.__setattr__(self, "evidence_references", refs)
        if self.applicability == "NOT_APPLICABLE":
            _required_text(self.not_applicable_reason, "not_applicable_reason")
        elif self.not_applicable_reason is not None:
            raise ValueError("not_applicable_reason requires NOT_APPLICABLE applicability")
        if self.applicability == "UNKNOWN" and self.state != "U":
            raise ValueError("UNKNOWN applicability input must use U")
        if self.applicability == "APPLICABLE" and self.state in {"T", "F"} and not refs:
            raise ValueError("T/F applicable predicates require evidence references")


@dataclass(frozen=True)
class ComponentInput:
    component_id: str
    predicates: Tuple[PredicateInput, ...]

    def __post_init__(self):
        _required_text(self.component_id, "component_id")
        if isinstance(self.predicates, (str, bytes)):
            raise ValueError("predicates must be a sequence")
        try:
            values = tuple(self.predicates)
        except TypeError as exc:
            raise ValueError("predicates must be a sequence") from exc
        if any(not isinstance(item, PredicateInput) for item in values):
            raise ValueError("component predicates must be PredicateInput records")
        object.__setattr__(self, "predicates", values)


@dataclass(frozen=True)
class EnvelopeRequest:
    asset_id: str
    asset_revision: str
    purpose_id: str
    global_predicates: Tuple[PredicateInput, ...]
    components: Tuple[ComponentInput, ...]
    evaluated_at: str

    def __post_init__(self):
        for field in ("asset_id", "asset_revision", "purpose_id"):
            _required_text(getattr(self, field), field)
        _timestamp(self.evaluated_at, "evaluated_at")
        for field in ("global_predicates", "components"):
            raw = getattr(self, field)
            if isinstance(raw, (str, bytes)):
                raise ValueError(f"{field} must be a sequence")
            try:
                values = tuple(raw)
            except TypeError as exc:
                raise ValueError(f"{field} must be a sequence") from exc
            object.__setattr__(self, field, values)
        if any(not isinstance(p, PredicateInput) for p in self.global_predicates):
            raise ValueError("global_predicates must contain PredicateInput records")
        if any(not isinstance(c, ComponentInput) for c in self.components):
            raise ValueError("components must contain ComponentInput records")


@dataclass(frozen=True)
class PredicateEvaluation:
    scope: str
    scope_id: str
    predicate_name: str
    state: str
    applicability: str
    not_applicable_reason: str
    evidence_references: Tuple[EvidenceReference, ...]


@dataclass(frozen=True)
class EligibilityEnvelopeV2Result:
    asset_id: str
    asset_revision: str
    purpose_id: str
    schema_id: str
    predicate_baseline_id: str
    content_eligibility: str
    trusted_eligibility: str
    policy_authenticity: str
    inventory_authenticity: str
    inventory_completeness: str
    subject_binding: str
    predicate_evaluations: Tuple[PredicateEvaluation, ...]
    evaluation_digest: str
    authorization: str = "NOT_EVALUATED"


def _effective_state(item):
    # Without a trusted applicability authority, N/A is not exculpatory.
    if item.applicability in {"NOT_APPLICABLE", "UNKNOWN"}:
        return "U"
    return item.state


def _canonical_timestamp(value):
    """Normalize an aware ISO-8601 timestamp to UTC for digest semantics."""
    return _timestamp(value, "timestamp").astimezone(timezone.utc).isoformat(
        timespec="microseconds"
    ).replace("+00:00", "Z")


def _evidence_payload(ref):
    return {
        "evidence_id": ref.evidence_id,
        "source_id": ref.source_id,
        "source_revision": ref.source_revision,
        "observed_at": _canonical_timestamp(ref.observed_at),
        "status": ref.status,
    }


def _evidence_sort_key(ref):
    return (
        ref.evidence_id,
        ref.source_id,
        ref.source_revision,
        _canonical_timestamp(ref.observed_at),
        ref.status,
    )


def _canonical_evidence_references(references):
    return tuple(sorted(references, key=_evidence_sort_key))


def _canonical_evidence_payloads(references):
    return [_evidence_payload(ref) for ref in _canonical_evidence_references(references)]


def _canonical_payload(request, evaluations):
    return {
        "schema_id": SCHEMA_ID,
        "predicate_baseline_id": PREDICATE_BASELINE_ID,
        "asset_id": request.asset_id,
        "asset_revision": request.asset_revision,
        "purpose_id": request.purpose_id,
        "evaluated_at": _canonical_timestamp(request.evaluated_at),
        "global_predicates": [
            {
                "predicate_name": p.predicate_name,
                "input_state": p.state,
                "applicability": p.applicability,
                "not_applicable_reason": p.not_applicable_reason,
                "evidence_references": _canonical_evidence_payloads(p.evidence_references),
            }
            for p in sorted(request.global_predicates, key=lambda x: x.predicate_name)
        ],
        "components": [
            {
                "component_id": c.component_id,
                "predicates": [
                    {
                        "predicate_name": p.predicate_name,
                        "input_state": p.state,
                        "applicability": p.applicability,
                        "not_applicable_reason": p.not_applicable_reason,
                        "evidence_references": _canonical_evidence_payloads(p.evidence_references),
                    }
                    for p in sorted(c.predicates, key=lambda x: x.predicate_name)
                ],
            }
            for c in sorted(request.components, key=lambda x: x.component_id)
        ],
        "effective_evaluations": [
            {
                "scope": e.scope,
                "scope_id": e.scope_id,
                "predicate_name": e.predicate_name,
                "state": e.state,
                "applicability": e.applicability,
                "not_applicable_reason": e.not_applicable_reason,
                "evidence_references": _canonical_evidence_payloads(e.evidence_references),
            }
            for e in sorted(
                evaluations,
                key=lambda item: (item.scope, item.scope_id, item.predicate_name),
            )
        ],
        "trust_gates": {
            "policy_authenticity": "U",
            "inventory_authenticity": "U",
            "inventory_completeness": "U",
            "subject_binding": "U",
        },
        "authorization": "NOT_EVALUATED",
    }


def _revalidate_request(request):
    """Re-run constructor invariants at the evaluator boundary.

    Frozen dataclasses prevent ordinary assignment, not deliberate mutation via
    object.__setattr__. Revalidation ensures such malformed objects cannot
    bypass the input contract before digest construction or aggregation.
    """
    EnvelopeRequest.__post_init__(request)
    for item in request.global_predicates:
        PredicateInput.__post_init__(item)
        for ref in item.evidence_references:
            EvidenceReference.__post_init__(ref)
    for component in request.components:
        ComponentInput.__post_init__(component)
        for item in component.predicates:
            PredicateInput.__post_init__(item)
            for ref in item.evidence_references:
                EvidenceReference.__post_init__(ref)


def evaluate_envelope_v2(request: EnvelopeRequest) -> EligibilityEnvelopeV2Result:
    """Validate fixed synthetic schema, emit atomic records, and bind a digest."""
    if type(request) is not EnvelopeRequest:
        raise ValueError("request must be an EnvelopeRequest")
    _revalidate_request(request)

    evaluation_time = _timestamp(request.evaluated_at, "evaluated_at")
    all_predicates = list(request.global_predicates)
    for component in request.components:
        all_predicates.extend(component.predicates)
    for item in all_predicates:
        if item.applicability == "APPLICABLE" and item.state in {"T", "F"}:
            if any(ref.status != "CURRENT" for ref in item.evidence_references):
                raise ValueError("T/F applicable predicates require CURRENT evidence references")
        for ref in item.evidence_references:
            if _timestamp(ref.observed_at, "observed_at") > evaluation_time:
                raise ValueError("evidence observed_at cannot be later than evaluated_at")

    global_names = tuple(p.predicate_name for p in request.global_predicates)
    if len(global_names) != len(set(global_names)) or set(global_names) != set(GLOBAL_PREDICATE_NAMES):
        raise ValueError("global predicate inventory must exactly match package baseline")
    if not request.components:
        raise ValueError("at least one component is required")

    component_ids = tuple(c.component_id for c in request.components)
    if len(component_ids) != len(set(component_ids)):
        raise ValueError("duplicate component_id")

    evaluations = []
    for item in request.global_predicates:
        evaluations.append(PredicateEvaluation(
            scope="global",
            scope_id="global",
            predicate_name=item.predicate_name,
            state=_effective_state(item),
            applicability=item.applicability,
            not_applicable_reason=item.not_applicable_reason,
            evidence_references=_canonical_evidence_references(item.evidence_references),
        ))

    for component in request.components:
        names = tuple(p.predicate_name for p in component.predicates)
        if len(names) != len(set(names)) or set(names) != set(COMPONENT_PREDICATE_NAMES):
            raise ValueError(
                f"component {component.component_id} predicates must exactly match package baseline"
            )
        for item in component.predicates:
            evaluations.append(PredicateEvaluation(
                scope="component",
                scope_id=component.component_id,
                predicate_name=item.predicate_name,
                state=_effective_state(item),
                applicability=item.applicability,
                not_applicable_reason=item.not_applicable_reason,
                evidence_references=_canonical_evidence_references(item.evidence_references),
            ))

    # Canonicalize the complete returned representation, not only its digest.
    evaluations.sort(key=lambda item: (item.scope, item.scope_id, item.predicate_name))

    # Aggregate is recomputed solely from the emitted atomic records.
    content = conjunction(item.state for item in evaluations)
    trust_states = ("U", "U", "U", "U")
    trusted = conjunction((content,) + trust_states)
    payload = _canonical_payload(request, tuple(evaluations))
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    digest = hashlib.sha256(encoded).hexdigest()

    return EligibilityEnvelopeV2Result(
        asset_id=request.asset_id,
        asset_revision=request.asset_revision,
        purpose_id=request.purpose_id,
        schema_id=SCHEMA_ID,
        predicate_baseline_id=PREDICATE_BASELINE_ID,
        content_eligibility=content,
        trusted_eligibility=trusted,
        policy_authenticity="U",
        inventory_authenticity="U",
        inventory_completeness="U",
        subject_binding="U",
        predicate_evaluations=tuple(evaluations),
        evaluation_digest=digest,
        authorization="NOT_EVALUATED",
    )
