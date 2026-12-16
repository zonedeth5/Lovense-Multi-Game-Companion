# OW2-SRC-005 v2 — Stage 6 Serialization and Reproducibility Dialectic Synthesis

**Date:** 2026-12-16  
**Run:** 4  
**Global cycle:** 138  
**Overwatch module cycle:** 137  
**Turn:** 1  
**Stage:** 6 of 9 — dialectic synthesis  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001  
**Branch:** `community-development`  
**Status:** SYNTHESIS_COMPLETE; RECOMMENDATIONS_RECORDED; USER_DECISIONS_NOT_INFERRED; NO_SOURCE_OR_TEST_CHANGES

## 1. Scope and evidence reviewed

This turn compared competing resolutions for F12 (UTC boundary behavior), F13 (equivalent-instant evidence ordering regression), F14 (Python support policy), F15 (Stage 4 artifact lineage), and F16 (public serialization scope). It also rechecked the exact Stage 4 Actions run and the Stage 4 source/test blobs at the workflow's actual checkout commit.

Relevant current artifacts:
- Stage 5 review: `OW2-SRC-005-REMEDIATION-STAGE5-SERIALIZATION-REPRODUCIBILITY-REVIEW-2026-12-16.md`, blob `36ebf4d2175d7272c7b15309976f6c31e6d22f6b`.
- Current branch v2 source: `eligibility_envelope_v2.py`, blob `3b753461b58d0c23562a89f8cd61d93b7af817d2`.
- Current branch v2 tests: `test_eligibility_envelope_v2.py`, blob `4d11bbacd2b6e996e6fe1209f53310edcfced997`.
- Current workflow: `.github/workflows/ow2-eligibility-envelope-v2.yml`, blob `2bc9c8021dfe16bb5f706dd268625eb926b0de93`.
- Stage 4 report: `OW2-SRC-005-REMEDIATION-STAGE4-TIMESTAMP-EVIDENCE-CLOSURE-2026-12-16.md`, blob `6529f356d7009e8cba52ba531106352eb3150e8a`.

## 2. F12 — UTC-normalizable timestamp boundary

### Competing approaches

**A. Narrowly translate normalization overflow into stable validation failure.** Define the supported normalized instant range as Python's UTC datetime range, inclusive: `0001-01-01T00:00:00.000000Z` through `9999-12-31T23:59:59.999999Z`. Reject syntactically valid local-offset timestamps whose UTC instant falls outside that range. Convert the specific `OverflowError` into a field-specific `ValueError`; do not clamp, wrap, truncate, or silently reinterpret.

**B. Extend the internal time representation beyond Python datetime's UTC range.** This could preserve a wider theoretical range, but requires a separate arithmetic representation and carefully specified comparison, ordering, and serialization semantics. It is disproportionate to the current four-digit-year input profile.

**C. Accept platform/runtime-specific OverflowError.** Rejected: it leaks an implementation exception through the adapter's validation boundary and makes error behavior less stable.

### Synthesis / recommendation

Prefer **A**. It is the smallest defensible contract aligned with the existing four-digit-year parser and current Python datetime representation. Validate UTC-normalizability at the timestamp-validation boundary so evaluation-time comparison, canonical sorting, and digest construction cannot disagree about whether a timestamp is supported.

Required regression cases:
1. exact lower UTC boundary accepted;
2. exact upper UTC boundary accepted;
3. lower boundary with a positive offset that normalizes before year 1 rejected as `ValueError`;
4. upper boundary with a negative offset that normalizes after year 9999 rejected as `ValueError`;
5. ordinary equivalent-offset timestamps retain equal canonical digests.

No source change is authorized by this synthesis.

## 3. F13 — multi-reference equal-instant ordering and permutation

### Important semantic distinction

The current implementation canonicalizes the sort key and digest timestamp to UTC, but returned `EvidenceReference` objects retain their original `observed_at` spelling. Therefore two inputs that merely reorder the same reference objects should produce equal complete result objects and equal digests. However, two inputs that reassign different equivalent-offset spellings between status-distinct references contain different raw timestamp strings; the returned result objects are not necessarily value-equal even though their canonical semantic digest should be equal.

### Competing test contracts

**A. Preserve raw timestamp spelling in returned references.** Test same-object input-order permutations with full result equality and digest equality. For equivalent-offset reassignment across status-distinct references, compare canonical semantic projections and assert digest equality, while separately asserting that raw timestamp spelling remains attached to its original input reference.

**B. Canonicalize timestamps in returned references.** This could make full result equality hold across equivalent-offset spellings, but it changes the result's provenance/display semantics by replacing the caller's original spelling. If both raw and normalized forms are needed, the schema should expose both explicitly rather than silently discarding the raw form.

### Synthesis / recommendation

Prefer **A** unless the user explicitly wants canonical UTC strings in the public result. Keep provenance-preserving raw input values in returned reference objects; canonicalize only comparison/sort/digest semantics. Add two separate regression tests:
- exact permutation of the same references: complete result equality + digest equality;
- equivalent-instant spelling reassignment across references with identical evidence/source/revision identities but differing statuses: canonical semantic projection equality + digest equality, with raw spelling preservation asserted.

Preserve duplicate multiplicity. The test must prove that status remains a deterministic tie-breaker after canonical UTC instant and identity fields. Do not assert full dataclass equality for inputs that intentionally differ in preserved raw timestamp strings.

## 4. F14 — Python support policy

### Competing approaches

**A. Declare Python 3.12 as the only supported runtime for this adapter.** This matches the currently observed CI target and avoids an untested compatibility promise.

**B. Declare a multi-version support range and add a CI matrix.** This is appropriate only if the project intends to support those versions and can maintain the matrix. Candidate versions must be selected deliberately; no current evidence establishes compatibility outside 3.12.

**C. Infer the support range from the CI configuration alone.** Rejected: one configured CI version proves only that version was exercised by that workflow, not the full package support policy.

### Synthesis / recommendation

Use **3.12 as the sole verified baseline for now**, but record the formal support policy as **UNDECLARED** until the project owner approves it. Do not claim cross-version reproducibility. If the owner selects a multi-version range, add the same fixed canonical digest vector, request reconstruction, boundary cases, and F13 regressions to every supported interpreter in CI. The Stage 4 run used CPython 3.12.16.

## 5. F15 — Stage 4 artifact lineage correction

The Stage 5 report's assertion that the Stage 4 v2 test blob `961566e372d007b77b8ffc5ec7dc0366cb52db8f` was the current v1 typed-test file was incorrect. The Stage 4 Actions log establishes the exact checkout commit as:

- **Stage 4 workflow run:** `49746523657`
- **Job:** `153247386160`, `synthetic-eligibility-compatibility`
- **Checkout commit:** `fc5ff52a706305846ca59a60bae8c71971c3d64b`
- **CPython:** `3.12.16`
- **v1/primitive and typed-envelope tests:** 40 passed
- **v2 contract tests:** 26 passed
- **v1/v2 compile step:** completed successfully
- **Job conclusion:** SUCCESS

Fetching files at that exact checkout commit resolves the lineage:
- v2 source blob: `046a706912767f5bad628d751d6f1f08fc87404f` — matches the Stage 4 report.
- v2 test blob: `961566e372d007b77b8ffc5ec7dc0366cb52db8f` — matches the Stage 4 report and resolves to the v2 test path at that commit.
- v1 typed-envelope test blob at that commit: `9615c34e30a5384f88ad08e41ac8657f1c302e61`.

The current branch later contains different v2 blobs (`3b753461b58d0c23562a89f8cd61d93b7af817d2` and `4d11bbacd2b6e996e6fe1209f53310edcfced997`). Thus the Stage 4 report's original hashes are valid for its tested commit; the later current-branch hashes are a distinct revision. Stage 4 green CI is valid evidence for the Stage 4 commit only, not for the current blobs.

**Correction:** F15's claimed v2-test-path misidentification is withdrawn as a Stage 5 review error. The unresolved work is narrower: identify and review the intervening commits/diff if needed, then run targeted CI against the exact current source/test blobs. The exact current-blob CI gate remains OPEN.

## 6. F16 — result serialization scope

The inspected implementation has an internal canonical JSON digest payload and a test that manually reconstructs an `EnvelopeRequest` after a JSON round-trip. It does not declare a public request/result wire codec. No inspected requirement establishes that the result crosses a process, file, or network boundary.

**Recommendation:** Treat F16 as a scope clarification, not a current defect. Do not add public `to_dict/from_dict`, `to_json/from_json`, or result serialization in this remediation without a separately approved wire-contract requirement. If such a boundary is later required, version the wire schema, define unknown-field and compatibility behavior, and test both request and result round-trips independently.

## 7. Consolidated recommendation and decision state

| Finding | Recommended disposition | Evidence state | Approval needed before implementation? |
|---|---|---|---|
| F12 | Reject UTC-out-of-range instants with stable field-specific `ValueError`; no clamping | DERIVATION + local stdlib OBSERVATION | Yes, as part of design/plan approval |
| F13 | Separate raw-reference permutation invariance from equivalent-offset semantic digest invariance; preserve duplicates | DERIVATION from inspected source semantics | Yes, as part of design/plan approval |
| F14 | Treat Python 3.12 as sole verified baseline; formal support policy remains undeclared | OBSERVATION of workflow/logs | Owner decision required to declare package support |
| F15 | Correct Stage 5's false path-mismatch assertion; Stage 4 lineage is resolved to commit `fc5ff52...`; current-blob CI remains open | OBSERVATION from Actions logs and exact commit fetchback | No code approval for the correction record; current-blob CI must be authorized/run under existing test gate |
| F16 | Defer public result codec unless a cross-boundary requirement is established | STATIC_REVIEW + scope analysis | Separate approval only if wire API is requested |

**Recommended implementation sequence after approval:**
1. Correct the Stage 5 F15 record with an append-only correction (this Stage 6 report is the correction record).
2. Approve the narrow F12/F13 design and explicit F14 support policy.
3. Write an implementation plan with exact files, tests-first order, and acceptance criteria.
4. Only after approval, implement F12/F13 and run the targeted workflow on the exact current blobs.
5. Keep F16 deferred unless a real boundary requirement is supplied.

**No source/test edits were made in this turn.** No repository tests, compilation, new CI run, benchmark, or runtime integration were performed. The Stage 4 Actions run was independently inspected this turn; it is inherited evidence for its exact historical commit, not a new test execution.

## 8. Evidence boundaries and unresolved items

- Stage 4's exact green run is verified at commit `fc5ff52a706305846ca59a60bae8c71971c3d64b`; current v2 source/test CI remains NOT_RUN.
- F12 boundary behavior and F13 adversarial regressions remain unimplemented/unverified.
- Python support range remains formally UNDECLARED; 3.12 is the only observed CI target.
- F16 remains deferred absent a declared cross-boundary serialization requirement.
- Four trust gates remain U; authorization remains NOT_EVALUATED.
- F3 remains EXTERNALLY_BLOCKED for real/private assets, rights, annotation truth, empirical transfer, production, and live-use claims.
- No live game, provider, account, network, bridge, device, actuation, real/private assets, or production operation was used.

## 9. Stage disposition

**Stage 6:** COMPLETE — competing approaches compared; recommendations and unresolved decisions recorded.  
**Task acceptance:** NOT_PASSED.  
**Ready to implement:** NO — explicit F12/F13 design approval and Python support-policy decision remain required.  
**Next:** Stage 7 claim certification, limited to evidence/provenance/status classification of the Stage 6 recommendations; no implementation or promotion.
