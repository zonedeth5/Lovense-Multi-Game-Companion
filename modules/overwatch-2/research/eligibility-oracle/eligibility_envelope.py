"""Typed synthetic envelope for purpose/component-scoped evidence.

This adapter validates declared structure and provenance binding only. It does
not verify evidence truth, resolve legal rights, or authorize an operation.
"""
from dataclasses import dataclass, replace
from datetime import datetime
import hashlib
import json
from typing import FrozenSet, Tuple

from eligibility_oracle import conjunction

_STATES = frozenset({"T", "F", "U"})
_APPLICABILITY = frozenset({"APPLICABLE", "NOT_APPLICABLE", "UNKNOWN"})
_EVIDENCE_STATUSES = frozenset({"CURRENT", "REVOKED", "UNKNOWN"})


def _required_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _timestamp(value, field):
    _required_text(value, field)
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
class PredicateRecord:
    predicate_name: str
    state: str
    applicability: str = "APPLICABLE"
    evidence_ref: EvidenceReference = None
    not_applicable_reason: str = None

    def __post_init__(self):
        _required_text(self.predicate_name, "predicate_name")
        if not isinstance(self.state, str) or self.state not in _STATES:
            raise ValueError("state must be exactly 'T', 'F', or 'U'")
        if not isinstance(self.applicability, str) or self.applicability not in _APPLICABILITY:
            raise ValueError("unsupported applicability state")
        if self.applicability == "NOT_APPLICABLE":
            if self.state != "T":
                raise ValueError("NOT_APPLICABLE must map to T only after explicit evidence")
            _required_text(self.not_applicable_reason, "not_applicable_reason")
            if not isinstance(self.evidence_ref, EvidenceReference) or self.evidence_ref.status != "CURRENT":
                raise ValueError("NOT_APPLICABLE requires CURRENT evidence")
        elif self.applicability == "UNKNOWN":
            if self.state != "U":
                raise ValueError("UNKNOWN applicability must remain U")
            if self.not_applicable_reason is not None:
                raise ValueError("UNKNOWN applicability cannot carry a NOT_APPLICABLE reason")
            if self.evidence_ref is not None and not isinstance(self.evidence_ref, EvidenceReference):
                raise ValueError("evidence_ref must be an EvidenceReference")
        else:
            if self.not_applicable_reason is not None:
                raise ValueError("not_applicable_reason is only valid for NOT_APPLICABLE")
            if self.state in {"T", "F"}:
                if not isinstance(self.evidence_ref, EvidenceReference):
                    raise ValueError("T/F predicates require an evidence reference")
                if self.evidence_ref.status != "CURRENT":
                    raise ValueError("T/F predicates require CURRENT evidence")
            elif self.evidence_ref is not None and not isinstance(self.evidence_ref, EvidenceReference):
                raise ValueError("evidence_ref must be an EvidenceReference")


@dataclass(frozen=True)
class ComponentRecord:
    component_id: str
    predicates: Tuple[PredicateRecord, ...]

    def __post_init__(self):
        _required_text(self.component_id, "component_id")
        if isinstance(self.predicates, (str, bytes)):
            raise ValueError("predicates must be a sequence of PredicateRecord")
        try:
            object.__setattr__(self, "predicates", tuple(self.predicates))
        except TypeError as exc:
            raise ValueError("predicates must be a sequence of PredicateRecord") from exc
        if not self.predicates or any(not isinstance(p, PredicateRecord) for p in self.predicates):
            raise ValueError("component predicates must be a non-empty sequence of PredicateRecord")


@dataclass(frozen=True)
class EnvelopePolicy:
    schema_version: str
    policy_version: str
    supported_purpose_ids: FrozenSet[str]
    required_component_ids: FrozenSet[str]
    required_predicate_names: FrozenSet[str]

    def __post_init__(self):
        _required_text(self.schema_version, "schema_version")
        _required_text(self.policy_version, "policy_version")
        for field in ("supported_purpose_ids", "required_component_ids", "required_predicate_names"):
            raw_values = getattr(self, field)
            if isinstance(raw_values, (str, bytes)):
                raise ValueError(f"{field} must be a set-like collection, not str or bytes")
            try:
                values = frozenset(raw_values)
            except TypeError as exc:
                raise ValueError(f"{field} must be a set-like collection") from exc
            if not values or any(not isinstance(v, str) or not v.strip() for v in values):
                raise ValueError(f"{field} must be a non-empty set of non-empty strings")
            object.__setattr__(self, field, values)


@dataclass(frozen=True)
class EligibilityEnvelope:
    asset_id: str
    asset_revision: str
    purpose_id: str
    components: Tuple[ComponentRecord, ...]
    schema_version: str
    policy_version: str
    evaluated_at: str

    def __post_init__(self):
        for field in ("asset_id", "asset_revision", "purpose_id", "schema_version", "policy_version"):
            _required_text(getattr(self, field), field)
        _timestamp(self.evaluated_at, "evaluated_at")
        if isinstance(self.components, (str, bytes)):
            raise ValueError("components must be a sequence of ComponentRecord")
        try:
            object.__setattr__(self, "components", tuple(self.components))
        except TypeError as exc:
            raise ValueError("components must be a sequence of ComponentRecord") from exc
        if not self.components or any(not isinstance(c, ComponentRecord) for c in self.components):
            raise ValueError("components must be a non-empty sequence of ComponentRecord")


@dataclass(frozen=True)
class EligibilityEnvelopeResult:
    asset_id: str
    asset_revision: str
    purpose_id: str
    component_ids: Tuple[str, ...]
    schema_version: str
    policy_version: str
    evaluated_at: str
    eligibility: str
    evidence_ids: Tuple[str, ...]
    evidence_references: Tuple[EvidenceReference, ...]
    evaluation_digest: str
    authorization: str = "NOT_EVALUATED"


def _evidence_payload(ref):
    return {
        "evidence_id": ref.evidence_id,
        "source_id": ref.source_id,
        "source_revision": ref.source_revision,
        "observed_at": ref.observed_at,
        "status": ref.status,
    }


def _binding_digest(envelope, policy):
    components = []
    for component in sorted(envelope.components, key=lambda item: item.component_id):
        predicates = []
        for predicate in sorted(component.predicates, key=lambda item: item.predicate_name):
            predicates.append({
                "predicate_name": predicate.predicate_name,
                "state": predicate.state,
                "applicability": predicate.applicability,
                "not_applicable_reason": predicate.not_applicable_reason,
                "evidence_ref": _evidence_payload(predicate.evidence_ref) if predicate.evidence_ref else None,
            })
        components.append({"component_id": component.component_id, "predicates": predicates})
    payload = {
        "asset_id": envelope.asset_id,
        "asset_revision": envelope.asset_revision,
        "purpose_id": envelope.purpose_id,
        "components": components,
        "schema_version": envelope.schema_version,
        "policy_version": envelope.policy_version,
        "evaluated_at": envelope.evaluated_at,
        "policy": {
            "supported_purpose_ids": sorted(policy.supported_purpose_ids),
            "required_component_ids": sorted(policy.required_component_ids),
            "required_predicate_names": sorted(policy.required_predicate_names),
        },
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def evaluate_envelope(envelope: EligibilityEnvelope, policy: EnvelopePolicy) -> EligibilityEnvelopeResult:
    """Validate exact scope/provenance binding and aggregate supplied states; never authorize."""
    if not isinstance(envelope, EligibilityEnvelope) or not isinstance(policy, EnvelopePolicy):
        raise ValueError("envelope and policy must use the typed envelope classes")
    if envelope.schema_version != policy.schema_version:
        raise ValueError("schema version does not match policy")
    if envelope.policy_version != policy.policy_version:
        raise ValueError("policy version does not match policy")
    if envelope.purpose_id not in policy.supported_purpose_ids:
        raise ValueError("purpose_id is not supported by this policy")

    evaluated_at = _timestamp(envelope.evaluated_at, "evaluated_at")
    component_ids = [c.component_id for c in envelope.components]
    if len(component_ids) != len(set(component_ids)):
        raise ValueError("duplicate component_id")
    if set(component_ids) != set(policy.required_component_ids):
        raise ValueError("component inventory does not exactly match policy")

    all_states = []
    evidence_by_id = {}
    for component in envelope.components:
        names = [p.predicate_name for p in component.predicates]
        if len(names) != len(set(names)):
            raise ValueError(f"duplicate predicate name in component {component.component_id}")
        if set(names) != set(policy.required_predicate_names):
            raise ValueError(f"predicate inventory mismatch in component {component.component_id}")
        for predicate in component.predicates:
            all_states.append(predicate.state)
            ref = predicate.evidence_ref
            if ref is not None:
                observed_at = _timestamp(ref.observed_at, "evidence observed_at")
                if observed_at > evaluated_at:
                    raise ValueError("evidence observed_at cannot be later than evaluated_at")
                prior = evidence_by_id.get(ref.evidence_id)
                if prior is not None and prior != ref:
                    raise ValueError("conflicting evidence references share an evidence_id")
                evidence_by_id[ref.evidence_id] = ref

    result_state = conjunction(all_states)
    refs = tuple(evidence_by_id[key] for key in sorted(evidence_by_id))
    return EligibilityEnvelopeResult(
        asset_id=envelope.asset_id,
        asset_revision=envelope.asset_revision,
        purpose_id=envelope.purpose_id,
        component_ids=tuple(sorted(component_ids)),
        schema_version=envelope.schema_version,
        policy_version=envelope.policy_version,
        evaluated_at=envelope.evaluated_at,
        eligibility=result_state,
        evidence_ids=tuple(ref.evidence_id for ref in refs),
        evidence_references=refs,
        evaluation_digest=_binding_digest(envelope, policy),
        authorization="NOT_EVALUATED",
    )


# Expose dataclasses.replace for concise immutable fixture construction.
replace = replace
