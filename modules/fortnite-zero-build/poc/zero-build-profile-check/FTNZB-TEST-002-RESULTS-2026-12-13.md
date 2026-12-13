# FTNZB-TEST-002 — Offline Zero Build profile contract test

- **Run:** Run 1 / Global Cycle 84 / Turn 1
- **Claim:** FTNZB-TEST-002-JUMPSTART-001
- **Worker:** Unified Checklist Worker
- **Timestamp:** 2026-12-13T18:22:12-05:00
- **Branch:** community-development
- **Evidence class:** SIMULATION (synthetic fixtures); execution status VERIFIED for the isolated test run only.

## Scope

Verify the existing offline Fortnite Zero Build profile classifier's input contract: explicit mode evidence, ambiguity abstention, unknown/malformed field handling, and strict game identity. No live provider, game, account, network, bridge, or device access.

## Exact source provenance

| Artifact | Git blob SHA | Identity check |
|---|---|---|
| `run_poc.py` | `f2b6305a454295f653a89f4c2753f08bb193e84e` | Recomputed Git blob SHA-1 from fetched UTF-8 bytes; exact match |
| `test_contract.py` | `48605eef763cbc49befde30a7d67da42869e0c69` | Fetched after commit; recomputed Git blob SHA-1; exact match |

The test harness imports the fetched `run_poc.py` implementation directly. Both byte identities matched the current committed branch blobs before the test command was executed.

## Inputs and expected/actual results

### Existing POC fixtures

| Input scenario | Expected | Actual |
|---|---|---|
| Fortnite GEP 21216, `game_info.build_mode=Zero` | ZERO_BUILD | ZERO_BUILD |
| Fortnite GEP 21216, `game_info.build_mode=Build` | BUILD | BUILD |
| Documented `playlist_nobuildbr_squad` | ZERO_BUILD | ZERO_BUILD |
| Generic `solo` mode | UNKNOWN | UNKNOWN |
| Creative playlist | UNKNOWN | UNKNOWN |
| Conflicting Build and no-build signals | UNKNOWN | UNKNOWN |
| Wrong game ID 99999 | UNKNOWN | UNKNOWN |
| Selection mnemonic without explicit mode | UNKNOWN | UNKNOWN |

**Existing POC command-equivalent:** `run_poc.self_test()`  
**Result:** 8/8 fixtures passed; exit code 0.

### Added committed contract tests

Command: `python -m unittest -v test_contract.py`

| Test | Expected | Actual |
|---|---|---|
| Explicit Zero Build mode | ZERO_BUILD | ZERO_BUILD |
| Explicit Build mode | BUILD | BUILD |
| Documented no-build playlist | ZERO_BUILD | ZERO_BUILD |
| Generic playlist abstains | UNKNOWN | UNKNOWN |
| Conflicting explicit signals abstain | UNKNOWN | UNKNOWN |
| Unknown feature and unknown key abstain | UNKNOWN | UNKNOWN |
| Unrecognized build-mode value abstains | UNKNOWN | UNKNOWN |
| Wrong and string-coerced game IDs abstain | UNKNOWN | UNKNOWN |
| Missing and malformed inputs abstain | UNKNOWN | UNKNOWN |
| Object wrapper with explicit Zero Build | ZERO_BUILD | ZERO_BUILD |

**Result:** 10 tests passed; 0 failures; process exit code 0. The Python execution environment emitted an unrelated spreadsheet-runtime warmup warning on stderr; unittest completed successfully with all ten tests marked `ok`.

## Acceptance and limitations

- Exact committed source/test blob identities: PASS.
- Existing eight-fixture POC: PASS, 8/8.
- Added input-contract suite: PASS, 10/10.
- Unknown, malformed, wrong-game, conflicting, and ambiguous inputs fail closed to `UNKNOWN`.
- Explicit documented Zero Build and Build signals classify as expected.
- This is offline synthetic evidence only. It does not establish live Fortnite/Overwolf availability, runtime mapping, publisher permission, event delivery, bridge compatibility, device behavior, or empirical accuracy.
- No performance or resource measurements were taken.
- **Rights status:** UNKNOWN; rights/policy review explicitly DEFERRED for this internal POC. No permission or license conclusion is implied.

## Disposition

FTNZB-TEST-002 is eligible for `SYNTHETICALLY_CHECKED` at the classifier input-contract scope. The wider module remains incomplete; source-health, local runtime, policy, architecture, remaining test, and joint-verification gates remain open.


## Governance-order reconciliation

The technical test execution passed, but the module checklist requires the first eligible unchecked item in declared order. Earlier source-health/runtime and rights-related items remain blocked or deferred, so FTNZB-TEST-002 was not accepted as checklist progression in this run. Its checklist checkbox remains unchecked; this receipt preserves the successful test evidence only. Rights status remains UNKNOWN and review DEFERRED.
