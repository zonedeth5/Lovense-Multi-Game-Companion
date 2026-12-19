# OW2-PAIR-001.f — Objective-comparison test design

**Run / cycle / turn:** Run 2 / Global Cycle 96 / Turn 11  
**Numbered stage:** Stage 4 of 9 — Objective-comparison test design  
**Status:** DESIGN COMPLETE; NOT EXECUTED  
**Evidence class:** DEFINITION + DERIVATION + SIMULATION_DESIGN

## 1. Purpose and non-goals

Define a matched synthetic test plan for three distinct one-to-one interval-assignment objectives before changing the evaluator:

1. **Maximum cardinality (MC):** maximize the number of admissible matches.
2. **Maximum total IoU (MT):** maximize the sum of temporal IoU over admissible matches; unmatched vertices are allowed.
3. **Lexicographic cardinality then IoU (LC):** maximize match count first, then maximize total temporal IoU among all maximum-cardinality matchings.

No objective is selected by this design. The committed evaluator remains the MC baseline. No code, tests, benchmark, real data, or production behavior is changed in this stage.

## 2. Shared comparison contract

All three methods must receive exactly the same predictions, truth intervals, threshold, and partition keys. Inputs use nonnegative integer frame coordinates and half-open intervals [start,end), with end > start.

An edge is admissible iff:
- source_group_id, timebase, source_clock, and normalized_label are exactly equal; and
- temporal IoU >= tau (inclusive).

Each prediction and truth may appear in at most one selected edge. No cross-partition edge is permitted. Unmatched predictions and truths remain explicit. For MT and LC, the unmatched policy is therefore explicit rather than hidden in a padded assignment matrix.

Tie-breaking is a separate final rule: among solutions equal under the declared objective, choose the lexicographically smallest sorted list of (prediction_id, truth_id) pairs. The implementation must report objective name, threshold, admissible edge list, selected pairs, unmatched IDs, cardinality, total IoU, and the same downstream TP/FP/FN and boundary metrics. Floating-point comparisons must use a declared tolerance or exact rational fixture arithmetic; the counterexample below is exactly rational.

## 3. Fixture A — objective-separating 2x2 counterexample

One partition; tau = 1/10.

| ID | Interval |
|---|---|
| P1 | [100,200) |
| P2 | [30,130) |
| T1 | [105,205) |
| T2 | [180,280) |

Exact temporal-IoU matrix:

| | T1 | T2 |
|---|---:|---:|
| P1 | 19/21 | 1/9 |
| P2 | 1/7 | 0 (ineligible) |

The admissible edges are P1-T1, P1-T2, and P2-T1.

Expected results:
- MC: {(P1,T2),(P2,T1)}; cardinality 2; total IoU = 1/9 + 1/7 = 16/63.
- MT: {(P1,T1)}; cardinality 1; total IoU = 19/21.
- LC: {(P1,T2),(P2,T1)}; cardinality 2; total IoU = 16/63.

With two predictions and two truths, MC/LC yield TP=2, FP=0, FN=0; MT yields TP=1, FP=1, FN=1. The fixture therefore distinguishes event-count objectives, not merely pair selection.

Independent exact-arithmetic check completed during Stage 4: 95/105 reduces to 19/21; 20/180 to 1/9; 25/175 to 1/7; MC/LC sum is 16/63. This verifies the arithmetic only; it is not an executable matcher test.

## 4. Matched adversarial fixture suite

| Fixture | Construction | Required assertions |
|---|---|---|
| A objective separation | The 2x2 intervals above, tau=0.10 | MC=2 matches; MT=1; LC=2; exact pair sets and totals match Section 3 |
| B equal-objective tie | Complete 2x2 graph with all intervals identical and distinct stable IDs | Each method returns cardinality 2 and total IoU 2; final canonical pair list is deterministic and lexicographically smallest |
| C inclusive threshold | One pair with IoU exactly tau; paired variant just below tau | Exact-threshold edge is admissible; below-threshold edge is absent for all methods |
| D duplicate predictions | Two identical candidate intervals, one truth interval | At most one TP; one unmatched prediction; no duplicate credit |
| E partition isolation | Geometrically identical intervals but one partition field differs | No cross-partition match; prediction and truth remain unmatched |
| F fragmentation/merge | One truth versus two adjacent candidate intervals; then two truths versus one spanning candidate | One-to-one constraints preserved; residuals reported; no semantic event identity inferred from overlap alone |
| G empty and unmatched | Empty/empty, predictions-only, truths-only, and no admissible edges | Explicit zero counts and undefined metric denominators per existing contract |
| H order invariance | Permute input list order while preserving IDs | Same objective value and canonical selected pair list |
| I boundary reporting | Use matched and unmatched intervals with different onset/offset errors | Boundary errors emitted only for matched pairs; unmatched IDs retained separately |

The fixture set is shared across all objectives. Do not compare methods on different random seeds, thresholds, or input subsets. If randomized cases are later added, pair the same generated graph across all methods and preserve seed and raw graph.

## 5. Required result record

For each method and fixture, retain:
- fixture ID and canonical input hash;
- method name and version;
- threshold and exact partition contract;
- full admissible edge list with exact/serialized IoU;
- selected prediction/truth pairs;
- match count and total IoU;
- unmatched prediction/truth IDs;
- TP, FP, FN, precision, recall, F1;
- mean matched IoU and onset/offset absolute frame errors;
- deterministic repeat and input-permutation result;
- raw output, errors, and explicit NOT_RUN/FAILED/PASSED state.

Observation admission coverage and abstention remain separate from event correctness. False-events-per-minute remains NOT_COMPUTED until a verified OW2 frame-rate/timebase mapping exists. Synthetic truth is not empirical event truth.

## 6. Decision and acceptance gates

Stage 4 acceptance for the *design*:
- all three objective definitions and unmatched policies are explicit;
- fixture A's exact arithmetic and expected outcomes are independently checked;
- all methods share identical fixtures and admissible-edge construction;
- tie-breaking is not conflated with the primary objective;
- privacy, partition, half-open interval, and no-clock-inference constraints are preserved.

Later execution gate:
- implement or isolate reference matchers without replacing the baseline;
- execute the fixture suite and retain raw results;
- verify objective invariants and order determinism;
- run exact-commit CI and fetch back source, tests, and raw results;
- only then report synthetic verification. Any objective selection requires a separate evidence-based decision and must not be inferred from this design.

## 7. Limitations and falsifiers

This design does not establish which objective best reflects human event identity, annotation policy, or product utility. A different threshold, unmatched penalty, or assignment convention may change the result. It is falsified if exact interval arithmetic contradicts Fixture A, a matcher violates one-to-one/partition/threshold constraints, or repeated/permuted identical inputs yield inconsistent canonical output without an explicit nondeterminism contract.

No real footage, private dataset, event labels, frame-rate mapping, live game/provider/account/network, bridge, device, training, or production integration was used.
