from __future__ import annotations

import itertools
import unittest

from asset_eligibility_oracle import (
    PREDICATES,
    TRUTH_VALUES,
    evaluate_asset_purpose_gate,
    kleene_and,
    resolve_not_applicable,
)


class AssetEligibilityOracleTests(unittest.TestCase):
    def test_exhaustive_seven_predicate_truth_space(self):
        checked = 0
        for values in itertools.product(TRUTH_VALUES, repeat=len(PREDICATES)):
            predicates = dict(zip(PREDICATES, values))
            result = evaluate_asset_purpose_gate(predicates)
            expected = "F" if "F" in values else ("T" if all(v == "T" for v in values) else "U")
            self.assertEqual(result["aggregate"], expected, predicates)
            checked += 1
        self.assertEqual(checked, 3 ** 7)
        self.assertEqual(checked, 2187)

    def test_only_all_true_returns_predicate_gate_pass(self):
        values = {name: "T" for name in PREDICATES}
        result = evaluate_asset_purpose_gate(values)
        self.assertEqual(result["aggregate"], "T")
        self.assertEqual(result["gate_status"], "PREDICATE_GATE_PASS")
        self.assertFalse(result["permission_granted"])

    def test_any_false_vetoes_even_when_other_predicates_are_unknown(self):
        values = {name: "U" for name in PREDICATES}
        values["platform_access"] = "F"
        result = evaluate_asset_purpose_gate(values)
        self.assertEqual(result["aggregate"], "F")
        self.assertEqual(result["gate_status"], "BLOCKED")
        self.assertIn("platform_access", result["false_predicates"])
        self.assertEqual(len(result["unknown_predicates"]), 6)

    def test_unknown_never_becomes_true(self):
        all_true = {name: "T" for name in PREDICATES}
        for name in PREDICATES:
            mutated = dict(all_true)
            mutated[name] = "U"
            self.assertNotEqual(evaluate_asset_purpose_gate(mutated)["aggregate"], "T")

    def test_input_order_does_not_change_aggregate(self):
        base = dict(zip(PREDICATES, ("T", "U", "T", "T", "F", "U", "T")))
        expected = evaluate_asset_purpose_gate(base)["aggregate"]
        reversed_items = dict(reversed(list(base.items())))
        self.assertEqual(evaluate_asset_purpose_gate(reversed_items)["aggregate"], expected)

    def test_missing_predicate_is_unknown_not_true(self):
        partial = {name: "T" for name in PREDICATES[:-1]}
        result = evaluate_asset_purpose_gate(partial)
        self.assertEqual(result["aggregate"], "U")
        self.assertEqual(result["predicate_values"][PREDICATES[-1]], "U")
        self.assertIn(PREDICATES[-1], result["unknown_predicates"])

    def test_invalid_truth_value_is_rejected(self):
        values = {name: "T" for name in PREDICATES}
        values["retention_deletion"] = "MAYBE"
        with self.assertRaises(ValueError):
            evaluate_asset_purpose_gate(values)

    def test_misspelled_or_unexpected_predicate_is_rejected(self):
        values = {name: "T" for name in PREDICATES}
        values["retention"] = "T"
        with self.assertRaises(ValueError):
            evaluate_asset_purpose_gate(values)

    def test_empty_conjunction_is_rejected(self):
        with self.assertRaises(ValueError):
            kleene_and([])

    def test_justified_not_applicable_maps_to_true(self):
        self.assertEqual(
            resolve_not_applicable(
                marked_not_applicable=True,
                reason="This asset revision contains no executable code component.",
                evidence_ref="synthetic-evidence://component-inventory/1",
            ),
            "T",
        )

    def test_unjustified_not_applicable_remains_unknown(self):
        self.assertEqual(
            resolve_not_applicable(
                marked_not_applicable=True,
                reason="",
                evidence_ref=None,
            ),
            "U",
        )

    def test_not_applicable_resolver_requires_explicit_flag(self):
        with self.assertRaises(ValueError):
            resolve_not_applicable(
                marked_not_applicable=False,
                reason="reason",
                evidence_ref="synthetic-evidence://1",
            )

    def test_false_unknown_and_true_remain_distinguishable_in_report(self):
        result = evaluate_asset_purpose_gate(
            {
                "asset_identity": "T",
                "component_license_scope": "T",
                "grantor_authority": "U",
                "platform_access": "F",
                "privacy_publicity": "T",
                "retention_deletion": "U",
                "purpose_compatibility": "T",
            }
        )
        self.assertEqual(result["aggregate"], "F")
        self.assertEqual(result["false_predicates"], ["platform_access"])
        self.assertEqual(result["unknown_predicates"], ["grantor_authority", "retention_deletion"])
        self.assertFalse(result["permission_granted"])

    def test_no_permission_claim_for_all_true(self):
        result = evaluate_asset_purpose_gate({name: "T" for name in PREDICATES})
        self.assertFalse(result["permission_granted"])
        self.assertIn("not legal clearance", result["disclaimer"])
        self.assertIn("device actuation", result["disclaimer"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
