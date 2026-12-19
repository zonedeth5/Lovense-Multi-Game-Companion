# FTNZB-FEAT-001.c.a — Status projection test results

- **Run:** 2 / Global Cycle 90 / Turn 2
- **Task:** FTNZB-FEAT-001-STATUS-PROJECTION-001
- **Scope:** pure offline projection from the committed lifecycle model to concise, non-actionable user-visible status.
- **Environment:** Python 3.13.5; standard-library `unittest`; no third-party packages.
- **Command:** `python -m unittest -v`
- **Result:** PASS — 15 tests, 0 failures, 0 errors; reported runtime 0.002 seconds (not a performance benchmark).
- **Existing lifecycle dependency:** local `lifecycle_model.py` Git blob `fe1069478b8b6390baaecafbb26a4a37e5a63e4e`, exactly matching the current committed GitHub blob.
- **Projection model blob:** `6a78fff838048f1ef56dca07f841432a5f44a42e`.
- **Test file blob:** `c19a7d86b26e88489e467418a6b283b0393287e7`.
- **Raw output:** `status_projection_test_output.txt`; local Git blob `a4509fdfb642c3e20a7c6a6bc0903c43c2a70f53`; repository readback recorded separately.

## Cases passed

1. Uninitialized provider is displayed as connecting.
2. Disconnected source masks any old match.
3. Unhealthy provider is displayed as degraded.
4. Missing required subscription is explicit.
5. Event gap is displayed and masks active match.
6. Conflicting mode is explicitly ambiguous.
7. Stale/missing mode is unconfirmed.
8. Non-Zero-Build mode is not accepted as Zero Build.
9. Ambiguous match epoch is visible.
10. Active match is displayed only when the lifecycle admission predicate is true.
11. Active enum without a valid epoch is not displayed as active.
12. Provider degradation masks an otherwise present epoch.
13. Match end is displayed.
14. Projection contains no command, target, authorization, bridge, device, or transport fields.
15. Status/recovery text is informational and has no executable action.

## Evidence boundary

- **VERIFIED:** local unit-test execution against byte-identical committed lifecycle model dependency; new projection/test/raw-result blobs locally hashed before repository write.
- **SIMULATION / SYNTHETIC:** all state inputs are constructed test fixtures.
- **NOT_IMPLEMENTED:** graphical UI, accessibility review, localization, UI framework integration, actual provider reliability monitoring, bridge integration, live/provider/game/account/device behavior.
- **Rights/policy:** UNKNOWN / review DEFERRED; no live-use clearance inferred.
- **Disposition:** child FTNZB-FEAT-001.c.a complete for offline projection model/test scope only. Parent .c and FTNZB-FEAT-001 remain open.
