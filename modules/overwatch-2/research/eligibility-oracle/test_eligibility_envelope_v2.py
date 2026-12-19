"""Contract tests for the additive synthetic eligibility-envelope v2 adapter."""
import dataclasses
import json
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



    def test_returned_atomic_evaluations_have_canonical_order(self):
        request = fixture()
        reversed_request = dataclasses.replace(
            request,
            global_predicates=tuple(reversed(request.global_predicates)),
            components=tuple(
                dataclasses.replace(c, predicates=tuple(reversed(c.predicates)))
                for c in reversed(request.components)
            ),
        )
        first = m.evaluate_envelope_v2(request).predicate_evaluations
        second = m.evaluate_envelope_v2(reversed_request).predicate_evaluations
        self.assertEqual(first, second)
        self.assertEqual(
            tuple((x.scope, x.scope_id, x.predicate_name) for x in first),
            tuple(sorted((x.scope, x.scope_id, x.predicate_name) for x in first)),
        )

    def test_revoked_or_unknown_evidence_cannot_support_tf_predicates(self):
        request = fixture()
        for status in ("REVOKED", "UNKNOWN"):
            with self.subTest(status=status):
                original = request.global_predicates[0]
                changed = dataclasses.replace(
                    original,
                    evidence_references=(evidence("status-" + status, status),),
                )
                candidate = dataclasses.replace(
                    request,
                    global_predicates=(changed,) + request.global_predicates[1:],
                )
                with self.assertRaises(ValueError):
                    m.evaluate_envelope_v2(candidate)

    def test_future_evidence_is_rejected(self):
        request = fixture()
        future_ref = dataclasses.replace(
            evidence("future"),
            observed_at="2026-12-16T00:00:01Z",
        )
        changed = dataclasses.replace(
            request.global_predicates[0],
            evidence_references=(future_ref,),
        )
        candidate = dataclasses.replace(
            request,
            global_predicates=(changed,) + request.global_predicates[1:],
        )
        with self.assertRaises(ValueError):
            m.evaluate_envelope_v2(candidate)

    def test_equivalent_timestamp_offsets_have_equal_digests(self):
        request = fixture()
        shifted_refs = tuple(
            dataclasses.replace(
                p,
                evidence_references=tuple(
                    dataclasses.replace(ref, observed_at="2026-12-16T05:00:00+05:00")
                    for ref in p.evidence_references
                ),
            )
            for p in request.global_predicates
        )
        shifted_components = tuple(
            dataclasses.replace(
                component,
                predicates=tuple(
                    dataclasses.replace(
                        p,
                        evidence_references=tuple(
                            dataclasses.replace(ref, observed_at="2026-12-16T05:00:00+05:00")
                            for ref in p.evidence_references
                        ),
                    )
                    for p in component.predicates
                ),
            )
            for component in request.components
        )
        shifted = dataclasses.replace(
            request,
            global_predicates=shifted_refs,
            components=shifted_components,
            evaluated_at="2026-12-16T05:00:00+05:00",
        )
        self.assertEqual(
            m.evaluate_envelope_v2(request).evaluation_digest,
            m.evaluate_envelope_v2(shifted).evaluation_digest,
        )

    def test_result_exposes_package_owned_schema_and_baseline_ids(self):
        result = m.evaluate_envelope_v2(fixture())
        self.assertEqual(result.schema_id, m.SCHEMA_ID)
        self.assertEqual(result.predicate_baseline_id, m.PREDICATE_BASELINE_ID)
        self.assertTrue(result.schema_id)
        self.assertTrue(result.predicate_baseline_id)

    def test_digest_is_domain_separated_by_schema_and_baseline_ids(self):
        from unittest.mock import patch
        baseline = m.evaluate_envelope_v2(fixture()).evaluation_digest
        with patch.object(m, "SCHEMA_ID", "test-alternate-schema"):
            schema_digest = m.evaluate_envelope_v2(fixture()).evaluation_digest
        with patch.object(m, "PREDICATE_BASELINE_ID", "test-alternate-baseline"):
            baseline_digest = m.evaluate_envelope_v2(fixture()).evaluation_digest
        self.assertNotEqual(baseline, schema_digest)
        self.assertNotEqual(baseline, baseline_digest)

    def test_component_inventory_rejects_extra_duplicate_predicates_and_duplicate_ids(self):
        request = fixture()
        component = request.components[0]
        extra = dataclasses.replace(
            component,
            predicates=component.predicates + (predicate("unexpected", key="extra-component"),),
        )
        with self.assertRaises(ValueError):
            m.evaluate_envelope_v2(dataclasses.replace(
                request, components=(extra, request.components[1])
            ))
        duplicate_predicate = dataclasses.replace(
            component,
            predicates=component.predicates + (component.predicates[0],),
        )
        with self.assertRaises(ValueError):
            m.evaluate_envelope_v2(dataclasses.replace(
                request, components=(duplicate_predicate, request.components[1])
            ))
        duplicate_id = dataclasses.replace(
            request.components[1], component_id=request.components[0].component_id
        )
        with self.assertRaises(ValueError):
            m.evaluate_envelope_v2(dataclasses.replace(
                request, components=(request.components[0], duplicate_id)
            ))

    def test_empty_component_inventory_is_rejected(self):
        request = fixture()
        with self.assertRaises(ValueError):
            m.evaluate_envelope_v2(dataclasses.replace(request, components=()))



    def test_returned_evidence_references_are_canonical_across_input_order(self):
        request = fixture()
        original = request.global_predicates[0]
        refs = (evidence("ref-z"), evidence("ref-a"))
        changed = dataclasses.replace(original, evidence_references=refs)
        forward = dataclasses.replace(
            request, global_predicates=(changed,) + request.global_predicates[1:]
        )
        reversed_predicate = dataclasses.replace(
            original, evidence_references=tuple(reversed(refs))
        )
        reverse = dataclasses.replace(
            request,
            global_predicates=(reversed_predicate,) + request.global_predicates[1:],
        )
        first = m.evaluate_envelope_v2(forward).predicate_evaluations
        second = m.evaluate_envelope_v2(reverse).predicate_evaluations
        self.assertEqual(first, second)

    def test_submicrosecond_timestamp_precision_is_rejected_not_truncated(self):
        with self.assertRaises(ValueError):
            m.EvidenceReference(
                evidence_id="submicro",
                source_id="synthetic-source",
                source_revision="r1",
                observed_at="2026-12-16T00:00:00.0000009Z",
                status="CURRENT",
            )

    def test_submicrosecond_future_evidence_cannot_collapse_to_evaluation_time(self):
        # Reject precision loss at record construction, before ordering or hashing.
        with self.assertRaises(ValueError):
            m.EvidenceReference(
                evidence_id="future-submicro",
                source_id="synthetic-source",
                source_revision="r1",
                observed_at="2026-12-16T00:00:00.0000009Z",
                status="CURRENT",
            )


    def test_timestamp_parser_rejects_non_profile_spellings(self):
        invalid = (
            "2026-12-16",
            "2026-12-16T00:00:00",
            "2026-12-16t00:00:00Z",
            "2026-12-16T00:00:00z",
            "2026-12-16 00:00:00Z",
            "2026-12-16T00:00:00,1Z",
            "2026-12-16T00:00:00+05:00:30",
            "2026-12-16T00:00Z",
            "2026-12-16T00:00:00.1234567Z",
        )
        for value in invalid:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    m.EvidenceReference(
                        evidence_id="bad-time",
                        source_id="synthetic-source",
                        source_revision="r1",
                        observed_at=value,
                        status="CURRENT",
                    )

    def test_mixed_status_unknown_predicate_remains_unknown_and_preserves_refs(self):
        request = fixture()
        original = request.global_predicates[0]
        refs = (evidence("mixed-current", "CURRENT"), evidence("mixed-revoked", "REVOKED"))
        changed = dataclasses.replace(original, state="U", evidence_references=refs)
        candidate = dataclasses.replace(
            request, global_predicates=(changed,) + request.global_predicates[1:]
        )
        result = m.evaluate_envelope_v2(candidate)
        atomic = next(x for x in result.predicate_evaluations if x.predicate_name == "asset_identity")
        self.assertEqual(atomic.state, "U")
        self.assertEqual(atomic.evidence_references, tuple(sorted(refs, key=m._evidence_sort_key)))
        self.assertEqual(result.content_eligibility, "U")
        self.assertEqual(result.trusted_eligibility, "U")
        self.assertEqual(result.authorization, "NOT_EVALUATED")

    def test_duplicate_evidence_references_are_preserved_and_digest_bound(self):
        request = fixture()
        original = request.global_predicates[0]
        single = dataclasses.replace(original, evidence_references=(evidence("duplicate"),))
        duplicate = dataclasses.replace(original, evidence_references=(evidence("duplicate"), evidence("duplicate")))
        single_request = dataclasses.replace(
            request, global_predicates=(single,) + request.global_predicates[1:]
        )
        duplicate_request = dataclasses.replace(
            request, global_predicates=(duplicate,) + request.global_predicates[1:]
        )
        single_result = m.evaluate_envelope_v2(single_request)
        duplicate_result = m.evaluate_envelope_v2(duplicate_request)
        atomic = next(x for x in duplicate_result.predicate_evaluations if x.predicate_name == "asset_identity")
        self.assertEqual(len(atomic.evidence_references), 2)
        self.assertNotEqual(single_result.evaluation_digest, duplicate_result.evaluation_digest)


    def test_timestamp_parser_accepts_profile_fraction_and_numeric_offset(self):
        ref = m.EvidenceReference(
            evidence_id="valid-profile-time",
            source_id="synthetic-source",
            source_revision="r1",
            observed_at="2026-12-16T00:00:00.123456+05:30",
            status="CURRENT",
        )
        self.assertEqual(ref.observed_at, "2026-12-16T00:00:00.123456+05:30")
        self.assertEqual(
            m._canonical_timestamp(ref.observed_at),
            "2026-12-15T18:30:00.123456Z",
        )


    def test_json_wire_round_trip_reconstruction_preserves_evaluation_digest(self):
        request = fixture()
        wire = json.loads(json.dumps(dataclasses.asdict(request)))

        def rebuild_evidence(value):
            return m.EvidenceReference(**value)

        def rebuild_predicate(value):
            value["evidence_references"] = tuple(
                rebuild_evidence(ref) for ref in value["evidence_references"]
            )
            return m.PredicateInput(**value)

        rebuilt = m.EnvelopeRequest(
            asset_id=wire["asset_id"],
            asset_revision=wire["asset_revision"],
            purpose_id=wire["purpose_id"],
            evaluated_at=wire["evaluated_at"],
            global_predicates=tuple(
                rebuild_predicate(item) for item in wire["global_predicates"]
            ),
            components=tuple(
                m.ComponentInput(
                    component_id=item["component_id"],
                    predicates=tuple(
                        rebuild_predicate(predicate_item)
                        for predicate_item in item["predicates"]
                    ),
                )
                for item in wire["components"]
            ),
        )
        self.assertEqual(
            m.evaluate_envelope_v2(request).evaluation_digest,
            m.evaluate_envelope_v2(rebuilt).evaluation_digest,
        )

    def test_fixture_digest_matches_stable_canonical_vector(self):
        self.assertEqual(
            m.evaluate_envelope_v2(fixture()).evaluation_digest,
            "c77dcbfab22d1f9328635bd68875adffabeeee88ff9d3e5f9bc28e38f9b51655",
        )

    def test_unknown_local_offset_is_not_normalized_as_utc(self):
        with self.assertRaises(ValueError):
            m.EvidenceReference(
                evidence_id="unknown-offset",
                source_id="synthetic-source",
                source_revision="r1",
                observed_at="2026-12-16T00:00:00-00:00",
                status="CURRENT",
            )


    def test_evaluator_revalidates_request_fields_after_frozen_dataclass_bypass(self):
        request = fixture()
        object.__setattr__(request, "asset_id", None)
        with self.assertRaises(ValueError):
            m.evaluate_envelope_v2(request)

    def test_evaluator_revalidates_nested_predicate_after_frozen_dataclass_bypass(self):
        request = fixture()
        item = request.global_predicates[0]
        object.__setattr__(item, "state", "T")
        object.__setattr__(item, "evidence_references", ())
        with self.assertRaises(ValueError):
            m.evaluate_envelope_v2(request)

    def test_evaluator_revalidates_nested_evidence_after_frozen_dataclass_bypass(self):
        request = fixture()
        ref = request.global_predicates[0].evidence_references[0]
        object.__setattr__(ref, "evidence_id", None)
        with self.assertRaises(ValueError):
            m.evaluate_envelope_v2(request)

    def test_global_and_component_aggregate_truth_table(self):
        request = fixture()
        states = ("T", "F", "U")
        for global_state in states:
            for component_state in states:
                with self.subTest(global_state=global_state, component_state=component_state):
                    global_item = dataclasses.replace(
                        request.global_predicates[0],
                        state=global_state,
                        evidence_references=(evidence("aggregate-global"),),
                    )
                    component = request.components[0]
                    component_item = dataclasses.replace(
                        component.predicates[0],
                        state=component_state,
                        evidence_references=(evidence("aggregate-component"),),
                    )
                    changed_component = dataclasses.replace(
                        component,
                        predicates=(component_item,) + component.predicates[1:],
                    )
                    candidate = dataclasses.replace(
                        request,
                        global_predicates=(global_item,) + request.global_predicates[1:],
                        components=(changed_component, request.components[1]),
                    )
                    result = m.evaluate_envelope_v2(candidate)
                    expected = (
                        "F" if "F" in (global_state, component_state)
                        else "T" if global_state == component_state == "T"
                        else "U"
                    )
                    self.assertEqual(result.content_eligibility, expected)
                    self.assertEqual(
                        result.trusted_eligibility, "F" if expected == "F" else "U"
                    )
                    self.assertEqual(result.authorization, "NOT_EVALUATED")

    def test_not_applicable_is_unknown_in_aggregate_and_false_still_dominates(self):
        request = fixture()
        not_applicable = dataclasses.replace(
            request.global_predicates[0],
            state="T",
            applicability="NOT_APPLICABLE",
            not_applicable_reason="synthetic fixture only",
        )
        false_component_item = dataclasses.replace(
            request.components[0].predicates[0],
            state="F",
            evidence_references=(evidence("aggregate-false"),),
        )
        changed_component = dataclasses.replace(
            request.components[0],
            predicates=(false_component_item,) + request.components[0].predicates[1:],
        )
        candidate = dataclasses.replace(
            request,
            global_predicates=(not_applicable,) + request.global_predicates[1:],
            components=(changed_component, request.components[1]),
        )
        result = m.evaluate_envelope_v2(candidate)
        self.assertEqual(result.content_eligibility, "F")
        self.assertEqual(result.trusted_eligibility, "F")
        self.assertEqual(result.authorization, "NOT_EVALUATED")

    def test_result_identity_metadata_matches_request_and_digest_is_stable(self):
        request = fixture()
        first = m.evaluate_envelope_v2(request)
        second = m.evaluate_envelope_v2(request)
        self.assertEqual(first.asset_id, request.asset_id)
        self.assertEqual(first.asset_revision, request.asset_revision)
        self.assertEqual(first.purpose_id, request.purpose_id)
        self.assertEqual(first.schema_id, m.SCHEMA_ID)
        self.assertEqual(first.predicate_baseline_id, m.PREDICATE_BASELINE_ID)
        self.assertEqual(first.evaluation_digest, second.evaluation_digest)
        self.assertEqual(first.predicate_evaluations, second.predicate_evaluations)


    def test_constructors_reject_malformed_types_sequences_enum_casing_and_blank_ids(self):
        valid_ref = evidence("valid")
        with self.assertRaises(ValueError):
            m.PredicateInput(predicate_name="bool-state", state=True)
        with self.assertRaises(ValueError):
            m.EvidenceReference(
                evidence_id="wrong-case",
                source_id="source",
                source_revision="r1",
                observed_at=STAMP,
                status="current",
            )
        with self.assertRaises(ValueError):
            m.PredicateInput(
                predicate_name="string-sequence",
                state="U",
                evidence_references="not-a-sequence-of-records",
            )
        with self.assertRaises(ValueError):
            m.PredicateInput(
                predicate_name="wrong-member",
                state="U",
                evidence_references=("not-an-evidence-record",),
            )
        with self.assertRaises(ValueError):
            m.ComponentInput(component_id="component", predicates=("not-a-predicate",))
        with self.assertRaises(ValueError):
            m.EnvelopeRequest(
                asset_id="asset",
                asset_revision="r1",
                purpose_id="purpose",
                global_predicates="not-a-predicate-sequence",
                components=(),
                evaluated_at=STAMP,
            )
        with self.assertRaises(ValueError):
            m.EvidenceReference(
                evidence_id="   ",
                source_id="source",
                source_revision="r1",
                observed_at=STAMP,
                status="CURRENT",
            )
        with self.assertRaises(ValueError):
            m.ComponentInput(component_id="   ", predicates=())
        self.assertEqual(valid_ref.status, "CURRENT")

    def test_nested_mutable_sequences_are_snapshotted_as_tuples(self):
        ref = evidence("mutable-sequence")
        ref_list = [ref]
        item = m.PredicateInput(
            predicate_name="snapshot",
            state="T",
            evidence_references=ref_list,
        )
        ref_list.clear()
        self.assertEqual(item.evidence_references, (ref,))
        predicate_list = [predicate(name, key=f"snapshot-{name}") for name in COMPONENT_NAMES]
        component = m.ComponentInput(component_id="snapshot-component", predicates=predicate_list)
        predicate_list.clear()
        self.assertEqual(len(component.predicates), 2)


    def test_component_id_rejects_str_subclasses_with_custom_ordering(self):
        class NonTotalOrderStr(str):
            def __lt__(self, other):
                return True

            __hash__ = str.__hash__

        request = fixture()
        with self.assertRaisesRegex(ValueError, "built-in str"):
            dataclasses.replace(
                request.components[0],
                component_id=NonTotalOrderStr(request.components[0].component_id),
            )


    def test_evidence_status_rejects_str_subclasses_with_custom_comparator(self):
        class NonTotalOrderStr(str):
            def __lt__(self, other):
                return True

            __hash__ = str.__hash__

        with self.assertRaisesRegex(ValueError, "status must be CURRENT, REVOKED, or UNKNOWN"):
            evidence("status-subclass", NonTotalOrderStr("CURRENT"))




    def test_predicate_input_rejects_evidence_reference_subclasses(self):
        class EvidenceReferenceSubclass(m.EvidenceReference):
            pass

        ref = EvidenceReferenceSubclass(
            evidence_id="subclass-evidence",
            source_id="synthetic-source",
            source_revision="r1",
            observed_at=STAMP,
            status="CURRENT",
        )
        with self.assertRaisesRegex(ValueError, "every evidence reference"):
            m.PredicateInput(
                predicate_name="nested-evidence-subclass",
                state="T",
                evidence_references=(ref,),
            )

    def test_component_input_rejects_predicate_input_subclasses(self):
        class PredicateInputSubclass(m.PredicateInput):
            pass

        item = PredicateInputSubclass(
            predicate_name="license_permission",
            state="T",
            evidence_references=(evidence("nested-predicate-subclass"),),
        )
        with self.assertRaisesRegex(ValueError, "component predicates"):
            m.ComponentInput(
                component_id="component-subclass",
                predicates=(item, predicate("grantor_authority", key="ordinary")),
            )

    def test_envelope_request_rejects_nested_predicate_and_component_subclasses(self):
        class PredicateInputSubclass(m.PredicateInput):
            pass

        class ComponentInputSubclass(m.ComponentInput):
            pass

        request = fixture()
        predicate_subclass = PredicateInputSubclass(
            predicate_name="asset_identity",
            state="T",
            evidence_references=(evidence("request-predicate-subclass"),),
        )
        with self.assertRaisesRegex(ValueError, "global_predicates"):
            m.EnvelopeRequest(
                asset_id=request.asset_id,
                asset_revision=request.asset_revision,
                purpose_id=request.purpose_id,
                global_predicates=(predicate_subclass,) + request.global_predicates[1:],
                components=request.components,
                evaluated_at=request.evaluated_at,
            )

        component_subclass = ComponentInputSubclass(
            component_id="component-subclass",
            predicates=request.components[0].predicates,
        )
        with self.assertRaisesRegex(ValueError, "components"):
            m.EnvelopeRequest(
                asset_id=request.asset_id,
                asset_revision=request.asset_revision,
                purpose_id=request.purpose_id,
                global_predicates=request.global_predicates,
                components=(component_subclass, request.components[1]),
                evaluated_at=request.evaluated_at,
            )

    def test_evaluator_revalidates_exact_nested_record_types_after_frozen_bypass(self):
        class PredicateInputSubclass(m.PredicateInput):
            pass

        class ComponentInputSubclass(m.ComponentInput):
            pass

        request = fixture()
        predicate_subclass = PredicateInputSubclass(
            predicate_name="asset_identity",
            state="T",
            evidence_references=(evidence("evaluator-predicate-subclass"),),
        )
        object.__setattr__(
            request,
            "global_predicates",
            (predicate_subclass,) + request.global_predicates[1:],
        )
        with self.assertRaisesRegex(ValueError, "global_predicates"):
            m.evaluate_envelope_v2(request)

        request = fixture()
        component_subclass = ComponentInputSubclass(
            component_id="component-subclass",
            predicates=request.components[0].predicates,
        )
        object.__setattr__(
            request,
            "components",
            (component_subclass, request.components[1]),
        )
        with self.assertRaisesRegex(ValueError, "components"):
            m.evaluate_envelope_v2(request)

    def test_stateful_evidence_reference_subclass_is_rejected_before_sort_key_read(self):
        class NonTotalOrderStr(str):
            def __lt__(self, other):
                raise RuntimeError("caller-controlled comparator reached canonical sort")

            __hash__ = str.__hash__

        class StatefulEvidenceReference(m.EvidenceReference):
            def __init__(self, evidence_id, source_id, source_revision, observed_at, status):
                object.__setattr__(self, "_evidence_id_reads", 0)
                super().__init__(evidence_id, source_id, source_revision, observed_at, status)

            def __getattribute__(self, name):
                if name == "evidence_id":
                    reads = object.__getattribute__(self, "_evidence_id_reads")
                    object.__setattr__(self, "_evidence_id_reads", reads + 1)
                    if reads >= 2:
                        return NonTotalOrderStr("stateful-evidence")
                return object.__getattribute__(self, name)

        request = fixture()
        stateful = StatefulEvidenceReference(
            "stateful-evidence",
            "synthetic-source",
            "r1",
            STAMP,
            "CURRENT",
        )
        # Bypass the frozen record once to model an already-composed hostile graph.
        # The evaluator must reject the concrete nested type before a later sort-key read.
        first = request.global_predicates[0]
        object.__setattr__(
            first,
            "evidence_references",
            (evidence("ordinary-before-stateful"), stateful),
        )
        with self.assertRaisesRegex(ValueError, "every evidence reference"):
            m.evaluate_envelope_v2(request)


    def test_digest_and_returned_evaluations_are_invariant_under_combined_multi_axis_permutation(self):
        request = fixture()

        # Give one global predicate and one component predicate multiple
        # references so evidence ordering is exercised at both scopes.
        global_original = request.global_predicates[0]
        global_multi = dataclasses.replace(
            global_original,
            evidence_references=(evidence("global-ref-z"), evidence("global-ref-a")),
        )
        global_predicates = (global_multi,) + request.global_predicates[1:]

        component_a = request.components[0]
        component_a_first = component_a.predicates[0]
        component_a_multi = dataclasses.replace(
            component_a_first,
            evidence_references=(
                evidence("component-ref-z"),
                evidence("component-ref-a"),
            ),
        )
        component_a = dataclasses.replace(
            component_a,
            predicates=(component_a_multi,) + component_a.predicates[1:],
        )
        components = (component_a, request.components[1])

        forward = dataclasses.replace(
            request,
            global_predicates=global_predicates,
            components=components,
        )
        reverse = dataclasses.replace(
            request,
            global_predicates=tuple(reversed(global_predicates)),
            components=tuple(
                dataclasses.replace(component, predicates=tuple(reversed(component.predicates)))
                for component in reversed(components)
            ),
        )

        forward_result = m.evaluate_envelope_v2(forward)
        reverse_result = m.evaluate_envelope_v2(reverse)

        self.assertEqual(forward_result.evaluation_digest, reverse_result.evaluation_digest)
        self.assertEqual(
            forward_result.predicate_evaluations,
            reverse_result.predicate_evaluations,
        )
        for result in (forward_result, reverse_result):
            for atomic in result.predicate_evaluations:
                keys = tuple(m._evidence_sort_key(ref) for ref in atomic.evidence_references)
                self.assertEqual(keys, tuple(sorted(keys)))



    def test_evaluator_revalidates_status_subclass_after_frozen_bypass(self):
        class NonTotalOrderStr(str):
            def __lt__(self, other):
                raise RuntimeError("caller-controlled status comparator reached")

            __hash__ = str.__hash__

        request = fixture()
        ref = request.global_predicates[0].evidence_references[0]
        # Model deliberate mutation of an otherwise valid frozen nested record.
        object.__setattr__(ref, "status", NonTotalOrderStr("CURRENT"))
        with self.assertRaisesRegex(ValueError, "status must be CURRENT, REVOKED, or UNKNOWN"):
            m.evaluate_envelope_v2(request)


    def test_predicate_state_rejects_str_subclass_with_hostile_hash_and_equality(self):
        class AllowedLookingStr(str):
            def __new__(cls, value, accepted):
                instance = super().__new__(cls, value)
                instance.accepted = accepted
                return instance

            def __hash__(self):
                return hash(self.accepted)

            def __eq__(self, other):
                return other == self.accepted

        hostile_state = AllowedLookingStr("X", "T")
        self.assertEqual(str(hostile_state), "X")
        self.assertIn(hostile_state, m._STATES)
        with self.assertRaisesRegex(ValueError, "state must be exactly T, F, or U"):
            predicate("hostile-state-subclass", state=hostile_state, key="hostile-state")

    def test_predicate_applicability_rejects_str_subclass_with_hostile_hash_and_equality(self):
        class AllowedLookingStr(str):
            def __new__(cls, value, accepted):
                instance = super().__new__(cls, value)
                instance.accepted = accepted
                return instance

            def __hash__(self):
                return hash(self.accepted)

            def __eq__(self, other):
                return other == self.accepted

        hostile_applicability = AllowedLookingStr("X", "APPLICABLE")
        self.assertEqual(str(hostile_applicability), "X")
        self.assertIn(hostile_applicability, m._APPLICABILITY)
        with self.assertRaisesRegex(ValueError, "unsupported applicability"):
            predicate("hostile-applicability-subclass", state="U", applicability=hostile_applicability)


if __name__ == "__main__":
    unittest.main()
