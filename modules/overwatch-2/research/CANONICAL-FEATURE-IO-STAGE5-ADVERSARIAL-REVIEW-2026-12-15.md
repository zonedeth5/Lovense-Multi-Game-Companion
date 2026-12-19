# CANONICAL-FEATURE-IO-001 — Stage 5 Adversarial Review
Date: 2026-12-15
Run: 2 / Global Cycle 104 / Overwatch Module Cycle 103 / Turn 1
Worker: Checklist Worker 03 (Automation_f1d88319d0bc81918eebea3a307973c8)
Branch: community-development
Status: REVIEW_COMPLETE; PRODUCTION_SCHEMA_NOT_IMPLEMENTED; TESTS_NOT_RUN

## Scope and evidence
Reviewed Stage 3 formal decomposition (blob 4a655a2ba7a110e8c89437c190c23e4fefc4ff7f), Stage 4 test-only oracle (blob 2e38f5513e916e544c5b1b42d27ec557e38d435b), focused tests (blob a4008a9427b817ccd05d8535711bbd972cbde596), and single-feature I/O standard (blob 5c99d873d3637edadfc733d88131f0e2cb3dd555). Static adversarial review only; no code or tests executed.

## Adversarial findings
| ID | Counterexample | Current oracle coverage | Required implementation-level falsifier |
|---|---|---|---|
| ADV-01 | Target-derived metadata nested inside an allowlisted feature object or aliased under a second key. | Top-level target/evidence excluded; no recursive semantic/provenance audit. | Nested target-only mutation leaves inference bytes and tensor identical. |
| ADV-02 | Same Field ID maps to incompatible semantic types, duplicate canonical targets, dangling references, or manifest/record schema-version disagreement. | Exact Field-ID lookup only; type/version/cardinality not validated. | Reject all mismatches; never infer mappings from names. |
| ADV-03 | dependency_keys=[] is treated as known independence although dependency inventory is incomplete or stale. | None fails closed; transitive closure works for supplied keys; empty list is accepted. | Distinguish authoritative empty from unknown/incomplete coverage; incomplete remains UNASSIGNED/NOT_CERTIFIED. |
| ADV-04 | Split values differ by case/alias or use undeclared labels. | None and UNASSIGNED rejected; arbitrary identical strings accepted. | Validate declared split enum and assignment provenance before closure. |
| ADV-05 | TRAIN values include NaN/Inf or overflow; malformed VALIDATION/TEST rows are silently ignored. | TRAIN type and bool checked; finite/range/shape/unit constraints absent. | Validate finite typed training values; report malformed held-out records while proving they do not affect fitted parameters. |
| ADV-06 | Unit conversion accepts non-finite values, extreme magnitudes, or semantically incompatible dimensions. | Two forward conversions and same-unit passthrough; Real permits non-finite floats. | Validate finite/range/dimension, conversion-table digest, and supported direction/round-trip tolerance. |
| ADV-07 | Cross-language digest differs due to Unicode/numeric normalization, bool/int ambiguity, non-string keys, or unsupported values. | JSON key sorting and NaN rejection only; not a full canonical serialization profile. | Pin complete canonical profile and reject unsupported key/value types; define Unicode/numeric normalization. |
| ADV-08 | Result lineage omits model artifact, code revision, dataset snapshot, environment lock, output digest, or decision status. | Current binding checks input/algorithm/adapter/config/runtime/seed/determinism only. | Require validated immutable model/code/dataset/environment/output/decision identities and recompute linkage. |
| ADV-09 | Deterministic=True with seed but nondeterministic kernels or hidden RNG state. | Seed required; runtime capability is not verified. | Record RNG sources and deterministic-op evidence; seed alone cannot certify bitwise determinism. |
| ADV-10 | Label status KNOWN with no value, or REJECTED label still enters training. | Enum preservation only; state/value/source consistency and training eligibility absent. | Validate status/value/source combinations; only reviewed eligible labels enter training. |

## Cross-cutting conclusions
1. Stage 4's 14/14 synthetic result is confined to its test-only oracle; it does not validate a project schema or adapter.
2. Two direct false-certification risks exist in the reference code: empty dependency lists imply independence without completeness evidence, and arbitrary split strings can pass if equal.
3. Reproducible result lineage is incomplete without model/code/dataset/output/environment identities.
4. JSON sort_keys alone does not establish cross-language canonical semantic identity.
5. Existing mutation checks target target leakage and all-split fitting; they do not mutate dependency completeness, split enum, label-state/value consistency, or result lineage.

## Disposition
- Claim OW2-KNOW-022: Stage 4 reference-oracle coverage is necessary but insufficient; robust canonical feature I/O must additionally reject incomplete dependency evidence, undeclared split values, label-state/value contradictions, lossy manifest type/version conflicts, and incomplete artifact lineage.
- Evidence: OBSERVATION + DERIVATION from static code/test inspection.
- Status: UNPROMOTED. No implementation approval inferred.
- Tests: NOT_RUN; listed cases are proposed falsifiers, not observed runtime failures.
- Rights: UNKNOWN / DEFERRED. No real/private data, training, Colab, GPU, Windows, live game/provider/account/network, bridge, device, or actuation used.
- Next: Stage 6 dialectic synthesis; compare strict fail-closed validation with permissive partial-record handling and preserve alternatives without implementation.
