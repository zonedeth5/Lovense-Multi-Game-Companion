# OW2-SRC-005 — Stage 7: Primitive hardening and synthetic API boundary

**Run:** 2  
**Global cycle:** 113  
**Overwatch module cycle:** 112  
**Turn:** 1  
**Stage:** 7 of 9  
**Status:** COMPLETE for primitive hardening and its local regression suite; typed envelope remains Stage 8  
**Evidence:** DERIVATION + SYNTHETIC  
**Branch:** community-development

## Scope

Implement the first remediation slice selected in Stage 6: harden the pure T/F/U primitive against scalar input ambiguity and remove result language that could be mistaken for authorization. No typed envelope was added in this stage.

## Test-first record

New regression tests were written and run against the prior implementation before changing production code.

- RED command: `python -m unittest -v test_eligibility_oracle`
- RED result: exit 1; 2 failures and 1 error across 5 new tests.
- Expected failures: scalar string was accepted as an iterable; non-iterable `None` raised raw TypeError instead of the documented ValueError; result exposed misleading `permitted` field.
- GREEN command: `python -m unittest -v`
- GREEN result: exit 0; 12 tests passed, including all 2,187 seven-predicate combinations and five hardening regressions.
- Environment: isolated temporary Python workspace; Python runtime used by the execution environment. The Python startup emitted a spreadsheet-runtime warmup diagnostic, but the unittest process itself exited 0 and reported 12/12 passing. This is recorded rather than suppressed.
- `py_compile`: not run in this stage.
- Full repository suite / CI: NOT_RUN.

## Implementation

Updated `research/eligibility-oracle/eligibility_oracle.py`:

1. Reject scalar `str` and `bytes` inputs rather than iterating their characters/bytes.
2. Convert non-iterable input TypeError into a clear ValueError.
3. Preserve one-time materialization and generator support.
4. Preserve exact T/F/U strong-Kleene conjunction.
5. Replace `permitted` with `all_supplied_predicates_true`.
6. Add `authorization: NOT_EVALUATED` and clarify that the result summarizes supplied synthetic evidence only.

Updated `test_eligibility_oracle.py` with the five regression cases while retaining the prior seven tests, including exhaustive 3^7 verification.

## Boundaries and limitations

- This primitive still does not bind asset revision, component inventory, purpose, evidence references, policy version, or NOT_APPLICABLE rationale. Stage 8 owns the typed envelope.
- A true result means only that all supplied state values were T; it does not establish completeness of the supplied predicate set or truth of the evidence.
- No licensing conclusion, real-asset eligibility, acquisition, training, redistribution, or authorization is inferred.
- No game, provider, account, bridge, device, or live network activity occurred.

## Next

Stage 8 of 9 — implement the separate typed synthetic envelope and tests-first binding/applicability validation, without expanding the primitive into an authorization engine.
