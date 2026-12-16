import unittest

from session_timeline import MAX_TIMELINE_EVENTS, build_session_timeline


def event(order, event_id, event_type, *, match_id="M1", round_id="R1"):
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
        "source_adapter": "timeline-fixture",
        "source_class": "LOCAL_SIMULATION",
        "game_id": "overwatch_2",
        "observed_at": "2026-12-16T12:00:00Z",
        "evidence_reference": "fixture:" + event_id,
        "source_health": "HEALTHY",
        "tos_risk_class": "R2",
        "live_use_disposition": "OFFLINE_ONLY",
        "payload": payload,
    }


class SessionTimelineTests(unittest.TestCase):
    def test_replays_match_and_round_events_in_explicit_order(self):
        result = build_session_timeline([
            event(30, "e3", "round.ended"),
            event(10, "e1", "match.started", round_id=None),
            event(20, "e2", "round.started"),
            event(40, "e4", "match.ended", round_id=None),
        ])
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual([entry.event_id for entry in result.entries], ["e1", "e2", "e3", "e4"])
        self.assertEqual(result.match_state.status, "ENDED")
        self.assertEqual(result.round_state.status, "UNKNOWN")
        self.assertTrue(all(entry.disposition == "APPLIED" for entry in result.entries))

    def test_missing_order_rejects_batch_without_partial_replay(self):
        first = event(1, "e1", "match.started", round_id=None)
        second = event(2, "e2", "match.ended", round_id=None)
        del second["timeline_order"]
        result = build_session_timeline([first, second])
        self.assertEqual(result.disposition, "REJECTED")
        self.assertEqual(result.reason, "MISSING_OR_INVALID_TIMELINE_ORDER")
        self.assertEqual(result.entries, ())
        self.assertEqual(result.match_state.status, "UNKNOWN")

    def test_duplicate_order_rejects_batch(self):
        result = build_session_timeline([
            event(1, "e1", "match.started", round_id=None),
            event(1, "e2", "match.ended", round_id=None),
        ])
        self.assertEqual(result.disposition, "REJECTED")
        self.assertEqual(result.reason, "DUPLICATE_TIMELINE_ORDER")

    def test_boolean_or_negative_order_is_invalid(self):
        for order in (True, -1, 1.5, "1"):
            with self.subTest(order=order):
                result = build_session_timeline([event(order, "e1", "match.started", round_id=None)])
                self.assertEqual(result.disposition, "REJECTED")
                self.assertEqual(result.reason, "MISSING_OR_INVALID_TIMELINE_ORDER")

    def test_round_without_active_match_abstains(self):
        result = build_session_timeline([event(1, "e1", "round.started")])
        self.assertEqual(result.entries[0].disposition, "ABSTAINED")
        self.assertEqual(result.entries[0].reason, "ROUND_WITHOUT_ACTIVE_MATCH")

    def test_round_with_wrong_match_identity_abstains(self):
        result = build_session_timeline([
            event(1, "e1", "match.started", match_id="M1", round_id=None),
            event(2, "e2", "round.started", match_id="M2"),
        ])
        self.assertEqual(result.entries[1].disposition, "ABSTAINED")
        self.assertEqual(result.entries[1].reason, "ROUND_MATCH_ID_MISMATCH")

    def test_round_state_resets_at_match_end(self):
        result = build_session_timeline([
            event(1, "e1", "match.started", round_id=None),
            event(2, "e2", "round.started"),
            event(3, "e3", "match.ended", round_id=None),
        ])
        self.assertEqual(result.match_state.status, "ENDED")
        self.assertEqual(result.round_state.status, "UNKNOWN")
        self.assertEqual(result.entries[-1].round_status, "UNKNOWN")

    def test_new_match_resets_prior_round_state(self):
        result = build_session_timeline([
            event(1, "e1", "match.started", match_id="M1", round_id=None),
            event(2, "e2", "round.started", match_id="M1", round_id="R1"),
            event(3, "e3", "match.ended", match_id="M1", round_id=None),
            event(4, "e4", "match.started", match_id="M2", round_id=None),
            event(5, "e5", "round.started", match_id="M2", round_id="R2"),
        ])
        self.assertEqual(result.match_state.match_id, "M2")
        self.assertEqual(result.round_state.match_id, "M2")
        self.assertEqual(result.round_state.round_id, "R2")

    def test_unsupported_event_rejects_batch(self):
        result = build_session_timeline([
            event(1, "e1", "match.started", round_id=None),
            event(2, "e2", "combat.kill"),
        ])
        self.assertEqual(result.disposition, "REJECTED")
        self.assertEqual(result.reason, "UNSUPPORTED_EVENT_TYPE")
        self.assertEqual(result.entries, ())

    def test_duplicate_event_id_across_event_types_rejects_batch(self):
        result = build_session_timeline([
            event(1, "same-id", "match.started", round_id=None),
            event(2, "same-id", "round.started"),
        ])
        self.assertEqual(result.disposition, "REJECTED")
        self.assertEqual(result.reason, "DUPLICATE_EVENT_ID_IN_BATCH")
        self.assertEqual(result.entries, ())

    def test_input_events_are_not_mutated(self):
        original = event(1, "e1", "match.started", round_id=None)
        before = dict(original)
        build_session_timeline([original])
        self.assertEqual(original, before)

    def test_empty_input_is_valid_empty_timeline(self):
        result = build_session_timeline([])
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.entries, ())
        self.assertEqual(result.match_state.status, "UNKNOWN")

    def test_event_limit_is_enforced(self):
        events = (event(index, f"e{index}", "match.started", round_id=None)
                  for index in range(MAX_TIMELINE_EVENTS + 1))
        result = build_session_timeline(events)
        self.assertEqual(result.disposition, "REJECTED")
        self.assertEqual(result.reason, "TIMELINE_EVENT_LIMIT_EXCEEDED")


if __name__ == "__main__":
    unittest.main()
