# OW2-PAIR-001.f — Adversarial review of matching-objective comparison design

**Run / cycle / turn:** Run 2 / Global Cycle 96 / Turn 12  
**Numbered stage:** Stage 5 of 9 — Adversarial challenge  
**Review scope:** Stage 4 objective-comparison design and isolated exact-rational oracle  
**Status:** REVIEW COMPLETE; NO IMPLEMENTATION OR TEST EXECUTION  
**Evidence class:** STATIC_REVIEW + DERIVATION

## 1. Executive result

The Stage 4 comparison design correctly separates maximum-cardinality (MC), maximum-total-IoU (MT), and lexicographic cardinality-then-IoU (LC), and it correctly requires matched inputs, a shared thresholded graph, explicit unmatched vertices, and a tie rule separate from the primary objective.

The design is not yet execution-ready. The review identifies unresolved input-contract and oracle issues that could make a comparison appear deterministic while silently changing the graph or its canonical result. The committed oracle also covers only five of the nine designed fixture families. No objective winner is selected and the production evaluator remains unchanged.

## 2. Adversarial findings

### A1 — Threshold domain is underspecified (HIGH)

The design requires IoU >= tau but does not constrain tau. If tau=0, zero-overlap pairs become admissible; if tau<0, every geometrically disjoint pair is admissible. If tau>1, no pair is admissible. NaN or infinite floating-point thresholds also require explicit rejection.

**Required contract:** 0 < tau <= 1, finite, with exact rational threshold for exact-rational fixtures. Add tests for tau=0, negative, >1, NaN, and infinity. If tau=0 is intentionally supported, zero-IoU edges and MT tie behavior need a separately explicit policy.

### A2 — Stable identity uniqueness and canonical ordering are not tested (HIGH)

The test design specifies lexicographically smallest sorted (prediction_id, truth_id) pairs, but the oracle represents vertices only by list indices. It therefore cannot validate duplicate IDs, missing IDs, ID type normalization, or the declared canonical tie rule.

**Required contract:** prediction IDs and truth IDs must be nonempty, unique within their respective sides, and normalized to one declared comparable type before matching. Define byte/code-point ordering and whether IDs are case-sensitive. Duplicate IDs must fail closed rather than silently alias distinct vertices.

### A3 — Oracle partition defaults can mask malformed caller input (HIGH)

In `admissible_edges`, `pred_partitions = pred_partitions or defaults` and the corresponding truth expression treat an explicitly supplied empty list as if no partitions were supplied. With nonempty intervals, a caller passing an empty partition list silently receives the default partition instead of a validation error. Wrong-length nonempty lists are not explicitly rejected and may fail later by indexing.

**Required correction before oracle execution is relied upon:** distinguish `None` (fixture helper requests default partitions) from an explicitly supplied list; require exactly one partition tuple per vertex; validate each tuple has exactly four nonempty, typed fields. Add tests for empty, short, long, missing, and malformed partition arrays. This is a static code-review finding; the committed oracle was not executed in this stage.

### A4 — Tie semantics are specified in prose but absent from the oracle (HIGH)

The design requires a lexicographically smallest sorted list of stable ID pairs after the primary objective. The oracle enumerates index pairs and returns every optimum; it does not implement or test canonical ID-based tie resolution. The equal-objective fixture is designed but not present in the five executed-equivalent cases as a stable-ID permutation test.

**Required test:** construct multiple MC, MT, and LC optima; shuffle input order; assert the same canonical ID-pair list. Also assert duplicate IDs are rejected before tie resolution. Do not confuse adjacency traversal order with a global canonical tie rule.

### A5 — Designed fixture coverage exceeds oracle coverage (MEDIUM)

The Stage 4 design defines fixtures A–I. The five-test oracle covers A, a cardinality-tie/LC case, threshold equality, partition mismatch, and one-to-one constraints. It does not execute:
- input-order invariance and stable-ID tie canonicalization (H);
- duplicate predictions with one truth and explicit unmatched IDs (D);
- empty/empty, predictions-only, truths-only, and no-edge states (G);
- fragmentation/merge residuals (F);
- matched-only onset/offset boundary reporting (I);
- threshold just-below-boundary, invalid tau domain, invalid interval types, or partition-array shape validation (C extensions/A3).

The design remains useful, but it must not be reported as if all nine fixture families were tested.

### A6 — Objective tie policy needs a complete output contract (MEDIUM)

The primary objective can have several optimal matchings. The final canonical tie rule chooses one representative, but the report should distinguish (a) objective optimum value, (b) number of optimal matchings when enumerable, and (c) selected canonical representative. For MT, equal total IoU can occur at different cardinalities; if the tie rule is intended to decide among them, it must be applied to a canonical sorted pair-list representation with a declared comparison rule. It must not silently add cardinality as a secondary objective, because that would change MT into a different lexicographic objective.

### A7 — Numeric semantics differ between exact oracle and production evaluator (MEDIUM)

The oracle uses `Fraction`, while the production evaluator uses floating-point IoU. Exact-rational fixture checks do not prove floating-point solver tie stability. Before any production comparison, define numeric serialization, tolerance policy, and deterministic behavior for values near tau and equal-sum assignments. Prefer exact rational values in fixture expectations; keep any floating-point tolerance explicit and never round before edge admission.

### A8 — Exhaustive enumeration requires a hard fixture-size guard (MEDIUM)

The oracle enumerates all one-to-one matchings recursively and has exponential growth. The design correctly limits it conceptually to small fixtures but gives no executable maximum vertex/edge count. Add a guard or explicit caller contract before accepting arbitrary generated inputs. It remains an offline tiny-graph oracle, not a production solver.

## 3. Objective-preservation checks

- MC: maximize match count only; a deterministic tie representative does not make the primary matching unique.
- MT: maximize total IoU with unmatched vertices permitted; do not insert a hidden cardinality-first rule.
- LC: maximize cardinality, then maximize total IoU among cardinality-optimal solutions; this is a distinct objective.
- All methods: identical vertex identities, partition keys, threshold, admissible edge list, and unmatched policy.
- Metrics: TP/FP/FN depend on the selected matching; boundary errors apply only to matched pairs; unmatched IDs must remain visible.
- Coverage/abstention remain separate from event correctness. No frame-rate conversion is authorized by this comparison.

## 4. Minimal next-stage acceptance additions

Before implementation/execution:
1. Constrain tau to finite 0 < tau <= 1.
2. Validate unique nonempty stable IDs and exact partition-array cardinality/schema.
3. Repair the `None` versus explicit-empty defaulting issue in the isolated oracle.
4. Implement and test canonical ID-based tie selection separately from primary objective optimization.
5. Add paired cases for duplicate IDs, unmatched vertices, empty/no-edge inputs, order permutation, fragmentation/merge, and matched-only boundary errors.
6. Add a small-graph size guard and preserve exact rational raw edge weights.
7. Record fixture IDs, canonical input hashes, admissible graph, raw selected pairs, unmatched IDs, objective values, and execution state per method.

These are review recommendations, not changes made in Stage 5. They must be claimed and implemented in a later numbered stage.

## 5. Decision

**No objective selected. No production code changed. No test was run.** Retain MC as the declared current baseline only because it is the existing implementation contract, not because this review demonstrates superiority. Keep MT and LC as separate comparison candidates. The next stage is technical verification planning/implementation according to the active nine-stage protocol; it must first resolve the high-severity input and identity issues in an isolated oracle, without replacing the production evaluator.

## 6. Limits and falsifiers

This is static code/design review and mathematical reasoning only. The exact repository oracle was fetched and inspected, not executed. No CI, benchmark, real event annotation, private dataset, Windows execution, game/provider/account/network, bridge, device, training, or production validation occurred.

The findings are falsified if the referenced oracle expressions do not behave as described under Python truthiness, or if an independently executed validation shows the proposed malformed inputs are rejected by an existing upstream contract not visible in this isolated helper. That upstream contract would need to be documented and tested rather than assumed.
