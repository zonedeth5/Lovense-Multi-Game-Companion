"""Offline validator for FTNZB raw-observation provenance v1.0.0.

Standard-library only. Validates metadata records; it does not ingest provider data,
perform network operations, or authorize downstream actions.
"""
from __future__ import annotations

from datetime import datetime
from math import isfinite
import re
from typing import Any

SCHEMA_ID = "ftnzb.raw-observation-provenance"
KNOWN_EVIDENCE = {"VERIFIED", "INFERRED", "NOT_RUN", "BLOCKED", "UNKNOWN"}
KNOWN_POLICY = {"ALLOWED", "DENIED", "REVIEW_REQUIRED", "UNKNOWN"}
SENSITIVE_KEYS = {
    "raw_payload", "payload", "access_token", "refresh_token", "token",
    "authorization", "password", "player_id", "playerid", "account_id",
    "accountid", "roster", "roster_data", "party_members",
    "unredacted_message", "provider_message",
}


def _is_nonnegative_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _has_sensitive_key(value: Any) -> bool:
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = str(key).strip().lower().replace("-", "_")
            if normalized in SENSITIVE_KEYS or normalized.endswith("_access_token"):
                return True
            if _has_sensitive_key(child):
                return True
    elif isinstance(value, list):
        return any(_has_sensitive_key(item) for item in value)
    return False


def _valid_utc_timestamp(value: Any) -> bool:
    if not isinstance(value, str) or not value.endswith("Z"):
        return False
    try:
        datetime.fromisoformat(value[:-1] + "+00:00")
        return True
    except ValueError:
        return False


def compare_monotonic(left: dict, right: dict) -> int | None:
    """Return -1/0/1 within one clock domain; None means incomparable."""
    if not isinstance(left, dict) or not isinstance(right, dict):
        return None
    if not left.get("clock_id") or left.get("clock_id") != right.get("clock_id"):
        return None
    a, b = left.get("monotonic_ns"), right.get("monotonic_ns")
    if not _is_nonnegative_int(a) or not _is_nonnegative_int(b):
        return None
    return (a > b) - (a < b)


def validate_correction(previous: dict, corrected: dict) -> tuple[bool, list[str]]:
    """Validate append-only correction linkage without mutating either input."""
    errors = []
    if not isinstance(previous, dict) or not isinstance(corrected, dict):
        return False, ["records_must_be_objects"]
    if previous.get("observation_id") == corrected.get("observation_id"):
        errors.append("correction_requires_new_observation_id")
    corrected_provenance = corrected.get("provenance", {})
    if not isinstance(corrected_provenance, dict):
        return False, ["correction_provenance_object_required"]
    lineage = corrected_provenance.get("lineage", {})
    if not isinstance(lineage, dict):
        return False, ["correction_lineage_object_required"]
    if lineage.get("supersedes_observation_id") != previous.get("observation_id"):
        errors.append("correction_must_link_to_previous_observation")
    if not lineage.get("correction_reason_code"):
        errors.append("correction_reason_code_required")
    return not errors, errors


def validate_observation(record: dict, seen_ids: set[str] | None = None) -> dict:
    """Return deterministic structural and downstream-interpretation decisions."""
    errors: list[str] = []
    if not isinstance(record, dict):
        return {"status": "REJECTED", "structurally_valid": False,
                "interpretable": False, "errors": ["record_must_be_object"]}
    if _has_sensitive_key(record):
        errors.append("sensitive_field_prohibited")
    observation_id = record.get("observation_id")
    if not isinstance(observation_id, str) or not observation_id.strip():
        errors.append("observation_id_required")
    if seen_ids is not None and observation_id in seen_ids:
        errors.append("duplicate_observation_id")

    provenance = record.get("provenance")
    if not isinstance(provenance, dict):
        errors.append("provenance_object_required")
        provenance = {}
    if provenance.get("schema_id") != SCHEMA_ID:
        errors.append("schema_id_mismatch")
    version = provenance.get("schema_version")
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        errors.append("schema_version_invalid")
    else:
        major = int(version.split(".", 1)[0])
        if major > 1:
            if errors:
                return {"status": "REJECTED", "structurally_valid": False,
                        "interpretable": False, "errors": errors}
            return {"status": "OPAQUE_UNSUPPORTED", "structurally_valid": False,
                    "interpretable": False, "errors": ["unsupported_schema_major_version"],
                    "preserve_opaque_metadata": True}
        if major != 1:
            errors.append("invalid_schema_major_version")

    provider = provenance.get("provider", {})
    adapter = provenance.get("adapter", {})
    if not isinstance(provider, dict) or not isinstance(adapter, dict):
        errors.append("provider_and_adapter_objects_required")
        provider, adapter = {}, {}
    for key in ("provider_id", "game_id", "feature_id", "provider_version", "provider_schema_version"):
        if not isinstance(provider.get(key), str) or not provider.get(key):
            errors.append("provider_" + key + "_required")
    for key in ("adapter_id", "adapter_version", "adapter_schema_version"):
        if not isinstance(adapter.get(key), str) or not adapter.get(key):
            errors.append("adapter_" + key + "_required")

    connection = provenance.get("connection", {})
    generation = connection.get("generation") if isinstance(connection, dict) else None
    if not _is_nonnegative_int(generation):
        errors.append("connection_generation_invalid")
    lifecycle = record.get("lifecycle_ref", {})
    if not isinstance(lifecycle, dict):
        errors.append("lifecycle_ref_required")
        lifecycle = {}
    if lifecycle.get("connection_generation") != generation:
        errors.append("lifecycle_generation_mismatch")
    if not lifecycle.get("contract_id") or not lifecycle.get("contract_version"):
        errors.append("lifecycle_contract_reference_required")

    source_time = provenance.get("source_time", {})
    if not isinstance(source_time, dict):
        errors.append("source_time_object_required")
        source_time = {}
    source_status = source_time.get("status")
    if source_status == "KNOWN":
        if not _valid_utc_timestamp(source_time.get("value")):
            errors.append("known_source_time_requires_rfc3339_utc")
        uncertainty = source_time.get("uncertainty_ms")
        if not _is_number(uncertainty) or not isfinite(uncertainty) or uncertainty < 0:
            errors.append("known_source_time_requires_nonnegative_uncertainty")
    elif source_status == "UNKNOWN":
        if source_time.get("value") is not None or source_time.get("uncertainty_ms") is not None:
            errors.append("unknown_source_time_requires_null_value_and_uncertainty")
    else:
        errors.append("source_time_status_invalid")

    received = provenance.get("received_time", {})
    if not isinstance(received, dict):
        errors.append("received_time_object_required")
        received = {}
    if not isinstance(received.get("clock_id"), str) or not received.get("clock_id"):
        errors.append("received_clock_id_required")
    if not _is_nonnegative_int(received.get("monotonic_ns")):
        errors.append("received_monotonic_ns_invalid")
    wall = received.get("wall_time_utc")
    if wall is not None and not _valid_utc_timestamp(wall):
        errors.append("received_wall_time_invalid")

    evidence = provenance.get("evidence", {})
    if not isinstance(evidence, dict) or not isinstance(evidence.get("status"), str) or evidence.get("status") not in KNOWN_EVIDENCE:
        errors.append("evidence_status_invalid_or_missing")
    elif evidence.get("reference") is not None and not isinstance(evidence.get("reference"), str):
        errors.append("evidence_reference_must_be_string_or_null")

    lineage = provenance.get("lineage", {})
    if not isinstance(lineage, dict):
        errors.append("lineage_object_required")

    if "event" in record and record["event"] is not None and not isinstance(record["event"], dict):
        errors.append("event_must_be_object_or_null")

    handling = record.get("handling", {})
    if not isinstance(handling, dict):
        errors.append("handling_object_required")
        handling = {}
    for key in ("retention_class", "retention_policy_ref"):
        if not isinstance(handling.get(key), str) or not handling.get(key):
            errors.append("handling_" + key + "_required")
    policy = handling.get("policy_disposition")
    policy_known = isinstance(policy, str) and policy in KNOWN_POLICY
    effective_policy = policy if policy_known else "UNKNOWN"

    structurally_valid = not errors
    evidence_verified = isinstance(evidence, dict) and evidence.get("status") == "VERIFIED"
    interpretable = structurally_valid and evidence_verified and effective_policy == "ALLOWED"
    return {
        "status": "ACCEPTED" if structurally_valid else "REJECTED",
        "structurally_valid": structurally_valid,
        "interpretable": interpretable,
        "effective_policy_disposition": effective_policy,
        "errors": errors,
    }
