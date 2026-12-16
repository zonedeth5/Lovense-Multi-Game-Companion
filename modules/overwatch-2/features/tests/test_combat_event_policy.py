import unittest

from combat_event_policy import classify_combat_event_candidate


def event(event_type="combat.kill", recipient_scope="SELF_CONFIRMED", **overrides):
    value = {
        "schema_version": "0.1",
        "event_id": "SYN-COMBAT-001",
        "event_type": event_type,
        "source_adapter": "synthetic-fixture",
        "source_class": "LOCAL_SIMULATION",
        "game_id": "overwatch_2",
        "observed_at": "2026-12-16T00:00:00Z",
        "evidence_reference": "fixture:combat-001",
        "source_health": "HEALTHY",
        "tos_risk_class": "R2",
        "live_use_disposition": "OFFLINE_ONLY",
        "payload": {"recipient_scope": recipient_scope},
    }
    value.update(overrides)
    return value


class CombatEventPolicyTests(unittest.TestCase):
    def test_self_confirmed_kill_is_offline_candidate_only(self):
        result = classify_combat_event_candidate(event("combat.kill"))
        self.assertEqual(result.disposition, "OFFLINE_CANDIDATE")
        self.assertEqual(result.event_type, "combat.kill")
        self.assertEqual(result.policy_status, "LIVE_DISABLED")

    def test_self_confirmed_assist_is_offline_candidate_only(self):
        result = classify_combat_event_candidate(event("combat.assist"))
        self.assertEqual(result.disposition, "OFFLINE_CANDIDATE")

    def test_self_confirmed_death_is_offline_candidate_only(self):
        result = classify_combat_event_candidate(event("combat.death"))
        self.assertEqual(result.disposition, "OFFLINE_CANDIDATE")

    def test_other_recipient_is_excluded(self):
        result = classify_combat_event_candidate(event(recipient_scope="OTHER"))
        self.assertEqual(result.disposition, "EXCLUDED")
        self.assertEqual(result.reason, "NOT_SELF_EVENT")

    def test_unknown_recipient_abstains(self):
        result = classify_combat_event_candidate(event(recipient_scope="UNKNOWN"))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "RECIPIENT_SCOPE_UNKNOWN")

    def test_unsupported_event_type_abstains(self):
        result = classify_combat_event_candidate(event("combat.ultimate"))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "UNSUPPORTED_COMBAT_EVENT")

    def test_live_provider_source_is_abstained(self):
        result = classify_combat_event_candidate(event(source_class="LIVE_PROVIDER"))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "SOURCE_CLASS_NOT_ALLOWED_OFFLINE")

    def test_review_required_live_disposition_is_abstained(self):
        result = classify_combat_event_candidate(event(live_use_disposition="REVIEW_REQUIRED"))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "LIVE_USE_NOT_ENABLED")

    def test_wrong_game_is_abstained(self):
        result = classify_combat_event_candidate(event(game_id="fortnite_zero_build"))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "WRONG_GAME_ID")

    def test_missing_evidence_reference_is_abstained(self):
        result = classify_combat_event_candidate(event(evidence_reference=""))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "MISSING_EVIDENCE_REFERENCE")

    def test_non_string_recipient_scope_is_malformed(self):
        fixture = event()
        fixture["payload"]["recipient_scope"] = ["SELF_CONFIRMED"]
        with self.assertRaisesRegex(ValueError, "recipient_scope"):
            classify_combat_event_candidate(fixture)

    def test_no_raw_identity_fields_are_emitted(self):
        fixture = event()
        fixture["payload"].update({"player_name": "PRIVATE-NAME", "battle_tag": "PRIVATE#1234"})
        result = classify_combat_event_candidate(fixture)
        self.assertFalse(hasattr(result, "player_name"))
        self.assertFalse(hasattr(result, "battle_tag"))


if __name__ == "__main__":
    unittest.main()
