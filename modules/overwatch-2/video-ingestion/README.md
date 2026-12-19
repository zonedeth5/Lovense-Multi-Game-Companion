# Overwatch Video Ingestion

This directory is the coordination point for the Overwatch video research and ingestion work. The workflow, definitions, schemas, research proposals, and implementation experiments all belong to the same repository, but they are at different maturity levels. Do not treat presence in this directory or a Git branch as approval to acquire media or adopt a pipeline.

## Operating baseline

- [Unified research and ingestion process](UNIFIED_VIDEO_RESEARCH_INGESTION_PROCESS_v0.1.md) — shared lifecycle and boundaries for discovery, metadata, rights, timestamp mapping, ownership, workers, and evidence.
- [Immutable change-control charter](PIPELINE_CHANGE_CONTROL_CHARTER_v0.1.md) — candidate isolation and the evidence, review, and loop-vote gates required before canonical adoption.
- [Formal definitions register](FORMAL_DEFINITIONS_REGISTER_v0.1.md) — provisional definitions and invariants; amendments must retain their lineage.
- [Metric registry](OW2_VIDEO_METRIC_REGISTRY_v1.0.0.json) — typed metric names, units, dependencies, and unavailable states.

The pipeline remains design-only. The 0.3.0 manifest schema and its conformance vectors are a reconciled successor **draft**, not a canonical contract or validated implementation. Earlier 0.2.0 schema/vector candidates remain preserved as evidence; their repeated P01 identifiers do not make them separate test executions.

## Consolidated candidate artifacts

- [PowerShell intake/chunking experiment](Invoke-OW2VideoIngestion.ps1) — explicitly noncanonical; catalog mode is metadata-only, materialization requires source-specific authority evidence.
- [Windows PowerShell 5.1 synthetic integration harness](Test-OW2VideoIngestion.Integration.ps1) — uses a synthetic video fixture and local backup emulator.
- [Candidate repair/evidence record](OW2-VIDEO-INGEST-PS1-CANDIDATE-REPAIR-2026-12-19.md) — records test failures, fixes, and remaining gates.
- [Read-only catalog identity audit](../tools/audit_video_catalog.py) and [unit tests](../tools/test_audit_video_catalog.py) — canonicalizes supported YouTube/replay-page IDs; it does not inspect media bytes.
- [Catalog identity reconciliation](../research/OW2_VIDEO_CATALOG_IDENTITY_RECONCILIATION_2026-12-19.md) and [research-cycle proposal](../research/OW2_VIDEO_RESEARCH_CYCLE_2026-12-19_PROPOSAL.md) — preserved as additive research records, not canonical catalog admissions.

## Consolidated candidate tracks

Selected work from the parallel branches is now brought together in this repository and review branch, without merging branch histories or unrelated governance changes.

| Track | Snapshot | Distinct contribution | Current disposition |
|---|---|---|---|
| `candidate/ow2-single-ps1-video-ingestion` | Source head `17447306f7fe703667bf4adb4aee7127429d4d50`; tested script/harness head `859de27dea80ff126f93d6a9a95f4f8417aeea9c` | PowerShell candidate, synthetic integration harness, Windows workflow, and repair record. | Included as a **noncanonical candidate**. Windows PowerShell 5.1 run `50481571970` passed the 15 embedded assertions, 112-row metadata-only catalog preflight, and synthetic download/probe/chunk/label/local-backup flow. No real media was accessed. |
| `ow2-video-ingestion-ps1-poc` | `c3626041adc6b93df194d1d3f489e657200ac656`; merged to `main` by PR #15 | Smaller, separate PowerShell runner at the same path. | The consolidated candidate replaces that same-path POC because it has stronger source-specific authority checks and a passing Windows integration suite. The POC's original source remains in Git history; no other CLI consumers were found. This is a candidate selection, not canonical pipeline adoption. |
| `research/ow2-video-cycle-2026-12-19` | `d19a7880277cddc27b7bb150668be67b9579adcc` | Read-only catalog identity audit, audit tests added here, and two append-only research records. | The audit tool and its testable research records are included. The audit reports source-page identity only; it does not prove same-footage equivalence, playback, acquisition rights, or annotation truth. |

All selected work now lives in one repository and review branch. Branch histories and the unselected competing script are preserved; their unrelated governance edits are not brought along.

## Safe integration sequence

1. Rerun the integrated workflow against this PR; it now tests the catalog auditor and the Windows synthetic pipeline.
2. Keep the runner noncanonical: frame-level ownership, semantic adjudication, P0-01 conformance, external Drive connectivity, and real-media validation remain incomplete.
3. Keep acquisition disabled unless source-specific rights, authority, permitted purpose, and retention are reviewed. Catalog URLs remain metadata references.
4. Apply the charter's evidence and review gates and pin the registered loop electorate before any canonical adoption vote. No loop roster, vote, or canonical implementation is asserted here.

Do not run materialization modes against real sources as part of this consolidation. The candidate's synthetic CI uses only a local fixture and local backup emulator.
