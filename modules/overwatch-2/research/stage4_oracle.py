"""Synthetic reference oracle for CANONICAL-FEATURE-IO-001 Stage 4.

This module is intentionally test-only. It is not a project schema,
production adapter, data-ingestion path, or runtime dependency.
"""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from numbers import Real


class ContractError(ValueError):
    """Stable machine-readable contract failure; args[0] is the error code."""


def _fail(code: str) -> None:
    raise ContractError(code)


def algorithm_projection(record: dict, allowlist: list[str]) -> dict:
    """Return only explicitly allowlisted fields from canonical input_values."""
    values = record.get("input_values")
    if not isinstance(values, dict):
        _fail("INPUT_VALUES_INVALID")
    if len(set(allowlist)) != len(allowlist):
        _fail("ALLOWLIST_DUPLICATE_FIELD")
    missing = [field_id for field_id in allowlist if field_id not in values]
    if missing:
        _fail("ALLOWLIST_FIELD_MISSING")
    return {field_id: values[field_id] for field_id in allowlist}


def dependency_components(records: list[dict]) -> list[list[str]]:
    """Build connected components over shared typed dependency identities."""
    ids = [record.get("id") for record in records]
    if any(not isinstance(item, str) or not item for item in ids):
        _fail("RECORD_ID_INVALID")
    if len(set(ids)) != len(ids):
        _fail("RECORD_ID_DUPLICATE")

    parent = {item: item for item in ids}

    def find(item: str) -> str:
        while parent[item] != item:
            parent[item] = parent[parent[item]]
            item = parent[item]
        return item

    def union(left: str, right: str) -> None:
        a, b = find(left), find(right)
        if a != b:
            parent[max(a, b)] = min(a, b)

    owner_by_dependency = {}
    for record in records:
        record_id = record["id"]
        dependencies = record.get("dependency_keys")
        if dependencies is None:
            _fail("DEPENDENCY_IDENTITY_UNKNOWN")
        if not isinstance(dependencies, list):
            _fail("DEPENDENCY_KEYS_INVALID")
        for dependency in dependencies:
            if (not isinstance(dependency, (tuple, list)) or len(dependency) != 2
                    or not all(isinstance(part, str) and part for part in dependency)):
                _fail("DEPENDENCY_KEY_INVALID")
            key = tuple(dependency)
            if key in owner_by_dependency:
                union(record_id, owner_by_dependency[key])
            else:
                owner_by_dependency[key] = record_id

    groups = defaultdict(list)
    for record_id in ids:
        groups[find(record_id)].append(record_id)
    return sorted((sorted(group) for group in groups.values()), key=lambda group: group[0])


def validate_split_closure(records: list[dict]) -> bool:
    """Require every dependency-connected component to have exactly one split."""
    by_id = {record["id"]: record for record in records}
    for component in dependency_components(records):
        splits = {by_id[record_id].get("split") for record_id in component}
        if None in splits or "UNASSIGNED" in splits:
            _fail("SPLIT_UNASSIGNED")
        if len(splits) != 1:
            _fail("SPLIT_COMPONENT_CROSSING")
    return True


def fit_train_mean(records: list[dict], field: str) -> Real:
    """Fit a scalar mean from TRAIN rows only; never inspect other partitions."""
    training_values = [record[field] for record in records if record.get("split") == "TRAIN" and field in record]
    if not training_values:
        _fail("TRAINING_VALUES_EMPTY")
    if any(not isinstance(value, Real) or isinstance(value, bool) for value in training_values):
        _fail("TRAINING_VALUE_TYPE_INVALID")
    return sum(training_values) / len(training_values)


def map_manifest_field(field_id: str, bindings: dict) -> str:
    """Resolve only by exact stable source Field ID; never by approximate name."""
    binding = bindings.get(field_id)
    if binding is None:
        _fail("FIELD_MAPPING_MISSING")
    if not isinstance(binding, dict):
        _fail("FIELD_MAPPING_INVALID")
    canonical_id = binding.get("canonical_field_id")
    if not isinstance(canonical_id, str) or not canonical_id:
        _fail("FIELD_MAPPING_TARGET_INVALID")
    return canonical_id


def convert_unit(value: Real, source_unit: str, target_unit: str, transform_version: str):
    """Apply a tiny explicit synthetic conversion table with a pinned version."""
    if transform_version != "unit-convert-v1":
        _fail("UNIT_TRANSFORM_VERSION_UNSUPPORTED")
    if not isinstance(value, Real) or isinstance(value, bool):
        _fail("UNIT_VALUE_TYPE_INVALID")
    factors = {("s", "ms"): 1000, ("m", "cm"): 100}
    if source_unit == target_unit:
        return value
    factor = factors.get((source_unit, target_unit))
    if factor is None:
        _fail("UNIT_CONVERSION_UNSUPPORTED")
    return value * factor


def preserve_label_state(status: str) -> str:
    """Preserve distinct label epistemic states; reject undeclared values."""
    allowed = {"KNOWN", "UNKNOWN", "AMBIGUOUS", "MISSING", "REJECTED", "NOT_APPLICABLE"}
    if status not in allowed:
        _fail("LABEL_STATUS_UNSUPPORTED")
    return status


def canonical_digest(value: dict, serializer_version: str) -> str:
    """Hash deterministic JSON bytes under an explicit serializer version."""
    if serializer_version != "json-c14n-v1":
        _fail("SERIALIZER_VERSION_UNSUPPORTED")
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    payload = (serializer_version + "\0" + encoded).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def result_binding(input_digest: str, algorithm_id: str, algorithm_version: str,
                   adapter_version: str, config_digest: str, runtime_id: str,
                   seed: int | None, deterministic: bool) -> dict:
    """Bind result identity to input and exact algorithm/adapter/config/runtime."""
    return {
        "input_digest": input_digest,
        "algorithm_id": algorithm_id,
        "algorithm_version": algorithm_version,
        "adapter_version": adapter_version,
        "config_digest": config_digest,
        "runtime_id": runtime_id,
        "seed": seed,
        "deterministic": deterministic,
    }


def reproducibility_status(deterministic: bool, seed: int | None) -> str:
    if deterministic:
        if seed is None:
            _fail("SEED_REQUIRED_FOR_DETERMINISTIC_DECLARATION")
        return "DETERMINISTIC_DECLARED"
    return "DECLARED_NONDETERMINISTIC"
