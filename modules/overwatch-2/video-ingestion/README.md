# Overwatch Video Ingestion

This directory is the coordination point for the Overwatch video research and ingestion work. The workflow, definitions, schemas, research proposals, and implementation experiments all belong to the same repository, but they are at different maturity levels. Do not treat presence in this directory or a Git branch as approval to acquire media or adopt a pipeline.

## Operating baseline

- [Unified research and ingestion process](UNIFIED_VIDEO_RESEARCH_INGESTION_PROCESS_v0.1.md) — shared lifecycle and boundaries for discovery, metadata, rights, timestamp mapping, ownership, workers, and evidence.
- [Immutable change-control charter](PIPELINE_CHANGE_CONTROL_CHARTER_v0.1.md) — candidate isolation and the evidence, review, and loop-vote gates required before canonical adoption.
- [Formal definitions register](FORMAL_DEFINITIONS_REGISTER_v0.1.md) — provisional definitions and invariants; amendments must retain their lineage.
- [Metric registry](OW2_VIDEO_METRIC_REGISTRY_v1.0.0.json) — typed metric names, units, dependencies, and unavailable states.

The pipeline remains design-only. The 0.3.0 manifest schema and its conformance vectors are a reconciled successor **draft**, not a canonical contract or validated implementation. Earlier 0.2.0 schema/vector candidates remain preserved as evidence; their repeated P01 identifiers do not make them separate test executions.

## Parallel work reconciliation

The following branches were inspected against `community-development` at `0b7babec687009e617ec92100b171277d6aa2394`. Exact heads are recorded so later work can revalidate branch movement rather than rely on this snapshot.

| Track | Snapshot | Distinct contribution | Current disposition |
|---|---|---|---|
| `candidate/ow2-single-ps1-video-ingestion` | `83f5e845b8006b50ed8fa577180cec3a7abd6bfc` | Larger PowerShell candidate, synthetic integration harness, Windows workflow, and repair record. | **Not adopted.** Latest observed Windows run `50481291047` failed during FFmpeg segmentation after the earlier harness/native-stderr failures. The branch is 42 commits ahead and 16 behind the current base, with unrelated changes in its total diff; do not merge it wholesale. |
| `ow2-video-ingestion-ps1-poc` | `c3626041adc6b93df194d1d3f489e657200ac656` | Smaller, separate PowerShell runner at the same path as the larger candidate. | **Not adopted.** The two scripts are competing implementations, not additive files; preserve both branch histories and compare behavior before selecting or replacing either. |
| `research/ow2-video-cycle-2026-12-19` | `d19a7880277cddc27b7bb150668be67b9579adcc` | Read-only catalog identity audit tool and a research-cycle proposal/reconciliation. | **Not adopted.** The branch also changes or removes unrelated governance files. Its tool's in-memory run reported 112 rows, 112 source keys, and no duplicates, but this is a candidate audit result—not a full media-identity, playback, rights, or content-equivalence verification. |

These are all branches of this repository, not separate repositories. Their non-overlapping research artifacts and competing implementations should not be collapsed into one runtime by concatenating files or merging branch histories wholesale.

## Safe integration sequence

1. Keep each candidate and its source commit intact; recheck current heads before preparing any integration.
2. Resolve the larger runner's failing synthetic FFmpeg segmentation test and rerun its Windows PowerShell 5.1 workflow to completion. The last observed result is a failure, not a pass.
3. Review the smaller runner and catalog audit independently; do not process real media or infer acquisition authority from public URLs.
4. Prepare a path-limited integration proposal on the active development base. Preserve candidate provenance and keep unresolved branches separate.
5. Apply the charter's evidence and review gates and pin the registered loop electorate before any adoption vote. No loop roster, vote, or canonical implementation is asserted here.

Until those gates are met, use this index to find the work; do not run materialization modes or merge candidate branches into the canonical pipeline.
