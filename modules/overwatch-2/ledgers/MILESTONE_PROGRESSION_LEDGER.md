# OW2 Milestone Progression Ledger

**Purpose:** Preserve milestone identity, completion, evidence, dependencies, acceptance criteria and next action across context resets. Missing evidence is NOT_RECOVERED, not automatically NOT_DONE.

## M-OW2-VI-001 — Candidate PowerShell 5.1 orchestrator

- **Objective:** Build an isolated offline-first candidate for authorized intake, PTS/timebase planning, physical chunking, labels, 50 GiB storage guard, append-only manifests and backup.
- **Status:** HISTORICALLY_VERIFIED_FOR_CANDIDATE_CODE_AND_PURE_TESTS.
- **Completed evidence:** candidate commit 859de27dea80ff126f93d6a9a95f4f8417aeea9c; Actions 50476723737 pure assertions and catalog audit; exact script blob cb247f1bef7771f0fa337bc691cdf4a620329995.
- **Remaining:** no canonical promotion; real media and Drive remain outside scope; rights gates remain active.
- **Acceptance:** exact candidate code readback, deterministic tests, static safety review, no unauthorized acquisition, no bridge/device authority.
- **Dependencies:** TASK-CORE-002 and OW2-BLK-006 for any live/production use.
- **Next:** preserve candidate status; do not merge/promote.

## M-OW2-VI-002 — Synthetic media end-to-end pipeline

- **Objective:** Exercise generated media through the PowerShell pipeline and local backup emulator.
- **Status:** PARTIALLY_VERIFIED_ON_CANDIDATE_BRANCH.
- **Completed evidence:** Actions 50481571970 / job 155764575747; artifact 17306399012; five synthetic chunks; five labels; local backup SHA-256 equality for chunks, labels and manifests; 50 GiB cap ledger recorded.
- **Remaining:** first-chunk PTS mapping, independently verified exclusive end PTS, frame index, event-boundary identity, UNKNOWN metadata cases, measured peak storage, 50 GiB workload, real Drive.
- **Acceptance:** deterministic synthetic fixture; no missing/overlapping frame ownership; every chunk has explicit source PTS/frame mapping; event IDs preserve identity across boundaries; UNKNOWN stays UNKNOWN; local backup copy/check hash equality; no real media/Drive.
- **Dependencies:** M-OW2-VI-001.
- **Next:** M-OW2-VI-003.

## M-OW2-VI-003 — Independent synthetic frame-boundary oracle

- **Objective:** Independently verify source-frame ordinal/PTS ownership for every physical chunk, including first chunk and exclusive end boundaries.
- **Status:** OPEN.
- **Evidence:** current artifact exposes chunk 0 mapping UNKNOWN and chunks 1–4 end boundaries not independently verified.
- **Acceptance:** independent frame enumeration; rational timebase preserved; exact source-to-chunk ownership; no unreported gaps/overlaps; deterministic tests cover first/last chunk, keyframe drift, non-zero PTS and malformed/missing timestamps.
- **Dependencies:** M-OW2-VI-001 and M-OW2-VI-002.
- **Next:** implement one synthetic oracle/test slice only.

## M-OW2-VI-004 — Authorized real-media validation

- **Objective:** Validate source-specific authorized media, annotation truth and downstream transfer.
- **Status:** BLOCKED / NOT_AUTHORIZED.
- **Evidence:** no user recording recovered; all 112 catalog rights states UNKNOWN; OW2-BLK-006 ACTIVE.
- **Acceptance:** source-specific rights/purpose/retention review, explicit user authorization, verified artifact identity, human annotation adjudication, independent media tests, and separate training/transfer gates.
- **Dependencies:** all prior milestones and rights/policy gates.
- **Next:** no action until authorization and artifact evidence exist.

## Run 11 progression

- **Complete:** candidate code and pure/catalog CI historically verified.
- **Active:** synthetic E2E partially verified on candidate branch.
- **Blocked:** real-media, Drive, training, transfer and production.
- **Next:** M-OW2-VI-003 independent synthetic frame-boundary oracle.

## Run 10 progression — 2026-12-28

- **Complete:** M-OW2-VI-001 candidate PowerShell 5.1 orchestrator remains HISTORICALLY_VERIFIED_FOR_CANDIDATE_CODE_AND_PURE_TESTS. M-OW2-VI-002 synthetic E2E remains PARTIALLY_VERIFIED_ON_CANDIDATE_BRANCH using Actions 50481571970 / artifact 17306399012; no repeat run.
- **Active:** M-OW2-VI-003 independent synthetic frame-boundary oracle remains OPEN. New external timing-check research OW2-SRC-108 / OW2-KNOW-053/054 informs a proposed auxiliary clock-scale sentinel ADAPT-OW2-053; it does not satisfy frame ordinal/PTS ownership acceptance.
- **Blocked:** M-OW2-VI-004 remains BLOCKED / NOT_AUTHORIZED; user media NOT_RECOVERED; rights UNKNOWN/DEFERRED; OW2-BLK-006 ACTIVE.
- **Acceptance unchanged:** independent source-frame enumeration; rational timebase; exact half-open ownership; no gaps/overlaps; deterministic first/last/exclusive-end, keyframe drift, non-zero PTS and malformed/missing timestamp fixtures. No checklist acceptance checkbox closed.
- **Next:** one synthetic M-OW2-VI-003 oracle implementation/test slice on the isolated candidate branch after current candidate head and exact files are fetched.


## Run 11 progression — 2026-12-29

- **Complete:** M-OW2-VI-001 candidate script/pure-test evidence remains HISTORICALLY_VERIFIED; M-OW2-VI-002 remains PARTIALLY_VERIFIED by synthetic E2E Actions `50481571970` / artifact `17306399012`.
- **Active:** M-OW2-VI-003 independent synthetic frame-boundary oracle remains OPEN. Current candidate script/test/workflow blobs were fetched and match the recorded revisions; current candidate branch HEAD itself could not be retrieved with the available connector.
- **Blocked:** implementation on the candidate branch is BLOCKED for this run because current branch HEAD identity cannot be verified before mutation. M-OW2-VI-004 remains BLOCKED / NOT_AUTHORIZED; user media NOT_RECOVERED; rights UNKNOWN/DEFERRED; OW2-BLK-006 ACTIVE.
- **Acceptance unchanged:** independent source-frame enumeration; rational timebase; exact half-open ownership; first/last/exclusive-end checks; keyframe/GOP drift; non-zero, VFR, missing and malformed timestamp cases; no hidden gaps/overlaps. No checklist checkbox closed.
- **Next:** obtain current candidate branch HEAD through an authenticated GitHub ref/branch endpoint, then implement exactly one isolated synthetic oracle/test slice.


## Run 11 progression — 2026-12-31 — Unified Project Loop Afternoon

- **Complete:** M-OW2-VI-001 candidate code/pure-test evidence remains HISTORICALLY_VERIFIED; candidate HEAD 17447306f7fe703667bf4adb4aee7127429d4d50 and exact pipeline/test/workflow blobs were fetched. M-OW2-VI-002 remains PARTIALLY_VERIFIED by historical synthetic E2E Actions 50481571970 / artifact 17306399012; no repeat run.
- **Active:** M-OW2-VI-003 independent synthetic frame-boundary oracle remains OPEN. Candidate HEAD identity blocker is RESOLVED by authenticated ref fetch; oracle acceptance is unchanged: independent frame enumeration, rational timebase, half-open ownership, no gaps/overlaps, first/last/exclusive-end, keyframe drift, non-zero/VFR/missing/malformed timestamp cases.
- **Blocked:** M-OW2-VI-004 remains BLOCKED / NOT_AUTHORIZED; user media NOT_RECOVERED; rights UNKNOWN/DEFERRED; OW2-BLK-006 ACTIVE. Real media, Drive, annotation truth, training, empirical transfer, production and live use remain gated.
- **Dependencies:** M-OW2-VI-003 depends on M-OW2-VI-001 and M-OW2-VI-002; both retain prior status. No acceptance checkbox changed.
- **Next:** Atomic Read Map Stage 3 mathematical decomposition of source-frame ordinal/PTS ownership and half-open chunk-boundary invariants for M-OW2-VI-003; no implementation or test in the present Stage 1 run.



## Run 12 — 2027-01-01 — Unified Project Loop Morning — Atomic Stage 3

- **M-OW2-VI-001 — Candidate PowerShell orchestrator:** HISTORICALLY_VERIFIED; candidate script identity retained at blob cb247f1bef7771f0fa337bc691cdf4a620329995.
- **M-OW2-VI-002 — Synthetic end-to-end pipeline:** PARTIALLY_VERIFIED; historical Actions 50481571970 / artifact 17306399012 remains the evidence; first-chunk PTS and exclusive-end ownership are not independently verified.
- **M-OW2-VI-003 — Independent synthetic frame-boundary oracle:** OPEN / ACTIVE. Atomic Read Map Stage 3 mathematical decomposition completed in report modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE3-MATHEMATICAL-DECOMPOSITION-2027-01-01.md, blob 0df8eff693a3d1159a155d9d10d2c99bfa68bc34. Formalized rational time, segment-scoped ordinal domain, exact half-open partition, primary ownership multiplicity, gap/overlap counts, context-only references, uncertainty, and complexity bounds.
- **M-OW2-VI-004 — Authorized real-media validation:** BLOCKED / NOT_AUTHORIZED. User media NOT_RECOVERED; rights UNKNOWN/DEFERRED; OW2-BLK-006 ACTIVE.
- **Acceptance delta:** NONE. No checklist acceptance checkbox closed. Stage 3 is design/derivation only; no implementation, fixture execution, or empirical verification.
- **Dependencies:** M-OW2-VI-003 retains dependencies on M-OW2-VI-001 and M-OW2-VI-002. Candidate branch HEAD 17447306f7fe703667bf4adb4aee7127429d4d50; branch divergence 50 ahead / 119 behind at preflight; no sync.
- **Next:** Atomic Read Map Stage 4 technical verification: create/run deterministic offline synthetic fixtures against the formalized invariants, with an independent correspondence oracle; no live/media activity.



## Run 13 — 2027-01-01 — Unified Project Loop Afternoon — Atomic Stage 4

- **M-OW2-VI-001:** HISTORICALLY_VERIFIED; candidate PowerShell runner and prior pure/catalog CI evidence retained.
- **M-OW2-VI-002:** PARTIALLY_VERIFIED; historical synthetic E2E Actions 50481571970 / artifact 17306399012 retained; not rerun.
- **M-OW2-VI-003:** OPEN / ACTIVE. Added an isolated candidate Python oracle and 19 deterministic in-memory tests. Local prototype suite: 19 passed, 0 failed, 0 errors. Committed candidate artifacts were fetched back, but byte-for-byte identity with the local execution files was not verified; no candidate CI or Windows PowerShell test was run. Physical media correspondence, first-chunk PTS and exclusive physical end boundaries remain unverified.
- **M-OW2-VI-004:** BLOCKED / NOT_AUTHORIZED; user media NOT_RECOVERED, rights UNKNOWN/DEFERRED, OW2-BLK-006 ACTIVE.
- **Acceptance delta:** none; no canonical checklist checkbox closed. Stage 4 is limited synthetic prototype verification, not full M-OW2-VI-003 acceptance.
- **Dependencies:** M-OW2-VI-003 retains M-OW2-VI-001 and M-OW2-VI-002 dependencies. Candidate branch remains isolated and diverged; no synchronization.
- **Next:** Atomic Read Map Stage 5 adversarial review of the oracle assumptions and counterexamples using synthetic fixtures only.
