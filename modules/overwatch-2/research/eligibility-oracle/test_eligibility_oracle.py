import itertools
import unittest

from eligibility_oracle import conjunction, eligibility_decision


class ExistingEligibilityOracleTests(unittest.TestCase):
    def test_exhaustive_seven_predicate_kleene_conjunction(self):
        values = ("T", "F", "U")
        checked = 0
        for predicates in itertools.product(values, repeat=7):
            result = conjunction(predicates)
            expected = "F" if "F" in predicates else "T" if all(v == "T" for v in predicates) else "U"
            self.assertEqual(result, expected, predicates)
            checked += 1
        self.assertEqual(checked, 2187)

    def test_unknown_denies_without_becoming_false(self):
        decision = eligibility_decision({"identity": "T", "license": "U", "authority": "T"})
        self.assertEqual(decision["eligibility"], "U")
        self.assertFalse(decision["all_supplied_predicates_true"])

    def test_false_dominates_unknown(self):
        decision = eligibility_decision({"identity": "U", "license": "F", "authority": "T"})
        self.assertEqual(decision["eligibility"], "F")

    def test_all_true_only_marks_supplied_predicates_true(self):
        decision = eligibility_decision({"identity": "T", "license": "T"})
        self.assertTrue(decision["all_supplied_predicates_true"])

    def test_empty_predicates_rejected(self):
        with self.assertRaises(ValueError):
            conjunction([])

    def test_invalid_states_rejected(self):
        for predicates in (["T", None], ["T", "TRUE"], ["T", 1]):
            with self.subTest(predicates=predicates), self.assertRaises(ValueError):
                conjunction(predicates)

    def test_empty_name_rejected(self):
        with self.assertRaises(ValueError):
            eligibility_decision({"": "T"})


class PrimitiveHardeningTests(unittest.TestCase):
    def test_scalar_string_rejected(self):
        with self.assertRaises(ValueError):
            conjunction("T")

    def test_scalar_bytes_rejected(self):
        with self.assertRaises(ValueError):
            conjunction(b"T")

    def test_non_iterable_rejected_as_value_error(self):
        with self.assertRaises(ValueError):
            conjunction(None)

    def test_generator_supported(self):
        self.assertEqual(conjunction(value for value in ("T", "U")), "U")

    def test_result_does_not_claim_authorization(self):
        result = eligibility_decision({"license": "T", "authority": "T"})
        self.assertNotIn("permitted", result)
        self.assertEqual(result["authorization"], "NOT_EVALUATED")
        self.assertTrue(result["all_supplied_predicates_true"])


if __name__ == "__main__":
    unittest.main()
