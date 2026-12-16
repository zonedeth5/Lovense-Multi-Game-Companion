import unittest

from session_lifecycle import MatchLifecycleState, reduce_match_lifecycle


def event(event_id, event_type, *, match_id="MATCH-1", game_id="overwatch_2",
          health="HEALTHY", disposition="OFFLINE_ONLY"):
    payload = {}
    if match_id is not None:
        payload["match_id"] = match_id
    return {
        "schema_version": "0.1",
        "event_id": event_id,
        "event_type": event_type,
        "source_adapter": "synthetic-fixture",
        "source_class": "LOCAL_SIMULATION",
        "game_id": game_id,
        "observed_at": "2026-12-16T12:00:00Z",
        "event_time_estimate": None,
        "sequence": None,
        "confidence": None,
        "evidence_reference": "fixture:" + event_id,
        "source_health": health,
        "tos_risk_class": "R2",
        "live_use_disposition": disposition,
        "payload": payload,
    }


class MatchLifecycleTests(unittest.TestCase):
    def test_match_start_moves_unknown_state_to_active(self):
        result = reduce_match_lifecycle(
            MatchLifecycleState(),
            event("E-1", "match.started"),
        )
        self.assertEqual(result.disposition, "APPLIED")
        self.assertIsNone(result.reason)
        self.assertEqual(result.state.status, "ACTIVE")
        self.assertEqual(result.state.match_id, "MATCH-1")

    def test_matching_match_end_moves_active_state_to_ended(self):
        started = reduce_match_lifecycle(
            MatchLifecycleState(),
            event("E-1", "match.started"),
        )
        ended = reduce_match_lifecycle(
            started.state,
            event("E-2", "match.ended"),
        )
        self.assertEqual(ended.disposition, "APPLIED")
        self.assertEqual(ended.state.status, "ENDED")
        self.assertEqual(ended.state.match_id, "MATCH-1")

    def test_exact_event_id_duplicate_is_ignored_idempotently(self):
        first = reduce_match_lifecycle(
            MatchLifecycleState(),
            event("E-1", "match.started"),
        )
        second = reduce_match_lifecycle(
            first.state,
            event("E-1", "match.started"),
        )
        self.assertEqual(second.disposition, "DUPLICATE_IGNORED")
        self.assertEqual(second.reason, "DUPLICATE_EVENT_ID")
        self.assertEqual(second.state, first.state)

    def test_orphan_match_end_does_not_claim_a_match_ended(self):
        result = reduce_match_lifecycle(
            MatchLifecycleState(),
            event("E-1", "match.ended"),
        )
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "ORPHAN_MATCH_END")
        self.assertEqual(result.state.status, "UNKNOWN")

    def test_mismatched_end_match_id_fails_closed(self):
        started = reduce_match_lifecycle(
            MatchLifecycleState(),
            event("E-1", "match.started", match_id="MATCH-1"),
        )
        result = reduce_match_lifecycle(
            started.state,
            event("E-2", "match.ended", match_id="MATCH-2"),
        )
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "MATCH_ID_MISMATCH")
        self.assertEqual(result.state.status, "UNKNOWN")
        self.assertIsNone(result.state.match_id)

    def test_missing_end_match_id_is_ambiguous_when_active_id_is_known(self):
        started = reduce_match_lifecycle(
            MatchLifecycleState(),
            event("E-1", "match.started", match_id="MATCH-1"),
        )
        result = reduce_match_lifecycle(
            started.state,
            event("E-2", "match.ended", match_id=None),
        )
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "MATCH_ID_MISMATCH")
        self.assertEqual(result.state.status, "UNKNOWN")

    def test_overlapping_start_with_different_match_id_fails_closed(self):
        started = reduce_match_lifecycle(
            MatchLifecycleState(),
            event("E-1", "match.started", match_id="MATCH-1"),
        )
        result = reduce_match_lifecycle(
            started.state,
            event("E-2", "match.started", match_id="MATCH-2"),
        )
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "CONFLICTING_MATCH_START")
        self.assertEqual(result.state.status, "UNKNOWN")
        self.assertIsNone(result.state.match_id)

    def test_same_match_start_with_new_event_id_is_semantic_duplicate(self):
        started = reduce_match_lifecycle(
            MatchLifecycleState(),
            event("E-1", "match.started", match_id="MATCH-1"),
        )
        replay = reduce_match_lifecycle(
            started.state,
            event("E-2", "match.started", match_id="MATCH-1"),
        )
        self.assertEqual(replay.disposition, "DUPLICATE_IGNORED")
        self.assertEqual(replay.reason, "MATCH_ALREADY_ACTIVE")
        self.assertEqual(replay.state.status, "ACTIVE")
        self.assertEqual(replay.state.match_id, "MATCH-1")

    def test_same_match_end_with_new_event_id_is_semantic_duplicate(self):
        started = reduce_match_lifecycle(
            MatchLifecycleState(),
            event("E-1", "match.started", match_id="MATCH-1"),
        )
        ended = reduce_match_lifecycle(
            started.state,
            event("E-2", "match.ended", match_id="MATCH-1"),
        )
        replay = reduce_match_lifecycle(
            ended.state,
            event("E-3", "match.ended", match_id="MATCH-1"),
        )
        self.assertEqual(replay.disposition, "DUPLICATE_IGNORED")
        self.assertEqual(replay.reason, "MATCH_ALREADY_ENDED")
        self.assertEqual(replay.state.status, "ENDED")

    def test_start_after_end_requires_new_proven_match_identity(self):
        started = reduce_match_lifecycle(
            MatchLifecycleState(),
            event("E-1", "match.started", match_id=None),
        )
        ended = reduce_match_lifecycle(
            started.state,
            event("E-2", "match.ended", match_id=None),
        )
        ambiguous = reduce_match_lifecycle(
            ended.state,
            event("E-3", "match.started", match_id=None),
        )
        self.assertEqual(ambiguous.disposition, "ABSTAINED")
        self.assertEqual(ambiguous.reason, "AMBIGUOUS_MATCH_ID")
        self.assertEqual(ambiguous.state.status, "UNKNOWN")

    def test_wrong_game_is_abstained_without_mutating_state(self):
        initial = MatchLifecycleState()
        result = reduce_match_lifecycle(
            initial,
            event("E-1", "match.started", game_id="fortnite_zero_build"),
        )
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "WRONG_GAME_ID")
        self.assertEqual(result.state, initial)

    def test_live_review_required_event_is_abstained(self):
        initial = MatchLifecycleState()
        result = reduce_match_lifecycle(
            initial,
            event("E-1", "match.started", disposition="REVIEW_REQUIRED"),
        )
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "LIVE_USE_NOT_ENABLED")
        self.assertEqual(result.state, initial)

    def test_unavailable_source_health_is_abstained(self):
        initial = MatchLifecycleState()
        result = reduce_match_lifecycle(
            initial,
            event("E-1", "match.started", health="UNAVAILABLE"),
        )
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "SOURCE_NOT_READY")
        self.assertEqual(result.state, initial)

    def test_unknown_source_health_is_abstained(self):
        initial = MatchLifecycleState()
        result = reduce_match_lifecycle(
            initial,
            event("E-1", "match.started", health="UNKNOWN"),
        )
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "SOURCE_NOT_READY")
        self.assertEqual(result.state, initial)

    def test_unsupported_event_type_is_abstained(self):
        initial = MatchLifecycleState()
        result = reduce_match_lifecycle(
            initial,
            event("E-1", "combat.kill"),
        )
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "UNSUPPORTED_EVENT_TYPE")
        self.assertEqual(result.state, initial)

    def test_missing_event_id_is_rejected_as_malformed(self):
        fixture = event("E-1", "match.started")
        del fixture["event_id"]
        with self.assertRaisesRegex(ValueError, "event_id"):
            reduce_match_lifecycle(MatchLifecycleState(), fixture)

    def test_start_and_end_without_match_id_are_supported_for_one_unambiguous_match(self):
        started = reduce_match_lifecycle(
            MatchLifecycleState(),
            event("E-1", "match.started", match_id=None),
        )
        ended = reduce_match_lifecycle(
            started.state,
            event("E-2", "match.ended", match_id=None),
        )
        self.assertEqual(started.state.status, "ACTIVE")
        self.assertEqual(ended.disposition, "APPLIED")
        self.assertEqual(ended.state.status, "ENDED")
        self.assertIsNone(ended.state.match_id)


if __name__ == "__main__":
    unittest.main()
