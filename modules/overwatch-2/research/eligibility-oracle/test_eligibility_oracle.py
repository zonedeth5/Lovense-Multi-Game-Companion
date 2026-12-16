import itertools
import unittest

from eligibility_oracle import conjunction, eligibility_decision


class EligibilityOracleTests(unittest.TestCase):
    def test_exhaustive_seven_predicate_kleene_conjunction(self):
        values = ("T", "F", "U")
        checked = 0
        for predicates in itertools.product(values, repeat=7):
            result = conjunction(predicates)
            expected = "F" if "F" in predicates else "T" if all(v == "T" for v in predicates) else "U"
            self.assertEqual(result, expected, predicates)
            checked += 1
        self.assertEqual(checked, 2187)

    def test_unknown_denies_operation_without_becoming_false(self):
        decision = eligibility_decision({"identity": "T", "license": "U", "authority": "T"})
        self.assertEqual(decision["eligibility"], "U")
        self.assertFalse(decision["permitted"])
        self.assertEqual(decision["reason"], "INSUFFICIENT_EVIDENCE")

    def test_any_false_predicate_denies_even_when_other_predicates_unknown(self):
        decision = eligibility_decision({"identity": "U", "license": "F", "authority": "T"})
        self.assertEqual(decision["eligibility"], "F")
        self.assertFalse(decision["permitted"])
        self.assertEqual(decision["reason"], "CONTRADICTED")

    def test_all_true_is_the_only_permitted_state(self):
        decision = eligibility_decision({"identity": "T", "license": "T", "authority": "T"})
        self.assertEqual(decision["eligibility"], "T")
        self.assertTrue(decision["permitted"])

    def test_empty_predicate_set_is_rejected(self):
        with self.assertRaises(ValueError):
            conjunction([])

    def test_invalid_or_missing_values_are_rejected_not_coerced(self):
        for predicates in (["T", None], ["T", "TRUE"], ["T", 1]):
            with self.subTest(predicates=predicates), self.assertRaises(ValueError):
                conjunction(predicates)

    def test_predicate_names_must_be_nonempty_strings(self):
        with self.assertRaises(ValueError):
            eligibility_decision({"": "T"})


if __name__ == "__main__":
    unittest.main()
