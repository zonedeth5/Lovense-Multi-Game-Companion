# OW2-SRC-005 v2 — Stage 5 serialization, digest, and schema closure

**Date:** 2026-12-16  
**Run:** 4  
**Global cycle:** 137  
**Overwatch module cycle:** 136  
**Turn:** 3  
**Stage:** 5 of 9 — serialization/reconstruction, digest reproducibility, schema invariants  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001  
**Branch:** `community-development`  
**Status:** COMPLETE; TARGETED CI GREEN

## 1. Serialization and reconstruction boundary

The v2 module exposes immutable dataclass inputs/results and a canonical internal digest payload. It does **not** expose a public JSON serializer, deserializer, or versioned wire-format API. This stage did not add one.

A test-only reconstruction path now:
1. Converts the request dataclasses with `dataclasses.asdict`.
2. Encodes/decodes through JSON, exercising tuple-to-array conversion.
3. Explicitly reconstructs nested EvidenceReference, PredicateInput, ComponentInput, and EnvelopeRequest instances.
4. Confirms the reconstructed request produces the same evaluation digest.

This verifies a concrete JSON-compatible reconstruction pattern without accidentally promising that arbitrary JSON dictionaries are accepted directly by the evaluator. A future public wire format requires an explicit versioned schema and compatibility policy.

## 2. Canonical digest reproducibility

A fixed fixture digest vector is now asserted:
`c77dcbfab22d1f9328635bd68875adffabeeee88ff9d3e5f9bc28e38f9b51655`.

The digest implementation uses:
- Canonically sorted mapping keys.
- Compact JSON separators.
- ASCII escaping.
- Canonical ordering for predicate/component/evidence records.
- UTC-normalized timestamps at fixed microsecond precision.
- SHA-256 over UTF-8 encoded canonical JSON.

The golden-vector test ran successfully on the dedicated workflow's Python 3.12.16 runner. This is a regression anchor for future runtime versions, not proof that multiple Python versions were executed. No multi-version CI matrix was run in this stage; cross-version empirical reproducibility remains OPEN pending a matrix run.

## 3. Timestamp semantic boundary: unknown local offset

A further timestamp edge case was found. RFC 3339 `-00:00` denotes an unknown local offset, not a known UTC offset. Treating it as ordinary UTC would erase that semantic distinction during digest normalization.

The v2 parser now rejects timestamps ending in `-00:00`. Explicit `Z` and numeric known offsets remain accepted under the strict timestamp profile. The original accepted timestamp text remains preserved in the input records.

## 4. Schema and immutability review

The reviewed input path:
- Validates required identifiers and state/applicability/status enumerations.
- Converts accepted iterable fields into tuples at construction.
- Rejects strings/bytes where a sequence of typed records is expected.
- Requires exact package-owned global and per-component predicate inventories during evaluation.
- Rejects duplicate predicate names and duplicate component IDs.
- Rejects malformed nested record types.
- Uses frozen dataclasses for request/evidence records.

No new schema mutation was necessary. The JSON reconstruction test documents the current supported-by-test pattern without adding a public wire contract.

## 5. Tests and CI

Tests-first commit: `e71dc2b352e29e4e3991fffe1a4448ae126524e2`.

Initial red run: `49747302687` — v1 compatibility passed; two v2 failures exposed:
- The manually proposed digest value did not match the implementation's canonical fixture vector.
- `-00:00` was accepted and normalized as UTC.

The expected digest was then pinned to the observed canonical output, and the parser was corrected to reject unknown local offsets.

Final targeted green run: `49747383575` — SUCCESS:
- v1 primitive and typed-envelope compatibility: PASS.
- v2 synthetic contract tests: 29 tests, PASS.
- v1/v2 source and test compilation: PASS.
- Green-run raw job log fetched and inspected.
- Runner version recorded in log: Python 3.12.16.

No full repository CI, cross-version matrix, or runtime integration test is claimed.

## 6. Exact fetchback

Final v2 source blob: `0ae4a91795d655a8ca8eb0a2e1b3cde2768310be`  
Final v2 test blob: `41acd35eccb00c8ec468a012fcedbf127bf88754`

v1 files remain unchanged by blob identity:
- Primitive source: `10ec495200a62c0a2fb7357b008810ecfceb5ed3`
- Typed-envelope source: `ad9c5583e9271ec6beb15ad5a02b279a2d253017`
- Primitive tests: `bb00d58a22de9966c27b2c98e14bf3401fc25165`
- Typed-envelope tests: `9615c34e30a5384f88ad08e41ac8657f1c302e61`

Implementation commit: `cc240b1f97a903d7a78103a8f60f03170908e6e5`.

## 7. Boundaries and next stage

- Trust gates remain U; trusted eligibility remains U.
- Authorization remains NOT_EVALUATED.
- F3 remains EXTERNALLY_BLOCKED.
- Caller-provided evidence status remains unauthenticated metadata.
- Digest remains a deterministic content fingerprint, not a signature, trusted timestamp, authenticity proof, or authorization credential.
- No production readiness, rights conclusion, or operational permission is inferred.
- No live game, provider, account, network, bridge, or device runtime work was performed.

**Next:** Stage 6 of 9 — inspect API misuse resistance, malformed object construction, aggregate edge states, and digest/result field consistency. Keep v1 unchanged; consider a Python-version CI matrix only if the workflow's current compatibility contract and repository CI budget support it.

```yaml
yaml_persistence_state_footer:
  project: "Lovense Multi-Game Companion"
  repository: "zonedeth5/Lovense-Multi-Game-Companion"
  branch: "community-development"
  run: 4
  global_cycle: 137
  overwatch_module_cycle: 136
  turn: 3
  stage: "5 of 9"
  stage_title: "Serialization, digest reproducibility, and schema invariants"
  stage_status: "COMPLETE; TARGETED_CI_GREEN"
  task: "TASK-OW2-SRC-005-REMEDIATION-001"
  claim: "NO_NEW_SCIENTIFIC_CLAIM"
  implementation: "V2_ONLY; ADDITIVE"
  v2_tests: 29
  ci_run_red: "49747302687"
  ci_run_green: "49747383575"
  ci_python: "3.12.16"
  cross_version_matrix: "NOT_RUN; GOLDEN_VECTOR_ADDED"
  public_wire_serializer: "NOT_DEFINED; TEST_ONLY_JSON_RECONSTRUCTION"
  v1_source_and_tests: "UNCHANGED_BY_BLOB_ID"
  timestamp_unknown_offset: "REJECT_-00:00"
  trust_gates: "U"
  authorization: "NOT_EVALUATED"
  f3: "EXTERNALLY_BLOCKED"
  next_stage: "6 of 9"
  next_action: "Inspect API misuse resistance, malformed construction, aggregate edge states, and digest/result field consistency"
  live_game_or_device_testing: "NOT_AUTHORIZED"
```
