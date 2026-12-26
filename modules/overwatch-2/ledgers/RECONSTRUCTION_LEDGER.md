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

