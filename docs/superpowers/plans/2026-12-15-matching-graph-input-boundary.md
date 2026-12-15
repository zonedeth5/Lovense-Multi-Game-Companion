# MatchingGraphInputBoundary Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Add an isolated, deterministic input-validation and canonicalization boundary to the synthetic matching-objective oracle so maximum-cardinality (MC), maximum-total-IoU (MT), and lexicographic-cardinality-then-IoU (LC) receive the same immutable graph without changing the production evaluator.

**Architecture:** A standard-library-only boundary validates raw interval nodes, partition metadata, candidate edges, exact IoU weights, and threshold eligibility; it preserves the raw immutable input snapshot and produces a canonically ordered immutable graph. Each objective solver consumes that exact graph object, retains its own objective/tie-policy function, and reports its objective optimum separately from the selected canonical representative and unmatched identities.

**Tech Stack:** Python 3 standard library; dataclasses; fractions.Fraction; unittest. No third-party dependencies.

**Spec:** User-approved Stage 8 design recorded in modules/overwatch-2/TASK_HANDOFF.md, Run 2 / Global Cycle 96 / Turn 18, and YAML_PERSISTENCE_STATE_FOOTER.yaml, run_2_global_cycle_96_turn_18.approved_design. Supporting objective semantics: modules/overwatch-2/experiments/OW2-PAIR-001-F-OBJECTIVE-COMPARISON-TEST-DESIGN-2026-12-15.md.

## Global Constraints

- Keep validation and canonicalization local to the isolated matching-objective oracle; production evaluator remains untouched.
- Pass one immutable normalized graph representation identically to MC, MT, and LC.
- Keep objective functions and tie policies solver-specific.
- Report objective optima separately from canonical representatives; preserve unmatched prediction and truth identities explicitly.
- Never silently deduplicate conflicting edges.
- Reject duplicate edge identities unless an aggregation policy is explicitly approved; no aggregation policy is currently approved.
- Distinguish omitted partition metadata from explicitly empty metadata; neither may be silently defaulted.
- Preserve the raw input snapshot alongside normalized output.
- Emit deterministic machine-readable validation errors.
- Canonicalization must not alter edge weights or matching eligibility.
- Use nonnegative integer frame coordinates and non-empty half-open intervals [start,end); use exact Fraction values for IoU and threshold comparisons; do not accept floats.
- Keep synthetic truth distinct from real annotation truth. Do not select an objective or claim that one represents human event identity.
- Do not infer frame rate, milliseconds, semantic event identity, or false-events/minute.
- No real/private data, Windows, live game/provider/account/network, bridge, device, training, or actuation operation.
- Keep rights and live-use disposition UNKNOWN / DEFERRED or BLOCKED as currently recorded.
- Do not modify the Overwatch module goal, scope, objective candidates, or acceptance criteria before module completion without new explicit user authorization.

## Review Focus

- Omitted versus explicitly empty partition metadata: the boundary must return different stable error codes and must never manufacture a shared partition.
- Threshold endpoints and non-finite numeric inputs: accept only exact Fraction thresholds satisfying 0 < tau <= 1; reject zero, negative, >1, and all float inputs before graph construction.
- Equal MT optima with different cardinalities: choose the final representative by stable ID pair ordering only; never introduce cardinality as a hidden secondary objective.
- Duplicate stable node IDs or duplicate prediction/truth edge identities: reject deterministically, including conflicting duplicate weights; never retain an arbitrary first/last record.
- Edge weight, partition, and threshold disagreement: reject rather than silently drop, reweight, or reclassify the edge.
- Input-order permutations: normalized graph and canonical representative must be stable while the raw snapshot preserves original order.
- Exhaustive-search growth: enforce explicit prediction/truth vertex caps before enumerating matchings; do not imply production scalability.

---

### Task 1: Define immutable graph input and validation boundary

**Files:**
- Create: modules/overwatch-2/experiments/matching_graph_input_boundary.py
- Test: modules/overwatch-2/experiments/test_matching_graph_input_boundary.py

**Interfaces:**
- IntervalNode(node_id: str, start_frame: int, end_frame: int, partition: tuple[str, ...] | None)
- CandidateEdge(prediction_id: str, truth_id: str, iou: Fraction)
- MatchingGraphInput(predictions: tuple[IntervalNode, ...], truths: tuple[IntervalNode, ...], candidate_edges: tuple[CandidateEdge, ...], threshold: Fraction)
- MatchingEdge(prediction_id: str, truth_id: str, iou: Fraction)
- NormalizedMatchingGraph(raw_snapshot: MatchingGraphInput, prediction_ids: tuple[str, ...], truth_ids: tuple[str, ...], edges: tuple[MatchingEdge, ...], threshold: Fraction)
- MatchingGraphValidationError exposes stable code, input path, and deterministic message.
- normalize_matching_graph(raw: MatchingGraphInput) -> NormalizedMatchingGraph; on invalid input raise MatchingGraphValidationError. All input records and output fields are frozen dataclasses/tuples/scalars/Fraction so the retained snapshot and normalized representation are immutable.

**Validation rules:**
- Node IDs are non-empty strings and unique within their own prediction or truth namespace.
- start_frame and end_frame are integers but not booleans; start_frame >= 0 and end_frame > start_frame.
- threshold is Fraction in (0,1]; floats and implicit numeric coercions are rejected. Zero, negative, and greater-than-one thresholds are invalid; NaN and infinity cannot enter because float thresholds are rejected.
- partition is exactly four non-empty strings in the order source_group_id, timebase, source_clock, normalized_label. None means omitted and produces PARTITION_METADATA_OMITTED; an empty tuple produces PARTITION_METADATA_EMPTY. No implicit default partition.
- Every candidate edge references one known prediction and one known truth, has a unique (prediction_id, truth_id) identity, and has an exact Fraction weight equal to recomputed half-open temporal IoU.
- Candidate edge endpoints must have exactly equal partition tuples and IoU >= threshold, inclusive. Invalid supplied edges are rejected, not silently filtered.
- Candidate edge identities must cover exactly the admissible graph implied by the supplied nodes, partitions, threshold, and exact temporal IoU. Missing or extra edges are rejected with deterministic codes.
- Preserve the raw input in original order. Canonical output sorts IDs and edges by stable string identity only; it must not change weights, partitions, or eligibility.
- Validation errors are deterministic and machine-readable; error ordering is stable by input collection order and field order.

- [ ] **Step 1: Write failing boundary tests** for valid construction, raw-order preservation, canonical ordering, duplicate node IDs, invalid/empty IDs, invalid and boolean frame coordinates, empty intervals, invalid threshold types/range including zero, omitted versus explicitly empty partitions, malformed partition arity, unknown edge endpoints, duplicate edge identities with equal and conflicting weights, wrong exact IoU, cross-partition edge, below-threshold edge, missing admissible edge, and extra inadmissible edge.
- [ ] **Step 2: Run the boundary tests** from modules/overwatch-2/experiments; expected result is failure because the boundary module and public types do not yet exist.
- [ ] **Step 3: Implement the frozen input/output dataclasses and deterministic validation error** in matching_graph_input_boundary.py.
- [ ] **Step 4: Implement normalize_matching_graph** with exact Fraction arithmetic, explicit None-versus-empty partition handling, full edge-set validation, immutable raw snapshot, and stable canonical sorting.
- [ ] **Step 5: Run the focused boundary suite**; expected result is all boundary validation tests PASS with no third-party packages.
- [ ] **Step 6: Commit the boundary module and focused tests** as one independently reviewable unit.

### Task 2: Route all objective alternatives through the same graph object

**Files:**
- Modify: modules/overwatch-2/experiments/verify_matching_objectives.py
- Test: modules/overwatch-2/experiments/test_matching_graph_input_boundary.py

**Interfaces:**
- ObjectiveResult(objective_name: str, objective_optimum: tuple[int, Fraction] | int | Fraction, optimal_matching_count: int, selected_pairs: tuple[tuple[str, str], ...], selected_cardinality: int, selected_total_iou: Fraction, unmatched_prediction_ids: tuple[str, ...], unmatched_truth_ids: tuple[str, ...]).
- solve_maximum_cardinality(graph: NormalizedMatchingGraph) -> ObjectiveResult.
- solve_maximum_total_iou(graph: NormalizedMatchingGraph) -> ObjectiveResult.
- solve_lexicographic_cardinality_then_iou(graph: NormalizedMatchingGraph) -> ObjectiveResult.
- compare_objectives(graph: NormalizedMatchingGraph) -> tuple[ObjectiveResult, ObjectiveResult, ObjectiveResult].
- Every solver receives the identical NormalizedMatchingGraph instance; no solver rebuilds, filters, sorts, or reweights its own graph.

**Objective and output semantics:**
- MC objective optimum is maximum cardinality. The selected representative's total IoU is reported as a descriptive property, not mislabeled as an MC objective optimum.
- MT objective optimum is maximum total IoU; selected cardinality is descriptive and may be lower than MC/LC.
- LC objective optimum is the pair (maximum cardinality, maximum total IoU among maximum-cardinality matchings).
- Keep each solver's objective selection and tie-policy function separate. Among equal primary-objective optima, choose the lexicographically smallest sorted list of (prediction_id, truth_id) pairs using case-sensitive Unicode code-point ordering as the final representative rule. This tie rule must not add cardinality as a hidden secondary objective for MT. Do not fold a secondary objective into another solver's primary objective.
- Report the objective optimum, number of optimal matchings, selected canonical pair identities, and all unmatched IDs as separate fields. Compute unmatched sets from the complete graph node identities, not array positions.
- Preserve exact rational objective values and the existing synthetic counterexample outcomes: MC and LC cardinality 2 / total IoU 16/63; MT cardinality 1 / total IoU 19/21.

- [ ] **Step 1: Add failing shared-input tests** proving all three solver entry points receive the same graph object, the synthetic objective-separation fixture retains its exact rational outcomes, objective optimum is distinct from representative score, and unmatched stable IDs are correct.
- [ ] **Step 2: Run the focused tests**; expected result is failure until the solver entry points accept NormalizedMatchingGraph.
- [ ] **Step 3: Refactor the isolated oracle** to build one NormalizedMatchingGraph and pass that exact object to all three solvers; leave production evaluator files untouched.
- [ ] **Step 4: Implement separate solver objective/tie functions** and ObjectiveResult output with objective optimum, canonical representative, and unmatched IDs.
- [ ] **Step 5: Run the objective comparison tests**; expected result is exact expected rational values and identical graph object identity at all solver boundaries.
- [ ] **Step 6: Commit the oracle refactor and its tests** as a separate reviewable unit.

### Task 3: Bound exhaustive enumeration and verify determinism/adversarial behavior

**Files:**
- Modify: modules/overwatch-2/experiments/matching_graph_input_boundary.py
- Modify: modules/overwatch-2/experiments/verify_matching_objectives.py
- Test: modules/overwatch-2/experiments/test_matching_graph_input_boundary.py
- Create: modules/overwatch-2/experiments/MATCHING_GRAPH_BOUNDARY_TEST_RESULTS.txt

**Bound and acceptance:**
- The oracle is exhaustive and synthetic-only. Proposed initial caps are at most 6 prediction nodes and 6 truth nodes per graph, checked before enumeration. The maximum possible partial one-to-one matching count at 6x6 is 13,327; this is a deterministic input-size guard, not a measured runtime guarantee. The cap is a plan-level proposal for human review and must not be changed silently during implementation.
- No production evaluator, source adapter, runtime event pipeline, or device path is in scope.

- [ ] **Step 1: Add failing tests** for exact-threshold inclusion, just-below-threshold exclusion, equal-optimum ties including MT equal-IoU alternatives with differing cardinality, input permutation invariance, repeated-run determinism, empty graph, prediction-only/truth-only graphs, no admissible edges, duplicate predictions, fragmentation/merge one-to-one constraints, partition isolation, unmatched identity reporting, and over-cap rejection before enumeration.
- [ ] **Step 2: Run the focused tests**; expected result is failure for any missing guard or invariant.
- [ ] **Step 3: Add the pre-enumeration vertex cap** and stable GRAPH_SIZE_LIMIT_EXCEEDED error; do not truncate or partially solve oversized graphs.
- [ ] **Step 4: Ensure each solver's canonical representative is stable under input permutation** while the raw input snapshot remains in original order.
- [ ] **Step 5: Run the full isolated oracle and boundary suite** using: cd modules/overwatch-2/experiments && python -m unittest -v test_matching_graph_input_boundary.py verify_matching_objectives.py
- [ ] **Step 6: Retain the complete raw test output** in MATCHING_GRAPH_BOUNDARY_TEST_RESULTS.txt; record interpreter version and exact command, and distinguish test execution from CI.
- [ ] **Step 7: Commit the bounded oracle, adversarial tests, and raw results** as a separate reviewable unit.

## Verification and closeout gates

- The exact committed files must be fetched back from community-development and their Git blob identities recorded.
- The raw test result must be retained; report test count, pass/fail count, and any skips from the actual output only.
- Run exact-commit CI only if a suitable existing workflow is identified and executed; otherwise CI is NOT_RUN.
- Verify that production evaluator paths and files are unchanged.
- Verify all three solvers receive the same immutable graph object and canonicalization preserves every admitted edge identity and exact weight.
- Verify no test or implementation uses real/private data, game/provider/account/network, Windows, bridge, device, or actuation.
- Runtime overhead, memory, latency, and scaling beyond the explicit exhaustive-search cap remain NOT_MEASURED.
- No objective is selected or promoted. Real annotation truth, metric policy, exact retail-client mapping, rights, and live-use permission remain separate open gates.

## Self-review record

- **Spec coverage:** All six approved architecture constraints are mapped to Task 1 or Task 2. Shared graph identity, solver separation, objective/representative separation, unmatched identities, exact threshold/partition behavior, and raw input preservation are covered.
- **Review Focus coverage:** All five high-risk input classes have explicit tests in Task 1 or Task 3.
- **Type consistency:** Node IDs, edge IDs, partitions, exact weights, graph fields, solver signatures, and result fields use one stable type vocabulary across tasks.
- **Scope:** Three implementation tasks are all within the single isolated oracle boundary. No production subsystem is included.
- **Open review items:** (1) The 6x6 exhaustive-search cap is a proposed plan-level bound, not a user-approved product requirement or measured performance result; confirm or revise it during plan review. (2) Threshold validation is exact Fraction only with 0 < tau <= 1. (3) MT ties use only the stable-ID representative rule and must not silently add cardinality as a secondary objective.
- **Execution status:** PLAN_ONLY. No implementation, tests, CI, benchmark, or production changes performed in this turn.
