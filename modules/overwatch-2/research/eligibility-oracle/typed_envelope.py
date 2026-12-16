"""Typed synthetic evidence envelope; never a rights or authorization engine."""
from dataclasses import dataclass
from datetime import datetime
from eligibility_oracle import conjunction

SCHEMA_VERSION = "synthetic-envelope-v1"
POLICY_VERSION = "synthetic-policy-v1"
ALLOWED_PURPOSES = frozenset({"research_review"})
REQUIRED_COMPONENTS = frozenset({"annotations", "code", "media", "model"})
REQUIRED_PREDICATES = frozenset({"authority","identity","license","privacy","provenance","purpose_fit","retention"})

def _nonempty(value, label):
    if not isinstance(value, str) or not value.strip(): raise ValueError(f"{label} must be non-empty")
def _timestamp(value, label):
    _nonempty(value,label)
    try: parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    except ValueError as exc: raise ValueError(f"{label} must be ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None: raise ValueError(f"{label} must include timezone")

@dataclass(frozen=True)
class AssetRevision:
    asset_id: str
    revision: str
@dataclass(frozen=True)
class EvidenceReference:
    evidence_id: str
    source_id: str
    source_revision: str
    observed_at: str
    status: str = "CURRENT"
@dataclass(frozen=True)
class PredicateAssessment:
    predicate_id: str
    state: str
    evidence: tuple = ()
    not_applicable_reason: str = ""
@dataclass(frozen=True)
class ComponentAssessment:
    component_id: str
    predicates: tuple
@dataclass(frozen=True)
class SyntheticEligibilityEnvelope:
    asset: AssetRevision
    purpose_id: str
    components: tuple
    policy_version: str
    schema_version: str
    evaluated_at: str
@dataclass(frozen=True)
class SyntheticEligibilityResult:
    asset: AssetRevision
    purpose_id: str
    component_ids: tuple
    eligibility: str
    evidence_ids: tuple
    policy_version: str
    schema_version: str
    evaluated_at: str
    authorization: str = "NOT_EVALUATED"

def _validate_evidence(ref):
    if not isinstance(ref,EvidenceReference): raise ValueError("evidence must be EvidenceReference")
    for field in ("evidence_id","source_id","source_revision"): _nonempty(getattr(ref,field),field)
    _timestamp(ref.observed_at,"evidence observed_at")
    if ref.status not in {"CURRENT","STALE","REVOKED"}: raise ValueError("unsupported evidence status")
    if ref.status != "CURRENT": raise ValueError("stale/revoked evidence cannot support an evaluated predicate")

def evaluate_envelope(envelope):
    if not isinstance(envelope,SyntheticEligibilityEnvelope): raise ValueError("invalid envelope type")
    if not isinstance(envelope.asset,AssetRevision): raise ValueError("asset must be AssetRevision")
    _nonempty(envelope.asset.asset_id,"asset_id"); _nonempty(envelope.asset.revision,"asset revision")
    if envelope.purpose_id not in ALLOWED_PURPOSES: raise ValueError("unregistered purpose")
    if envelope.policy_version != POLICY_VERSION: raise ValueError("unsupported policy version")
    if envelope.schema_version != SCHEMA_VERSION: raise ValueError("unsupported schema version")
    _timestamp(envelope.evaluated_at,"evaluated_at")
    if not isinstance(envelope.components,tuple) or not envelope.components: raise ValueError("components must be non-empty tuple")
    component_ids=[]; states=[]; evidence_ids=[]
    for component in envelope.components:
        if not isinstance(component,ComponentAssessment): raise ValueError("invalid component type")
        cid=component.component_id; _nonempty(cid,"component_id")
        if cid in component_ids: raise ValueError("duplicate component")
        component_ids.append(cid)
        if not isinstance(component.predicates,tuple): raise ValueError("predicates must be tuple")
        predicate_ids=[]
        for item in component.predicates:
            if not isinstance(item,PredicateAssessment): raise ValueError("invalid predicate type")
            pid=item.predicate_id; _nonempty(pid,"predicate_id")
            if pid not in REQUIRED_PREDICATES: raise ValueError("unrecognized predicate")
            if pid in predicate_ids: raise ValueError("duplicate predicate")
            predicate_ids.append(pid)
            if item.state not in {"T","F","U","NOT_APPLICABLE"}: raise ValueError("invalid predicate state")
            if not isinstance(item.evidence,tuple): raise ValueError("evidence must be tuple")
            if item.state in {"T","F"} and not item.evidence: raise ValueError("T/F requires evidence")
            if item.state=="U" and item.evidence: raise ValueError("U cannot carry asserted evidence")
            if item.state=="NOT_APPLICABLE":
                _nonempty(item.not_applicable_reason,"N/A reason")
                if not item.evidence: raise ValueError("N/A requires evidence")
            elif item.not_applicable_reason: raise ValueError("N/A reason only valid for NOT_APPLICABLE")
            for ref in item.evidence:
                _validate_evidence(ref)
                if ref.evidence_id in evidence_ids: raise ValueError("duplicate evidence id")
                evidence_ids.append(ref.evidence_id)
            states.append("T" if item.state=="NOT_APPLICABLE" else item.state)
        if set(predicate_ids)!=REQUIRED_PREDICATES: raise ValueError("missing required predicate")
    if set(component_ids)!=REQUIRED_COMPONENTS: raise ValueError("component inventory mismatch")
    return SyntheticEligibilityResult(envelope.asset,envelope.purpose_id,tuple(sorted(component_ids)),
        conjunction(states),tuple(sorted(evidence_ids)),envelope.policy_version,envelope.schema_version,envelope.evaluated_at)
