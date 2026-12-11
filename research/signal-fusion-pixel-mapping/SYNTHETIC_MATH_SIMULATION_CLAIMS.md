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


## SYN-C57-001 — Bounded-window timestamp alignment tradeoff on paired asynchronous fixtures

- **Run / global cycle / research cycle / turn:** Run 1 / Global Cycle 57 / Research Cycle 55 / Turn 4.
- **Related records:** SYN-C56-001 (benchmark cardinality invariant); timestamp freshness/offset-bounded alignment prototype; predeclared protocol `TIMESTAMP_ALIGNMENT_BENCHMARK_PROTOCOL_CYCLE56.md`.
- **Bounded claim:** Under the exact synthetic generator and frozen parameters in `timestamp_alignment_benchmark.py`, the bounded-uncertainty-window strategy attained higher aggregate pair recall than the fixed-offset strategy in both separately evaluated game strata, while its false-pair tradeoff differed by stratum. Overwatch 2: bounded recall 0.9824 vs fixed-offset 0.9306, precision 0.9814 vs 0.9912, false pairs 18 vs 8. Fortnite Zero Build: bounded recall 0.9759 vs 0.9204, precision 0.9811 vs 0.9767, false pairs 18 vs 21.
- **Method definitions:** Arrival-time-only compares absolute arrival-time differences; fixed-offset compares point-corrected event timestamps; bounded-window compares intervals centered on point-corrected timestamps with declared uncertainty radii, rejecting radii above 0.35 seconds. All use a 0.20-second tolerance and deterministic greedy one-to-one matching.
- **Predeclared design:** 2 separate game strata × 7 scenario families × 20 cases = 280 paired fixtures; each fixture scored by all 3 methods (840 method-case evaluations). Protocol and SHA-256 salt commitment were committed before execution. Commitment: `794ca88ff7f5a6560f84bb93383e7e4e0384f75679dbda641b72875527456400`.
- **Full stratum results:**  
  - Overwatch 2: arrival-only 426 true / 31 false / 965 eligible (precision 0.9322, recall 0.4415); fixed-offset 898 / 8 / 965 (0.9912, 0.9306); bounded-window 948 / 18 / 965 (0.9814, 0.9824). Minimum per-case recall: 0.000, 0.500, 0.750 respectively.  
  - Fortnite Zero Build: arrival-only 393 / 26 / 955 (0.9379, 0.4115); fixed-offset 879 / 21 / 955 (0.9767, 0.9204); bounded-window 932 / 18 / 955 (0.9811, 0.9759). Minimum per-case recall: 0.000, 0.250, 0.625 respectively.
- **Adverse observations:** In Overwatch 2 mixed-stress cases, bounded-window produced 108 true and 13 false pairs versus fixed-offset 88 true and 4 false. In Fortnite Zero Build mixed-stress cases, bounded-window produced 92 true and 13 false versus fixed-offset 67 true and 18 false. Distractor-only cases also produced false-pair increases for bounded-window in both strata. These outcomes are retained, not averaged away.
- **Implementation:** `timestamp_alignment_benchmark.py`; invariant tests in `test_timestamp_alignment_benchmark.py`; report `TIMESTAMP_ALIGNMENT_COMPARISON_CYCLE56.md`; predeclared protocol `TIMESTAMP_ALIGNMENT_BENCHMARK_PROTOCOL_CYCLE56.md`.
- **Exact artifacts:** code blob `70bd36d6f31de641cbe30e7c50db2a6800edaac7`; test blob `e55e90463a528d97a7b3788aedf091c3af126f5b`; latest test commit `27d95736cd2fccadcf0cbf1ab9b1583a3503e7f4`; CI run `48712654666` SUCCESS, Python 3.12, 38 tests passed. The predeclared 280-fixture run and salt-commitment checks are part of that test suite.
- **Raw outputs:** Full local JSON artifact SHA-256 `45f612e3a99505b013f5151470b7410b14cb0fc6b9cbd2d27633fea37e43d482`, 1,584,519 bytes; it contains per-case outcomes and matched observation identities. A compact summary is in the report. The full JSON is retained as a conversation-local downloadable artifact, not a committed repository blob.
- **Assumptions / limitations:** All clock offsets, jitter, arrival delays, uncertainty radii, dropout, and distractors are synthetic. The two game profiles are arbitrary distinct fixture parameters, not game-specific empirical estimates. Twenty cases per stratum do not establish statistical power or generalization. No independent holdout, repeated independent salt batches, confidence interval, measured clock calibration, real source latency, or live capture was performed. Greedy matching is not globally optimal.
- **Falsifiers:** Re-running the same committed salt and exact source revision with different raw fixture outcomes; failure of the commitment or 280-case cardinality assertions; method outputs that do not reconcile with raw matched pairs; or a future predeclared independent batch showing the recall/false-pair tradeoff does not reproduce under the same generator would falsify the corresponding bounded statement.
- **Evidence class / status:** SIMULATION + UNIT_VERIFICATION; VERIFIED for the tested synthetic generator and exact committed test suite only. No empirical game, provider, clock-accuracy, or production claim is established.
- **Adaptation hypothesis:** Preserve fixed-offset as a precision-oriented baseline and bounded-window as a recall-oriented alternative. Do not select either for production until clock uncertainty can be calibrated on an authorized source and false-pair costs are defined.
- **Next bounded step:** Repeat on an independently committed salt batch, then test sensitivity to miscalibrated uncertainty radii and one-to-many/distractor ambiguity before considering runtime integration.
