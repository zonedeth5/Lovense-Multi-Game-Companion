"""Synthetic reference model for TASK-OW2-SRC-005 remediation Stage 4.

This is an independent specification oracle, not production adapter code.
It tests deterministic aggregation, global predicate coverage, inventory
binding, result traceability, evidence-reference validation, UTC timestamps,
and non-authorization semantics without loading game assets.
"""
from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
import json
import unittest

GLOBAL = ("asset_identity", "platform_access", "privacy_publicity",
          "retention", "purpose_scope")
COMPONENT = ("license", "authority")


def _utc_timestamp(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be an ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("invalid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _valid_evidence_ref(value):
    return (isinstance(value, str) and bool(value.strip())
            and len(value) <= 256 and not any(ord(ch) < 32 for ch in value))


def kleene_and(states):
    states = tuple(states)
    if not states or any(state not in {"T", "F", "U"} for state in states):
        raise ValueError("non-empty T/F/U domain required")
    if "F" in states:
        return "F"
    return "T" if all(state == "T" for state in states) else "U"


def evaluate(*, asset_id, revision, purpose, observed_at, inventory,
             policy, atoms, trust):
    timestamp = _utc_timestamp(observed_at)
    if not isinstance(asset_id, str) or not asset_id.strip():
        raise ValueError("asset identity required")
    if not isinstance(revision, str) or not revision.strip():
        raise ValueError("asset revision required")
    if not isinstance(purpose, str) or not purpose.strip():
        raise ValueError("purpose scope required")
    if not isinstance(inventory, (list, tuple)) or not inventory:
        raise ValueError("non-empty component inventory required")
    if any(not isinstance(item, str) or not item.strip() for item in inventory):
        raise ValueError("invalid component identity")
    if len(inventory) != len(set(inventory)):
        raise ValueError("duplicate component identity")
    if not isinstance(policy, dict) or not policy.get("policy_id") or not policy.get("version"):
        raise ValueError("versioned policy identity required")
    policy_components = policy.get("component_ids")
    if not isinstance(policy_components, (list, tuple)) or len(policy_components) != len(set(policy_components)):
        raise ValueError("policy component inventory invalid")
    if set(inventory) != set(policy_components):
        raise ValueError("observed inventory does not match policy inventory")

    expected = {(None, name) for name in GLOBAL}
    expected.update((component, name) for component in inventory for name in COMPONENT)
    if not isinstance(atoms, (list, tuple)):
        raise ValueError("atomic predicate records required")
    keys = []
    normalized = []
    for atom in atoms:
        if not isinstance(atom, dict):
            raise ValueError("atomic predicate must be a mapping")
        key = (atom.get("component_id"), atom.get("predicate"))
        keys.append(key)
        applicability = atom.get("applicability")
        state = atom.get("state")
        evidence = atom.get("evidence_ref")
        if applicability not in {"APPLICABLE", "NOT_APPLICABLE", "UNKNOWN"}:
            raise ValueError("invalid applicability")
        if not _valid_evidence_ref(evidence):
            raise ValueError("valid evidence reference required for every applicability state")
        if applicability == "UNKNOWN":
            state = "U"
        elif applicability == "NOT_APPLICABLE":
            if atom.get("na_trusted") is not True or not atom.get("reason"):
                state = "U"
            else:
                state = "T"
        if state not in {"T", "F", "U"}:
            raise ValueError("invalid predicate state")
        normalized.append({
            "component_id": atom.get("component_id"),
            "predicate": atom.get("predicate"),
            "applicability": applicability,
            "state": state,
            "evidence_ref": evidence,
            "reason": atom.get("reason"),
        })
    if len(keys) != len(set(keys)) or set(keys) != expected:
        raise ValueError("missing, duplicate, or unlisted predicate")

    content_state = kleene_and(atom["state"] for atom in normalized)
    gates = (trust.get("policy"), trust.get("inventory"), trust.get("completeness"))
    trusted_state = kleene_and((*gates, content_state))
    ordered = sorted(normalized, key=lambda atom: (
        atom["component_id"] or "", atom["predicate"]))
    bound = {
        "asset_id": asset_id,
        "revision": revision,
        "purpose": purpose,
        "observed_at": timestamp,
        "inventory": sorted(inventory),
        "policy": policy,
        "atoms": ordered,
        "trust": trust,
    }
    digest = sha256(json.dumps(
        bound, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")).hexdigest()
    return {
        "content_state": content_state,
        "trusted_state": trusted_state,
        "observed_at": timestamp,
        "atomic_results": ordered,
        "binding_digest": digest,
        "authorization": "NOT_EVALUATED",
    }


def fixture(component_count=2, state="T"):
    inventory = [f"component-{i}" for i in range(component_count)]
    policy = {"policy_id": "policy-1", "version": "1",
              "component_ids": list(inventory)}
    atoms = [
        {"component_id": None, "predicate": name, "state": state,
         "applicability": "APPLICABLE", "evidence_ref": f"evidence-{name}"}
        for name in GLOBAL
    ]
    for component in inventory:
        for name in COMPONENT:
            atoms.append({
                "component_id": component, "predicate": name, "state": state,
                "applicability": "APPLICABLE",
                "evidence_ref": f"evidence-{component}-{name}",
            })
    trust = {"policy": "T", "inventory": "T", "completeness": "T"}
    return inventory, policy, atoms, trust


def run_fixture(inventory, policy, atoms, trust, **changes):
    args = dict(asset_id="asset-1", revision="rev-1", purpose="research",
                observed_at="2026-12-16T00:00:00Z", inventory=inventory,
                policy=policy, atoms=atoms, trust=trust)
    args.update(changes)
    return evaluate(**args)


class Stage4ReferenceModelTests(unittest.TestCase):
    def test_predicate_cardinality_is_five_global_plus_two_per_component(self):
        for count in range(1, 9):
            inventory, _, atoms, _ = fixture(count)
            self.assertEqual(len(atoms), 5 + 2 * len(inventory))

    def test_each_global_predicate_is_mandatory(self):
        inventory, policy, atoms, trust = fixture()
        for name in GLOBAL:
            omitted = [a for a in atoms if not (
                a["component_id"] is None and a["predicate"] == name)]
            with self.subTest(predicate=name), self.assertRaises(ValueError):
                run_fixture(inventory, policy, omitted, trust)

    def test_each_component_requires_both_predicates(self):
        inventory, policy, atoms, trust = fixture()
        for name in COMPONENT:
            omitted = [a for a in atoms if not (
                a["component_id"] == inventory[0] and a["predicate"] == name)]
            with self.subTest(predicate=name), self.assertRaises(ValueError):
                run_fixture(inventory, policy, omitted, trust)

    def test_missing_extra_and_duplicate_inventory_reject(self):
        inventory, policy, atoms, trust = fixture()
        with self.assertRaises(ValueError):
            run_fixture(inventory[:-1], policy, atoms, trust)
        with self.assertRaises(ValueError):
            run_fixture(inventory + ["component-x"], policy, atoms, trust)
        with self.assertRaises(ValueError):
            run_fixture(inventory + [inventory[0]], policy, atoms, trust)

    def test_duplicate_and_unlisted_predicate_records_reject(self):
        inventory, policy, atoms, trust = fixture()
        with self.assertRaises(ValueError):
            run_fixture(inventory, policy, atoms + [atoms[0]], trust)
        extra = atoms + [{"component_id": None, "predicate": "invented",
                           "state": "T", "applicability": "APPLICABLE",
                           "evidence_ref": "evidence-extra"}]
        with self.assertRaises(ValueError):
            run_fixture(inventory, policy, extra, trust)

    def test_strong_kleene_truth_table_exhaustive_for_seven_values(self):
        for states in product(("T", "F", "U"), repeat=7):
            expected = ("F" if "F" in states else
                        ("T" if all(state == "T" for state in states) else "U"))
            self.assertEqual(kleene_and(states), expected)

    def test_false_dominates_unknown_and_true(self):
        self.assertEqual(kleene_and(("T", "U", "F")), "F")

    def test_unknown_prevents_positive_aggregate(self):
        self.assertEqual(kleene_and(("T", "U", "T")), "U")

    def test_each_trust_gate_is_preserved_and_blocks_trusted_true(self):
        for gate in ("policy", "inventory", "completeness"):
            inventory, policy, atoms, trust = fixture()
            trust[gate] = "U"
            result = run_fixture(inventory, policy, atoms, trust)
            self.assertEqual(result["content_state"], "T")
            self.assertEqual(result["trusted_state"], "U")

    def test_known_trust_failure_dominates_unknown(self):
        inventory, policy, atoms, trust = fixture()
        trust.update(policy="F", inventory="U", completeness="T")
        self.assertEqual(
            run_fixture(inventory, policy, atoms, trust)["trusted_state"], "F")

    def test_every_atomic_result_and_evidence_reference_is_returned(self):
        inventory, policy, atoms, trust = fixture()
        atoms[0]["state"] = "U"
        result = run_fixture(inventory, policy, atoms, trust)
        self.assertEqual(len(result["atomic_results"]), len(atoms))
        self.assertEqual(result["atomic_results"][0]["predicate"], "asset_identity")
        self.assertEqual(result["atomic_results"][0]["evidence_ref"],
                         "evidence-asset_identity")

    def test_aggregate_recomputes_from_returned_atomic_records(self):
        inventory, policy, atoms, trust = fixture()
        atoms[2]["state"] = "U"
        result = run_fixture(inventory, policy, atoms, trust)
        self.assertEqual(result["content_state"], kleene_and(
            atom["state"] for atom in result["atomic_results"]))

    def test_unknown_applicability_requires_well_formed_evidence_reference(self):
        inventory, policy, atoms, trust = fixture()
        atoms[0].update(applicability="UNKNOWN", state="T", evidence_ref="")
        with self.assertRaises(ValueError):
            run_fixture(inventory, policy, atoms, trust)

    def test_not_applicable_requires_trusted_reason_and_evidence(self):
        inventory, policy, atoms, trust = fixture()
        atoms[0].update(applicability="NOT_APPLICABLE", state="T",
                        na_trusted=False, reason="out of scope")
        self.assertEqual(run_fixture(inventory, policy, atoms, trust)[
            "content_state"], "U")
        atoms[0]["na_trusted"] = True
        self.assertEqual(run_fixture(inventory, policy, atoms, trust)[
            "content_state"], "T")

    def test_naive_timestamp_rejects_and_aware_timestamp_normalizes_to_utc(self):
        inventory, policy, atoms, trust = fixture()
        with self.assertRaises(ValueError):
            run_fixture(inventory, policy, atoms, trust,
                        observed_at="2026-12-16T00:00:00")
        result = run_fixture(inventory, policy, atoms, trust,
                             observed_at="2026-12-16T05:00:00+05:00")
        self.assertEqual(result["observed_at"], "2026-12-16T00:00:00Z")

    def test_order_permutation_preserves_digest(self):
        inventory, policy, atoms, trust = fixture()
        baseline = run_fixture(inventory, policy, atoms, trust)
        permuted = run_fixture(list(reversed(inventory)), policy,
                               list(reversed(atoms)), trust)
        self.assertEqual(baseline["binding_digest"], permuted["binding_digest"])

    def test_digest_changes_for_asset_revision_purpose_policy_inventory_and_evidence(self):
        inventory, policy, atoms, trust = fixture()
        baseline = run_fixture(inventory, policy, atoms, trust)["binding_digest"]
        variants = [
            run_fixture(inventory, policy, atoms, trust,
                        revision="rev-2")["binding_digest"],
            run_fixture(inventory, policy, atoms, trust,
                        purpose="training")["binding_digest"],
            run_fixture(inventory, {**policy, "version": "2"}, atoms,
                        trust)["binding_digest"],
            run_fixture(inventory, policy,
                        [{**atoms[0], "evidence_ref": "evidence-mutated"}] + atoms[1:],
                        trust)["binding_digest"],
        ]
        self.assertTrue(all(value != baseline for value in variants))

    def test_evaluator_never_asserts_operational_authorization(self):
        inventory, policy, atoms, trust = fixture()
        self.assertEqual(run_fixture(inventory, policy, atoms, trust)[
            "authorization"], "NOT_EVALUATED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
