# F7 execution-evidence correction — 2026-12-16

## Scope and correction

This supplement corrects the earlier status in `OW2-SRC-005-REMEDIATION-STAGE8-F7-RED-TEST-2026-12-16.md`. That report's sections 4 and 7 state that the focused regression was NOT_RUN and RED was NOT_ESTABLISHED. Those statements are superseded by the GitHub Actions evidence below. The original report is preserved unchanged for audit history.

Task: `TASK-OW2-SRC-005-REMEDIATION-001`; F7 only.
Repository/branch: `zonedeth5/Lovense-Multi-Game-Companion` / `community-development`.
Regression: `test_evidence_status_rejects_str_subclasses_with_custom_comparator`.
Test-only commit: `f29c531707f9aaa44ecbf07733dff50cafb55853`.
Test blob at test-only commit: `c598ce213337bf76b059036bc0511cf33e097668`.

## Observed RED

Two GitHub Actions jobs were retrieved, including their decoded logs:

- Run `49785459950`, job `153379208819`: 51 tests ran; the named regression failed with `AssertionError: ValueError not raised`; job conclusion FAILURE.
- Run `49785459954`, job `153379210210`: 39 v2 tests ran after v1 compatibility tests passed; the named regression failed with the same `AssertionError: ValueError not raised`; job conclusion FAILURE.

This is an observed RED for the exact regression. Compilation steps were skipped after the test step failed; no compile success is claimed for RED.

## Observed GREEN

The minimal source correction was committed at `7d201d21da02158aa4f5d985e95e3a0e9aed882e`, source blob `94fa0b94173fb795d77b5697818ca00fd0be5576`. It rejects non-exact built-in string types before membership comparison:

```python
if type(self.status) is not str or self.status not in _EVIDENCE_STATUSES:
    raise ValueError("status must be CURRENT, REVOKED, or UNKNOWN")
```

Two subsequent Actions jobs were retrieved, including decoded logs:

- Run `49787181746`, job `153385146515`: 51 tests ran; result OK; compilation step completed successfully; job conclusion SUCCESS.
- Run `49787181718`, job `153385146242`: 39 v2 tests ran after v1 compatibility tests; result OK; compilation step completed successfully; job conclusion SUCCESS.

The focused regression is included in the passing v2 test suite. The Actions logs explicitly report the complete suites as OK.

## Current-branch fetchback

At the time of this correction, the current `community-development` branch file fetches show:

- Current source blob: `19edcf3d1223b8cde51936e0d24ad2989327388f`; exact built-in `str` type guard retained.
- Current test blob: `78e2265e3853aad843e2122ab6f3469554589989`; named regression retained.

The current branch head is not re-labelled as the historical fix commit. The current branch had advanced to other work; no source or test edits were made during this correction.

## Disposition and limits

- F7 focused regression: RED observed, then GREEN observed.
- Targeted v1/v2 Actions test suites: PASS on the cited GREEN runs.
- Python compilation steps: PASS on the cited GREEN runs.
- Current branch source/test preservation: verified by exact blob fetchback.
- No new workflow, secret, source change, test change, or production integration was made in this correction.
- This establishes only the synthetic test contract covered by these suites. It does not establish real-data correctness, rights, authorization, live-game behavior, product readiness, or production safety.
- `OW2-BLK-006` remains ACTIVE for external evidence, rights, real/private assets, training, production, and live use. F8/F9 remain untouched.
- F7 may proceed to evidence-backed remediation review; do not infer broader claim promotion from test success alone.

## Provenance

Evidence retrieved during this correction from GitHub Actions run/job records and decoded job logs for the four run IDs above, plus current-branch fetches of the source and test files. This correction records repository evidence; it does not claim that the present assistant authored the earlier commits or initiated those historical Actions runs.
