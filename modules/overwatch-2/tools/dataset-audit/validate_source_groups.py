#!/usr/bin/env python3
"""Offline synthetic source-group, duplicate, and cross-version audit.

Consumes the draft OW2-PAIR-001.a provenance envelope. Exact SHA-256 equality
is treated as byte identity, not semantic equivalence. This tool never infers
source independence from filenames or dataset version labels.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any


def _records(document: Any) -> list:
    if isinstance(document, dict):
        records = document.get("records")
    else:
        records = document
    if not isinstance(records, list):
        raise ValueError("document must be an array or contain a records array")
    return records


def audit_source_groups(document: Any) -> dict:
    records = _records(document)
    errors: list[str] = []
    warnings: list[str] = []
    groups: dict[str, list[dict]] = defaultdict(list)
    hashes: dict[str, list[dict]] = defaultdict(list)
    asset_versions: dict[tuple[str, str], list[dict]] = defaultdict(list)
    seen_record_ids: set[str] = set()

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            errors.append(f"records[{index}]: expected object")
            continue
        record_id = record.get("record_id")
        if not isinstance(record_id, str) or not record_id.strip():
            errors.append(f"records[{index}]: missing record_id")
            record_id = f"<index:{index}>"
        elif record_id in seen_record_ids:
            errors.append(f"duplicate record_id: {record_id}")
        seen_record_ids.add(record_id)

        provenance = record.get("provenance")
        if not isinstance(provenance, dict):
            errors.append(f"{record_id}: missing provenance object")
            continue

        dataset_id = provenance.get("dataset_id")
        dataset_version = provenance.get("dataset_version")
        asset_id = provenance.get("asset_id")
        digest = provenance.get("asset_sha256")
        group_id = provenance.get("source_group_id")
        split = provenance.get("split_assignment")
        status = provenance.get("verification_status")

        if status == "VERIFIED":
            if not isinstance(group_id, str) or not group_id.strip():
                errors.append(f"{record_id}: VERIFIED provenance requires source_group_id")
            if not isinstance(split, str) or not split.strip():
                errors.append(f"{record_id}: VERIFIED provenance requires split_assignment")
        elif status in ("UNKNOWN", "PARTIAL", "CONFLICTED", "REJECTED"):
            warnings.append(f"{record_id}: provenance status {status} is not independently auditable")
        else:
            warnings.append(f"{record_id}: provenance verification status missing or unrecognized")

        item = {
            "record_id": record_id,
            "dataset_id": dataset_id,
            "dataset_version": dataset_version,
            "asset_id": asset_id,
            "asset_sha256": digest,
            "source_group_id": group_id,
            "split_assignment": split,
        }
        if isinstance(group_id, str) and group_id.strip():
            groups[group_id].append(item)
        if isinstance(digest, str) and len(digest) == 64 and all(c in "0123456789abcdef" for c in digest):
            hashes[digest].append(item)
        else:
            warnings.append(f"{record_id}: no valid lowercase SHA-256; duplicate-byte audit incomplete")
        if isinstance(dataset_id, str) and isinstance(asset_id, str):
            asset_versions[(dataset_id, asset_id)].append(item)

    group_split_conflicts = []
    for group_id, items in sorted(groups.items()):
        splits = sorted({i["split_assignment"] for i in items if isinstance(i["split_assignment"], str) and i["split_assignment"]})
        if len(splits) > 1:
            group_split_conflicts.append({"source_group_id": group_id, "splits": splits,
                                          "record_ids": sorted(i["record_id"] for i in items)})
            errors.append(f"source_group_id {group_id} spans multiple splits: {', '.join(splits)}")

    exact_duplicate_conflicts = []
    for digest, items in sorted(hashes.items()):
        distinct_groups = sorted({i["source_group_id"] for i in items if isinstance(i["source_group_id"], str) and i["source_group_id"]})
        distinct_splits = sorted({i["split_assignment"] for i in items if isinstance(i["split_assignment"], str) and i["split_assignment"]})
        if len(distinct_groups) > 1 or len(distinct_splits) > 1:
            exact_duplicate_conflicts.append({
                "asset_sha256": digest,
                "source_group_ids": distinct_groups,
                "splits": distinct_splits,
                "record_ids": sorted(i["record_id"] for i in items),
            })
            errors.append(f"identical asset bytes cross source groups or splits: {digest}")

    cross_version = []
    for (dataset_id, asset_id), items in sorted(asset_versions.items()):
        versions = sorted({i["dataset_version"] for i in items if isinstance(i["dataset_version"], str)})
        digests = sorted({i["asset_sha256"] for i in items if isinstance(i["asset_sha256"], str)})
        groups_for_asset = sorted({i["source_group_id"] for i in items if isinstance(i["source_group_id"], str) and i["source_group_id"]})
        if len(versions) > 1:
            cross_version.append({
                "dataset_id": dataset_id,
                "asset_id": asset_id,
                "versions": versions,
                "source_group_ids": groups_for_asset,
                "distinct_hash_count": len(digests),
                "record_ids": sorted(i["record_id"] for i in items),
            })
            if len(groups_for_asset) > 1:
                errors.append(f"asset identity {dataset_id}/{asset_id} changes source_group_id across versions")
            if len(digests) > 1:
                warnings.append(f"asset identity {dataset_id}/{asset_id} changed bytes across versions; review lineage")

    return {
        "valid": not errors,
        "records_checked": len(records),
        "source_groups_checked": len(groups),
        "exact_hashes_checked": len(hashes),
        "cross_version_assets_observed": len(cross_version),
        "group_split_conflicts": group_split_conflicts,
        "exact_duplicate_conflicts": exact_duplicate_conflicts,
        "cross_version_assets": cross_version,
        "errors": errors,
        "warnings": warnings,
        "mode": "OFFLINE_SYNTHETIC_OR_USER_AUTHORIZED_LOCAL_INPUT_ONLY",
        "semantic_duplicate_detection": "NOT_PERFORMED",
        "source_independence": "NOT_INFERRED",
        "real_dataset_validation": "NOT_ESTABLISHED_BY_SYNTHETIC_FIXTURES",
    }
