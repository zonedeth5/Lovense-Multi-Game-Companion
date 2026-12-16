"""Contract tests for the additive synthetic eligibility-envelope v2 adapter."""
import dataclasses
import unittest

import eligibility_envelope_v2 as m


GLOBAL_NAMES = (
    "asset_identity",
    "platform_permission",
    "privacy_subject_constraints",
    "retention_deletion",
    "purpose_scope",
)
COMPONENT_NAMES = ("license_permission", "grantor_authority")
STAMP = "2026-12-16T00:00:00Z"


def evidence(key, status="CURRENT"):
    return m.EvidenceReference(
        evidence_id=f"ev-{key}",
        source_id=f"synthetic-source-{key}",
        source_revision="fixture-r1",
        observed_at=STAMP,
        status=status,
    )


def predicate(name, state="T", key=None, applicability="APPLICABLE", reason=None):
    refs = () if key is None else (evidence(key),)
    return m.PredicateInput(
        predicate_name=name,
        state=state,
        applicability=applicability,
        not_applicable_reason=reason,
        evidence_references=refs,
    )


def fixture():
    globals_ = tuple(predicate(name, key=f"g-{name}") for name in GLOBAL_NAMES)
    components = tuple(
        m.ComponentInput(
            component_id=component_id,
            predicates=tuple(
                predicate(name, key=f"{component_id}-{name}")
                for name in COMPONENT_NAMES
            ),
        )
        for component_id in ("component-a", "component-b")
    )
    return m.EnvelopeRequest(
        asset_id="synthetic-asset",
        asset_revision="revision-1",
        purpose_id="offline-research",
        global_predicates=globals_,
        components=components,
        evaluated_at=STAMP,
    )


class EligibilityEnvelopeV2ContractTests(unittest.TestCase):
    def test_package_owned_predicate_baseline_is_exact(self):
        self.assertEqual(tuple(m.GLOBAL_PREDICATE_NAMES), GLOBAL_NAMES)
        self.assertEqual(tuple(m.COMPONENT_PREDICATE_NAMES), COMPONENT_NAMES)

    def test_complete_atomic_inventory_has_five_plus_two_per_component(self):
        result = m.evaluate_envelope_v2(fixture())
        self.assertEqual(len(result.predicate_evaluations), 9)
        keys = {(x.scope, x.scope_id, x.predicate_name) for x in result.predicate_evaluations}
        self.assertEqual(len(keys), 9)
        self.assertEqual(
            {x.predicate_name for x in result.predicate_evaluations if x.scope == "global"},
            set(GLOBAL_NAMES),
        )
        for component_id in ("component-a", "component-b"):
            self.assertEqual(
                {x.predicate_name for x in result.predicate_evaluations
                 if x.scope == "component" and x.scope_id == component_id},
                set(COMPONENT_NAMES),
            )

    def test_missing_extra_duplicate_and_empty_records_are_rejected(self):
        request = fixture()
        with self.assertRaises(ValueError):
            m.evaluate_envelope_v2(dataclasses.replace(
                request, global_predicates=request.global_predicates[:-1]
            ))
        with self.assertRaises(ValueError):
            m.evaluate_envelope_v2(dataclasses.replace(
                request, global_predicates=request.global_predicates + (
                    predicate("unexpected_global", key="extra"),
                )
            ))
        with self.assertRaises(ValueError):
            m.evaluate_envelope_v2(dataclasses.replace(
                request, global_predicates=request.global_predicates + (request.global_predicates[0],)
            ))
        component = request.components[0]
        with self.assertRaises(ValueError):
            m.evaluate_envelope_v2(dataclasses.replace(
                request, components=(dataclasses.replace(component, predicates=()), request.components[1])
            ))
        with self.assertRaises(ValueError):
            m.evaluate_envelope_v2(dataclasses.replace(
                request,
                components=(dataclasses.replace(
                    component, predicates=component.predicates[:-1]
                ), request.components[1]),
            ))

    def test_atomic_records_keep_scope_and_exact_evidence_association(self):
        result = m.evaluate_envelope_v2(fixture())
        by_key = {(x.scope, x.scope_id, x.predicate_name): x for x in result.predicate_evaluations}
        global_eval = by_key[("global", "global", "asset_identity")]
        self.assertEqual(tuple(global_eval.evidence_references), (evidence("g-asset_identity"),))
        component_eval = by_key[("component", "component-b", "grantor_authority")]
        self.assertEqual(
            tuple(component_eval.evidence_references),
            (evidence("component-b-grantor_authority"),),
        )

    def test_content_aggregate_is_recomputed_from_atomic_records(self):
        result = m.evaluate_envelope_v2(fixture())
        states = tuple(x.state for x in result.predicate_evaluations)
        expected = "F" if "F" in states else ("T" if all(x == "T" for x in states) else "U")
        self.assertEqual(result.content_eligibility, expected)

    def test_not_applicable_never_becomes_true_from_caller_reason_or_current_label(self):
        request = fixture()
        first = dataclasses.replace(
            request.global_predicates[0],
            state="T",
            applicability="NOT_APPLICABLE",
            not_applicable_reason="synthetic caller assertion",
            evidence_references=(evidence("na", "CURRENT"),),
        )
        changed = dataclasses.replace(
            request, global_predicates=(first,) + request.global_predicates[1:]
        )
        result = m.evaluate_envelope_v2(changed)
        atomic = next(x for x in result.predicate_evaluations if x.predicate_name == "asset_identity")
        self.assertEqual(atomic.state, "U")
        self.assertEqual(result.content_eligibility, "U")

    def test_all_unprovisioned_trust_gates_remain_unknown_and_no_authorization(self):
        result = m.evaluate_envelope_v2(fixture())
        for field in (
            "policy_authenticity",
            "inventory_authenticity",
            "inventory_completeness",
            "subject_binding",
        ):
            self.assertEqual(getattr(result, field), "U")
        self.assertEqual(result.trusted_eligibility, "U")
        self.assertEqual(result.authorization, "NOT_EVALUATED")

    def test_public_request_has_no_caller_trust_or_policy_injection_fields(self):
        fields = {field.name for field in dataclasses.fields(m.EnvelopeRequest)}
        self.assertFalse(fields.intersection({
            "policy", "trust_states", "inventory_complete", "resolver",
            "policy_authenticity", "inventory_authenticity", "subject_binding",
        }))

    def test_digest_is_order_independent_and_binds_semantic_inputs(self):
        request = fixture()
        baseline = m.evaluate_envelope_v2(request).evaluation_digest
        reversed_request = dataclasses.replace(
            request,
            global_predicates=tuple(reversed(request.global_predicates)),
            components=tuple(
                dataclasses.replace(c, predicates=tuple(reversed(c.predicates)))
                for c in reversed(request.components)
            ),
        )
        self.assertEqual(
            baseline, m.evaluate_envelope_v2(reversed_request).evaluation_digest
        )
        changed_revision = dataclasses.replace(request, asset_revision="revision-2")
        self.assertNotEqual(
            baseline, m.evaluate_envelope_v2(changed_revision).evaluation_digest
        )
        changed_purpose = dataclasses.replace(request, purpose_id="different-purpose")
        self.assertNotEqual(
            baseline, m.evaluate_envelope_v2(changed_purpose).evaluation_digest
        )
        changed_predicate = dataclasses.replace(
            request.global_predicates[0], state="F"
        )
        changed_state = dataclasses.replace(
            request,
            global_predicates=(changed_predicate,) + request.global_predicates[1:],
        )
        self.assertNotEqual(
            baseline, m.evaluate_envelope_v2(changed_state).evaluation_digest
        )
        changed_evidence = dataclasses.replace(
            request.global_predicates[0],
            evidence_references=(evidence("mutated-evidence"),),
        )
        changed_binding = dataclasses.replace(
            request,
            global_predicates=(changed_evidence,) + request.global_predicates[1:],
        )
        self.assertNotEqual(
            baseline, m.evaluate_envelope_v2(changed_binding).evaluation_digest
        )


    def test_digest_is_invariant_to_evidence_reference_order(self):
        request = fixture()
        multi_ref_predicate = dataclasses.replace(
            request.global_predicates[0],
            evidence_references=(evidence("ref-z"), evidence("ref-a")),
        )
        with_refs = dataclasses.replace(
            request,
            global_predicates=(multi_ref_predicate,) + request.global_predicates[1:],
        )
        reversed_refs = dataclasses.replace(
            multi_ref_predicate,
            evidence_references=tuple(reversed(multi_ref_predicate.evidence_references)),
        )
        reversed_request = dataclasses.replace(
            request,
            global_predicates=(reversed_refs,) + request.global_predicates[1:],
        )
        self.assertEqual(
            m.evaluate_envelope_v2(with_refs).evaluation_digest,
            m.evaluate_envelope_v2(reversed_request).evaluation_digest,
        )

    def test_digest_binds_component_identity(self):
        request = fixture()
        baseline = m.evaluate_envelope_v2(request).evaluation_digest
        renamed = dataclasses.replace(request.components[0], component_id="component-renamed")
        changed = dataclasses.replace(
            request, components=(renamed, request.components[1])
        )
        self.assertNotEqual(
            baseline, m.evaluate_envelope_v2(changed).evaluation_digest
        )


if __name__ == "__main__":
    unittest.main()
