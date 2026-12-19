# OW2-SRC-005 v2 — Stage 5 Serialization, Reproducibility, and Schema Review

**Date:** 2026-12-16  
**Run:** 4  
**Global cycle:** 137  
**Overwatch module cycle:** 136  
**Turn:** 1  
**Stage:** 5 of 9 — adversarial review  
**Task:** TASK-OW2-SRC-005-REMEDIATION-001  
**Branch:** `community-development`  
**Status:** REVIEW_COMPLETE; ACCEPTANCE_NOT_PASSED; FOLLOW-UP_FINDINGS_OPEN  
**Review mode:** Read-only static inspection plus one Python standard-library boundary probe

## 1. Scope and exact revisions inspected

- v2 implementation: `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope_v2.py`, blob `3b753461b58d0c23562a89f8cd61d93b7af817d2`.
- v2 contract tests: `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope_v2.py`, blob `4d11bbacd2b6e996e6fe1209f53310edcfced997`.
- v1 typed-envelope tests: `test_eligibility_envelope.py`, blob `9615c34e30a5384f88ad08e41ac8657f1c302e61`.
- Targeted workflow: `.github/workflows/ow2-eligibility-envelope-v2.yml`, blob `2bc9c8021dfe16bb5f706dd268625eb926b0de93`.
- Stage 4 closure report: `OW2-SRC-005-REMEDIATION-STAGE4-TIMESTAMP-EVIDENCE-CLOSURE-2026-12-16.md`, blob `6529f356d7009e8cba52ba531106352eb3150e8a`.
- Design record: `docs/superpowers/specs/2026-12-16-ow2-eligibility-envelope-v2-canonicalization-design.md`, blob `50b0ee7ba2ce1120231c250b1564316986b600e6`.

This was a read-only review. No repository tests, compilation, CI, benchmark, or runtime integration were run in this turn.

## 2. Strengths and controls observed

1. Input records use frozen dataclasses and snapshot caller-provided sequences into tuples. Evaluator-boundary revalidation checks nested records again, including cases where ordinary frozen-dataclass protections were bypassed with `object.__setattr__`.
2. Canonical evidence ordering uses normalized UTC timestamp values and all evidence identity/status fields. Returned nested evidence-reference tuples are also canonicalized. The inspected source therefore appears to address the earlier F10/F11 implementation defects.
3. The digest payload binds package-owned schema and predicate-baseline identifiers, asset/revision/purpose, evaluation time, input predicates, effective atomic evaluations, trust-gate states, and the non-authorizing status.
4. JSON digest encoding fixes key ordering, separators, ASCII escaping, UTF-8 encoding, and SHA-256. The payload is composed of validated strings, lists, and dictionaries rather than floating-point values.
5. The v2 tests include a request JSON round-trip reconstruction check, a fixed canonical digest vector, canonical nested-result ordering, and constructor/mutable-sequence validation.
6. Four trust gates remain U and authorization remains NOT_EVALUATED. The adapter does not claim to authenticate evidence, establish rights, or authorize an operation.

## 3. Findings

### F12 — UTC normalization can raise OverflowError for otherwise accepted boundary timestamps (IMPORTANT)

**File:** `eligibility_envelope_v2.py:200–203` (canonical timestamp normalization); `41–60` (timestamp parsing).

The timestamp grammar accepts four-digit years and valid numeric offsets. Python can parse boundary timestamps whose UTC-equivalent instant falls outside the representable year range. `astimezone(timezone.utc)` then raises `OverflowError`, rather than the adapter's documented validation-style `ValueError`.

A separate Python standard-library probe reproduced both directions:
- `0001-01-01T00:00:00+01:00` → `OverflowError: date value out of range`.
- `9999-12-31T23:59:59-01:00` → `OverflowError: date value out of range`.

**Impact:** A structurally accepted timestamp can escape the adapter's expected validation error contract during digest construction or timestamp ordering.

**Required follow-up:** Decide and document the supported UTC-normalizable date range. Reject out-of-range normalized instants with a stable `ValueError` (or define another explicit representation), and add lower/upper boundary tests. Do not silently clamp or truncate.

**Evidence:** DERIVATION + local standard-library OBSERVATION; not a repository test run.

### F13 — F11's exact multi-reference tie/permutation case is not directly covered (IMPORTANT)

**File:** `test_eligibility_envelope_v2.py` around `test_digest_is_invariant_to_evidence_reference_order`, `test_equivalent_timestamp_offsets_have_equal_digests`, and `test_mixed_status_unknown_predicate_remains_unknown_and_preserves_refs`.

The implementation now sorts by canonical UTC timestamp before status, which is the correct structural direction. Existing tests separately cover reference-order invariance with distinct evidence IDs, a single-reference equivalent-offset case, and mixed statuses. They do not combine the F11 counterexample: two U-state references sharing evidence ID, source ID, and source revision; equal instants represented with different offsets; differing statuses; then reassignment/permutation of the offset spellings across those statuses.

**Impact:** The earlier F11 ordering defect appears corrected in source, but the exact adversarial regression that exposed it is not locked into the suite.

**Required follow-up:** Add the multi-reference equal-instant/different-status permutation test and assert both complete returned result equality and digest equality. Preserve duplicate-reference multiplicity.

### F14 — Cross-version digest reproducibility is not established (IMPORTANT)

**File:** `.github/workflows/ow2-eligibility-envelope-v2.yml:20–23`.

The workflow tests Python 3.12 only. No Python support range or multi-version CI matrix was identified in the inspected module contract/workflow. The fixed digest vector establishes a useful same-runtime regression anchor, but does not establish reproducibility across other Python versions.

**Required follow-up:** Declare the supported Python version range first. If support is intentionally Python 3.12 only, record that boundary and do not claim cross-version coverage. If multiple versions are supported, run the same canonical vector and request/reconstruction tests on each supported version.

### F15 — Stage 4 v2 test-blob reference is misidentified; current source lineage needs reconciliation (IMPORTANT)

**Files:** Stage 4 closure report §6; current v1/v2 test paths.

The Stage 4 report labels blob `961566e372d007b77b8ffc5ec7dc0366cb52db8f` as the v2 test file. Fetching the current repository paths shows that the corresponding v1 typed-envelope test file has blob `9615c34e30a5384f88ad08e41ac8657f1c302e61`, while the current v2 test file is blob `4d11bbacd2b6e996e6fe1209f53310edcfced997`. The Stage 4 report's recorded v2 source blob `046a706912767f5bad628d751d6f1f08fc87404f` also differs from the current v2 source blob `3b753461b58d0c23562a89f8cd61d93b7af817d2`.

The test-blob path mismatch is directly established. The source-blob difference establishes that the current branch file is not byte-identical to the Stage 4 recorded source; the intervening change lineage was not resolved in this bounded review.

**Impact:** The Stage 4 green CI result must not be attributed to the current v2 source/test blobs until the exact workflow head and artifact identities are reconciled.

**Required follow-up:** Inspect the workflow run's triggering commit and changed-file history; correct the Stage 4 test-path/blob reference through an append-only correction record; identify the commit that produced the current source/test blobs; rerun targeted CI on the exact current revision.

### F16 — Request round-trip is tested; result serialization is not a defined public contract (MINOR / SCOPE CLARIFICATION)

**File:** `test_eligibility_envelope_v2.py:501–536`; implementation module.

The round-trip test converts `EnvelopeRequest` with `dataclasses.asdict`, JSON encodes/decodes it, manually reconstructs typed request records, and compares evaluation digests. The implementation exposes no public `to_dict`/`from_dict`, `to_json`/`from_json`, or result codec. The test does not serialize/reconstruct `EligibilityEnvelopeV2Result`.

**Disposition:** This is not a defect if the v2 adapter is intentionally an in-process evaluator whose only serialization is its internal canonical digest payload. It becomes a required contract if requests/results will cross a process, file, or network boundary. Do not introduce a wire API as part of this review without a separately approved scope.

## 4. F10/F11 status

- **F10:** The current source canonicalizes nested returned evidence-reference tuples; a focused test compares complete returned evaluation tuples after reversing references. Structural implementation candidate present; current-blob CI evidence NOT_RUN.
- **F11:** The current source sorts using normalized UTC timestamps before later tie fields. Structural implementation candidate present; exact multi-reference tie/permutation regression remains missing (F13).
- Neither finding is promoted to accepted until the current exact blobs pass targeted CI and the acceptance report is reconciled.

## 5. Verification and evidence limits

- Repository tests: NOT_RUN this turn.
- Compilation: NOT_RUN this turn.
- GitHub Actions for the current exact blobs: NOT_VERIFIED this turn.
- Cross-version matrix: NOT_RUN; workflow presently specifies Python 3.12 only.
- Local probe: Python standard-library datetime boundary conversion only; no repository source/test execution.
- No full-repository CI, benchmark, game/provider/account/network/bridge/device access, actuation, real/private asset use, rights determination, or production validation.
- v1 source/test blobs were inspected as references; no v1 files were changed.

## 6. Declined to judge

- Result-object wire compatibility as a public API: no such API is declared in the inspected requirements; recorded as F16 scope clarification rather than assumed behavior.
- Python versions other than 3.12 as supported targets: support policy is not declared, so cross-version support is UNKNOWN rather than presumed.
- Trusted clock, evidence truth, authenticity, freshness, rights, source-owner authority, and authorization: outside this synthetic adapter's authority and remain U / NOT_EVALUATED.

## 7. Assessment

**Stage 5 review:** COMPLETE.  
**Task acceptance:** NOT_PASSED.  
**Ready to merge:** NO — current-blob CI/lineage reconciliation and F12/F13 follow-up remain open.  
**Source/test changes this turn:** NONE.

**Next:** Stage 6 dialectic synthesis — resolve the narrow alternatives for UTC boundary handling, F11 regression shape, Python support policy, and Stage 4 artifact lineage. Do not modify v1 or claim cross-version/production readiness.
