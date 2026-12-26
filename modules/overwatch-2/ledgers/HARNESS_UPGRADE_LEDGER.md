# OW2 Harness Upgrade Ledger

**Lifecycle:** DISCOVERED → TRIAGED → SPECIFIED → IMPLEMENTED → VERIFIED → ADOPTED; REJECTED and DEFERRED entries retain rationale. Search for duplicate IDs before assigning new IDs.

## HUP-OW2-001 — Independent frame-boundary oracle for synthetic chunking

- **Harness/component:** modules/overwatch-2/video-ingestion/Invoke-OW2VideoIngestion.ps1 and Test-OW2VideoIngestion.Integration.ps1.
- **Weakness/opportunity:** retained synthetic E2E artifact has null PTS mapping for chunk 0; chunks 1–4 report start/timebase match only and explicitly leave end boundaries unverified; frame index is NOT_BUILT.
- **Proposed upgrade:** add an independent frame enumeration/oracle over the generated source and every physical chunk; compare source frame ordinals and rational PTS/timebase against half-open chunk ownership; explicitly report gaps, overlaps and unknowns.
- **Evidence/provenance:** Actions 50481571970 / job 155764575747; artifact 17306399012; SHA-256 d03ffbea8e67b05e3be3b5f5fa0b5f29d4271f57ac106aaf89678b7eca164cd5; report modules/overwatch-2/research/OW2-VIDEO-INGEST-SYNTHETIC-E2E-ARTIFACT-RECONCILIATION-2026-12-26.md.
- **Expected measurable benefit:** zero unreported frame-ownership gaps/overlaps across all fixture chunks; complete first/last chunk PTS mapping; exact pass/fail counts. No benefit measured yet.
- **Risks/compatibility:** an oracle using the same FFmpeg segmentation assumptions may share defects; prefer an independent reader or frame-level source manifest; preserve VFR/non-zero PTS and rational timebase; no inference of semantic event truth.
- **Dependencies:** M-OW2-VI-001 and M-OW2-VI-002; generated synthetic fixture only.
- **Acceptance criteria:** deterministic fixture tests cover first chunk, last chunk, exclusive ends, keyframe/GOP drift, non-zero PTS, VFR, missing PTS and malformed timebase; no hidden gaps/overlaps; UNKNOWN preserved; exact output hashes and test results retained.
- **Status:** DISCOVERED.
- **Related milestones/artifacts:** M-OW2-VI-003; Actions run 50481571970; artifact 17306399012.
- **Policy/safety:** synthetic/offline only; no user recording, platform acquisition, real Drive, live game/provider/account, bridge or device actuation; rights UNKNOWN/DEFERRED.
