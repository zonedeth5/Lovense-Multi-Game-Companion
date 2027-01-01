# OW2 Reconstruction Ledger

**Purpose:** Preserve recovered repository/artifact state, provenance, contradictions, unknowns, and completed work not to repeat. Append corrections; do not erase historical findings.

## RL-OW2-2026-12-26-001 — synthetic E2E candidate artifact recovered

- **Repository:** zonedeth5/Lovense-Multi-Game-Companion
- **Branch:** community-development
- **Branch HEAD before final footer update:** b5d90215cc7f1b824cdb17edc79002243fe993f4
- **Candidate branch:** candidate/ow2-single-ps1-video-ingestion
- **Candidate tested commit:** 859de27dea80ff126f93d6a9a95f4f8417aeea9c
- **Current pipeline script blob:** cb247f1bef7771f0fa337bc691cdf4a620329995
- **Current integration-test blob:** f9801821f643211601cd2a817c307e67a0d45288
- **Tested candidate workflow blob:** c3e3d6db2ccb33eb7b13c53dd459d8d0a0e77509
- **Current community workflow blob:** 0926c420e3b34d507da93e3c8f8cf18d97911e84
- **Historical run:** Actions 50481571970 / job 155764575747; SUCCESS; Windows 2025 runner; full synthetic integration step and artifact upload completed.
- **Artifact:** ID 17306399012; SHA-256 d03ffbea8e67b05e3be3b5f5fa0b5f29d4271f57ac106aaf89678b7eca164cd5.
- **Artifact observations:** synthetic source SHA-256 a3d87d85d976045099750d291759a3c5e13457744d0cd13efb45c4e851cc386d; 580,959 bytes; 21 seconds; five chunks; five labels; source PTS 0..322560 exclusive at 1/15360; local backup chunks/labels/manifests SHA-256 maps equal.
- **Historical evidence classification:** HISTORICALLY_VERIFIED for the CI run; SIMULATED for generated media; VERIFIED this turn for downloaded artifact digest and local backup-tree hash equality.
- **Limitations:** first chunk PTS mapping UNKNOWN; chunks 1–4 start/timebase match only; end boundaries not independently verified; frame index NOT_BUILT; event labels empty; unknown metadata cases not exercised; peak working set NOT_MEASURED; Google Drive NOT_RUN.
- **USER_REPORTED:** possible separate gameplay/Play-of-the-Game capture. Artifact existence, recovery, ingestion and validation remain NOT_RECOVERED.
- **Rights:** UNKNOWN/DEFERRED; OW2-BLK-006 ACTIVE.
- **Completed work not to repeat absent new evidence:** run 50481571970 and inspection of artifact 17306399012. Do not rerun merely to reproduce the same synthetic evidence.
- **Contradiction:** root footer's old END_TO_END_NOT_RUN statement was stale relative to run 50481571970. Updated footer now records partial synthetic E2E verification and remaining boundary gaps.
- **Next evidence:** independent frame-level boundary oracle; no user media or real Drive.


## RL-OW2-2026-12-28-001 — Run 10 stage/claim reconciliation and timing research

- **Repository/branch:** zonedeth5/Lovense-Multi-Game-Companion / community-development.
- **Run starting commit:** b266811d2c4c3718c84f309e2d449bfe7e265221 (Run 10 sign-in commit); latest non-footer commit at this addendum: e61bcae6e4e39d3fc510c0d05142f501f66baba7.
- **Recovered current artifacts:** constitution blob 30997c74d967e44928452b6bff6d5010cd786617; Atomic Read Map 8280562c112a334d11b6c8851144dc39125581b1; root footer before final Run 10 update 106f99a4322ca87c5cff0ca1ade141733be6aef0; queue before Run 10 claim update 9edfaf305d8df3ec050085c0273f22170b5bd38a; module handoff 218245c1ef34adc14e5375c7de988fba07eefd3a; checklist 87625c9539eed2eeece95499357e870c8f7b4d35; pointer registry before preflight 93f9f4fce6be26d1ce936f4fab4e1397364a9d23; blocker register 09aca0f4fff1e8bf757bdbbcc3bb1b4706a249f5.
- **Run 10 writes/readbacks:** pointer registry blob 51e9d8a6ca603489b4e45ba3be0e374461e5102d; queue blob 77b8df0c2e454e66560e196e6b5d1990bd0e4b21; source register blob 8b42c599f967e35d44eddff2f6865e24bc567105; knowledge ledger blob 5474f81b03d09dfe8e0f546b771a5625581d8114; adaptation ledger blob 319b7f8e0949f6500c25adf47b359bf5c6722b8d. Each was fetched back with matching blob SHA.
- **Claim reconciliation:** prior Afternoon parent claim dated 2026-12-26T15:24:20-05:00 expired 2026-12-27T15:24:20-05:00 under the 24-hour rule; no refresh/active handoff found. Run 10 stale determination and new bounded parent claim appended; claim ID CLAIM-2026-12-28-OW2-VIDEO-INGEST-001-MORNING-RUN10-001.
- **Stage namespace reconciliation:** Atomic Read Map Stage 2 is the nine-stage protocol's orthogonal concept-research step; the 2026-12-16 video-ingestion Stage 2 report and sources OW2-SRC-081..087 historically document that work. Candidate-specific M-OW2-VI-003 / candidate Stage 2 is the independent synthetic frame-boundary oracle. These are distinct scopes; candidate oracle remains OPEN and is the next implementation objective. No stage acceptance or checklist checkbox changed.
- **New external source:** OW2-SRC-108, Jin et al., arXiv:2612.34834v1, submitted 2026-12-21; full text inspected 2026-12-28. Claims OW2-KNOW-053/054 and adaptation ADAPT-OW2-053 recorded. Evidence is EXTERNAL + DERIVATION; paper-domain findings do not validate OW2 pipeline behavior.
- **Historical results not repeated:** candidate Actions run 50481571970 / artifact 17306399012 remain HISTORICALLY_VERIFIED; no test rerun. Possible user recording remains USER_REPORTED / NOT_RECOVERED. Rights remain UNKNOWN/DEFERRED; OW2-BLK-006 ACTIVE.
- **Completed work not to repeat:** prior candidate pure CI and synthetic E2E artifact reconciliation absent changed code, new fixture, or falsifying evidence.
- **Unknowns:** exact source-frame ownership, first-chunk PTS, exclusive end PTS, VFR/negative/missing/non-monotonic timestamp behavior, peak storage, Google Drive and any user recording remain NOT_VERIFIED/NOT_RECOVERED.


## RL-OW2-2026-12-29-001 — Run 11 read-only candidate-state reconciliation

- **Repository/branch:** zonedeth5/Lovense-Multi-Game-Companion / community-development. Constitution v1.3 blob `30997c74d967e44928452b6bff6d5010cd786617`; Run 11 sign-in commit `8a195b6b04ac79502cf1911c18e4b63d71a587d8`.
- **Recovered current governance:** Atomic Read Map `8280562c112a334d11b6c8851144dc39125581b1`; shared knowledge `a39c9ac428de4786b64b5c7c1c5a864bcea350d5`; module governance v1.2 `3984cc159aaea8a3ab611ddd9430af71b95c8cf2`; instructions `24218f9f9e9aa035570f85b484af996f7ca9caed`; queue `235a8d42ada1bc382b4a738858a31f6d01184a4a`; checklist `87625c9539eed2eeece95499357e870c8f7b4d35`; handoff `81c744635401c907e98b152dea55f413828fe23b`; pointer registry `51e9d8a6ca603489b4e45ba3be0e374461e5102d`; blocker register `09aca0f4fff1e8bf757bdbbcc3bb1b4706a249f5`; root footer opening blob `9f159046be1288970bc4526ec230d692e4e69e1e` (752,992 characters).
- **Candidate readback:** candidate branch exists. Script blob `cb247f1bef7771f0fa337bc691cdf4a620329995`; integration test blob `f9801821f643211601cd2a817c307e67a0d45288`; candidate workflow blob `c3e3d6db2ccb33eb7b13c53dd459d8d0a0e77509`. These match the previously recorded revisions.
- **Important limitation:** the available authenticated GitHub connector exposes branch names and file contents but did not expose the candidate branch ref's current HEAD SHA. Therefore branch-head identity is NOT_VERIFIED, and no candidate mutation was made. Matching file blobs do not prove the branch head is unchanged.
- **Historical work not repeated:** Actions run `50481571970`, artifact `17306399012`, digest `d03ffbea8e67b05e3be3b5f5fa0b5f29d4271f57ac106aaf89678b7eca164cd5` remain HISTORICALLY_VERIFIED; no rerun. Synthetic source remains SIMULATED. Possible user gameplay/Play-of-the-Game capture remains USER_REPORTED / NOT_RECOVERED.
- **Contradiction/unknowns:** no contradictory candidate file blob found; branch HEAD unavailable through current connector. Rights UNKNOWN/DEFERRED; BLK-006 ACTIVE.
- **Completed work not to repeat:** candidate pure/catalog CI and historical synthetic E2E artifact inspection absent changed blobs/new fixtures/falsifying evidence.
 

## RL-OW2-2026-12-31-001 — Run 11 Afternoon state/branch reconciliation

- **Repository:** zonedeth5/Lovense-Multi-Game-Companion.
- **Authoritative branch:** community-development; constitution v1.3 blob 30997c74d967e44928452b6bff6d5010cd786617. Opening HEAD at sign-in: e29a15f0fe7d9eec6ca698c953483596c8a58d14. Subsequent additive run commits: queue claim 45092325029a088b8f32e3542db996541465aa57; blocker preflight db28a4e059a5497aca8eb42d0e88f0e05fa340bb.
- **Candidate branch:** candidate/ow2-single-ps1-video-ingestion; exact current HEAD VERIFIED as 17447306f7fe703667bf4adb4aee7127429d4d50 by authenticated Git ref endpoint and commit metadata. At comparison time community HEAD was e29a15f0fe7d9eec6ca698c953483596c8a58d14; candidate was diverged, 50 ahead / 107 behind. No merge/sync.
- **Recovered candidate artifacts:** Invoke-OW2VideoIngestion.ps1 blob cb247f1bef7771f0fa337bc691cdf4a620329995; Test-OW2VideoIngestion.Integration.ps1 blob f9801821f643211601cd2a817c307e67a0d45288; candidate workflow blob c3e3d6db2ccb33eb7b13c53dd459d8d0a0e77509. Exact candidate-branch fetches matched recorded blobs.
- **Governance recovered:** Atomic Read Map 8280562c112a334d11b6c8851144dc39125581b1; shared knowledge a39c9ac428de4786b64b5c7c1c5a864bcea350d5; foundational instructions 5717a88e13def88ae8267c54ddc81fc9c8e9ed00; module governance v1.2 3984cc159aaea8a3ab611ddd9430af71b95c8cf2; module instructions 24218f9f9e9aa035570f85b484af996f7ca9caed; opening queue 4f779caaea2cd43c55c49493291230116531bb01; checklist 87625c9539eed2eeece95499357e870c8f7b4d35; handoff f0b4c6c2fe322d3bf33062beb751cac7f93f2f94; blocker register 09aca0f4fff1e8bf757bdbbcc3bb1b4706a249f5; pointer registry opening blob 51e9d8a6ca603489b4e45ba3be0e374461e5102d.
- **New run records:** sign-in SIGNIN-2026-12-31-UNIFIED-AFTERNOON-RUN11-001; task claim CLAIM-2026-12-31-OW2-VIDEO-INGEST-001-AFTERNOON-RUN11-001 (completed/released at sign-out); pointer preflight receipt appended. Readbacks matched returned blobs.
- **Historical evidence preserved:** Actions 50481571970 / job 155764575747 / artifact 17306399012 / SHA-256 d03ffbea8e67b05e3be3b5f5fa0b5f29d4271f57ac106aaf89678b7eca164cd5 remain HISTORICALLY_VERIFIED for the synthetic E2E run; no rerun. Generated media remains SIMULATED. Possible user gameplay/Play-of-the-Game recording remains USER_REPORTED / NOT_RECOVERED. Rights remain UNKNOWN/DEFERRED; OW2-BLK-006 ACTIVE.
- **Contradiction resolved:** prior Run 11 said candidate HEAD was not exposed; this run's authenticated Git ref endpoint returned exact candidate HEAD. Earlier ahead/behind counts used an older community HEAD; current comparison is 50 ahead / 107 behind against opening HEAD e29a15f0. No contradiction in candidate identity; comparison base advanced.
- **Completed work not to repeat:** historical candidate pure/catalog CI and synthetic E2E artifact inspection, absent changed code/new fixture/falsifying evidence.
- **Unknowns:** source-frame ownership, first-chunk PTS, exclusive end PTS, VFR/negative/missing/non-monotonic timestamp behavior, peak storage, Drive, and any user recording remain NOT_VERIFIED/NOT_RECOVERED.



## RL-OW2-2027-01-01-001 — Unified Morning automation turn 11 / Atomic Stage 3

- **Repository/branch:** zonedeth5/Lovense-Multi-Game-Companion; authoritative branch community-development. Constitution v1.3 blob 30997c74d967e44928452b6bff6d5010cd786617.
- **Run identity:** Unified Project Loop — Morning; Automation_106fa334452c8191a6d7c5d8a0489521. Sign-in SIGNIN-2027-01-01-UNIFIED-MORNING-AUTO-T11-001; sign-in commit c9d81e5e9cb9ea7aa920c72d3b6481addd5e853e. Claim CLAIM-2027-01-01-OW2-VIDEO-INGEST-001-MORNING-AUTO-T11-001.
- **Branch refs:** candidate/ow2-single-ps1-video-ingestion HEAD 17447306f7fe703667bf4adb4aee7127429d4d50. At preflight, candidate was diverged 50 ahead / 119 behind community-development. No merge, sync, cherry-pick, or promotion.
- **Candidate artifacts:** pipeline script cb247f1bef7771f0fa337bc691cdf4a620329995; integration test f9801821f643211601cd2a817c307e67a0d45288; workflow .github/workflows/ow2-video-ingestion-ps1-candidate.yml blob c3e3d6db2ccb33eb7b13c53dd459d8d0a0e77509. Exact branch fetches matched.
- **Stage 3 artifact:** modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE3-MATHEMATICAL-DECOMPOSITION-2027-01-01.md; blob 0df8eff693a3d1159a155d9d10d2c99bfa68bc34. It formalizes map/stream/segment-scoped frame identity, exact rational PTS coordinates, ordinal partition, physical-chunk correspondence, gap/overlap counts, uncertainty, and asymptotic bounds using existing provisional definitions.
- **Provenance/classification:** current Git ref/file reads OBSERVATION / VERIFIED; mathematical relations DERIVATION / PROVISIONAL; historical synthetic E2E HISTORICALLY_VERIFIED; generated media SIMULATED; possible user gameplay/Play-of-the-Game capture USER_REPORTED / NOT_RECOVERED.
- **Contradictions/unknowns:** current candidate branch is independently verified but increasingly diverged from community-development; no synchronization performed. Exact physical frame correspondence method for transcoded/lossy outputs remains unresolved. Decoder presentation-order stability and discontinuity policy remain provisional. Rights UNKNOWN/DEFERRED; OW2-BLK-006 ACTIVE.
- **Tests:** NONE executed. Historical Actions 50481571970 / artifact 17306399012 / SHA-256 d03ffbea8e67b05e3be3b5f5fa0b5f29d4271f57ac106aaf89678b7eca164cd5 not rerun.
- **Completed work not to repeat:** prior Stage 2 orthogonal research; candidate pure/catalog CI; historical synthetic E2E inspection; Stage 9 Step 2 ordinal-ownership proposal, absent changed inputs or falsifying evidence.



## RL-OW2-2027-01-01-002 — Unified Afternoon automation / Atomic Stage 4 synthetic oracle

- **Repository/branch:** zonedeth5/Lovense-Multi-Game-Companion / community-development; constitution v1.3 blob 30997c74d967e44928452b6bff6d5010cd786617. Afternoon sign-in commit 692b58c8a7a78fbbdd127f8da7a7e5202bda8389; queue claim commit 7c9f1ed2f70cc543c3b01ed4ea65baa0d10e6ae1; Stage 4 report commit b7f524a99895edfe0dd66f6732bba92df36b98a7.
- **Candidate branch:** candidate/ow2-single-ps1-video-ingestion; exact HEAD f8964b55f86fe8b91a6f68ceb5f3bbe6e54e02c2 verified by comparing that SHA to the named branch (IDENTICAL, 0/0). At the recorded comparison, candidate was diverged 57 ahead / 133 behind community-development HEAD 7c9f1ed2f70cc543c3b01ed4ea65baa0d10e6ae1; no merge/sync/cherry-pick/promotion.
- **Candidate artifacts fetched back:** independent oracle blob 9d40c4b52115540694bcec44baf04c5a621be318; test file blob b54905a9ea86318e681613f3e0067ab3086809b8; summary blob 54dc377fb0e9524bf8a1b9f9c69590864be2438d; raw-output transcript blob f6d71bcedbe8a6ca1545f0645070172dc77bb6e5. Existing PS1 pipeline/integration test/workflow not modified.
- **Local synthetic execution:** Python 3.13.5 / Linux x86_64; 19 tests, 0 failures, 0 errors, exit 0. Local execution file SHA-256: oracle b15f274faaae7e6429bd9bc64a8b3c97385481af8bc434d8efd637732ecd95fe; tests 9183f1b2c140f9c4c8debc326c9b6769405295355de2113423325c9ff457a190. Exact byte identity between the local execution files and committed Git blobs was NOT_VERIFIED; no candidate CI or Windows PowerShell execution is claimed.
- **Evidence/provenance:** DEFINITION/DERIVATION for exact rational-time and half-open partition predicates; SIMULATION for in-memory unique-ordinal-marker fixtures; OBSERVATION for the local 19-test result; VERIFIED for candidate file/branch readbacks; HISTORICALLY_VERIFIED for prior Actions 50481571970/artifact 17306399012, not repeated; USER_REPORTED/NOT_RECOVERED for possible user capture; rights UNKNOWN/DEFERRED.
- **Limitations/unknowns:** no FFmpeg/FFprobe decoding or physical chunk inspection; no actual keyframe/GOP drift; no physical first/end PTS validation; marker correspondence is limited to the synthetic fixture contract; Python runtime emitted an unrelated spreadsheet warmup warning before tests. M-OW2-VI-003 remains OPEN. OW2-BLK-006 ACTIVE.
- **Completed work not to repeat:** Stage 3 derivation and historical synthetic E2E inspection absent changed inputs or falsifying evidence. The new oracle is a first limited synthetic slice, not full acceptance.
