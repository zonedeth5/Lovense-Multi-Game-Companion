import importlib.util
import pathlib
import sys
import unittest

MODULE_PATH = pathlib.Path(__file__).with_name("eligibility_envelope.py")


def load_adapter():
    if not MODULE_PATH.exists():
        return None
    spec = importlib.util.spec_from_file_location("eligibility_envelope", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class TypedEnvelopeContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.adapter = load_adapter()

    def require_adapter(self):
        self.assertIsNotNone(self.adapter, "typed envelope adapter is not implemented")
        return self.adapter

    def valid_fixture(self):
        m = self.require_adapter()
        policy = m.EnvelopePolicy(
            schema_version="schema-1",
            policy_version="policy-7",
            supported_purpose_ids=frozenset({"research"}),
            required_component_ids=frozenset({"annotation", "image"}),
            required_predicate_names=frozenset({"license", "authority"}),
        )
        evidence_a = m.EvidenceReference("ev-a", "source-a", "rev-3", "2026-12-16T00:00:00Z")
        evidence_b = m.EvidenceReference("ev-b", "source-b", "rev-2", "2026-12-16T00:01:00Z")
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

    def test_valid_request_returns_bound_non_authorizing_result(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        result = m.evaluate_envelope(request, policy)
        self.assertEqual(result.asset_id, "asset-1")
        self.assertEqual(result.asset_revision, "sha256:abc")
        self.assertEqual(result.purpose_id, "research")
        self.assertEqual(result.component_ids, ("annotation", "image"))
        self.assertEqual(result.schema_version, "schema-1")
        self.assertEqual(result.policy_version, "policy-7")
        self.assertEqual(result.eligibility, "T")
        self.assertEqual(result.authorization, "NOT_EVALUATED")
        self.assertEqual(set(result.evidence_ids), {"ev-a", "ev-b"})

    def test_rejects_unsupported_purpose(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        bad = m.replace(request, purpose_id="production")
        with self.assertRaises(ValueError):
            m.evaluate_envelope(bad, policy)

    def test_rejects_missing_required_component(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        bad = m.replace(request, components=request.components[:1])
        with self.assertRaises(ValueError):
            m.evaluate_envelope(bad, policy)

    def test_rejects_duplicate_component_ids(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        bad = m.replace(request, components=request.components + (request.components[0],))
        with self.assertRaises(ValueError):
            m.evaluate_envelope(bad, policy)

    def test_rejects_missing_required_predicate(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        component = m.replace(request.components[0], predicates=request.components[0].predicates[:1])
        bad = m.replace(request, components=(component, request.components[1]))
        with self.assertRaises(ValueError):
            m.evaluate_envelope(bad, policy)

    def test_rejects_duplicate_predicate_names(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        c = request.components[0]
        bad_c = m.replace(c, predicates=c.predicates + (c.predicates[0],))
        bad = m.replace(request, components=(bad_c, request.components[1]))
        with self.assertRaises(ValueError):
            m.evaluate_envelope(bad, policy)

    def test_rejects_true_or_false_without_evidence_reference(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        c = request.components[0]
        with self.assertRaises(ValueError):
            m.replace(c.predicates[0], evidence_ref=None)

    def test_not_applicable_requires_reason_and_evidence(self):
        m = self.require_adapter()
        with self.assertRaises(ValueError):
            m.PredicateRecord("license", "T", applicability="NOT_APPLICABLE")

    def test_evidence_backed_not_applicable_maps_to_true(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        c = request.components[0]
        na = m.PredicateRecord("license", "T", applicability="NOT_APPLICABLE",
                               not_applicable_reason="component excludes licensed material",
                               evidence_ref=request.components[0].predicates[0].evidence_ref)
        good_c = m.replace(c, predicates=(na,) + c.predicates[1:])
        good = m.replace(request, components=(good_c, request.components[1]))
        result = m.evaluate_envelope(good, policy)
        self.assertEqual(result.eligibility, "T")

    def test_unknown_applicability_remains_unknown(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        c = request.components[0]
        unknown = m.PredicateRecord("license", "U", applicability="UNKNOWN")
        changed = m.replace(c, predicates=(unknown,) + c.predicates[1:])
        req = m.replace(request, components=(changed, request.components[1]))
        result = m.evaluate_envelope(req, policy)
        self.assertEqual(result.eligibility, "U")

    def test_rejects_asset_revision_or_policy_version_mismatch(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        result = m.evaluate_envelope(request, policy)
        changed_revision = m.evaluate_envelope(
            m.replace(request, asset_revision="sha256:other"), policy
        )
        self.assertNotEqual(result.asset_revision, changed_revision.asset_revision)
        self.assertEqual(changed_revision.asset_revision, "sha256:other")
        with self.assertRaises(ValueError):
            m.evaluate_envelope(m.replace(request, policy_version="policy-old"), policy)

    def test_rejects_invalid_or_duplicate_evidence_identifiers(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        c = request.components[0]
        duplicate = m.EvidenceReference("ev-a", "other-source", "rev-9", "2026-12-16T00:03:00Z")
        bad_p = m.replace(c.predicates[1], evidence_ref=duplicate)
        bad_c = m.replace(c, predicates=(c.predicates[0], bad_p))
        bad = m.replace(request, components=(bad_c, request.components[1]))
        with self.assertRaises(ValueError):
            m.evaluate_envelope(bad, policy)

    def test_result_changes_when_revision_purpose_or_component_set_changes(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        result = m.evaluate_envelope(request, policy)
        self.assertNotEqual(result.asset_revision, "sha256:other")
        self.assertNotEqual(result.purpose_id, "production")
        self.assertNotEqual(set(result.component_ids), {"annotation"})

    def test_policy_rejects_scalar_string_as_identifier_set(self):
        m = self.require_adapter()
        with self.assertRaises(ValueError):
            m.EnvelopePolicy("schema-1", "policy-7", "research", frozenset({"image"}), frozenset({"license"}))

    def test_rejects_non_string_predicate_state_cleanly(self):
        m = self.require_adapter()
        with self.assertRaises(ValueError):
            m.PredicateRecord("license", ["T"])


if __name__ == "__main__":
    unittest.main()
