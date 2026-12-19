# FTNZB-FEAT-001.b — Offline lifecycle test results

- **Run:** Run 2 / Global Cycle 90 / Turn 1
- **Task:** FTNZB-FEAT-001-LIFECYCLE-TEST-001
- **Scope:** pure Python reference model and deterministic offline tests for SESSION_MATCH_LIFECYCLE_CONTRACT v0.1.0.
- **Environment:** Python 3.13.5; standard-library `unittest`; isolated local execution; no third-party packages.
- **Command:** `python -m unittest -v`
- **Result:** PASS — 23 tests, 0 failures, 0 errors; reported runtime 0.001 seconds. This is a unit-test runtime, not a performance benchmark.
- **Model Git blob:** `fe1069478b8b6390baaecafbb26a4a37e5a63e4e`; local `git hash-object` matched fetched GitHub blob.
- **Test Git blob:** `c0a4047bb72ce43c369427997cea018408f1b2f0`; local `git hash-object` matched fetched GitHub blob.
- **Exact GitHub fetch-back:** both committed files fetched from `community-development`; content and Git blob identity confirmed before treating the run as exact-commit evidence.

## Test cases

All passed:
1. Valid start creates one active epoch.
2. Unknown mode start remains a candidate, not active.
3. Conflicting mode suspends the epoch.
4. Generic playlist value is not Zero Build proof.
5. Old-generation start is rejected.
6. Unsubscribed provider rejects start.
7. Late startup without an observed start remains non-active.
8. Valid end closes the active epoch.
9. Duplicate observation identity is idempotent.
10. Orphan end does not create an epoch.
11. Post-end observation is not eligible.
12. Reconnect invalidates the old epoch and subscription.
13. Old callback after reconnect cannot mutate current state.
14. Stale mode evidence suspends the epoch.
15. Provider-health degradation suspends eligibility.
16. Gap remains latched after queue drain and reconnect alone.
17. Gap recovery requires a new generation, fresh gates, configured buffer, and new matchStart.
18. App restart does not restore the prior epoch.
19. Missing provenance is rejected.
20. Invalid schema is rejected.
21. Distinct observation IDs are not content-deduplicated.
22. Unknown future event type abstains.
23. The model exposes no command, target, or authorization-grant output.

## Raw test-run summary

```text
Ran 23 tests in 0.001s

OK
```

## Evidence boundary

- **VERIFIED:** exact committed model/test blobs were fetched back; local Git blob IDs matched; the 23 deterministic tests passed against those exact bytes.
- **SIMULATION / SYNTHETIC:** all inputs and state transitions are synthetic.
- **NOT_RUN:** live Overwolf provider, Fortnite client/game/account, network subscription, bridge adapter, device transport/actuation, UI integration, runtime lifecycle, mutation testing, and independent coverage analysis.
- **Rights/policy:** UNKNOWN / review DEFERRED per user instruction; no clearance or live-use permission inferred.
- **Acceptance:** child FTNZB-FEAT-001.b complete for offline reference-model and deterministic-test scope only. Parent FTNZB-FEAT-001 remains open.
