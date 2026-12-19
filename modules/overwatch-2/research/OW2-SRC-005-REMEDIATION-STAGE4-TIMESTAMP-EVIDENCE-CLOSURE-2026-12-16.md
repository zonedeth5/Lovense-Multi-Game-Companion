# OW2-SRC-005 v2 — Stage 4 timestamp and evidence-boundary closure

**Date:** 2026-12-16  
**Run:** 4  
**Global cycle:** 136  
**Overwatch module cycle:** 135  
**Turn:** 2  
**Stage:** 4 of 9 — timestamp grammar, mixed statuses, duplicates, digest/result consistency  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001  
**Branch:** `community-development`  
**Status:** COMPLETE; TARGETED CI GREEN

## 1. Timestamp grammar defect and correction

The tests-first commit `e17cda3215271106dc1398fd7496a827f734a4b7` added malformed timestamp cases. GitHub Actions run `49746402705` failed as expected: five non-profile spellings were accepted by Python's permissive `datetime.fromisoformat` parser (lowercase T, a space separator, comma fractional separator, second-resolution timezone offset, and omitted seconds).

The v2 parser now applies an explicit grammar before datetime parsing:

- Four-digit date, uppercase `T`, and mandatory `HH:MM:SS`.
- Optional decimal fractional seconds of 1–6 digits.
- Required uppercase `Z` or numeric `±HH:MM` timezone.
- Calendar validity and offset validity remain checked by `datetime.fromisoformat`.
- Naive timestamps, lowercase separators, space separators, comma fractions, timezone seconds, missing seconds, and >6 fractional digits are rejected.
- Accepted original timestamp strings remain unchanged in the immutable input records; digest normalization remains UTC/microsecond based.

The explicit profile is intentionally narrower than every spelling Python may parse. This removes runtime-version-dependent acceptance of alternate forms.

## 2. Mixed evidence statuses

The new test confirms a predicate with state `U` may retain mixed CURRENT/REVOKED references as provenance while its effective state and content aggregate remain `U`. Existing tests continue to reject T/F applicable predicates when any supporting reference is REVOKED or UNKNOWN.

The status strings remain caller-supplied metadata, not authenticated evidence-state assertions.

## 3. Duplicate evidence references

Exact duplicate references are preserved in returned atomic records and remain multiplicity-bound in the digest. No silent deduplication was introduced because the current contract does not establish whether repeated references are accidental duplication or meaningful repeated provenance. This is a conservative preservation decision, not a claim that duplicates are semantically useful. A future schema may choose explicit rejection only with a versioned contract decision.

## 4. Digest/result consistency review

The targeted tests establish:
- Equivalent timestamp offsets produce the same canonical digest.
- Evidence-reference order does not alter canonical output or digest.
- Duplicate reference multiplicity changes the digest and is retained in the result.
- Mixed status inputs cannot turn an unknown predicate or aggregate into T.
- Trusted eligibility remains U and authorization remains NOT_EVALUATED.
- Existing aggregate recomputation and domain-separated schema/baseline binding remain covered.

The digest remains a deterministic content fingerprint, not a signature, trusted timestamp, authenticity proof, or authorization credential.

## 5. CI evidence

Tests-first red run: `49746402705` — v1 compatibility passed; v2 failed on the five malformed timestamp forms; expected RED.

Final targeted green run: `49746523657` — SUCCESS:
- v1 primitive and typed-envelope compatibility: PASS.
- v2 synthetic contract tests: 26 tests, PASS.
- v1/v2 source and test compilation: PASS.
- Green-run raw job log fetched and inspected.

No full repository CI or runtime integration test is claimed.

## 6. Exact fetchback

Final v2 source blob: `046a706912767f5bad628d751d6f1f08fc87404f`  
Final v2 test blob: `961566e372d007b77b8ffc5ec7dc0366cb52db8f`

v1 files remain unchanged by blob identity:
- Primitive source: `10ec495200a62c0a2fb7357b008810ecfceb5ed3`
- Typed-envelope source: `ad9c5583e9271ec6beb15ad5a02b279a2d253017`
- Primitive tests: `bb00d58a22de9966c27b2c98e14bf3401fc25165`
- Typed-envelope tests: `9615c34e30a5384f88ad08e41ac8657f1c302e61`

## 7. Boundaries and next stage

- Trust gates remain U; trusted eligibility remains U.
- Authorization remains NOT_EVALUATED.
- F3 remains EXTERNALLY_BLOCKED.
- No host trust owner, trusted evidence resolver, authoritative inventory producer/attester, or source-owner authority was introduced.
- No live game, provider, account, network, bridge, or device runtime work was performed.
- No production readiness, rights conclusion, or operational permission is inferred.

**Next:** Stage 5 of 9 — review result serialization/reconstruction boundaries, digest reproducibility across supported Python versions, and explicit schema invariants. Keep v1 unchanged and stay within the offline synthetic adapter.

```yaml
yaml_persistence_state_footer:
  project: "Lovense Multi-Game Companion"
  repository: "zonedeth5/Lovense-Multi-Game-Companion"
  branch: "community-development"
  run: 4
  global_cycle: 136
  overwatch_module_cycle: 135
  turn: 2
  stage: "4 of 9"
  stage_title: "Timestamp grammar and evidence-boundary adversarial review"
  stage_status: "COMPLETE; TARGETED_CI_GREEN"
  task: "TASK-OW2-SRC-005-REMEDIATION-001"
  claim: "NO_NEW_SCIENTIFIC_CLAIM"
  implementation: "V2_ONLY; ADDITIVE"
  v2_tests: 26
  ci_run_red: "49746402705"
  ci_run_green: "49746523657"
  v1_source_and_tests: "UNCHANGED_BY_BLOB_ID"
  duplicate_evidence_policy: "PRESERVE; MULTIPLICITY_DIGEST_BOUND; NO_SILENT_DEDUP"
  timestamp_profile: "STRICT_RFC3339_LIKE; MICROSECOND_MAX"
  trust_gates: "U"
  authorization: "NOT_EVALUATED"
  f3: "EXTERNALLY_BLOCKED"
  next_stage: "5 of 9"
  next_action: "Review serialization/reconstruction boundaries, cross-version digest reproducibility, and schema invariants"
  live_game_or_device_testing: "NOT_AUTHORIZED"
```
