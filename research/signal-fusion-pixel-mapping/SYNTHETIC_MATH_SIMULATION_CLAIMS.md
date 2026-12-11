# Synthetic, Mathematical, and Simulation Claims Ledger

Owner: Governance Queue Steward
Branch: research/signal-fusion-pixel-mapping
Status: initialized 2026-12-11; research-only; no production promotion implied.

## Scope

Authoritative intake for synthetic, mathematical, formal/derivational, unit-verification, and simulated claims developed on this research branch. Separate from external paper/source claims and empirical Overwatch 2 or Fortnite Zero Build observations.

## Required record fields

- Stable claim ID; date; task/run/cycle; related claim IDs.
- Bounded claim statement and scope.
- Definitions, assumptions, axioms, domain, units, and boundary conditions.
- Full derivation/proof or reproducible computational procedure.
- Counterexamples, edge cases, alternatives, and falsifiers.
- Exact repository commit and file/blob identities.
- For simulations: model equations, generator, parameters, seed derivation, seeds, scenario IDs, raw per-case outputs, exclusions, and execution environment.
- Uncertainty/sensitivity analysis, limitations, and model-misspecification risks.
- Evidence class: DEFINITION, DERIVATION, UNIT_VERIFICATION, or SIMULATION.
- Verification status: VERIFIED, INFERRED, NOT_RUN, or BLOCKED.
- Explicit statement of what the claim does not establish.
- Adaptation links and next bounded verification step.

## Rules

1. Preserve prior claims and raw outputs; append corrections rather than rewriting history.
2. A derivation is only as sound as its assumptions and proof steps.
3. Unit tests establish only the properties they exercise.
4. Simulation establishes behavior of the implemented model under generated cases, not actual game/device behavior.
5. Never relabel these records as external literature claims, empirical game observations, or replications.
6. Keep Overwatch 2 and Fortnite Zero Build synthetic scenarios separately tagged; pooled summaries are supplemental.
7. Retain failed, adverse, null, and rejected outcomes.
8. Research branch work remains isolated from production.

## Initial cross-references

- `CLAIM_INTAKE_LEDGER_CYCLE55.md` — external literature/source claims; retain EXTERNAL classification.
- `mask_conditional_conformal.py` and tests — mask-conditional conformal prediction prototype.
- `timestamp_alignment.py` and tests — timestamp freshness/alignment prototype.
- `five_method_tensor_benchmark.py` — synthetic structural comparison harness; not a trained multimodal system.
- `STATE.yaml` — research-branch persistence state.

No historical claim is retroactively imported or promoted by initialization. Existing source records remain unchanged.



## SYN-C56-001 — Cartesian benchmark cardinality invariant

- **Run / cycle / turn:** Run 1 / Research Cycle 55 / Turn 3; global cycle 56.
- **Related claims:** CLM-C55-003 through CLM-C55-005 (method harness and timestamp-aware evidence eligibility); no external claim is being promoted by this record.
- **Bounded claim:** For the benchmark implementation at commit `d5c7b1c5361e582b27e41d7e2ee1ffa3aba0761c`, with game set \(G\), scenario set \(S\), cases per game/scenario \(n\), and method set \(M\), the number of raw method-case rows is \(|G||S|n|M|\), and the per-method case count is \(|G||S|n\), provided each generated case is scored exactly once by every method.
- **Derivation:** The loops enumerate each tuple \((g,s,i)\in G\times S\times\{1,\ldots,n\}\). For each tuple, the inner method loop emits one raw record and increments one case counter per \(m\in M\). Therefore there are \(|G||S|n\) generated cases and \(|G||S|n|M|\) raw method-case records. For the current constants, \(|G|=2\), \(|S|=7\), and \(|M|=5\); at \(n=1\), each method has 14 cases and the raw-record total is 70; at \(n=2\), the raw-record total is 140.
- **Assumptions / boundaries:** The game, scenario, and method collections are finite and stable during one evaluation; no case is silently skipped or duplicated; every method receives the same generated case; counters are incremented once per case-method pair. This is a cardinality invariant, not a claim about classifier quality or statistical power.
- **Implementation:** `five_method_tensor_benchmark.py` now defines a single `SCENARIOS` constant used by the evaluator; `test_five_method_tensor_benchmark.py` derives expected cardinalities from `GAMES`, `SCENARIOS`, and `METHODS` rather than a duplicated literal.
- **Exact artifacts:** code blob `9d8eaf92c6809a2672f7b7f9efd5db9bb580deb0`; test blob `bc0a5fb3e90e0af9fa7bdb31ea97e9ef3dc97730`; commit `d5c7b1c5361e582b27e41d7e2ee1ffa3aba0761c`.
- **Verification:** GitHub Actions run `48709008179` completed SUCCESS on the exact commit. Python 3.12 executed 28 unit tests successfully, including the cardinality and per-game/scenario stratum checks. The workflow's separate `simulator.py` run processed six illustrative synthetic fixtures: five accepted, one abstained, zero wrong accepted. This fixture result is SIMULATION only.
- **Falsifiers:** Any evaluation result where per-method cases differ from \(|G||S|n\), raw rows differ from \(|G||S|n|M|\), or a game/scenario stratum count differs from \(n\) falsifies the implementation invariant. Mutation tests that skip/duplicate a loop iteration should cause the assertions to fail.
- **Limitations:** CI success verifies the committed test and simulator commands, not real game signals, empirical accuracy, calibration, clock synchronization, independent modalities, or hardware performance. The six illustrative simulator cases are not representative gameplay data. No full salted multi-batch five-method benchmark, independent holdout, sample-size power calculation, or adverse-tail study was run.
- **Evidence class / status:** DERIVATION + UNIT_VERIFICATION; VERIFIED for the tested code revision and exercised cardinality cases; broader model validity NOT_ESTABLISHED.
- **Next bounded step:** Compare naive arrival-time, fixed-offset, and bounded-window alignment using paired salted asynchronous-stream fixtures; preserve raw per-case results and adverse tails, and do not claim real clock accuracy without measured calibration.
