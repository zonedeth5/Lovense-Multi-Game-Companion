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
        duplicate = m.EvidenceReference("ev-a", "other-source", "rev-9", "2026-12-16T00:03:00Z", "CURRENT")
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



    def test_evidence_reference_has_explicit_status_field(self):
        import inspect
        self.assertIn("status", inspect.signature(self.adapter.EvidenceReference).parameters)

    def test_evidence_timestamp_requires_timezone(self):
        m = self.require_adapter()
        with self.assertRaises(ValueError):
            m.EvidenceReference("naive", "source", "rev", "2026-12-16T00:00:00")

    def test_evidence_observed_after_evaluation_is_rejected(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        future = m.EvidenceReference("future", "source-future", "rev-future",
                                     "2026-12-16T00:03:00Z", "CURRENT")
        component = request.components[0]
        changed_predicate = m.replace(component.predicates[0], evidence_ref=future)
        changed_component = m.replace(component, predicates=(changed_predicate, component.predicates[1]))
        changed_request = m.replace(request, components=(changed_component, request.components[1]))
        with self.assertRaises(ValueError):
            m.evaluate_envelope(changed_request, policy)

    def test_component_inventory_rejects_unlisted_extra_component(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        extra = m.ComponentRecord("extra", request.components[0].predicates)
        changed = m.replace(request, components=request.components + (extra,))
        with self.assertRaises(ValueError):
            m.evaluate_envelope(changed, policy)

    def test_result_exposes_binding_digest(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        result = m.evaluate_envelope(request, policy)
        self.assertEqual(len(result.evaluation_digest), 64)

    def test_binding_digest_changes_for_revision_purpose_component_and_evidence_revision(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        base = m.evaluate_envelope(request, policy)
        revision = m.evaluate_envelope(m.replace(request, asset_revision="sha256:other"), policy)
        purpose_policy = m.replace(policy, supported_purpose_ids=frozenset({"research", "research-alt"}))
        purpose_request = m.replace(request, purpose_id="research-alt")
        purpose = m.evaluate_envelope(purpose_request, purpose_policy)
        extra = m.ComponentRecord("extra", request.components[0].predicates)
        expanded_policy = m.replace(policy, required_component_ids=frozenset({"annotation", "image", "extra"}))
        expanded_request = m.replace(request, components=request.components + (extra,))
        component = m.evaluate_envelope(expanded_request, expanded_policy)
        original_ref = request.components[0].predicates[0].evidence_ref
        changed_ref = m.replace(original_ref, evidence_id="ev-a2", source_revision="rev-99")
        original_component = request.components[0]
        changed_predicate = m.replace(original_component.predicates[0], evidence_ref=changed_ref)
        changed_component = m.replace(original_component, predicates=(changed_predicate, original_component.predicates[1]))
        changed_request = m.replace(request, components=(changed_component, request.components[1]))
        evidence = m.evaluate_envelope(changed_request, policy)
        for other in (revision, purpose, component, evidence):
            self.assertNotEqual(base.evaluation_digest, other.evaluation_digest)

    def test_revoked_evidence_cannot_support_true_or_false(self):
        m = self.require_adapter()
        revoked = m.EvidenceReference("revoked", "source", "rev", "2026-12-16T00:00:00Z", "REVOKED")
        with self.assertRaises(ValueError):
            m.PredicateRecord("license", "T", evidence_ref=revoked)

    def test_unknown_applicability_rejects_untyped_evidence_reference(self):
        m = self.require_adapter()
        with self.assertRaises(ValueError):
            m.PredicateRecord("license", "U", applicability="UNKNOWN", evidence_ref="not-an-evidence-reference")

    def test_evaluation_timestamp_requires_explicit_timezone(self):
        m = self.require_adapter()
        with self.assertRaises(ValueError):
            m.replace(self.valid_fixture()[1], evaluated_at="2026-12-16T00:02:00")


    def test_unknown_applicability_rejects_malformed_evidence_reference(self):
        m = self.require_adapter()
        with self.assertRaises(ValueError):
            m.PredicateRecord("license", "U", applicability="UNKNOWN",
                              evidence_ref="not-an-evidence-reference")

    def test_not_applicable_rejects_revoked_evidence(self):
        m = self.require_adapter()
        revoked = m.EvidenceReference("revoked-na", "source", "rev",
                                      "2026-12-16T00:00:00Z", "REVOKED")
        with self.assertRaises(ValueError):
            m.PredicateRecord("license", "T", applicability="NOT_APPLICABLE",
                              not_applicable_reason="not applicable", evidence_ref=revoked)

    def test_binding_digest_changes_when_policy_version_changes(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        base = m.evaluate_envelope(request, policy)
        changed_policy = m.replace(policy, policy_version="policy-8")
        changed_request = m.replace(request, policy_version="policy-8")
        changed = m.evaluate_envelope(changed_request, changed_policy)
        self.assertNotEqual(base.evaluation_digest, changed.evaluation_digest)

    def test_binding_digest_is_stable_under_component_and_predicate_order(self):
        m = self.require_adapter()
        policy, request = self.valid_fixture()
        base = m.evaluate_envelope(request, policy)
        components = []
        for component in reversed(request.components):
            components.append(m.replace(component, predicates=tuple(reversed(component.predicates))))
        reordered = m.replace(request, components=tuple(components))
        result = m.evaluate_envelope(reordered, policy)
        self.assertEqual(base.evaluation_digest, result.evaluation_digest)

if __name__ == "__main__":
    unittest.main()
