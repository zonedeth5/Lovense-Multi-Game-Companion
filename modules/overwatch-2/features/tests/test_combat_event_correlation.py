import unittest

from session_timeline import build_session_timeline
from combat_event_correlation import (
    MAX_COMBAT_EVENTS,
    correlate_combat_candidates,
)


def lifecycle(order, event_id, event_type, match_id="M1", round_id="R1"):
    payload = {}
    if match_id is not None:
        payload["match_id"] = match_id
    if round_id is not None:
        payload["round_id"] = round_id
    return {
        "timeline_order": order,
        "schema_version": "0.1",
        "event_id": event_id,
        "event_type": event_type,
        "source_adapter": "synthetic-fixture",
        "source_class": "LOCAL_SIMULATION",
        "game_id": "overwatch_2",
        "observed_at": "2026-12-16T00:00:00Z",
        "evidence_reference": "fixture:" + event_id,
        "source_health": "HEALTHY",
        "tos_risk_class": "R2",
        "live_use_disposition": "OFFLINE_ONLY",
        "payload": payload,
    }


def combat(order, event_id="c1", event_type="combat.kill", scope="SELF_CONFIRMED",
           match_id="M1", round_id="R1"):
    return {
        "timeline_order": order,
        "schema_version": "0.1",
        "event_id": event_id,
        "event_type": event_type,
        "source_adapter": "synthetic-fixture",
        "source_class": "LOCAL_SIMULATION",
        "game_id": "overwatch_2",
        "observed_at": "2026-12-16T00:01:00Z",
        "evidence_reference": "fixture:" + event_id,
        "source_health": "HEALTHY",
        "tos_risk_class": "R2",
        "live_use_disposition": "OFFLINE_ONLY",
        "payload": {
            "recipient_scope": scope,
            "match_id": match_id,
            "round_id": round_id,
            "player_name": "MUST_NOT_ESCAPE",
        },
    }


def active_timeline():
    return build_session_timeline([
        lifecycle(1, "m1", "match.started", round_id=None),
        lifecycle(2, "r1", "round.started"),
    ])


class CombatEventCorrelationTests(unittest.TestCase):
    def test_self_confirmed_event_correlates_to_active_round(self):
        result = correlate_combat_candidates(active_timeline(), [combat(3)])
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.results[0].disposition, "CORRELATED_OFFLINE")
        self.assertEqual(result.results[0].reason, "SELF_SCOPE_AND_ACTIVE_ROUND_CONFIRMED")

    def test_other_recipient_is_excluded(self):
        result = correlate_combat_candidates(active_timeline(), [combat(3, scope="OTHER")])
        self.assertEqual(result.results[0].disposition, "EXCLUDED")

    def test_unknown_recipient_abstains(self):
        result = correlate_combat_candidates(active_timeline(), [combat(3, scope="UNKNOWN")])
        self.assertEqual(result.results[0].disposition, "ABSTAINED")

    def test_mismatched_match_identity_abstains(self):
        result = correlate_combat_candidates(active_timeline(), [combat(3, match_id="M2")])
        self.assertEqual(result.results[0].reason, "COMBAT_MATCH_ID_MISMATCH")

    def test_mismatched_round_identity_abstains(self):
        result = correlate_combat_candidates(active_timeline(), [combat(3, round_id="R2")])
        self.assertEqual(result.results[0].reason, "COMBAT_ROUND_ID_MISMATCH")

    def test_event_before_or_at_snapshot_order_rejects_batch(self):
        for order in (1, 2):
            with self.subTest(order=order):
                result = correlate_combat_candidates(active_timeline(), [combat(order)])
                self.assertEqual(result.disposition, "REJECTED")
                self.assertEqual(result.reason, "COMBAT_EVENT_NOT_AFTER_SESSION_SNAPSHOT")

    def test_inactive_round_rejects_correlation(self):
        timeline = build_session_timeline([
            lifecycle(1, "m1", "match.started", round_id=None),
            lifecycle(2, "r1", "round.started"),
            lifecycle(3, "r2", "round.ended"),
        ])
        result = correlate_combat_candidates(timeline, [combat(4)])
        self.assertEqual(result.reason, "NO_ACTIVE_MATCH_AND_ROUND")

    def test_ended_match_rejects_correlation(self):
        timeline = build_session_timeline([
            lifecycle(1, "m1", "match.started", round_id=None),
            lifecycle(2, "r1", "round.started"),
            lifecycle(3, "m2", "match.ended", round_id=None),
        ])
        result = correlate_combat_candidates(timeline, [combat(4)])
        self.assertEqual(result.reason, "NO_ACTIVE_MATCH_AND_ROUND")

    def test_duplicate_orders_reject_batch(self):
        result = correlate_combat_candidates(active_timeline(), [combat(3), combat(3, "c2")])
        self.assertEqual(result.reason, "DUPLICATE_TIMELINE_ORDER")

    def test_duplicate_event_ids_reject_batch(self):
        result = correlate_combat_candidates(active_timeline(), [combat(3), combat(4)])
        self.assertEqual(result.reason, "DUPLICATE_EVENT_ID_IN_BATCH")

    def test_invalid_order_rejects_batch(self):
        result = correlate_combat_candidates(active_timeline(), [combat(True)])
        self.assertEqual(result.reason, "MISSING_OR_INVALID_TIMELINE_ORDER")

    def test_live_provider_source_never_correlates(self):
        fixture = combat(3)
        fixture["source_class"] = "LIVE_PROVIDER"
        result = correlate_combat_candidates(active_timeline(), [fixture])
        self.assertEqual(result.results[0].disposition, "ABSTAINED")

    def test_no_player_identity_is_emitted(self):
        result = correlate_combat_candidates(active_timeline(), [combat(3)])
        rendered = repr(result)
        self.assertNotIn("MUST_NOT_ESCAPE", rendered)
        self.assertNotIn("player_name", rendered)

    def test_empty_batch_is_valid(self):
        result = correlate_combat_candidates(active_timeline(), [])
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.results, ())

    def test_event_limit_is_enforced(self):
        events = (combat(index + 3, f"c{index}") for index in range(MAX_COMBAT_EVENTS + 1))
        result = correlate_combat_candidates(active_timeline(), events)
        self.assertEqual(result.disposition, "REJECTED")
        self.assertEqual(result.reason, "COMBAT_EVENT_LIMIT_EXCEEDED")


if __name__ == "__main__":
    unittest.main()
