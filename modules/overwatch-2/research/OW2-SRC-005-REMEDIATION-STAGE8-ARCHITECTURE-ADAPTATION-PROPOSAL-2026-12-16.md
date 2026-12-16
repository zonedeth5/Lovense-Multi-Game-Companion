# TASK-OW2-SRC-005-REMEDIATION-001 — Stage 8 Architecture Adaptation Proposal

**Run:** 4  
**Global cycle / module cycle / turn:** 140 / 139 / 1  
**Stage:** 8 of 9 — architecture adaptation  
**Status:** PROPOSAL_RECORDED; USER_DESIGN_APPROVAL_PENDING; NO_SOURCE_OR_TEST_CHANGES; NO_TEST_EXECUTION; ACCEPTANCE_NOT_PASSED

## 1. Decision

Select exactly one smallest additive adaptation for this turn:

**ADAPTATION PROPOSAL — F13 equal-instant evidence-reference regression contract.**

Add a versioned, reviewable test-contract note specifying two complementary regression cases for the current v2 evidence-reference canonicalization behavior. This proposal does not modify the adapter, test suite, CI workflow, public result schema, or v1 files. It does not authorize implementation.

The proposal is deliberately limited to F13 because Stage 7 certified a precise coverage gap and Stage 6 supplied a bounded contract that can be tested without expanding the architecture or introducing a new dependency.

## 2. Evidence basis and exact scope

- Stage 5 review: `36ebf4d2175d7272c7b15309976f6c31e6d22f6b`.
- Stage 6 synthesis: `9e88b756a0b88a0d53b0a8689948e25e97b80fc0`.
- Stage 7 certification addendum: `95373868a5243f732ea9e417718c2fe24790ea68`.
- Current v2 source: `3b753461b58d0c23562a89f8cd61d93b7af817d2`.
- Current v2 tests: `4d11bbacd2b6e996e6fe1209f53310edcfced997`.
- Current v2 workflow: `2bc9c8021dfe16bb5f706dd268625eb926b0de93`.

F13 is a certified repository coverage/semantics finding: UTC-normalized instants participate in sort/digest semantics while returned evidence references preserve raw timestamp spelling. Existing tests cover related properties separately but omit the combined multi-reference, equal-instant, status-distinct, offset-spelling reassignment case.

This is a deterministic serialization/test-contract concern, not a claim about evidence truth, freshness, clock trust, source authority, rights, or authorization.

## 3. Proposed test contract

### Case A — exact reference permutation invariance

Construct one request containing multiple evidence references, including a repeated identical reference so multiplicity is observable. Evaluate the same logical request with the reference sequence permuted.

Required assertions:

1. The complete returned result objects are equal.
2. The canonical digest values are equal.
3. The number of returned references equals the number supplied, including repeated identical references.
4. No reference is silently deduplicated or detached from its atomic predicate association.

This case tests permutation of the same reference objects; raw timestamp strings are unchanged.

### Case B — equivalent-instant spelling reassignment across statuses

Construct two otherwise identity-equal references that share evidence ID, source ID, and source revision; both represent the same instant but use distinct valid offset spellings. Give them different status values. Construct a second request that reassigns the two equivalent timestamp spellings across those status-distinct references.

Required assertions:

1. The canonical semantic projection is equal after converting each timestamp to its UTC instant and sorting by the complete canonical semantic key, including status.
2. The canonical digest values are equal.
3. The returned references preserve the exact raw timestamp strings supplied to each evaluation; normalization is not allowed to overwrite the public raw representation.
4. Status-to-reference association is preserved within each result.
5. Reference multiplicity remains unchanged.

The complete returned objects are **not** required to be equal in Case B because the raw timestamp spelling is intentionally reassigned between status-distinct references. Equality is required only for the normalized semantic projection and digest. This distinction prevents a test from accidentally requiring loss of raw provenance.

## 4. Invariants preserved

- Preserve v1 source and tests byte-for-byte.
- Do not alter the v2 result schema or introduce a public codec.
- Do not clamp, truncate, or silently rewrite timestamp values.
- Keep evidence status descriptive; do not treat caller-supplied status as authenticity or proof of evidence truth.
- Preserve all four trust gates as U where unprovisioned; keep `authorization=NOT_EVALUATED`.
- No rights, policy approval, source-owner authority, inventory completeness, freshness, or live-use permission is inferred.
- No provider, network, game, account, bridge, device, or actuation dependency is introduced.

## 5. Approval and implementation gates

1. User reviews and approves or revises this F13 contract proposal.
2. After approval, create a focused tests-first implementation plan with exact target files and acceptance commands.
3. User approves the plan before source/test edits.
4. Implement tests first; preserve the raw timestamp behavior and duplicate multiplicity.
5. Run targeted tests and compilation on the exact resulting commit; inspect raw output and fetch back exact source/test/workflow blobs.
6. Reconcile any failure before acceptance. Historical Stage 4 CI is not evidence for current blobs.

Until those gates are satisfied, F13 remains NOT_APPROVED_FOR_IMPLEMENTATION, NOT_IMPLEMENTED, NOT_TESTED, and NOT_PROMOTED.

## 6. Deferred findings and alternatives

- **F12:** UTC-boundary overflow policy remains a separate unapproved recommendation. No conversion to stable `ValueError` and no timestamp-range policy change is included in this adaptation.
- **F14:** CPython 3.12 remains the only observed CI baseline; the formal supported-version range remains UNDECLARED pending owner decision.
- **F15:** historical Stage 4 commit/path/blob lineage is reconciled. No further history rewrite is proposed; current-blob CI remains NOT_RUN.
- **F16:** public result codec remains deferred absent a concrete cross-process/file/network consumer requirement.
- No broader adapter rewrite, new time representation, result schema expansion, trust resolver, registry, or service is justified by the current evidence.

## 7. Stage 8 disposition

- **Architecture adaptation:** one additive F13 test-contract proposal recorded; no implementation.
- **Design approval:** PENDING.
- **Plan approval:** NOT_REQUESTED; requires design approval first.
- **Source/test/workflow changes:** NONE.
- **Tests / compile / CI / benchmark:** NOT_RUN this turn.
- **New scientific claim:** NONE.
- **Promotion:** NONE. Existing candidates remain in their separate review queue.
- **Blockers:** no status changed. The dedicated blocker-processing and promotion-candidate-processing turns remain separate Stage 8 work items, to be scheduled independently before Stage 9.
- **Task acceptance:** NOT_PASSED; parent task remains OPEN.
- **Next bounded action:** obtain user review of this F13 test-contract proposal; separately schedule the required blocker-processing and promotion-candidate-processing turns without combining them.
