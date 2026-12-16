# OW2-SRC-005 — Stage 5: Adversarial review of the synthetic eligibility oracle

**Run:** 2  
**Global cycle:** 110  
**Overwatch module cycle:** 109  
**Stage:** 5 of 9 — Adversarial review  
**Status:** COMPLETE for static review; remediation remains open  
**Evidence class:** OBSERVATION (repository code inspection) + DERIVATION  
**Execution:** Static inspection only. No tests, CI, benchmark, data access, or runtime execution.

## Scope

Reviewed the committed pure synthetic oracle and its seven focused tests:

- `research/eligibility-oracle/eligibility_oracle.py` (blob `84bf6e653fcae975dad551071f0eb2bb72537962`)
- `research/eligibility-oracle/test_eligibility_oracle.py` (blob `ea8a7a9b7a0c9ea907e366f258b5e8d6661f495d`)
- Stage 3 decomposition (blob `010715b92aa4bfb5dc3dee1e0d73295b717988b5`)

No production integration or authorization is implied.

## Findings

### F1 — Purpose and component scope are not represented in the oracle input (MATERIAL)

The design requires a decision scoped to an exact asset revision, component set, and intended purpose. The current API accepts only a mapping of caller-named predicates to T/F/U. It does not require asset identity, revision, purpose, component identity, or evidence references, and cannot detect predicates copied from a different purpose/component.

**Counterexample:** a caller supplies seven T values gathered for annotation reuse, then reuses the same mapping for model training. The function returns T even though the training-purpose predicates were never evaluated.

**Disposition:** The oracle is a truth-table primitive only. Its `permitted` result must not be treated as an authorization or reusable purpose decision. A later adapter must bind the evaluation to immutable asset revision + component + purpose + evidence set and recompute on any change.

### F2 — The output field `permitted` is semantically over-broad (MATERIAL)

The implementation returns `permitted: true` when all supplied values are T. Because the input is caller-defined and unbound to a purpose/component, this can be mistaken for permission to acquire, process, train, redistribute, or deploy.

**Disposition:** For current synthetic-only use, interpret this field strictly as “all supplied synthetic predicates evaluated T”; it is not a rights or policy authorization. Before any product use, replace or wrap it with a purpose-bound decision type and a separate authorization boundary. Keep external evidence gates independent.

### F3 — NOT_APPLICABLE is not modeled as a first-class input (LIMITED GAP)

The Stage 3 design says an inapplicable component can map to T only after explicit applicability evidence and reason are recorded. The oracle rejects values outside T/F/U, so it cannot itself validate the required NOT_APPLICABLE justification.

**Disposition:** Do not coerce NOT_APPLICABLE to T at this layer. A future typed applicability resolver must require a reason and evidence reference before producing T for the scoped predicate. Until implemented, callers must not silently omit an applicable component or use a free-form N/A value.

### F4 — Iterable and string edge behavior (LOW RISK / TEST GAP)

`conjunction("T")` treats the string as a one-element iterable and returns T. The public mapping API normally passes mapping values, but the lower-level function's contract says predicates plural and does not explicitly reject a scalar string. This is surprising input acceptance rather than a truth-table error.

**Disposition:** Add a regression test and reject scalar strings/bytes as the predicate collection. Also test generators and non-iterables to make the accepted input contract explicit.

### F5 — Core strong-Kleene truth table is consistent by inspection (PASS, STATIC ONLY)

The implementation returns F if any input is F, T only if every input is T, and U otherwise. The committed exhaustive test enumerates 3^7 = 2,187 combinations. This review did not rerun that test; prior Stage 4 handoff reports its execution as passing.

## Adversarial cases not covered by current tests

1. Same all-T predicate mapping reused across two distinct purposes.
2. Same all-T mapping reused across two distinct components or asset revisions.
3. A missing component silently omitted by the caller.
4. NOT_APPLICABLE without reason/evidence.
5. Scalar string passed to `conjunction`.
6. Bytes, non-iterable, generator, and custom mapping inputs.
7. Stale or revoked evidence remaining represented as T.
8. `permitted=true` misread as legal or product authorization.

## Stage decision

- Static review: COMPLETE.
- Core Kleene logic: no defect found by inspection; prior Stage 4 test evidence is reported but not rerun here.
- API scope safety: NOT READY for production or rights authorization due to F1/F2.
- NOT_APPLICABLE evidence handling: NOT IMPLEMENTED at this layer.
- Remediation: required before the oracle can be used as a purpose-bound decision API.
- Real/private assets, annotation truth, training, redistribution, empirical transfer, production, live game/provider/account/network, bridge, device, and actuation remain outside scope and blocked by existing gates.

## Next bounded action

Stage 6 — dialectic synthesis and minimal remediation plan. Compare (A) keeping this module as a deliberately narrow three-valued primitive with a separate typed purpose-bound adapter, against (B) expanding the oracle API itself. Preserve the simpler boundary unless tests show the wrapper cannot enforce the required invariants. No real asset access or authorization.
