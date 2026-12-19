# OW2-PAIR-001.f — Matching-objective mathematical decomposition

**Run / cycle / turn:** Run 2 / Global Cycle 96 / Turn 10  
**Numbered stage:** Stage 3 of 9 — Mathematical decomposition  
**Task:** OW2-PAIR-001.f (existing claim retained; no new implementation)  
**Evidence class:** DEFINITION + DERIVATION; interval example is a hand-constructed mathematical counterexample, not empirical data.

## 1. Admissible matching graph

Let candidate intervals be P={p_i} and reference intervals T={t_j}. Each interval is half-open, [s,e), with integer frame coordinates and 0 <= s < e.

For each pair, define temporal intersection-over-union:

tIoU(p_i,t_j) = max(0, min(e_i,e_j)-max(s_i,s_j)) / (max(e_i,e_j)-min(s_i,s_j)).

An edge exists only when all four partition keys are equal (source_group_id, timebase, source_clock, normalized_label) and tIoU is at least threshold tau. Thus matching is performed independently within each exact partition. No edge may cross a partition.

Let E_tau be this admissible edge set and M a subset of E_tau. M is a matching: each prediction and each truth event occurs in at most one selected edge.

## 2. Two distinct optimization objectives

**Maximum-cardinality matching:**

maximize |M| over M subset E_tau.

This maximizes the number of admissible one-to-one matches. If multiple maximum-cardinality matchings exist, a separate secondary objective or deterministic tie rule is required to choose among them.

**Maximum-total-IoU matching:**

maximize sum of tIoU(p_i,t_j) over selected edges (i,j) in M.

With unmatched vertices permitted, this can prefer fewer high-overlap matches over a larger number of low-but-admissible matches. A Hungarian assignment implementation must specify how unmatched vertices and below-threshold pairs are represented; otherwise the objective is underspecified.

These are not interchangeable. “Hungarian” names an assignment algorithm family, not the optimization objective or unmatched-event policy.

## 3. Minimal interval counterexample

Use one common partition and threshold tau = 0.10:

| Interval | Half-open frame range |
|---|---:|
| Prediction P1 | [100, 200) |
| Prediction P2 | [30, 130) |
| Truth T1 | [105, 205) |
| Truth T2 | [180, 280) |

The admissible overlap matrix is:

| | T1 | T2 |
|---|---:|---:|
| P1 | 95/105 = 0.904762 | 20/180 = 0.111111 |
| P2 | 25/175 = 0.142857 | 0 (ineligible) |

There are two admissible edges in the cardinality-two matching: P1→T2 and P2→T1. Its total tIoU is approximately 0.253968.

The maximum-total-IoU matching instead selects P1→T1 (0.904762) and leaves P2 and T2 unmatched. It has cardinality one. Therefore maximum-cardinality and maximum-total-IoU can return different event counts and different TP/FP/FN metrics, even with one-to-one constraints and the same thresholded edge set.

This counterexample is exact under the stated half-open interval convention. The decimal values are displays of the exact rational overlaps.

## 4. Implications for OW2 evaluator

- The committed evaluator implements deterministic augmenting-path maximum-cardinality matching over threshold-qualified edges. It does not implement maximum-total-IoU assignment.
- Its stated objective MAXIMIZE_MATCH_COUNT_SUBJECT_TO_TEMPORAL_IOU_THRESHOLD is consistent with the maximum-cardinality objective.
- The Stage 2 literature source's IoU-maximizing Hungarian assignment is a materially different objective. It is a comparison candidate, not evidence that the current evaluator should be replaced.
- Current per-partition constraints, frame-based onset/offset errors, explicit unmatched IDs, and separation of observation coverage from event correctness remain independent requirements.
- A secondary IoU objective among maximum-cardinality matchings is a third, lexicographic objective: first maximize |M|, then maximize total tIoU among those maximum-cardinality matchings. The current augmenting-path implementation does not establish that secondary optimum merely because adjacency candidates are sorted by IoU.
- The evaluator's emitted tie_break description should be treated as traversal-order metadata until a proof/test establishes the exact global tie-selection semantics. Stage 3 does not change code.

## 5. Decision boundary and falsifiers

No winner is selected in this stage. Retain the current maximum-cardinality implementation as the declared baseline, and preserve maximum-total-IoU as a separate candidate for matched-fixture comparison.

The decomposition is falsified if the stated interval ranges produce different tIoU values under the repository's half-open convention, if either claimed matching violates one-to-one/partition/threshold constraints, or if the two stated objective values are equal under exact arithmetic.

## 6. Limits

This is a mathematical construction over synthetic frame intervals. It does not establish real event identity, annotation quality, temporal grouping accuracy, a suitable threshold, OW2 frame-rate mapping, false-events/minute, runtime performance, or product validity. No tests, benchmarks, real data, Windows execution, training, game/provider/account/network, bridge, or device operations were performed.
