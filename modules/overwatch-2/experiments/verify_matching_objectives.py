"""Offline exact-rational oracle for OW2 matching-objective fixtures.

This is an isolated experiment. It does not import or modify the production evaluator.
Run: python verify_matching_objectives.py
"""
from fractions import Fraction
from itertools import combinations
import unittest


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


if __name__ == "__main__":
    unittest.main(verbosity=2)
