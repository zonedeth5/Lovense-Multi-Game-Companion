# OW2-SRC-005 Remediation — Stage 4 F7 Verification: Isolated Adversarial Comparator Check

- Date: 2026-12-16; Run 5 / Global Cycle 147 / Overwatch Module Cycle 146 / Turn 1.
- Owner: Manual Integrated Coding Agent (MOD-OW2), under the previously user-authorized remediation-child transfer. Not Checklist Worker 01/02/03.
- Scope: F7 deterministic ordering only. No F8/F9 work, no production source changes, no live/game/provider/device activity.
- Preflight: Constitution v1.3 PASS (blob 30997c74d967e44928452b6bff6d5010cd786617); atomic map PASS (blob 396e6f9b7ff7964eac54d8db387843f285ed03ca); shared knowledge fully read (blob c5b31b62c248047e3b8dd508cb3678000dede066); issue pointer OW2-PTR-TASK-OW2-SRC-005-REMEDIATION-001 resolved; blocker register blob 39c2c83a9f70bf27fb49957ed037859b07dd066 reviewed. BLK-001 RESOLVED; BLK-002 USER_DECISION_PENDING but unrelated to F7; BLK-003 RESOLVED; BLK-004 EVIDENCE_PENDING but unrelated; BLK-005 NOT_RUN_OR_NOT_RECORDED for the matching oracle, distinct from this F7 local isolated check; BLK-006 external real/private data, rights, truth, training, production and live-use gate, not a blocker to synthetic logic. Decision: PROCEED_WITH_LIMITS for isolated synthetic check only.
- Exact inspected adapter blob: 3b753461b58d0c23562a89f8cd61d93b7af817d2. Exact inspected test blob: 4d11bbacd2b6e996e6fe1209f53310edcfced997.
- Test inputs: two component sort-key tuples with component IDs implemented as a str subclass overriding __lt__ to always return True; second run reverses the input sequence.
- Expected: same sorted output for both permutations, or strict rejection of non-built-in string identifiers.
- Actual: isolated Python reproduction returned different output sequences for forward and reversed inputs; permutation_invariant=False. This confirms the comparator-domain counterexample at the Python tuple-sort pattern level.
- Additional static source observation: _required_text uses isinstance(value, str), and ComponentInput.component_id enters the sort key. Current test source contains no explicit comparator-overriding str-subclass rejection case.
- Evidence: OBSERVATION + SIMULATION (isolated synthetic Python reproduction) + STATIC_REVIEW. The Python execution occurred in this conversation; it did not import or execute the repository module.
- Limitations: Repository test suite, exact adapter import, py_compile, CI, benchmark and full runtime remain NOT_RUN. The GitHub connector can fetch/update repository files but no authorized repository execution environment is available in this run. Data-analysis/Python additional execution was unavailable after the initial reproduction; no further Python test suite was attempted.
- Disposition: F7 remains OPEN / ACCEPTANCE_NOT_PASSED. Do not edit production source before a focused regression can be run RED in an authorized environment. Proposed minimal fix remains type(value) is str at the shared text boundary, plus a regression test for a comparison-overriding subclass; compatibility impact must be checked.
- Next: obtain an authorized repository execution environment; run the focused subclass regression RED against exact current revision, then apply minimal fix and run focused/full suite plus compile.

## Append-only reconciliation — subsequent test-only branch update

After this report was committed, the current branch test file was updated with a focused constructor-level regression:
`test_component_id_rejects_str_subclasses_with_custom_ordering`.
The current fetched test blob is `57ebf72a5976c37596e9888ceb4dcac2519be377`. It asserts that constructing a component with a `str` subclass overriding `__lt__` raises `ValueError` mentioning built-in `str`. This is a test-only update; production source remains unchanged. The earlier statement that no explicit comparator-subclass test existed was accurate for the report's pinned test blob `4d11bbacd2b6e996e6fe1209f53310edcfced997`, but is superseded by this current branch state. RED has still NOT been observed; repository test execution remains NOT_RUN.


## Append-only exact-revision repository verification — 2026-12-16

### TDD red-green evidence
- **RED revision:** corrected test-only commit `95a24d2b031ce8c532751dedb4eb8614e41696d7`; test blob `57ebf72a5976c37596e9888ceb4dcac2519be377`. The focused constructor-level regression failed for the expected reason: `ValueError not raised` for `NonTotalOrderStr`. The v1 compatibility suite passed 40/40; the v2 suite ran 50 tests with exactly this one expected failure. CPython 3.12.16.
- **GREEN/fix revision:** commit `643cc9472ff1a166d92aeb66b2477becbd393b9c`; source blob `c71dc36ed431f707ed11b880d68f2739fe856cc7`; test blob remains `57ebf72a5976c37596e9888ceb4dcac2519be377`.
- **Minimal source delta:** shared `_required_text` now requires `type(value) is str` and emits a field-specific ValueError mentioning “built-in str”. The source change is limited to this helper; no v1 source, test, workflow, production integration, or device path changed.
- **Targeted Actions run:** `49769116338` (“OW2 Eligibility Oracle Targeted Tests”), job `153323034540`, COMPLETED / SUCCESS; CPython 3.12.16; 50 tests passed; v1/v2 module compilation passed.
- **Compatibility Actions run:** `49769116346` (“OW2 eligibility envelope v2 contract tests”), job `153323034941`, COMPLETED / SUCCESS; CPython 3.12.16; v1 primitive + typed-envelope suite 40/40 passed; v2 contract suite 38/38 passed; all six v1/v2 source and test files compiled successfully.
- **Raw evidence:** workflow-run and job records fetched; decoded job logs inspected. No failed tests or errors in the two GREEN jobs. Workflow logs include upstream Node.js 20 deprecation warnings for checkout/setup-python actions; these are environment warnings, not Python test failures.
- **Scope:** these are exact-revision synthetic adapter compatibility and contract tests, not the entire repository suite. No Windows, cross-version matrix, benchmark, real asset/data, live game, provider, bridge, device, or actuation validation.
- **Disposition:** Stage 4 technical verification COMPLETE_WITH_LIMITS for the F7 comparator-domain hardening. The strict input boundary and regression are verified on the recorded commit. F7 and parent task acceptance remain OPEN pending Stage 5 adversarial review and remaining task-cycle gates; F8/F9 remain outside this stage.
- **Architecture overhead:** one shared validation predicate tightened; no new component, dependency, service, hop, or runtime path. Runtime latency, memory, CPU, I/O, and benchmark effects remain NOT_MEASURED.
