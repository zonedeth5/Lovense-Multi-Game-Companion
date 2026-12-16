"""Offline exact-rational oracle for OW2 matching-objective fixtures.

This is an isolated experiment. It does not import or modify the production evaluator.
Run: python verify_matching_objectives.py
"""
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
import unittest

MAX_PREDICTION_NODES = 6
MAX_TRUTH_NODES = 6


from matching_graph_input_boundary import (
    MatchingGraphValidationError,
    NormalizedMatchingGraph,
)


def temporal_iou(left, right):
    start = max(left[0], right[0])
    end = min(left[1], right[1])
    intersection = max(0, end - start)
    union = max(left[1], right[1]) - min(left[0], right[0])
    if left[0] >= left[1] or right[0] >= right[1]:
        raise ValueError("intervals must be non-empty and half-open")
    return Fraction(intersection, union)


def admissible_edges(predictions, truths, tau, pred_partitions=None, truth_partitions=None):
    pred_partitions = pred_partitions or [("G", "frames", "clock-A", "kill")] * len(predictions)
    truth_partitions = truth_partitions or [("G", "frames", "clock-A", "kill")] * len(truths)
    edges = {}
    for i, pred in enumerate(predictions):
        for j, truth in enumerate(truths):
            if pred_partitions[i] != truth_partitions[j]:
                continue
            weight = temporal_iou(pred, truth)
            if weight >= tau:
                edges[(i, j)] = weight
    return edges


def all_matchings(edges, prediction_count, truth_count):
    """Enumerate every one-to-one matching, including the empty matching."""
    if prediction_count > MAX_PREDICTION_NODES:
        raise MatchingGraphValidationError(
            "GRAPH_SIZE_LIMIT_EXCEEDED",
            "predictions",
            f"prediction vertex count exceeds the synthetic oracle cap of {MAX_PREDICTION_NODES}",
        )
    if truth_count > MAX_TRUTH_NODES:
        raise MatchingGraphValidationError(
            "GRAPH_SIZE_LIMIT_EXCEEDED",
            "truths",
            f"truth vertex count exceeds the synthetic oracle cap of {MAX_TRUTH_NODES}",
        )
    output = []

    def visit(pred_index, used_truths, selected):
        if pred_index == prediction_count:
            output.append(tuple(selected))
            return
        visit(pred_index + 1, used_truths, selected)
        for truth_index in range(truth_count):
            edge = (pred_index, truth_index)
            if truth_index not in used_truths and edge in edges:
                visit(pred_index + 1, used_truths | {truth_index}, selected + [edge])

    visit(0, set(), [])
    return output


def score(matching, edges):
    return len(matching), sum((edges[edge] for edge in matching), Fraction(0, 1))


def objective_optima(edges, prediction_count, truth_count):
    candidates = all_matchings(edges, prediction_count, truth_count)
    scored = [(matching, *score(matching, edges)) for matching in candidates]
    max_cardinality = max(item[1] for item in scored)
    max_total_iou = max(item[2] for item in scored)
    cardinality_optima = [item for item in scored if item[1] == max_cardinality]
    total_iou_optima = [item for item in scored if item[2] == max_total_iou]
    lexicographic_optima = [
        item for item in cardinality_optima
        if item[2] == max(candidate[2] for candidate in cardinality_optima)
    ]
    return {
        "maximum_cardinality": cardinality_optima,
        "maximum_total_iou": total_iou_optima,
        "lexicographic": lexicographic_optima,
    }


class MatchingObjectiveFixtures(unittest.TestCase):
    def test_counterexample_separates_cardinality_from_total_iou(self):
        predictions = [(100, 200), (30, 130)]
        truths = [(105, 205), (180, 280)]
        edges = admissible_edges(predictions, truths, Fraction(1, 10))
        self.assertEqual(edges, {
            (0, 0): Fraction(19, 21),
            (0, 1): Fraction(1, 9),
            (1, 0): Fraction(1, 7),
        })
        result = objective_optima(edges, 2, 2)
        card = result["maximum_cardinality"]
        total = result["maximum_total_iou"]
        lex = result["lexicographic"]
        self.assertEqual((card[0][1], card[0][2]), (2, Fraction(16, 63)))
        self.assertEqual((total[0][1], total[0][2]), (1, Fraction(19, 21)))
        self.assertEqual((lex[0][1], lex[0][2]), (2, Fraction(16, 63)))
        self.assertEqual(set(card[0][0]), {(0, 1), (1, 0)})
        self.assertEqual(set(total[0][0]), {(0, 0)})

    def test_lexicographic_secondary_iou_resolves_cardinality_tie(self):
        predictions = [(0, 1), (0, 2)]
        truths = [(0, 1), (0, 2)]
        edges = admissible_edges(predictions, truths, Fraction(1, 10))
        result = objective_optima(edges, 2, 2)
        card = result["maximum_cardinality"]
        lex = result["lexicographic"]
        self.assertEqual(len(card), 2)
        self.assertEqual({item[2] for item in card}, {Fraction(1), Fraction(2)})
        self.assertEqual(len(lex), 1)
        self.assertEqual((lex[0][1], lex[0][2]), (2, Fraction(2)))
        self.assertEqual(set(lex[0][0]), {(0, 0), (1, 1)})

    def test_threshold_is_inclusive_at_exact_one_tenth(self):
        self.assertEqual(temporal_iou((0, 9), (8, 10)), Fraction(1, 10))
        edges = admissible_edges([(0, 9)], [(8, 10)], Fraction(1, 10))
        self.assertIn((0, 0), edges)

    def test_partition_mismatch_removes_otherwise_valid_edge(self):
        predictions = [(0, 10)]
        truths = [(0, 10)]
        edges = admissible_edges(
            predictions, truths, Fraction(1, 2),
            pred_partitions=[("G1", "frames", "clock-A", "kill")],
            truth_partitions=[("G2", "frames", "clock-A", "kill")],
        )
        self.assertEqual(edges, {})

    def test_every_selected_matching_is_one_to_one(self):
        predictions = [(0, 10), (0, 10), (0, 10)]
        truths = [(0, 10), (0, 10)]
        edges = admissible_edges(predictions, truths, Fraction(1, 2))
        for matching in all_matchings(edges, len(predictions), len(truths)):
            self.assertEqual(len({i for i, _ in matching}), len(matching))
            self.assertEqual(len({j for _, j in matching}), len(matching))


@dataclass(frozen=True)
class ObjectiveResult:
    objective_name: str
    objective_optimum: tuple[int, Fraction] | int | Fraction
    optimal_matching_count: int
    selected_pairs: tuple[tuple[str, str], ...]
    selected_cardinality: int
    selected_total_iou: Fraction
    unmatched_prediction_ids: tuple[str, ...]
    unmatched_truth_ids: tuple[str, ...]


def _enumerate_graph_matchings(graph: NormalizedMatchingGraph):
    """Enumerate all partial one-to-one matchings from the shared graph."""
    _validate_graph_size(graph)
    weights = {
        (edge.prediction_id, edge.truth_id): edge.iou
        for edge in graph.edges
    }
    output = []

    def visit(prediction_index, used_truth_ids, selected):
        if prediction_index == len(graph.prediction_ids):
            output.append(tuple(selected))
            return

        prediction_id = graph.prediction_ids[prediction_index]
        visit(prediction_index + 1, used_truth_ids, selected)
        for truth_id in graph.truth_ids:
            identity = (prediction_id, truth_id)
            if truth_id not in used_truth_ids and identity in weights:
                visit(
                    prediction_index + 1,
                    used_truth_ids | {truth_id},
                    selected + [identity],
                )

    visit(0, set(), [])
    return tuple(output), weights


def _validate_graph_size(graph: NormalizedMatchingGraph) -> None:
    if len(graph.prediction_ids) > MAX_PREDICTION_NODES:
        raise MatchingGraphValidationError(
            "GRAPH_SIZE_LIMIT_EXCEEDED",
            "predictions",
            f"prediction vertex count exceeds the synthetic oracle cap of {MAX_PREDICTION_NODES}",
        )
    if len(graph.truth_ids) > MAX_TRUTH_NODES:
        raise MatchingGraphValidationError(
            "GRAPH_SIZE_LIMIT_EXCEEDED",
            "truths",
            f"truth vertex count exceeds the synthetic oracle cap of {MAX_TRUTH_NODES}",
        )


def _solve_graph_objective(
    graph: NormalizedMatchingGraph,
    objective_name: str,
) -> ObjectiveResult:
    _validate_graph_size(graph)
    matchings, weights = _enumerate_graph_matchings(graph)
    scored = tuple(
        (
            matching,
            len(matching),
            sum((weights[pair] for pair in matching), Fraction(0, 1)),
        )
        for matching in matchings
    )

    if objective_name == "maximum_cardinality":
        optimum = max(item[1] for item in scored)
        optimal = tuple(item for item in scored if item[1] == optimum)
        objective_optimum = optimum
    elif objective_name == "maximum_total_iou":
        optimum = max(item[2] for item in scored)
        optimal = tuple(item for item in scored if item[2] == optimum)
        objective_optimum = optimum
    elif objective_name == "lexicographic_cardinality_then_iou":
        optimum = max((item[1], item[2]) for item in scored)
        optimal = tuple(
            item for item in scored if (item[1], item[2]) == optimum
        )
        objective_optimum = optimum
    else:
        raise ValueError(f"unsupported matching objective: {objective_name}")

    # This is only a final representative rule among equal primary-objective
    # optima. In particular, MT does not acquire a cardinality secondary goal.
    selected_pairs, selected_cardinality, selected_total_iou = min(
        optimal, key=lambda item: item[0]
    )
    matched_predictions = {prediction_id for prediction_id, _ in selected_pairs}
    matched_truths = {truth_id for _, truth_id in selected_pairs}

    return ObjectiveResult(
        objective_name=objective_name,
        objective_optimum=objective_optimum,
        optimal_matching_count=len(optimal),
        selected_pairs=selected_pairs,
        selected_cardinality=selected_cardinality,
        selected_total_iou=selected_total_iou,
        unmatched_prediction_ids=tuple(
            node_id for node_id in graph.prediction_ids
            if node_id not in matched_predictions
        ),
        unmatched_truth_ids=tuple(
            node_id for node_id in graph.truth_ids
            if node_id not in matched_truths
        ),
    )


def solve_maximum_cardinality(graph: NormalizedMatchingGraph) -> ObjectiveResult:
    return _solve_graph_objective(graph, "maximum_cardinality")


def solve_maximum_total_iou(graph: NormalizedMatchingGraph) -> ObjectiveResult:
    return _solve_graph_objective(graph, "maximum_total_iou")


def solve_lexicographic_cardinality_then_iou(
    graph: NormalizedMatchingGraph,
) -> ObjectiveResult:
    return _solve_graph_objective(graph, "lexicographic_cardinality_then_iou")


def compare_objectives(
    graph: NormalizedMatchingGraph,
) -> tuple[ObjectiveResult, ObjectiveResult, ObjectiveResult]:
    """Run all objective alternatives against the identical graph instance."""
    return (
        solve_maximum_cardinality(graph),
        solve_maximum_total_iou(graph),
        solve_lexicographic_cardinality_then_iou(graph),
    )


if __name__ == "__main__":
    unittest.main(verbosity=2)
