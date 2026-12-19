# OW2-SRC-005 v2 — Stage 6 closure: API misuse, aggregate edges, and result consistency

**Date:** 2026-12-16  
**Run:** 4  
**Global cycle:** 138  
**Overwatch module cycle:** 137  
**Turn:** 4  
**Stage:** 6 of 9  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001  
**Branch:** `community-development`  
**Status:** COMPLETE — TARGETED CI GREEN

## 1. Scope

Completed the v2-only review of:
- evaluator-boundary validation after object construction;
- malformed scalar and nested input types;
- caller-supplied mutable sequence handling;
- global/component aggregate combinations;
- NOT_APPLICABLE treatment and F/U dominance;
- result identity metadata and digest stability.

No v1 source or test files were changed.

## 2. Finding and implementation

Frozen dataclasses do not prevent deliberate post-construction mutation through `object.__setattr__`. The evaluator previously relied on constructor-time validation. The additive v2 source change now re-runs request invariants and recursively revalidates global predicates, components, component predicates, and evidence references before evaluation.

Implementation commit:
- `5067706635ab867a4557447b2be77feb97db93ec`

The source was not changed after that commit in this stage. The tests were expanded and corrected in subsequent commits.

## 3. Tests added and clarified

The v2 test module now includes:
- three post-construction tampering rejection tests (request field, predicate state/evidence binding, nested evidence identifier);
- a 3×3 global/component T/F/U aggregate truth table;
- explicit NOT_APPLICABLE→U and F-dominance coverage;
- result identity metadata and deterministic digest consistency checks;
- malformed constructor tests for bool-as-state, wrong enum casing, scalar string sequences, wrong nested record types, and whitespace-only identifiers;
- mutable input sequence snapshot tests confirming normalization to tuples.

A test-placement defect was caught during execution: the first three misuse tests had initially been placed after the module's `if __name__ == "__main__"` guard, so unittest module discovery did not include them. They were moved into the test class before the guard and subsequently appeared in raw test logs.

An initial aggregate test expectation was also corrected. Under the existing three-valued conjunction, F dominates U. Therefore `trusted_eligibility` is F when content eligibility is F, and U when content eligibility is T or U because all trust gates remain U. The implementation was correct; the first test expectation was not.

## 4. CI evidence

Final targeted workflow:
- Run ID: `49750018979`
- Result: SUCCESS
- Python: 3.12.16
- Combined v1 primitive + v2 contract tests: 49 passed
- v1 and v2 module compilation: PASS
- Raw job log fetched and inspected.

Existing broader eligibility compatibility workflow:
- Run ID: `49750019002`
- Result: SUCCESS
- v1 primitive and typed-envelope compatibility tests: 40 passed
- v2 synthetic contract tests: 37 passed
- v1/v2 sources and test modules compilation: PASS
- Raw job log fetched and inspected.

Earlier failed test runs are retained as audit evidence:
- `49749869493` and `49749869445`: six aggregate assertion failures caused by the incorrect expected trusted state when content was F. Corrected tests pass in the final runs above.
- `49749650323`: an earlier green run did not discover the three misuse tests due their placement below the main guard; it is not used as evidence for those cases.

## 5. Final branch fetchback

Exact fetchback from `community-development`:
- v2 source blob: `3b753461b58d0c23562a89f8cd61d93b7af817d2`
- v2 test blob: `4d11bbacd2b6e996e6fe1209f53310edcfced997`
- targeted workflow blob: `a529cb15395de30b113a168e732bc13569a5e81a`
- v1 primitive source unchanged: `10ec495200a62c0a2fb7357b008810ecfceb5ed3`
- v1 primitive tests unchanged: `bb00d58a22de9966c27b2c98e14bf3401fc25165`

## 6. Conclusions and limitations

Verified in Python 3.12.16:
- tested post-construction malformed object states are rejected at the evaluator boundary;
- tested malformed constructor inputs are rejected;
- caller-owned mutable sequences are snapshotted to tuples;
- F dominates U across tested global/component aggregate combinations;
- NOT_APPLICABLE is mapped to U rather than treated as exculpatory;
- trusted eligibility remains U for content T/U while trust gates remain U, and F when content is F;
- authorization remains NOT_EVALUATED;
- tested result identity fields match request metadata and repeated evaluation produces the same digest.

Not established:
- cross-Python-version or cross-platform digest reproducibility;
- a public/versioned JSON wire serializer or deserializer;
- resistance to every possible malicious Python subclass, metaclass, monkeypatch, or interpreter-level mutation;
- authenticity, completeness, rights, or truth of external evidence;
- any operational or production readiness.

Trust gates remain U. Authorization remains NOT_EVALUATED. F3 remains EXTERNALLY_BLOCKED. No new scientific claim is made. No live game, provider, account, network, bridge, or device runtime work was performed.

## 7. Next stage

Stage 7 should focus on cross-version and cross-process digest reproducibility strategy, plus the boundary between the current test-only JSON reconstruction pattern and any future public wire contract. Do not introduce a public serializer without a separately reviewed versioning and compatibility contract.

```yaml
yaml_persistence_state_footer:
  project: "Lovense Multi-Game Companion"
  repository: "zonedeth5/Lovense-Multi-Game-Companion"
  branch: "community-development"
  run: 4
  global_cycle: 138
  overwatch_module_cycle: 137
  turn: 4
  stage: "6 of 9"
  stage_title: "API misuse resistance, malformed construction, aggregate and digest/result consistency"
  stage_status: "COMPLETE; TARGETED_CI_GREEN; FETCHBACK_VERIFIED"
  task: "TASK-OW2-SRC-005-REMEDIATION-001"
  claim: "NO_NEW_SCIENTIFIC_CLAIM"
  implementation: "V2_ONLY; ADDITIVE"
  v2_tests: 37
  v1_compatibility_tests: 40
  targeted_ci_run: "49750018979"
  broader_compatibility_ci_run: "49750019002"
  ci_python: "3.12.16"
  compile: "PASS"
  v2_source_blob: "3b753461b58d0c23562a89f8cd61d93b7af817d2"
  v2_test_blob: "4d11bbacd2b6e996e6fe1209f53310edcfced997"
  v1_source_and_tests: "UNCHANGED_BY_BLOB_ID"
  cross_version_matrix: "NOT_RUN"
  public_wire_serializer: "NOT_DEFINED; TEST_ONLY_JSON_RECONSTRUCTION"
  trust_gates: "U"
  authorization: "NOT_EVALUATED"
  f3: "EXTERNALLY_BLOCKED"
  next_stage: "7 of 9"
  next_action: "Review cross-version and cross-process digest reproducibility and public wire-contract boundary"
  live_game_or_device_testing: "NOT_AUTHORIZED"
```
