import unittest

from combat_event_policy import classify_combat_event_candidate
from combat_event_correlation import (
    CombatCorrelation,
    CombatCorrelationBatch,
    correlate_combat_candidates,
)
from haptic_intent_mapping import (
    MAX_INTENT_EVENTS,
    map_correlated_events_to_haptic_intents,
)
from session_timeline import build_session_timeline


def lifecycle(order, event_id, event_type, match_id="M1", round_id="R1"):
    payload = {}
    if match_id is not None:
        payload["match_id"] = match_id
    if round_id is not None:
        payload["round_id"] = round_id
    return {
        "timeline_order": order, "schema_version": "0.1",
        "event_id": event_id, "event_type": event_type,
        "source_adapter": "synthetic-fixture",
        "source_class": "LOCAL_SIMULATION", "game_id": "overwatch_2",
        "observed_at": "2026-12-16T00:00:00Z",
        "evidence_reference": "fixture:" + event_id,
        "source_health": "HEALTHY", "tos_risk_class": "R2",
        "live_use_disposition": "OFFLINE_ONLY", "payload": payload,
    }


def combat(order, event_id, event_type="combat.kill", scope="SELF_CONFIRMED"):
    return {
        "timeline_order": order, "schema_version": "0.1",
        "event_id": event_id, "event_type": event_type,
        "source_adapter": "synthetic-fixture",
        "source_class": "LOCAL_SIMULATION", "game_id": "overwatch_2",
        "observed_at": "2026-12-16T00:01:00Z",
        "evidence_reference": "fixture:" + event_id,
        "source_health": "HEALTHY", "tos_risk_class": "R2",
        "live_use_disposition": "OFFLINE_ONLY",
        "payload": {
            "recipient_scope": scope, "match_id": "M1", "round_id": "R1",
            "player_name": "PRIVATE-IDENTITY-MUST-NOT-ESCAPE",
        },
    }


def active_timeline():
    return build_session_timeline([
        lifecycle(1, "m1", "match.started", round_id=None),
        lifecycle(2, "r1", "round.started"),
    ])


def correlate(events):
    return correlate_combat_candidates(active_timeline(), events)


class HapticIntentMappingTests(unittest.TestCase):
    def test_kill_maps_to_abstract_intent(self):
        events = [combat(3, "k1", "combat.kill")]
        result = map_correlated_events_to_haptic_intents(correlate(events), events)
        self.assertEqual(result.disposition, "APPLIED")
        intent = result.intents[0]
        self.assertEqual(intent.profile, "OW2_KILL_CONFIRM")
        self.assertEqual(intent.intensity_class, "MEDIUM")
        self.assertEqual(intent.duration_ms, 180)
        self.assertEqual(intent.disposition, "PROPOSED_OFFLINE_ONLY")

    def test_assist_and_death_have_distinct_profiles(self):
        events = [
            combat(3, "a1", "combat.assist"),
            combat(4, "d1", "combat.death"),
        ]
        result = map_correlated_events_to_haptic_intents(correlate(events), events)
        self.assertEqual(
            [intent.profile for intent in result.intents],
            ["OW2_ASSIST_CONFIRM", "OW2_DEATH_NOTICE"],
        )

    def test_other_and_unknown_scope_do_not_create_intents(self):
        events = [
            combat(3, "o1", scope="OTHER"),
            combat(4, "u1", scope="UNKNOWN"),
        ]
        result = map_correlated_events_to_haptic_intents(correlate(events), events)
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.intents, ())

    def test_only_correlated_offline_results_create_intents(self):
        events = [combat(3, "k1")]
        correlation = CombatCorrelationBatch((
            CombatCorrelation("k1", "combat.kill", 3, "ABSTAINED", "test"),
        ), "APPLIED", None)
        result = map_correlated_events_to_haptic_intents(correlation, events)
        self.assertEqual(result.intents, ())

    def test_failed_correlation_rejects_mapping(self):
        events = [combat(3, "k1")]
        correlation = CombatCorrelationBatch((), "REJECTED", "bad")
        result = map_correlated_events_to_haptic_intents(correlation, events)
        self.assertEqual(result.disposition, "REJECTED")
        self.assertEqual(result.reason, "COMBAT_CORRELATION_NOT_APPLIED")

    def test_event_count_must_match_correlation(self):
        events = [combat(3, "k1")]
        correlation = correlate(events)
        result = map_correlated_events_to_haptic_intents(correlation, [])
        self.assertEqual(result.reason, "CORRELATION_EVENT_COUNT_MISMATCH")

    def test_event_metadata_must_match_correlation(self):
        events = [combat(3, "k1")]
        correlation = correlate(events)
        changed = [dict(events[0], event_type="combat.death")]
        result = map_correlated_events_to_haptic_intents(correlation, changed)
        self.assertEqual(result.reason, "CORRELATION_EVENT_TYPE_MISMATCH")

    def test_event_order_must_match_correlation(self):
        events = [combat(3, "k1")]
        correlation = correlate(events)
        changed = [dict(events[0], timeline_order=4)]
        result = map_correlated_events_to_haptic_intents(correlation, changed)
        self.assertEqual(result.reason, "CORRELATION_EVENT_ORDER_MISMATCH")

    def test_self_scope_is_revalidated_before_mapping(self):
        events = [combat(3, "k1")]
        correlation = correlate(events)
        tampered = [dict(events[0], payload={**events[0]["payload"], "recipient_scope": "OTHER"})]
        result = map_correlated_events_to_haptic_intents(correlation, tampered)
        self.assertEqual(result.reason, "SELF_SCOPE_POLICY_REVALIDATION_FAILED")

    def test_raw_identity_and_payload_are_not_emitted(self):
        events = [combat(3, "k1")]
        result = map_correlated_events_to_haptic_intents(correlate(events), events)
        rendered = repr(result)
        self.assertNotIn("PRIVATE-IDENTITY", rendered)
        self.assertNotIn("player_name", rendered)

    def test_output_is_always_live_disabled(self):
        events = [combat(3, "k1")]
        result = map_correlated_events_to_haptic_intents(correlate(events), events)
        self.assertEqual(result.policy_status, "LIVE_DISABLED")

    def test_duplicate_event_ids_reject_batch(self):
        events = [combat(3, "k1"), combat(4, "k1")]
        correlation = CombatCorrelationBatch((), "APPLIED", None)
        result = map_correlated_events_to_haptic_intents(correlation, events)
        self.assertEqual(result.reason, "CORRELATION_EVENT_COUNT_MISMATCH")

    def test_live_provider_event_cannot_be_mapped(self):
        events = [combat(3, "k1")]
        correlation = correlate(events)
        tampered = [dict(events[0], source_class="LIVE_PROVIDER")]
        result = map_correlated_events_to_haptic_intents(correlation, tampered)
        self.assertEqual(result.reason, "SELF_SCOPE_POLICY_REVALIDATION_FAILED")

    def test_empty_batch_is_valid(self):
        correlation = CombatCorrelationBatch((), "APPLIED", None)
        result = map_correlated_events_to_haptic_intents(correlation, [])
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.intents, ())

    def test_event_limit_is_enforced(self):
        correlation = CombatCorrelationBatch((), "APPLIED", None)
        events = (combat(i, f"e{i}") for i in range(MAX_INTENT_EVENTS + 1))
        result = map_correlated_events_to_haptic_intents(correlation, events)
        self.assertEqual(result.reason, "HAPTIC_INTENT_EVENT_LIMIT_EXCEEDED")


if __name__ == "__main__":
    unittest.main()
