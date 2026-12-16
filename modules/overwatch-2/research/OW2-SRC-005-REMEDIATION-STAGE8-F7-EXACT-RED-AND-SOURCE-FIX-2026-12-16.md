# Stage 8 F7 — exact-revision RED and minimal source correction

**Run / cycle / turn:** Run 6 / Global Cycle 157 / Overwatch Module Cycle 156 / Turn 1  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001; F7 only  
**Worker:** ChatGPT / Manual Integrated Coding Agent (MOD-OW2), not scheduled Worker 03  
**Branch:** community-development  
**Status:** `SOURCE_FIX_COMMITTED; RED_VERIFIED; GREEN_PENDING`

## 1. Authorization and boundary

The user explicitly approved F7 with “You may begin f7.” Scope remains the exact synthetic v2 source/test pair in the F7 authorization preflight. F8/F9, unrelated task work, product integration, real data, and live operation are excluded. OW2-BLK-006 remains active for real/private assets, rights, truth, training, production and live use. Rights status UNKNOWN / DEFERRED.

## 2. Test inputs and expected result

- Test commit: `f29c531707f9aaa44ecbf07733dff50cafb55853`.
- Test file: `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope_v2.py`.
- Test blob: `c598ce213337bf76b059036bc0511cf33e097668`.
- Source before fix: `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope_v2.py`, blob `c71dc36ed431f707ed11b880d68f2739fe856cc7`.
- Focused input: an `EvidenceReference.status` value is a `str` subclass overriding comparison behavior.
- Expected RED: construction rejects any non-exact built-in `str` status with `ValueError("status must be CURRENT, REVOKED, or UNKNOWN")`.

## 3. Actual exact-commit CI results

GitHub Actions push lookup for the exact test commit returned two completed failed workflows:

### Run 49785459950 — OW2 Eligibility Oracle Targeted Tests

- Job: `targeted-tests`, job ID `153379208819`.
- 51 tests ran; 1 failure.
- Target regression failed exactly as expected: `AssertionError: ValueError not raised` at test line 739.
- Compile step skipped because the test step failed.

### Run 49785459954 — OW2 eligibility envelope v2 contract tests

- Job: `synthetic-eligibility-compatibility`, job ID `153379210210`.
- v1 primitive/typed-envelope compatibility: 40 tests passed.
- v2 suite: 39 tests ran; the same target regression failed with `ValueError not raised`.
- Compile step skipped because the v2 test step failed.

**RED conclusion:** `EXPECTED_RED_OBSERVED`. This is verified CI execution, not a simulated result. The target test exposes the exact comparator-domain defect. The RED workflow failure is expected and does not mean the eventual fix is accepted.

## 4. Minimal source correction

After observing RED, changed exactly one validation predicate in `EvidenceReference.__post_init__`:

- Before: `isinstance(self.status, str)`
- After: `type(self.status) is str`

The membership check against the fixed allowed status set remains unchanged. This rejects caller-controlled string subclasses before comparator behavior can affect canonical sorting.

- Fix commit: `7d201d21da02158aa4f5d985e95e3a0e9aed882e`.
- Updated source blob: `94fa0b94173fb795d77b5697818ca00fd0be5576`.
- Exact branch fetchback confirms the new predicate is present.
- No test file was changed after the RED commit.

## 5. Post-fix verification state

Push workflow lookup for fix commit `7d201d21da02158aa4f5d985e95e3a0e9aed882e` returned no runs at two consecutive lookups. Therefore:

- GREEN: NOT_RUN / NOT_VERIFIED.
- v2 regression after fix: NOT_RUN.
- v1 compatibility after fix: NOT_RUN.
- compile after fix: NOT_RUN.
- F7 acceptance: OPEN / NOT_PASSED.
- No benchmark or runtime measurement.

Do not infer green from the exact source readback or from the lack of workflow runs.

## 6. Successor bootstrap

A durable successor prompt was added at `modules/overwatch-2/SUCCESSOR_BOOTSTRAP_PROMPT.md`. It records the exact current stage, identity, scope, test/fix commits, RED evidence, and next action. It directs the successor to poll exact-commit CI and not edit further until the current result is known.

## 7. Evidence and limitations

- **Evidence class:** OBSERVATION (exact GitHub Actions logs and source fetchback); DERIVATION (why exact built-in type closes this comparator path).
- **Tests:** RED verified; GREEN NOT_RUN.
- **Architecture:** one scalar validation predicate changed; no new layer, dependency, service, transport, or command path. Runtime latency, CPU, memory, I/O and maintenance overhead NOT_MEASURED.
- **Safety:** offline synthetic CI only; no live game/provider/account/network/bridge/device/actuation.
- **Rights:** UNKNOWN / DEFERRED; no rights determination made.
- **Claim:** NO_NEW_CLAIM. Existing OW2-KNOW-028 remains certified only for bounded design derivation, unpromoted. ADAPT-OW2-033 remains not promoted.

## 8. Next bounded action

Poll GitHub Actions for exact fix commit `7d201d21da02158aa4f5d985e95e3a0e9aed882e`. If runs appear, inspect all job steps and raw logs; require the F7 regression, full v2 suite, v1 compatibility suite, and compile step to pass. If no run appears, record the runner/workflow blocker and do not claim completion. F8/F9 remain excluded.
