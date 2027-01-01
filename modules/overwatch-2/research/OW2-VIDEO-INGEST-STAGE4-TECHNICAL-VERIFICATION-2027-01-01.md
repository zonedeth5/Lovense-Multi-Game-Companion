# OW2 Video Ingestion — Atomic Read Map Stage 4 Technical Verification

**Date:** 2027-01-01  
**Automation:** Unified Project Loop — Afternoon  
**Task:** TASK-OW2-VIDEO-INGEST-001  
**Milestone:** M-OW2-VI-003 — Independent synthetic frame-boundary oracle  
**Stage:** Atomic Read Map Stage 4 of 9 — Technical verification  
**Disposition:** LIMITED SYNTHETIC PROTOTYPE PASS / COMMITTED-REVISION AND PIPELINE INTEGRATION NOT VERIFIED

## 1. Scope and preflight

The Stage 3 derivation at `modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE3-MATHEMATICAL-DECOMPOSITION-2027-01-01.md` (blob `0df8eff693a3d1159a155d9d10d2c99bfa68bc34`) was used as the test contract.

Issue pointer: `OW2-PTR-TASK-OW2-VIDEO-INGEST-001`.

Blocker preflight disposition: `PROCEED_WITH_LIMITS` for repository-only, in-memory synthetic tests. BLK-001 and BLK-003 remain RESOLVED; BLK-002 and BLK-004 remain EVIDENCE_PENDING; BLK-005 remains NOT_RUN_OR_NOT_RECORDED for its separately scoped matching-oracle evidence; BLK-006 remains ACTIVE for rights-dependent media, annotation truth, training, empirical transfer, production and live use. No blocker was closed and no permission was inferred.

## 2. Candidate branch and artifacts

Candidate branch: `candidate/ow2-single-ps1-video-ingestion`.

Candidate HEAD after additive Stage 4 artifacts: `f8964b55f86fe8b91a6f68ceb5f3bbe6e54e02c2`. An authenticated compare of this exact commit against the candidate branch returned IDENTICAL (0 ahead / 0 behind).

The candidate remains isolated from `community-development`. At the latest comparison, the candidate was diverged 57 commits ahead and 133 behind community-development. No merge, sync, cherry-pick or promotion occurred.

New candidate artifacts fetched back:

- `modules/overwatch-2/video-ingestion/ow2_frame_boundary_oracle.py` — blob `9d40c4b52115540694bcec44baf04c5a621be318`.
- `modules/overwatch-2/video-ingestion/test_ow2_frame_boundary_oracle.py` — blob `b54905a9ea86318e681613f3e0067ab3086809b8`.
- `modules/overwatch-2/video-ingestion/results/OW2-FRAME-BOUNDARY-ORACLE-RAW-RESULTS-2027-01-01.md` — blob `54dc377fb0e9524bf8a1b9f9c69590864be2438d`.
- `modules/overwatch-2/video-ingestion/results/OW2-FRAME-BOUNDARY-ORACLE-RAW-OUTPUT-2027-01-01.txt` — blob `f6d71bcedbe8a6ca1545f0645070172dc77bb6e5`.

The existing PowerShell pipeline, integration test and workflow were not modified.

## 3. Independent oracle design

The prototype uses explicit synthetic ordinal markers as the correspondence signal. It does not join by PTS alone.

It separates:

- Decoder output index from eligible source-frame ordinal.
- Signed integer PTS from the positive rational time base.
- Exact rational presentation time from floating-point approximations.
- Primary half-open chunk ownership from context-only overlap references.
- A deterministic PASS/FAIL result from unresolved correspondence, which returns UNKNOWN.

The oracle checks source ordinal-domain completeness, first and final boundaries, adjacent chunk boundaries, empty/out-of-domain intervals, equal-PTS group indivisibility, physical primary multiplicity, missing primary frames, out-of-interval markers, cross-segment observations, and timestamp quarantine.

## 4. Test execution

Local execution environment: Python 3.13.5, Linux x86_64.  
Command: `python -m unittest discover -s /mnt/data -p test_ow2_frame_boundary_oracle.py -v`.

Result: **19 tests run; 19 passed; 0 failures; 0 errors; exit code 0.**

Cases cover:

1. Valid half-open partition.
2. Exact rational arithmetic.
3. Negative PTS.
4. Variable-frame-rate timestamp spacing.
5. Missing PTS quarantine without an eligible ordinal.
6. Invalid time-base quarantine.
7. Equal-PTS group retained in one chunk.
8. Equal-PTS group split rejected.
9. Partition gap rejected.
10. Partition overlap rejected.
11. Duplicate physical primary rejected.
12. Missing physical primary rejected.
13. Context overlap excluded from primary multiplicity.
14. Primary marker outside its owning interval rejected.
15. Cross-segment observation rejected.
16. First/final boundary mismatch rejected.
17. Source enumeration hole rejected.
18. Exact equality across different rational time bases.
19. Unresolved correspondence returns UNKNOWN rather than PASS.

The raw test output and run summary are retained under the candidate branch results directory. Python startup emitted an unrelated spreadsheet-runtime warmup warning; the unittest process itself exited 0 and reported all 19 cases passing.

## 5. Verification limitations

This is a limited prototype result, not full M-OW2-VI-003 acceptance:

- The local in-memory prototype execution was not a Windows PowerShell 5.1 run.
- The committed candidate files were fetched back, but byte-for-byte equivalence between the local execution files and the committed Git blobs was not established; therefore the committed revision is NOT claimed as test-executed.
- No FFmpeg/FFprobe decoding or physical chunk inspection was performed.
- The marker correspondence is valid only for the synthetic fixture contract. It does not establish a reliable mapping for arbitrary lossy/transcoded media.
- No candidate CI run was triggered.
- Keyframe/GOP drift against actual encoded chunks, first-chunk PTS against physical media, and exclusive-end PTS against physical media remain NOT_VERIFIED.
- No user/catalog media, Drive, live game/account/provider/network/bridge/device, training, production or rights operation occurred.

## 6. Evidence classification and falsifiers

- **DEFINITION:** half-open ordinal ownership and exact rational-time contract inherited from the Stage 3 report.
- **DERIVATION:** exact Fraction-based comparison and partition/multiplicity predicates.
- **SIMULATION:** deterministic in-memory synthetic fixtures with unique ordinal markers.
- **OBSERVATION:** 19 local unit tests passed in the declared Python environment.
- **HISTORICALLY_VERIFIED:** prior candidate synthetic E2E Actions run 50481571970 / artifact 17306399012; not repeated.
- **USER_REPORTED / NOT_RECOVERED:** possible user gameplay/Play-of-the-Game capture.
- **EXTERNAL:** no new external claim this stage.

Falsifiers include a missing source ordinal not detected by domain-completeness checks, any valid fixture with multiple primary owners, a gap or overlap accepted as PASS, equal-PTS group splitting accepted, or unresolved correspondence returned as PASS. The finite synthetic suite does not establish behavior outside its declared fixture domain.

**Claim intake:** NO_NEW_CLAIM. The bounded search did not ingest a new qualifying full-text arXiv source; prior OW2-SRC-108 / OW2-KNOW-053/054 are retained without duplication.

## 7. Milestone and next action

M-OW2-VI-003 remains OPEN. The prototype establishes a first limited synthetic oracle slice but does not satisfy the complete physical-chunk correspondence acceptance gate. HUP-OW2-001 advances to IMPLEMENTED on the isolated candidate branch, not VERIFIED or ADOPTED.

M-OW2-VI-004 remains BLOCKED / NOT_AUTHORIZED. Rights remain UNKNOWN/DEFERRED.

**Next bounded action:** Atomic Read Map Stage 5 adversarial review of the oracle's assumptions and counterexamples, using only synthetic fixtures and the exact candidate artifacts; do not run live/media operations or change acceptance checkboxes.
