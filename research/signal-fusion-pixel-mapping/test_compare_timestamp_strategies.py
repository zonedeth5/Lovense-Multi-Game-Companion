import unittest
from compare_timestamp_strategies import (
    GAMES, SCENARIOS, METHODS, generate_case, seed_for, run, align
)
import random


class TimestampStrategyComparisonTests(unittest.TestCase):
    def test_case_generation_is_salted_and_deterministic(self):
        salt = bytes.fromhex("11" * 32)
        cid = "overwatch_2:nominal:0000"
        a = generate_case(random.Random(seed_for(salt, cid)), "overwatch_2", "nominal", 0)
        b = generate_case(random.Random(seed_for(salt, cid)), "overwatch_2", "nominal", 0)
        self.assertEqual(a, b)
        self.assertNotEqual(seed_for(salt, cid), seed_for(bytes.fromhex("22"*32), cid))

    def test_game_profiles_remain_separate(self):
        salt = bytes.fromhex("33" * 32)
        ow = generate_case(random.Random(seed_for(salt, "ow")), "overwatch_2", "nominal", 0)
        fn = generate_case(random.Random(seed_for(salt, "fn")), "fortnite_zero_build", "nominal", 0)
        self.assertNotEqual(ow["true_offsets"], fn["true_offsets"])
        self.assertEqual(set(GAMES), {"overwatch_2", "fortnite_zero_build"})

    def test_each_strategy_returns_bounded_case_metrics(self):
        salt = bytes.fromhex("44" * 32)
        case = generate_case(random.Random(seed_for(salt, "case")), "fortnite_zero_build", "jitter", 1)
        for method in METHODS:
            result = align(case, method)
            self.assertGreaterEqual(result["correct"], 0)
            self.assertLessEqual(result["correct"], 4)
            self.assertGreaterEqual(result["wrong"], 0)
            self.assertGreaterEqual(result["missed"], 0)

    def test_run_retains_paired_raw_results_and_strata(self):
        result = run("55" * 32, cases_per_stratum=2)
        self.assertEqual(result["evidence_class"], "SIMULATION")
        self.assertEqual(result["games"], list(GAMES))
        self.assertEqual(result["scenarios"], list(SCENARIOS))
        self.assertEqual(set(result["methods"]), set(METHODS))
        expected_cases = len(GAMES) * len(SCENARIOS) * 2
        self.assertEqual(result["methods"]["arrival_time_only"]["cases"], expected_cases)
        self.assertTrue(any("paired_vs_arrival" in row for row in result["raw_case_results"]))
        self.assertTrue(any(row["game"] == "overwatch_2" for row in result["raw_case_results"]))
        self.assertTrue(any(row["game"] == "fortnite_zero_build" for row in result["raw_case_results"]))


if __name__ == "__main__":
    unittest.main()
