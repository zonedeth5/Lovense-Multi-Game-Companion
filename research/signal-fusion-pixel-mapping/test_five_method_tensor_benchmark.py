import unittest

from five_method_tensor_benchmark import (
    GAMES, METHODS, common_modalities, decide, evaluate, score_candidates,
)


class FiveMethodTensorBenchmarkTests(unittest.TestCase):
    def test_common_evidence_is_intersection_not_union(self):
        evidence = {
            "event_A": {"screen": 0.9, "audio": 0.8, "video": None},
            "event_B": {"screen": 0.2, "audio": None, "video": 0.9},
        }
        self.assertEqual(["screen"], common_modalities(evidence))

    def test_empty_common_basis_abstains_for_every_method(self):
        evidence = {
            "event_A": {"screen": 0.9, "audio": None},
            "event_B": {"screen": None, "audio": 0.9},
        }
        for method in METHODS:
            self.assertEqual({}, score_candidates(evidence, method))
            self.assertIsNone(decide(score_candidates(evidence, method)))

    def test_all_methods_score_candidates_on_same_common_basis(self):
        evidence = {
            "event_A": {"screen": 0.91, "audio": 0.84, "video": 0.92},
            "event_B": {"screen": 0.12, "audio": 0.10, "video": 0.08},
        }
        for method in METHODS:
            scores = score_candidates(evidence, method)
            self.assertEqual({"event_A", "event_B"}, set(scores))
            self.assertTrue(all(0.0 <= value <= 1.0 for value in scores.values()))

    def test_cp_rank_one_consensus_does_not_exceed_arithmetic_mean(self):
        evidence = {
            "event_A": {"screen": 0.9, "audio": 0.1},
            "event_B": {"screen": 0.2, "audio": 0.2},
        }
        cp = score_candidates(evidence, "cp_rank1_consensus")["event_A"]
        weighted = score_candidates(evidence, "weighted_common")["event_A"]
        self.assertLessEqual(cp, weighted)

    def test_outer_product_penalizes_disagreement(self):
        evidence = {
            "event_A": {"screen": 0.9, "audio": 0.1},
            "event_B": {"screen": 0.2, "audio": 0.2},
        }
        additive = score_candidates(evidence, "weighted_common")["event_A"]
        interaction = score_candidates(evidence, "outer_product_interaction")["event_A"]
        self.assertLess(interaction, additive)

    def test_salted_runs_are_reproducible_and_change_with_salt(self):
        salt_a = "11" * 32
        salt_b = "22" * 32
        first = evaluate(salt_a, cases_per_scenario=2)
        repeat = evaluate(salt_a, cases_per_scenario=2)
        changed = evaluate(salt_b, cases_per_scenario=2)
        self.assertEqual(first["raw_case_results"], repeat["raw_case_results"])
        self.assertNotEqual(first["salt_commitment_sha256"], changed["salt_commitment_sha256"])
        self.assertEqual(2 * 7 * len(GAMES) * len(METHODS), len(first["raw_case_results"]))
        self.assertIn("outer_product_interaction", first["paired_vs_weighted_common"])
        self.assertIn("normal_95_ci", first["paired_vs_weighted_common"]["outer_product_interaction"]["correct_accepted_delta"])

    def test_per_game_and_scenario_counts_are_retained(self):
        result = evaluate("33" * 32, cases_per_scenario=1)
        expected_cases = len(GAMES) * 7
        for method in METHODS:
            counts = result["methods"][method]
            self.assertEqual(expected_cases, counts["cases"])
            self.assertIn("overwatch_2:nominal:cases", counts)
            self.assertIn("fortnite_zero_build:domain_shift:wrong", counts)
            for game in GAMES:
                for scenario in ("nominal", "correlated", "missing", "noise",
                                 "contradiction", "stale", "domain_shift"):
                    self.assertEqual(1, counts[f"{game}:{scenario}:cases"])


if __name__ == "__main__":
    unittest.main()
