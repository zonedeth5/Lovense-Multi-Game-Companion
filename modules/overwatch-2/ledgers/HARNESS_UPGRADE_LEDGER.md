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

### Run 10 reconciliation — 2026-12-28

- **Existing HUP:** HUP-OW2-001 remains DISCOVERED; no duplicate HUP assigned.
- **New related evidence:** OW2-SRC-108 and OW2-KNOW-053/054 describe a model clock-scale sentinel using synthetic known-time visual markers and reference-normalized timing ratios. ADAPT-OW2-053 proposes this only as an auxiliary clock-scale check; exact source-frame ordinal ownership remains a separate oracle requirement.
- **Status discipline:** no HUP implementation, verification, adoption, rejection or deferral claimed. No candidate source/test file changed; no tests executed.
- **Related milestone/artifacts:** M-OW2-VI-003; candidate E2E Actions run 50481571970 / artifact 17306399012; OW2-SRC-108; ADAPT-OW2-053.


### Run 11 reconciliation — 2026-12-29

- **HUP-OW2-001:** remains DISCOVERED; no duplicate assigned. Candidate script/test/workflow current blob fetches match the recorded revisions (`cb247f1...`, `f980182...`, `c3e3d6d...`).
- **Disposition:** no implementation or tests performed because candidate branch HEAD SHA could not be obtained through the available GitHub connector. No HUP status transition. The independent oracle must avoid sharing the candidate's FFmpeg boundary assumptions; preserve rational PTS/timebase and half-open ownership.
- **Next acceptance evidence:** verified candidate branch HEAD, isolated independent frame enumeration, deterministic first/last/exclusive-end, keyframe drift, non-zero/VFR/missing/malformed timestamp fixtures, exact fetchback and test results.


### Run 11 reconciliation — 2026-12-31 — candidate identity restored

- **HUP-OW2-001:** remains DISCOVERED; no duplicate ID assigned.
- **Evidence update:** exact candidate branch HEAD is now VERIFIED as 17447306f7fe703667bf4adb4aee7127429d4d50 through authenticated Git ref and commit metadata. Script/test/workflow blobs remain cb247f1bef7771f0fa337bc691cdf4a620329995, f9801821f643211601cd2a817c307e67a0d45288, and c3e3d6db2ccb33eb7b13c53dd459d8d0a0e77509 respectively.
- **Weakness/opportunity and acceptance unchanged:** first chunk PTS mapping and exclusive chunk ends still lack independent verification; frame index NOT_BUILT. Require independent reader/manifest enumeration, rational PTS/timebase, half-open ownership and deterministic boundary/edge fixtures.
- **Status:** DISCOVERED. No implementation, tests, verification, adoption, rejection or deferral transition claimed. No source/test/workflow changed.
- **Related milestone/artifact:** M-OW2-VI-003; historical Actions 50481571970 / artifact 17306399012.



### Run 12 reconciliation — 2027-01-01 — Atomic Stage 3 mathematical decomposition

- **HUP-OW2-001:** remains DISCOVERED; no duplicate HUP assigned and no lifecycle transition claimed.
- **Stage 3 output:** report modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE3-MATHEMATICAL-DECOMPOSITION-2027-01-01.md, blob 0df8eff693a3d1159a155d9d10d2c99bfa68bc34, formalizes the acceptance equations and separates interval-plan correctness from physical-chunk correspondence.
- **Acceptance refinement:** for each map/stream/segment ordinal domain D_s, primary intervals must form a disjoint exact partition; independently matched physical primary multiplicity c_s(i) must equal one for every eligible ordinal. Missing count G_s=0 and excess duplicate count O_s=0. Context references do not increment primary multiplicity. Ambiguous correspondence cannot pass.
- **Risks:** an oracle using the candidate's own FFmpeg boundary assumptions can share defects; PTS-only matching fails on collisions/resets/missing PTS; lossy transcoding requires a separately validated correspondence method.
- **Status:** HUP-OW2-001 remains DISCOVERED. No implementation, tests, verification, adoption, rejection or deferral transition. No measurable benefit yet.
- **Next acceptance evidence:** Stage 4 independent synthetic frame enumeration and deterministic boundary/edge fixtures, exact raw results, exact revision identity and fetchback.



### Run 13 — 2027-01-01 — HUP-OW2-001 implementation update

- **HUP ID:** HUP-OW2-001; duplicate search not needed because the existing record directly covers the independent frame-boundary oracle and no new HUP ID was created.
- **Lifecycle transition:** DISCOVERED → IMPLEMENTED (candidate-only prototype). Not VERIFIED or ADOPTED.
- **Harness/component:** candidate/ow2-single-ps1-video-ingestion; modules/overwatch-2/video-ingestion/ow2_frame_boundary_oracle.py and test_ow2_frame_boundary_oracle.py.
- **Implemented slice:** exact Fraction-based rational PTS; separate decoder index and eligible ordinal; half-open interval partition checks; source ordinal-domain completeness; equal-PTS group indivisibility; primary physical multiplicity; gap/duplicate detection; context-only overlap separation; unresolved correspondence abstention.
- **Evidence:** candidate HEAD f8964b55f86fe8b91a6f68ceb5f3bbe6e54e02c2; oracle blob 9d40c4b52115540694bcec44baf04c5a621be318; test blob b54905a9ea86318e681613f3e0067ab3086809b8; results summary blob 54dc377fb0e9524bf8a1b9f9c69590864be2438d; raw-output transcript blob f6d71bcedbe8a6ca1545f0645070172dc77bb6e5. Local prototype execution: 19/19 tests pass in Python 3.13.5. Exact local-to-committed file identity and CI execution remain NOT_VERIFIED.
- **Expected measurable benefit:** expose synthetic source-ordinal gaps, excess primary ownership, partition defects and ambiguous correspondence rather than silently accepting them; measured benefit remains NOT_MEASURED outside the 19 test cases.
- **Risks/compatibility:** Python harness is not integrated into the PowerShell 5.1 pipeline; unique ordinal markers do not solve correspondence for arbitrary lossy/transcoded media; decoder presentation order and real keyframe behavior remain untested.
- **Dependencies:** M-OW2-VI-001 and M-OW2-VI-002; Stage 3 derivation; synthetic fixtures only.
- **Acceptance criteria remaining:** exact committed-revision test execution, integration with independently decoded physical synthetic chunks, keyframe/GOP drift and physical first/end boundary checks, missing/ambiguous timestamp behavior across supported media, and full reproducible result readback. No live media or rights gate bypass.
