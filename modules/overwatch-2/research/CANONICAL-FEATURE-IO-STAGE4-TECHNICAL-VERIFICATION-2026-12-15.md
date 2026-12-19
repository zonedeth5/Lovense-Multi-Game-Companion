# CANONICAL-FEATURE-IO-001 — Stage 4 technical verification

**Run/cycle/turn:** Run 2 / Global Cycle 103 / Overwatch Module Cycle 102 / Turn 5  
**Stage:** 4 of 9 — Technical verification  
**Task claim:** \`CLAIM-CANONICAL-FEATURE-IO-001-R2-C103-T5\`  
**Status:** SYNTHETIC_REFERENCE_ORACLE_CHECKED; NOT A PRODUCTION IMPLEMENTATION

## 1. Stage-sequence reconciliation

The Stage 3 handoff described the next step as “Stage 4 adversarial review.” The controlling sequence in \`docs/governance/ATOMIC_READ_MAP.md#nine-turn-numbered-stage-protocol\` defines Stage 4 as **technical verification** and Stage 5 as **adversarial review**. This turn follows the controlling protocol. The previously described counterexample review is retained as the next Stage 5 action; no historical Stage 3 text is rewritten.

## 2. Scope and boundary

Created a small, test-only Python reference oracle to exercise the Stage 3 contract invariants with deterministic synthetic records. It is not a JSON Schema, production normalizer, source adapter, algorithm adapter, dataset pipeline, or runtime dependency. No production module code or shared bridge code was changed.

## 3. Verified synthetic checks

The 14 tests cover:

1. Algorithm projection selects only explicit allowlisted input fields; target/evidence/context are excluded.
2. Target-only mutation leaves the expected inference projection unchanged.
3. Dependency components include transitive links (A↔B↔C).
4. A transitive dependency component crossing TRAIN/TEST is rejected.
5. Unknown dependency identity prevents a leakage-safe certification.
6. Learned mean is fitted from TRAIN records only; extreme VALIDATION/TEST values do not affect it.
7. Manifest mapping resolves by exact stable Field ID.
8. Missing Field-ID mapping fails closed with a stable error code.
9. Explicit, versioned seconds-to-milliseconds conversion preserves the exact synthetic result.
10. Unsupported unit conversion fails closed.
11. KNOWN, UNKNOWN, AMBIGUOUS, MISSING, REJECTED, and NOT_APPLICABLE label states remain distinct.
12. Canonical digest is stable under mapping insertion-order changes.
13. Result binding changes when algorithm configuration changes and retains the input digest.
14. A nondeterministic algorithm is explicitly declared nondeterministic rather than bitwise reproducible.

## 4. Test-first and mutation evidence

- **Environment:** Python 3.13.5 in the isolated ChatGPT tool container; not the user's PC, Windows, or Colab.
- **RED command:** \`python -m unittest -v test_stage4_oracle.py\` against an intentionally unimplemented reference-oracle stub. Result: 14 tests, 14 expected assertion failures, exit code 1.
- **GREEN command:** same command against the completed test-only reference oracle. Result: 14 tests, 14 passed, exit code 0.
- **Mutation check:** a temporary copy deliberately leaked the target into the algorithm projection and fitted the mean using all splits. The target-isolation test and train-only-fit test both failed, as expected (2 failures, exit code 1). Mutant files were isolated under \`/tmp\` and are not project artifacts.
- An initial absolute-path unittest invocation had an import-path error; the command was corrected to run from the test directory before the valid RED run. The import error is not counted as a test result.

Full raw stdout/stderr, commands, and exit codes are retained in \`CANONICAL-FEATURE-IO-STAGE4-RAW-RESULTS-2026-12-15.txt\`.

## 5. Evidence classification and limitations

- **Evidence:** SIMULATION + DERIVATION; local synthetic reference-oracle execution.
- **Result:** 14/14 reference-oracle tests passed after a 14/14 RED run; two targeted behavioral mutations were detected.
- **What this supports:** the test-only reference oracle behaves consistently with the selected literal synthetic expectations for the covered cases; the tests detect the two injected regressions.
- **What this does not support:** correctness of any future project implementation; conformance of a machine-valid schema; real dataset leakage safety; annotation truth; source provenance authenticity; model quality; performance; runtime reproducibility across environments; Overwatch 2 transfer; or permission to use data or outputs.
- **Not tested:** complete Croissant conformance, manifest/record conflict resolution, every dtype/shape/unit conversion, dependency-graph completeness/authenticity, full transform pipelines, actual canonical serializer standardization, model/runtime determinism, CI, Colab, GPU, Windows, or production integration.
- **No new runtime hop or production data copy was introduced.** Runtime/resource overhead remains NOT_MEASURED. The 0.001-second unittest duration is a single local test-run observation, not a benchmark.

## 6. Safety and policy

Only hand-authored synthetic values were used. No real/private dataset, annotation, media, model, training, Windows environment, live game, provider, account, network, Lovense bridge, device, or actuation was accessed. Rights/usage status remains UNKNOWN / DEFERRED. BLK-006 remains a hard gate for real/private data, training, empirical transfer, and production claims.

## 7. Disposition

\`OW2-KNOW-021\` records this narrow synthetic verification result as UNPROMOTED. \`ADAPT-OW2-026\` proposes carrying these checks into a future implementation acceptance suite; no production implementation is authorized or claimed by this artifact.

## 8. Next stage

**Stage 5 of 9 — Adversarial review.** Challenge the current design and Stage 4 reference tests with manifest/record disagreement, target leakage through metadata or nested fields, transitive and missing dependency edges, conflicting/unknown splits, lossy dtype/unit/shape mappings, train/validation/test contamination, serializer ambiguity, and incomplete/nondeterministic result metadata. Do not implement the production schema in Stage 5.
