"""Contract tests for the synthetic matching-graph input boundary.

Run from this directory with:
    python -m unittest -v test_matching_graph_input_boundary.py

These tests intentionally import the planned API before its implementation exists.
"""
from dataclasses import FrozenInstanceError
from fractions import Fraction
import unittest
from unittest.mock import patch

import verify_matching_objectives as objective_solver

from matching_graph_input_boundary import (
    CandidateEdge,
    IntervalNode,
    MatchingGraphInput,
    MatchingGraphValidationError,
    normalize_matching_graph,
)


PARTITION = ("source-A", "frames", "clock-A", "kill")


def node(node_id, start, end, partition=PARTITION):
    return IntervalNode(node_id, start, end, partition)


def valid_input():
    return MatchingGraphInput(
        predictions=(node("P2", 10, 20), node("P1", 0, 10)),
        truths=(node("T2", 10, 20), node("T1", 0, 10)),
        candidate_edges=(
            CandidateEdge("P2", "T2", Fraction(1, 1)),
            CandidateEdge("P1", "T1", Fraction(1, 1)),
        ),
        threshold=Fraction(1, 2),
    )


class MatchingGraphInputBoundaryTests(unittest.TestCase):
    def assert_code(self, code, raw):
        with self.assertRaises(MatchingGraphValidationError) as caught:
            normalize_matching_graph(raw)
        self.assertEqual(caught.exception.code, code)
        self.assertIsInstance(caught.exception.input_path, str)
        self.assertTrue(caught.exception.input_path)
        self.assertIsInstance(caught.exception.message, str)
        self.assertTrue(caught.exception.message)

    def test_valid_input_builds_normalized_graph(self):
        graph = normalize_matching_graph(valid_input())
        self.assertEqual(graph.prediction_ids, ("P1", "P2"))
        self.assertEqual(graph.truth_ids, ("T1", "T2"))
        self.assertEqual(graph.threshold, Fraction(1, 2))
        self.assertEqual(
            tuple((edge.prediction_id, edge.truth_id, edge.iou) for edge in graph.edges),
            (("P1", "T1", Fraction(1)), ("P2", "T2", Fraction(1))),
        )

    def test_raw_snapshot_preserves_original_collection_order(self):
        raw = valid_input()
        graph = normalize_matching_graph(raw)
        self.assertEqual(graph.raw_snapshot, raw)
        self.assertEqual(
            tuple(item.node_id for item in graph.raw_snapshot.predictions),
            ("P2", "P1"),
        )
        self.assertEqual(
            tuple((edge.prediction_id, edge.truth_id) for edge in graph.raw_snapshot.candidate_edges),
            (("P2", "T2"), ("P1", "T1")),
        )

    def test_normalized_output_uses_stable_canonical_order(self):
        graph = normalize_matching_graph(valid_input())
        self.assertEqual(graph.prediction_ids, tuple(sorted(graph.prediction_ids)))
        self.assertEqual(graph.truth_ids, tuple(sorted(graph.truth_ids)))
        identities = tuple((edge.prediction_id, edge.truth_id) for edge in graph.edges)
        self.assertEqual(identities, tuple(sorted(identities)))

    def test_input_and_normalized_snapshot_are_immutable(self):
        raw = valid_input()
        graph = normalize_matching_graph(raw)
        with self.assertRaises(FrozenInstanceError):
            raw.threshold = Fraction(1, 3)
        with self.assertRaises(FrozenInstanceError):
            graph.threshold = Fraction(1, 3)

    def test_duplicate_prediction_ids_are_rejected(self):
        raw = valid_input()
        raw = MatchingGraphInput(
            predictions=(node("P", 0, 10), node("P", 10, 20)),
            truths=raw.truths,
            candidate_edges=(),
            threshold=raw.threshold,
        )
        self.assert_code("DUPLICATE_NODE_ID", raw)

    def test_duplicate_truth_ids_are_rejected(self):
        raw = valid_input()
        raw = MatchingGraphInput(
            predictions=raw.predictions,
            truths=(node("T", 0, 10), node("T", 10, 20)),
            candidate_edges=(),
            threshold=raw.threshold,
        )
        self.assert_code("DUPLICATE_NODE_ID", raw)

    def test_empty_prediction_or_truth_ids_are_rejected(self):
        for predictions, truths in (
            ((node("", 0, 10),), ()),
            ((), (node("", 0, 10),)),
            ((node("   ", 0, 10),), ()),
        ):
            with self.subTest(predictions=predictions, truths=truths):
                raw = MatchingGraphInput(predictions, truths, (), Fraction(1, 2))
                self.assert_code("INVALID_NODE_ID", raw)

    def test_non_string_node_ids_are_rejected(self):
        raw = MatchingGraphInput((node(7, 0, 10),), (), (), Fraction(1, 2))
        self.assert_code("INVALID_NODE_ID", raw)

    def test_boolean_frame_coordinates_are_rejected(self):
        for start, end in ((False, 10), (0, True)):
            with self.subTest(start=start, end=end):
                raw = MatchingGraphInput((node("P", start, end),), (), (), Fraction(1, 2))
                self.assert_code("INVALID_FRAME_COORDINATE", raw)

    def test_negative_or_non_integer_frame_coordinates_are_rejected(self):
        for start, end in ((-1, 10), (0, 10.0)):
            with self.subTest(start=start, end=end):
                raw = MatchingGraphInput((node("P", start, end),), (), (), Fraction(1, 2))
                self.assert_code("INVALID_FRAME_COORDINATE", raw)

    def test_empty_or_reversed_half_open_intervals_are_rejected(self):
        for start, end in ((0, 0), (10, 5)):
            with self.subTest(start=start, end=end):
                raw = MatchingGraphInput((node("P", start, end),), (), (), Fraction(1, 2))
                self.assert_code("INVALID_INTERVAL", raw)

    def test_threshold_requires_exact_fraction(self):
        for threshold in (0.5, 1, 0, -1, Fraction(0), Fraction(-1), Fraction(2)):
            with self.subTest(threshold=threshold):
                raw = MatchingGraphInput((), (), (), threshold)
                self.assert_code("INVALID_THRESHOLD", raw)

    def test_omitted_partition_metadata_has_distinct_error(self):
        raw = MatchingGraphInput((node("P", 0, 10, None),), (), (), Fraction(1, 2))
        self.assert_code("PARTITION_METADATA_OMITTED", raw)

    def test_explicitly_empty_partition_metadata_has_distinct_error(self):
        raw = MatchingGraphInput((node("P", 0, 10, ()),), (), (), Fraction(1, 2))
        self.assert_code("PARTITION_METADATA_EMPTY", raw)

    def test_malformed_partition_arity_is_rejected(self):
        raw = MatchingGraphInput((node("P", 0, 10, ("A", "frames", "clock")),), (), (), Fraction(1, 2))
        self.assert_code("INVALID_PARTITION_METADATA", raw)

    def test_empty_partition_component_is_rejected(self):
        raw = MatchingGraphInput((node("P", 0, 10, ("A", "frames", "", "kill")),), (), (), Fraction(1, 2))
        self.assert_code("INVALID_PARTITION_METADATA", raw)

    def test_unknown_prediction_endpoint_is_rejected(self):
        raw = MatchingGraphInput(
            (node("P", 0, 10),), (node("T", 0, 10),),
            (CandidateEdge("MISSING", "T", Fraction(1)),), Fraction(1, 2),
        )
        self.assert_code("UNKNOWN_EDGE_ENDPOINT", raw)

    def test_unknown_truth_endpoint_is_rejected(self):
        raw = MatchingGraphInput(
            (node("P", 0, 10),), (node("T", 0, 10),),
            (CandidateEdge("P", "MISSING", Fraction(1)),), Fraction(1, 2),
        )
        self.assert_code("UNKNOWN_EDGE_ENDPOINT", raw)

    def test_duplicate_edge_identity_is_rejected_even_with_equal_weights(self):
        duplicate = CandidateEdge("P", "T", Fraction(1))
        raw = MatchingGraphInput((node("P", 0, 10),), (node("T", 0, 10),),
                                 (duplicate, duplicate), Fraction(1, 2))
        self.assert_code("DUPLICATE_EDGE_IDENTITY", raw)

    def test_duplicate_edge_identity_with_conflicting_weights_is_rejected(self):
        raw = MatchingGraphInput(
            (node("P", 0, 10),), (node("T", 0, 10),),
            (CandidateEdge("P", "T", Fraction(1)),
             CandidateEdge("P", "T", Fraction(1, 2))),
            Fraction(1, 2),
        )
        self.assert_code("DUPLICATE_EDGE_IDENTITY", raw)

    def test_wrong_exact_iou_weight_is_rejected(self):
        raw = MatchingGraphInput(
            (node("P", 0, 10),), (node("T", 0, 10),),
            (CandidateEdge("P", "T", Fraction(9, 10)),), Fraction(1, 2),
        )
        self.assert_code("EDGE_IOU_MISMATCH", raw)

    def test_cross_partition_edge_is_rejected(self):
        raw = MatchingGraphInput(
            (node("P", 0, 10, ("A", "frames", "clock-A", "kill")),),
            (node("T", 0, 10, ("B", "frames", "clock-A", "kill")),),
            (CandidateEdge("P", "T", Fraction(1)),), Fraction(1, 2),
        )
        self.assert_code("EDGE_PARTITION_MISMATCH", raw)

    def test_below_threshold_edge_is_rejected_not_silently_filtered(self):
        raw = MatchingGraphInput(
            (node("P", 0, 10),), (node("T", 9, 19),),
            (CandidateEdge("P", "T", Fraction(1, 19)),), Fraction(1, 10),
        )
        self.assert_code("EDGE_BELOW_THRESHOLD", raw)

    def test_missing_admissible_edge_is_rejected(self):
        raw = MatchingGraphInput(
            (node("P", 0, 10),), (node("T", 0, 10),), (), Fraction(1, 2),
        )
        self.assert_code("MISSING_ADMISSIBLE_EDGE", raw)

    def test_extra_inadmissible_edge_is_rejected(self):
        raw = MatchingGraphInput(
            (node("P", 0, 10),), (node("T", 20, 30),),
            (CandidateEdge("P", "T", Fraction(0)),), Fraction(1, 2),
        )
        self.assert_code("EXTRA_INADMISSIBLE_EDGE", raw)

    def test_exact_threshold_endpoint_is_inclusive(self):
        raw = MatchingGraphInput(
            (node("P", 0, 9),), (node("T", 8, 10),),
            (CandidateEdge("P", "T", Fraction(1, 10)),), Fraction(1, 10),
        )
        graph = normalize_matching_graph(raw)
        self.assertEqual(len(graph.edges), 1)
        self.assertEqual(graph.edges[0].iou, Fraction(1, 10))

    def test_input_permutations_have_identical_normalized_graph(self):
        first = valid_input()
        second = MatchingGraphInput(
            predictions=tuple(reversed(first.predictions)),
            truths=tuple(reversed(first.truths)),
            candidate_edges=tuple(reversed(first.candidate_edges)),
            threshold=first.threshold,
        )
        left = normalize_matching_graph(first)
        right = normalize_matching_graph(second)
        self.assertEqual(left.prediction_ids, right.prediction_ids)
        self.assertEqual(left.truth_ids, right.truth_ids)
        self.assertEqual(left.edges, right.edges)
        self.assertNotEqual(left.raw_snapshot, right.raw_snapshot)



class MatchingObjectiveSharedGraphTests(unittest.TestCase):
    def objective_fixture_graph(self):
        predictions = (
            IntervalNode("P1", 100, 200, PARTITION),
            IntervalNode("P2", 30, 130, PARTITION),
        )
        truths = (
            IntervalNode("T1", 105, 205, PARTITION),
            IntervalNode("T2", 180, 280, PARTITION),
        )
        edges = (
            CandidateEdge("P1", "T1", Fraction(19, 21)),
            CandidateEdge("P1", "T2", Fraction(1, 9)),
            CandidateEdge("P2", "T1", Fraction(1, 7)),
        )
        return normalize_matching_graph(
            MatchingGraphInput(predictions, truths, edges, Fraction(1, 10))
        )

    def test_all_objectives_receive_the_identical_graph_instance(self):
        graph = self.objective_fixture_graph()
        originals = (
            objective_solver.solve_maximum_cardinality,
            objective_solver.solve_maximum_total_iou,
            objective_solver.solve_lexicographic_cardinality_then_iou,
        )
        with (
            patch.object(objective_solver, "solve_maximum_cardinality", wraps=originals[0]) as mc,
            patch.object(objective_solver, "solve_maximum_total_iou", wraps=originals[1]) as mt,
            patch.object(objective_solver, "solve_lexicographic_cardinality_then_iou", wraps=originals[2]) as lc,
        ):
            objective_solver.compare_objectives(graph)
        for spy in (mc, mt, lc):
            self.assertEqual(spy.call_count, 1)
            self.assertIs(spy.call_args.args[0], graph)

    def test_objective_separation_retains_exact_rational_results(self):
        graph = self.objective_fixture_graph()
        mc, mt, lc = objective_solver.compare_objectives(graph)
        self.assertEqual(mc.objective_name, "maximum_cardinality")
        self.assertEqual(mc.objective_optimum, 2)
        self.assertEqual(mc.selected_pairs, (("P1", "T2"), ("P2", "T1")))
        self.assertEqual(mc.selected_cardinality, 2)
        self.assertEqual(mc.selected_total_iou, Fraction(16, 63))

        self.assertEqual(mt.objective_name, "maximum_total_iou")
        self.assertEqual(mt.objective_optimum, Fraction(19, 21))
        self.assertEqual(mt.selected_pairs, (("P1", "T1"),))
        self.assertEqual(mt.selected_cardinality, 1)
        self.assertEqual(mt.selected_total_iou, Fraction(19, 21))

        self.assertEqual(lc.objective_name, "lexicographic_cardinality_then_iou")
        self.assertEqual(lc.objective_optimum, (2, Fraction(16, 63)))
        self.assertEqual(lc.selected_pairs, (("P1", "T2"), ("P2", "T1")))
        self.assertEqual(lc.selected_cardinality, 2)
        self.assertEqual(lc.selected_total_iou, Fraction(16, 63))

    def test_unmatched_ids_are_reported_by_stable_identity(self):
        graph = self.objective_fixture_graph()
        _, mt, _ = objective_solver.compare_objectives(graph)
        self.assertEqual(mt.unmatched_prediction_ids, ("P2",))
        self.assertEqual(mt.unmatched_truth_ids, ("T2",))

    def test_optimal_matching_count_is_reported_separately(self):
        graph = self.objective_fixture_graph()
        mc, mt, lc = objective_solver.compare_objectives(graph)
        self.assertEqual(mc.optimal_matching_count, 1)
        self.assertEqual(mt.optimal_matching_count, 1)
        self.assertEqual(lc.optimal_matching_count, 1)



class MatchingObjectiveAdversarialTests(unittest.TestCase):
    def build_graph(self, predictions, truths, edges=(), threshold=Fraction(1, 2)):
        return normalize_matching_graph(
            MatchingGraphInput(tuple(predictions), tuple(truths), tuple(edges), threshold)
        )

    def test_mt_tie_does_not_add_cardinality_as_secondary_objective(self):
        graph = self.build_graph(
            predictions=(
                IntervalNode("P1", 0, 6, PARTITION),
                IntervalNode("P2", 0, 3, PARTITION),
            ),
            truths=(
                IntervalNode("T1", 0, 6, PARTITION),
                IntervalNode("T2", 2, 8, PARTITION),
            ),
            edges=(
                CandidateEdge("P1", "T1", Fraction(1)),
                CandidateEdge("P1", "T2", Fraction(1, 2)),
                CandidateEdge("P2", "T1", Fraction(1, 2)),
            ),
        )
        result = objective_solver.solve_maximum_total_iou(graph)
        self.assertEqual(result.objective_optimum, Fraction(1))
        self.assertEqual(result.optimal_matching_count, 2)
        self.assertEqual(result.selected_pairs, (("P1", "T1"),))
        self.assertEqual(result.selected_cardinality, 1)

    def test_repeated_solver_runs_are_deterministic(self):
        graph = MatchingObjectiveSharedGraphTests().objective_fixture_graph()
        first = objective_solver.compare_objectives(graph)
        for _ in range(5):
            self.assertEqual(objective_solver.compare_objectives(graph), first)

    def test_empty_graph_has_one_empty_optimal_matching(self):
        graph = self.build_graph((), ())
        for result in objective_solver.compare_objectives(graph):
            self.assertEqual(result.selected_pairs, ())
            self.assertEqual(result.selected_cardinality, 0)
            self.assertEqual(result.selected_total_iou, Fraction(0))
            self.assertEqual(result.optimal_matching_count, 1)
            self.assertEqual(result.unmatched_prediction_ids, ())
            self.assertEqual(result.unmatched_truth_ids, ())

    def test_prediction_only_graph_reports_all_prediction_ids_unmatched(self):
        graph = self.build_graph((IntervalNode("P2", 0, 5, PARTITION),
                                  IntervalNode("P1", 5, 10, PARTITION)), ())
        for result in objective_solver.compare_objectives(graph):
            self.assertEqual(result.unmatched_prediction_ids, ("P1", "P2"))
            self.assertEqual(result.unmatched_truth_ids, ())

    def test_truth_only_graph_reports_all_truth_ids_unmatched(self):
        graph = self.build_graph((), (IntervalNode("T2", 0, 5, PARTITION),
                                      IntervalNode("T1", 5, 10, PARTITION)))
        for result in objective_solver.compare_objectives(graph):
            self.assertEqual(result.unmatched_prediction_ids, ())
            self.assertEqual(result.unmatched_truth_ids, ("T1", "T2"))

    def test_no_admissible_edges_preserves_all_unmatched_identities(self):
        other_partition = ("source-B", "frames", "clock-A", "kill")
        graph = self.build_graph(
            (IntervalNode("P", 0, 10, PARTITION),),
            (IntervalNode("T", 0, 10, other_partition),),
        )
        for result in objective_solver.compare_objectives(graph):
            self.assertEqual(result.selected_pairs, ())
            self.assertEqual(result.unmatched_prediction_ids, ("P",))
            self.assertEqual(result.unmatched_truth_ids, ("T",))

    def test_many_predictions_to_fewer_truths_remains_one_to_one(self):
        predictions = tuple(IntervalNode(f"P{i}", 0, 10, PARTITION) for i in range(3))
        truths = tuple(IntervalNode(f"T{i}", 0, 10, PARTITION) for i in range(2))
        edges = tuple(CandidateEdge(p.node_id, t.node_id, Fraction(1))
                      for p in predictions for t in truths)
        graph = self.build_graph(predictions, truths, edges)
        result = objective_solver.solve_maximum_cardinality(graph)
        self.assertEqual(result.selected_cardinality, 2)
        self.assertEqual(len({p for p, _ in result.selected_pairs}), 2)
        self.assertEqual(len({t for _, t in result.selected_pairs}), 2)
        self.assertEqual(len(result.unmatched_prediction_ids), 1)

    def test_fewer_predictions_to_many_truths_remains_one_to_one(self):
        predictions = tuple(IntervalNode(f"P{i}", 0, 10, PARTITION) for i in range(2))
        truths = tuple(IntervalNode(f"T{i}", 0, 10, PARTITION) for i in range(3))
        edges = tuple(CandidateEdge(p.node_id, t.node_id, Fraction(1))
                      for p in predictions for t in truths)
        graph = self.build_graph(predictions, truths, edges)
        result = objective_solver.solve_maximum_cardinality(graph)
        self.assertEqual(result.selected_cardinality, 2)
        self.assertEqual(len({p for p, _ in result.selected_pairs}), 2)
        self.assertEqual(len({t for _, t in result.selected_pairs}), 2)
        self.assertEqual(len(result.unmatched_truth_ids), 1)

    def test_seven_prediction_vertices_are_rejected_before_enumeration(self):
        predictions = tuple(IntervalNode(f"P{i}", 0, 10, PARTITION) for i in range(7))
        truths = tuple(IntervalNode(f"T{i}", 0, 10, PARTITION) for i in range(6))
        edges = tuple(CandidateEdge(p.node_id, t.node_id, Fraction(1))
                      for p in predictions for t in truths)
        graph = self.build_graph(predictions, truths, edges)
        with patch.object(objective_solver, "_enumerate_graph_matchings",
                          wraps=objective_solver._enumerate_graph_matchings) as enumerator:
            with self.assertRaises(MatchingGraphValidationError) as caught:
                objective_solver.solve_maximum_cardinality(graph)
        self.assertEqual(caught.exception.code, "GRAPH_SIZE_LIMIT_EXCEEDED")
        self.assertEqual(caught.exception.input_path, "predictions")
        enumerator.assert_not_called()

    def test_seven_truth_vertices_are_rejected_before_enumeration(self):
        predictions = tuple(IntervalNode(f"P{i}", 0, 10, PARTITION) for i in range(6))
        truths = tuple(IntervalNode(f"T{i}", 0, 10, PARTITION) for i in range(7))
        edges = tuple(CandidateEdge(p.node_id, t.node_id, Fraction(1))
                      for p in predictions for t in truths)
        graph = self.build_graph(predictions, truths, edges)
        with patch.object(objective_solver, "_enumerate_graph_matchings",
                          wraps=objective_solver._enumerate_graph_matchings) as enumerator:
            with self.assertRaises(MatchingGraphValidationError) as caught:
                objective_solver.solve_maximum_cardinality(graph)
        self.assertEqual(caught.exception.code, "GRAPH_SIZE_LIMIT_EXCEEDED")
        self.assertEqual(caught.exception.input_path, "truths")
        enumerator.assert_not_called()



    def test_equal_objective_ties_choose_lexicographically_smallest_pair_list(self):
        predictions = (
            IntervalNode("P2", 0, 10, PARTITION),
            IntervalNode("P1", 0, 10, PARTITION),
        )
        truths = (
            IntervalNode("T2", 0, 10, PARTITION),
            IntervalNode("T1", 0, 10, PARTITION),
        )
        edges = tuple(
            CandidateEdge(prediction.node_id, truth.node_id, Fraction(1))
            for prediction in predictions for truth in truths
        )
        graph = self.build_graph(predictions, truths, edges)
        expected = (("P1", "T1"), ("P2", "T2"))
        for result in objective_solver.compare_objectives(graph):
            self.assertEqual(result.selected_pairs, expected)
            self.assertEqual(result.optimal_matching_count, 2)

    def test_objective_results_are_invariant_to_input_permutation(self):
        original = MatchingObjectiveSharedGraphTests().objective_fixture_graph()
        raw = original.raw_snapshot
        permuted = normalize_matching_graph(
            MatchingGraphInput(
                tuple(reversed(raw.predictions)),
                tuple(reversed(raw.truths)),
                tuple(reversed(raw.candidate_edges)),
                raw.threshold,
            )
        )
        self.assertEqual(
            objective_solver.compare_objectives(original),
            objective_solver.compare_objectives(permuted),
        )

    def test_exactly_six_by_six_is_allowed_and_has_13327_partial_matchings(self):
        predictions = tuple(IntervalNode(f"P{i}", 0, 10, PARTITION) for i in range(6))
        truths = tuple(IntervalNode(f"T{i}", 0, 10, PARTITION) for i in range(6))
        edges = tuple(CandidateEdge(p.node_id, t.node_id, Fraction(1))
                      for p in predictions for t in truths)
        graph = self.build_graph(predictions, truths, edges)
        matchings, _ = objective_solver._enumerate_graph_matchings(graph)
        self.assertEqual(len(matchings), 13327)
        result = objective_solver.solve_maximum_cardinality(graph)
        self.assertEqual(result.selected_cardinality, 6)
        self.assertEqual(result.optimal_matching_count, 720)



    def test_legacy_enumerator_enforces_vertex_cap_before_edge_iteration(self):
        class ExplodingEdges:
            def __contains__(self, identity):
                raise AssertionError("edge iteration began before the size guard")

        with self.assertRaises(MatchingGraphValidationError) as caught:
            objective_solver.all_matchings(ExplodingEdges(), 7, 1)
        self.assertEqual(caught.exception.code, "GRAPH_SIZE_LIMIT_EXCEEDED")
        self.assertEqual(caught.exception.input_path, "predictions")



    def test_internal_graph_enumerator_also_enforces_vertex_cap(self):
        other_partition = ("source-B", "frames", "clock-A", "kill")
        predictions = tuple(IntervalNode(f"P{i}", i * 10, i * 10 + 5, PARTITION)
                            for i in range(7))
        truths = tuple(IntervalNode(f"T{i}", i * 10 + 5, i * 10 + 10, other_partition)
                       for i in range(6))
        graph = self.build_graph(predictions, truths)
        with self.assertRaises(MatchingGraphValidationError) as caught:
            objective_solver._enumerate_graph_matchings(graph)
        self.assertEqual(caught.exception.code, "GRAPH_SIZE_LIMIT_EXCEEDED")
        self.assertEqual(caught.exception.input_path, "predictions")


if __name__ == "__main__":
    unittest.main(verbosity=2)
