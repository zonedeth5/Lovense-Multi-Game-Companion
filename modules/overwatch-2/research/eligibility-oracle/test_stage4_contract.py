import itertools
import unittest
from dataclasses import fields

import eligibility_envelope as m
from eligibility_oracle import conjunction


class Stage4ContractTests(unittest.TestCase):
    def valid_fixture(self):
        policy = m.EnvelopePolicy(
            schema_version="schema-1",
            policy_version="policy-7",
            supported_purpose_ids=frozenset({"research"}),
            required_component_ids=frozenset({"annotation", "image"}),
            required_predicate_names=frozenset({"license", "authority"}),
        )
        evidence_a = m.EvidenceReference("ev-a", "source-a", "rev-3", "2026-12-16T00:00:00Z", "CURRENT")
        evidence_b = m.EvidenceReference("ev-b", "source-b", "rev-2", "2026-12-16T00:01:00Z", "CURRENT")
        components = (
            m.ComponentRecord("annotation", (
                m.PredicateRecord("license", "T", evidence_ref=evidence_a),
                m.PredicateRecord("authority", "T", evidence_ref=evidence_b),
            )),
            m.ComponentRecord("image", (
                m.PredicateRecord("license", "T", evidence_ref=evidence_a),
                m.PredicateRecord("authority", "T", evidence_ref=evidence_b),
            )),
        )
        request = m.EligibilityEnvelope(
            asset_id="asset-1", asset_revision="sha256:abc", purpose_id="research",
            components=components, schema_version="schema-1", policy_version="policy-7",
            evaluated_at="2026-12-16T00:02:00Z",
        )
        return policy, request

    # Expected RED: the current envelope still has one predicate set replicated
    # across components; the Stage 3 contract requires a separate global set.
    def test_policy_separates_global_and_component_predicate_sets(self):
        names = set(m.EnvelopePolicy.__dataclass_fields__)
        self.assertIn("required_global_predicate_names", names)
        self.assertIn("required_component_predicate_names", names)
        self.assertNotIn("required_predicate_names", names)

    # Expected RED: global records are absent from the current request model.
    def test_envelope_carries_global_predicate_records(self):
        names = set(m.EligibilityEnvelope.__dataclass_fields__)
        self.assertIn("global_predicates", names)

    # Expected RED: current result reports only aggregate + evidence index.
    def test_result_preserves_atomic_predicate_evaluations(self):
        names = set(m.EligibilityEnvelopeResult.__dataclass_fields__)
        self.assertIn("predicate_evaluations", names)

    # Expected RED: policy and inventory trust/completeness are not represented.
    def test_result_separates_content_eligibility_from_trust_gates(self):
        names = set(m.EligibilityEnvelopeResult.__dataclass_fields__)
        required = {
            "content_eligibility",
            "trusted_eligibility",
            "policy_authenticity",
            "inventory_authenticity",
            "inventory_completeness",
            "subject_binding",
        }
        self.assertTrue(required.issubset(names), f"missing trust/result fields: {sorted(required - names)}")

    # Expected RED: atomic result item type must preserve evidence association,
    # not merely a deduplicated evidence list.
    def test_atomic_evaluation_type_preserves_scope_state_and_evidence(self):
        self.assertTrue(hasattr(m, "PredicateEvaluation"), "PredicateEvaluation record type is missing")
        names = {f.name for f in fields(m.PredicateEvaluation)}
        required = {
            "scope", "scope_id", "predicate_name", "state",
            "applicability", "not_applicable_reason", "evidence_reference",
        }
        self.assertTrue(required.issubset(names), f"missing atomic fields: {sorted(required - names)}")

    # Existing hardening checks — expected GREEN against current branch.
    def test_timezone_naive_evidence_is_rejected(self):
        with self.assertRaises(ValueError):
            m.EvidenceReference("naive", "source", "rev", "2026-12-16T00:00:00")

    def test_future_evidence_is_rejected(self):
        policy, request = self.valid_fixture()
        future = m.EvidenceReference("future", "source-future", "rev-future",
                                     "2026-12-16T00:03:00Z", "CURRENT")
        component = request.components[0]
        changed_predicate = m.replace(component.predicates[0], evidence_ref=future)
        changed_component = m.replace(component, predicates=(changed_predicate, component.predicates[1]))
        changed_request = m.replace(request, components=(changed_component, request.components[1]))
        with self.assertRaises(ValueError):
            m.evaluate_envelope(changed_request, policy)

    def test_unknown_applicability_rejects_malformed_reference(self):
        with self.assertRaises(ValueError):
            m.PredicateRecord("license", "U", applicability="UNKNOWN",
                              evidence_ref="not-an-evidence-reference")

    def test_empty_component_inventory_is_rejected(self):
        policy, request = self.valid_fixture()
        with self.assertRaises(ValueError):
            m.replace(request, components=())

    def test_authorization_remains_not_evaluated(self):
        policy, request = self.valid_fixture()
        result = m.evaluate_envelope(request, policy)
        self.assertEqual(result.authorization, "NOT_EVALUATED")

    # Non-vacuous mutation test: each changed input is actually evaluated and
    # the returned digest is compared with the unchanged request.
    def test_binding_digest_changes_for_each_real_input_mutation(self):
        policy, request = self.valid_fixture()
        base = m.evaluate_envelope(request, policy)

        changed_revision = m.evaluate_envelope(
            m.replace(request, asset_revision="sha256:other"), policy
        )

        expanded_purpose_policy = m.replace(
            policy, supported_purpose_ids=frozenset({"research", "research-alt"})
        )
        changed_purpose = m.evaluate_envelope(
            m.replace(request, purpose_id="research-alt"), expanded_purpose_policy
        )

        extra = m.ComponentRecord("extra", request.components[0].predicates)
        expanded_policy = m.replace(
            policy, required_component_ids=frozenset({"annotation", "image", "extra"})
        )
        changed_components = m.evaluate_envelope(
            m.replace(request, components=request.components + (extra,)), expanded_policy
        )

        original_ref = request.components[0].predicates[0].evidence_ref
        changed_ref = m.replace(original_ref, evidence_id="ev-a2", source_revision="rev-99")
        first_component = request.components[0]
        changed_predicate = m.replace(first_component.predicates[0], evidence_ref=changed_ref)
        changed_component = m.replace(
            first_component,
            predicates=(changed_predicate, first_component.predicates[1]),
        )
        changed_evidence = m.evaluate_envelope(
            m.replace(request, components=(changed_component, request.components[1])), policy
        )

        for changed in (changed_revision, changed_purpose, changed_components, changed_evidence):
            self.assertNotEqual(base.evaluation_digest, changed.evaluation_digest)

    def test_digest_is_stable_under_component_and_predicate_permutation(self):
        policy, request = self.valid_fixture()
        base = m.evaluate_envelope(request, policy)
        reversed_components = tuple(
            m.replace(c, predicates=tuple(reversed(c.predicates)))
            for c in reversed(request.components)
        )
        reordered = m.evaluate_envelope(
            m.replace(request, components=reversed_components), policy
        )
        self.assertEqual(base.evaluation_digest, reordered.evaluation_digest)

    def test_strong_kleene_primitive_exhaustive_seven_atoms(self):
        for states in itertools.product(("T", "F", "U"), repeat=7):
            expected = "F" if "F" in states else ("T" if all(x == "T" for x in states) else "U")
            self.assertEqual(conjunction(states), expected, states)


if __name__ == "__main__":
    unittest.main()
