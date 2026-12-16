import unittest

from roster_privacy import project_roster_privacy


def event(participants=None, **overrides):
    value = {
        "schema_version": "0.1",
        "event_id": "SYN-ROSTER-001",
        "event_type": "roster.updated",
        "source_adapter": "synthetic-roster-fixture",
        "source_class": "LOCAL_SIMULATION",
        "game_id": "overwatch_2",
        "observed_at": "2026-12-16T12:00:00Z",
        "evidence_reference": "fixture:roster-001",
        "source_health": "HEALTHY",
        "live_use_disposition": "OFFLINE_ONLY",
        "payload": {"participants": participants or []},
    }
    value.update(overrides)
    return value


class RosterPrivacyTests(unittest.TestCase):
    def test_returns_aggregate_counts_only(self):
        result = project_roster_privacy(event([
            {"battleTag": "PRIVATE#1111", "playerId": "PLAYER-1", "hero": "hero-a"},
            {"display_name": "PRIVATE-NAME", "account_id": "ACCOUNT-2", "role": "role-a"},
        ]))
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.summary.participant_count, 2)
        self.assertEqual(result.summary.identifier_fields_removed, 4)
        self.assertEqual(result.summary.unrecognized_fields_discarded, 2)
        self.assertTrue(result.summary.identifiers_redacted)
        self.assertEqual(result.summary.live_use_disposition, "LIVE_DISABLED")

    def test_no_identity_values_or_participant_records_escape(self):
        fixture = event([{
            "battle_tag": "PRIVATE#1234",
            "player_name": "PRIVATE-NAME",
            "nested": {"account_id": "PRIVATE-ACCOUNT"},
        }])
        result = project_roster_privacy(fixture)
        rendered = repr(result)
        for secret in ("PRIVATE#1234", "PRIVATE-NAME", "PRIVATE-ACCOUNT"):
            self.assertNotIn(secret, rendered)
        self.assertNotIn("participants", rendered)

    def test_identifier_key_matching_is_case_and_separator_insensitive(self):
        result = project_roster_privacy(event([{
            "BattleTag": "A#1", "PLAYER-ID": "P1", "accountId": "A1", "display_name": "N"
        }]))
        self.assertEqual(result.summary.identifier_fields_removed, 4)

    def test_unknown_fields_are_discarded_not_echoed(self):
        result = project_roster_privacy(event([{"unexpected_private_field": "SECRET", "hero": "HERO-X"}]))
        self.assertEqual(result.summary.unrecognized_fields_discarded, 2)
        self.assertNotIn("SECRET", repr(result))
        self.assertNotIn("HERO-X", repr(result))

    def test_malformed_participant_entries_are_counted_and_not_returned(self):
        result = project_roster_privacy(event([{"name": "PRIVATE"}, None, "not-a-record", ["x"]]))
        self.assertEqual(result.summary.participant_count, 1)
        self.assertEqual(result.summary.malformed_entry_count, 3)
        self.assertNotIn("PRIVATE", repr(result))

    def test_oversized_roster_abstains(self):
        result = project_roster_privacy(event([{}] * 65))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "ROSTER_TOO_LARGE")
        self.assertIsNone(result.summary)

    def test_oversized_participant_record_is_counted_as_malformed(self):
        result = project_roster_privacy(event([{f"field-{i}": i for i in range(65)}]))
        self.assertEqual(result.summary.malformed_entry_count, 1)
        self.assertEqual(result.summary.participant_count, 0)

    def test_wrong_game_abstains(self):
        result = project_roster_privacy(event([], game_id="fortnite_zero_build"))
        self.assertEqual(result.reason, "WRONG_GAME_ID")

    def test_live_provider_source_abstains(self):
        result = project_roster_privacy(event([], source_class="LIVE_PROVIDER"))
        self.assertEqual(result.reason, "SOURCE_CLASS_NOT_ALLOWED_OFFLINE")

    def test_unavailable_source_abstains(self):
        result = project_roster_privacy(event([], source_health="UNAVAILABLE"))
        self.assertEqual(result.reason, "SOURCE_NOT_READY")

    def test_review_required_disposition_abstains(self):
        result = project_roster_privacy(event([], live_use_disposition="REVIEW_REQUIRED"))
        self.assertEqual(result.reason, "LIVE_USE_NOT_ENABLED")

    def test_unsupported_event_and_schema_abstain(self):
        self.assertEqual(project_roster_privacy(event([], event_type="combat.kill")).reason, "UNSUPPORTED_EVENT_TYPE")
        self.assertEqual(project_roster_privacy(event([], schema_version="9.0")).reason, "UNSUPPORTED_SCHEMA_VERSION")

    def test_malformed_payload_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "payload"):
            project_roster_privacy(event([], payload=[]))
        with self.assertRaisesRegex(ValueError, "participants"):
            project_roster_privacy(event([], payload={"participants": {}}))

    def test_non_mapping_event_is_rejected(self):
        with self.assertRaises(TypeError):
            project_roster_privacy(["not", "an", "event"])


if __name__ == "__main__":
    unittest.main()
