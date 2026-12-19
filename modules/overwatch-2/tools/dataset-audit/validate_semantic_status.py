#!/usr/bin/env python3
"""Offline synthetic semantic-state and lineage consistency audit for OW2-PAIR-001.c.

This composes the draft .a record validator and .b source-group audit. It does
not establish label truth, infer semantics, or authorize live event generation.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from validate_provenance_contract import validate_record
from validate_source_groups import audit_source_groups

SEMANTIC_STATES = {"UNREVIEWED", "REVIEWED_CONFIRMED", "AMBIGUOUS", "UNKNOWN", "REJECTED"}


def _records(document: Any) -> list:
    records = document.get("records") if isinstance(document, dict) else document
    if not isinstance(records, list):
        raise ValueError("document must be an array or contain a records array")
    return records


def audit_semantic_status(document: Any) -> dict:
    records = _records(document)
    errors: list[str] = []
    warnings: list[str] = []
    results: list[dict] = []
    record_by_id: dict[str, dict] = {}
    annotation_ids: dict[str, list[str]] = {}

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            errors.append(f"records[{index}]: expected object")
            continue
        record_id = record.get("record_id")
        if not isinstance(record_id, str) or not record_id.strip():
            errors.append(f"records[{index}]: missing record_id")
            record_id = f"<index:{index}>"
        elif record_id in record_by_id:
            errors.append(f"duplicate record_id: {record_id}")
        else:
            record_by_id[record_id] = record

        annotation = record.get("annotation")
        if not isinstance(annotation, dict):
            errors.append(f"{record_id}: missing annotation object")
            annotation = {}
        semantic = annotation.get("semantic_review_status")
        if not isinstance(semantic, str) or semantic not in SEMANTIC_STATES:
            errors.append(f"{record_id}: unsupported semantic_review_status")
            semantic = None

        annotation_id = annotation.get("annotation_id")
        if isinstance(annotation_id, str) and annotation_id.strip():
            annotation_ids.setdefault(annotation_id, []).append(record_id)

        lineage = record.get("lineage")
        if not isinstance(lineage, dict):
            errors.append(f"{record_id}: missing lineage object")
            lineage = {}
        parents = lineage.get("parent_record_ids", [])
        if not isinstance(parents, list) or any(not isinstance(p, str) or not p.strip() for p in parents):
            errors.append(f"{record_id}: invalid parent_record_ids")
            parents = []
        elif len(parents) != len(set(parents)):
            errors.append(f"{record_id}: duplicate parent_record_ids")
        if record_id in parents:
            errors.append(f"{record_id}: record cannot be its own parent")

        evidence_refs = lineage.get("evidence_refs", [])
        if not isinstance(evidence_refs, list) or any(not isinstance(v, str) or not v.strip() for v in evidence_refs):
            errors.append(f"{record_id}: invalid evidence_refs")
            evidence_refs = []
        elif len(evidence_refs) != len(set(evidence_refs)):
            errors.append(f"{record_id}: duplicate evidence_refs")

        base = validate_record(record)
        for error in base.get("errors", []):
            errors.append(f"{record_id}: {error}")

        normalized = annotation.get("normalized_label")
        has_normalized = isinstance(normalized, str) and bool(normalized.strip())
        review_evidence = bool(evidence_refs)
        eligible = bool(
            base.get("valid")
            and base.get("eligible_for_temporal_grouping")
            and semantic == "REVIEWED_CONFIRMED"
            and has_normalized
            and review_evidence
        )
        if semantic != "REVIEWED_CONFIRMED" and has_normalized:
            warnings.append(f"{record_id}: normalized label retained but suppressed from positive ground truth ({semantic})")
        if semantic == "REVIEWED_CONFIRMED" and not review_evidence:
            warnings.append(f"{record_id}: confirmed label lacks lineage evidence reference; positive eligibility withheld")
        if semantic == "REVIEWED_CONFIRMED" and not has_normalized:
            warnings.append(f"{record_id}: confirmed review lacks normalized_label; positive eligibility withheld")

        results.append({
            "record_id": record_id,
            "semantic_review_status": semantic,
            "normalized_label_present": has_normalized,
            "review_evidence_present": review_evidence,
            "eligible_for_positive_event_ground_truth": eligible,
            "parent_record_ids": parents,
        })

    for annotation_id, owners in sorted(annotation_ids.items()):
        if len(owners) > 1:
            errors.append(f"duplicate annotation_id {annotation_id}: {', '.join(sorted(owners))}")

    # Parent references are document-local in this prototype: the audit input
    # must contain the full lineage closure, rather than silently accepting
    # dangling references to unavailable records.
    for result in results:
        child_id = result["record_id"]
        child = record_by_id.get(child_id)
        if child is None:
            continue
        child_prov = child.get("provenance") if isinstance(child.get("provenance"), dict) else {}
        for parent_id in result["parent_record_ids"]:
            parent = record_by_id.get(parent_id)
            if parent is None:
                errors.append(f"{child_id}: dangling parent_record_id {parent_id}")
                continue
            parent_prov = parent.get("provenance") if isinstance(parent.get("provenance"), dict) else {}
            for field in ("source_group_id", "split_assignment"):
                child_value, parent_value = child_prov.get(field), parent_prov.get(field)
                if child_value is not None and parent_value is not None and child_value != parent_value:
                    errors.append(f"{child_id}: parent {parent_id} conflicts on provenance.{field}")

    # Detect cycles in the directed child -> parent graph.
    graph = {r["record_id"]: r["parent_record_ids"] for r in results if r["record_id"] in record_by_id}
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            errors.append(f"lineage cycle detected at {node}")
            return
        if node in visited:
            return
        visiting.add(node)
        for parent in graph.get(node, []):
            if parent in graph:
                visit(parent)
        visiting.remove(node)
        visited.add(node)

    for node in graph:
        visit(node)

    try:
        source_group_audit = audit_source_groups(records)
    except (TypeError, ValueError) as exc:
        source_group_audit = {"valid": False, "errors": [f"source-group audit failed: {exc}"], "warnings": []}
    errors.extend(f"source_group_audit: {e}" for e in source_group_audit.get("errors", []))
    warnings.extend(f"source_group_audit: {w}" for w in source_group_audit.get("warnings", []))

    eligible_count = sum(r["eligible_for_positive_event_ground_truth"] for r in results)
    return {
        "valid": not errors,
        "records_checked": len(records),
        "eligible_positive_records": eligible_count if not errors else 0,
        "abstained_records": sum(not r["eligible_for_positive_event_ground_truth"] for r in results),
        "results": results,
        "errors": errors,
        "warnings": warnings,
        "source_group_audit_valid": source_group_audit.get("valid", False),
        "lineage_reference_scope": "DOCUMENT_LOCAL",
        "mode": "OFFLINE_SYNTHETIC_ONLY",
        "semantic_truth": "NOT_ESTABLISHED_BY_STRUCTURAL_VALIDATION",
        "real_dataset_validation": "NOT_ESTABLISHED_BY_SYNTHETIC_FIXTURES",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", required=True)
    parser.add_argument("--synthetic-only", action="store_true", required=True)
    parser.add_argument("--report-json", required=True)
    args = parser.parse_args()
    fixture = Path(__file__).resolve().parent / "tests" / "fixtures" / "provenance_contract_smoke.json"
    document = json.loads(fixture.read_text(encoding="utf-8"))
    report = audit_semantic_status(document)
    output = Path(args.report_json)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("valid", "records_checked", "eligible_positive_records", "abstained_records", "errors", "warnings")}, indent=2))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
