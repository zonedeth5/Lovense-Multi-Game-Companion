import unittest

from round_lifecycle import (
    MAX_PROCESSED_EVENT_IDS,
    RoundLifecycleState,
    reduce_round_lifecycle,
)


def event(event_id, event_type, *, match_id="MATCH-1", round_id="ROUND-1",
          game_id="overwatch_2", source_class="LOCAL_SIMULATION",
          source_health="HEALTHY", disposition="OFFLINE_ONLY", schema="0.1"):
    return {
        "schema_version": schema,
        "event_id": event_id,
        "event_type": event_type,
        "source_adapter": "synthetic-round-fixture",
        "source_class": source_class,
        "game_id": game_id,
        "observed_at": "2026-12-16T12:00:00Z",
        "evidence_reference": "fixture:" + event_id,
        "source_health": source_health,
        "tos_risk_class": "R2",
        "live_use_disposition": disposition,
        "payload": {"match_id": match_id, "round_id": round_id},
    }


class RoundLifecycleTests(unittest.TestCase):
    def test_start_and_matching_end(self):
        started = reduce_round_lifecycle(
            RoundLifecycleState(), event("E1", "round.started")
        )
        self.assertEqual(started.disposition, "APPLIED")
        self.assertEqual(started.state.status, "ACTIVE")
        ended = reduce_round_lifecycle(
            started.state, event("E2", "round.ended")
        )
        self.assertEqual(ended.disposition, "APPLIED")
        self.assertEqual(ended.state.status, "ENDED")

    def test_orphan_end_abstains_without_mutation(self):
        initial = RoundLifecycleState()
        result = reduce_round_lifecycle(initial, event("E1", "round.ended"))
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "ORPHAN_ROUND_END")
        self.assertIs(result.state, initial)

    def test_mismatched_round_or_match_identity_preserves_active_state(self):
        started = reduce_round_lifecycle(
            RoundLifecycleState(), event("E1", "round.started")
        )
        for match_id, round_id in [("MATCH-2", "ROUND-1"), ("MATCH-1", "ROUND-2")]:
            with self.subTest(match_id=match_id, round_id=round_id):
                result = reduce_round_lifecycle(
                    started.state,
                    event("E2-" + match_id + round_id, "round.ended",
                          match_id=match_id, round_id=round_id),
                )
                self.assertEqual(result.disposition, "ABSTAINED")
                self.assertEqual(result.reason, "ROUND_IDENTITY_MISMATCH")
                self.assertEqual(result.state, started.state)

    def test_conflicting_start_does_not_replace_active_round(self):
        started = reduce_round_lifecycle(
            RoundLifecycleState(), event("E1", "round.started")
        )
        result = reduce_round_lifecycle(
            started.state, event("E2", "round.started", round_id="ROUND-2")
        )
        self.assertEqual(result.disposition, "ABSTAINED")
        self.assertEqual(result.reason, "CONFLICTING_ROUND_START")
        self.assertEqual(result.state, started.state)

    def test_same_active_round_start_is_semantic_duplicate(self):
        started = reduce_round_lifecycle(
            RoundLifecycleState(), event("E1", "round.started")
        )
        duplicate = reduce_round_lifecycle(
            started.state, event("E2", "round.started")
        )
        self.assertEqual(duplicate.disposition, "DUPLICATE_IGNORED")
        self.assertEqual(duplicate.reason, "ROUND_ALREADY_ACTIVE")
        self.assertEqual(duplicate.state.status, "ACTIVE")
        self.assertIn("E2", duplicate.state.processed_event_ids)

    def test_same_ended_round_start_is_semantic_duplicate(self):
        started = reduce_round_lifecycle(
            RoundLifecycleState(), event("E1", "round.started")
        )
        ended = reduce_round_lifecycle(
            started.state, event("E2", "round.ended")
        )
        duplicate = reduce_round_lifecycle(
            ended.state, event("E3", "round.started")
        )
        self.assertEqual(duplicate.disposition, "DUPLICATE_IGNORED")
        self.assertEqual(duplicate.reason, "ROUND_ALREADY_ENDED")
        self.assertEqual(duplicate.state.status, "ENDED")

    def test_new_round_after_end_is_accepted(self):
        started = reduce_round_lifecycle(
            RoundLifecycleState(), event("E1", "round.started")
        )
        ended = reduce_round_lifecycle(
            started.state, event("E2", "round.ended")
        )
        next_round = reduce_round_lifecycle(
            ended.state, event("E3", "round.started", round_id="ROUND-2")
        )
        self.assertEqual(next_round.disposition, "APPLIED")
        self.assertEqual(next_round.state.status, "ACTIVE")
        self.assertEqual(next_round.state.round_id, "ROUND-2")

    def test_duplicate_event_id_is_ignored(self):
        started = reduce_round_lifecycle(
            RoundLifecycleState(), event("E1", "round.started")
        )
        duplicate = reduce_round_lifecycle(
            started.state, event("E1", "round.ended")
        )
        self.assertEqual(duplicate.disposition, "DUPLICATE_IGNORED")
        self.assertEqual(duplicate.reason, "DUPLICATE_EVENT_ID")
        self.assertEqual(duplicate.state, started.state)

    def test_wrong_game_source_health_and_live_disposition_abstain(self):
        cases = [
            ({"game_id": "fortnite_zero_build"}, "WRONG_GAME_ID"),
            ({"source_class": "LIVE_PROVIDER"}, "SOURCE_CLASS_NOT_ALLOWED_OFFLINE"),
            ({"source_health": "UNAVAILABLE"}, "SOURCE_NOT_READY"),
            ({"disposition": "REVIEW_REQUIRED"}, "LIVE_USE_NOT_ENABLED"),
            ({"schema": "9.9"}, "UNSUPPORTED_SCHEMA_VERSION"),
        ]
        for overrides, reason in cases:
            kwargs = dict(overrides)
            if "disposition" in kwargs:
                kwargs["disposition"] = kwargs.pop("disposition")
            result = reduce_round_lifecycle(
                RoundLifecycleState(), event("E1", "round.started", **kwargs)
            )
            self.assertEqual(result.disposition, "ABSTAINED")
            self.assertEqual(result.reason, reason)

    def test_required_round_identity_is_not_inferred(self):
        for payload in ({"match_id": "MATCH-1"}, {"round_id": "ROUND-1"}, {}):
            with self.subTest(payload=payload):
                candidate = event("E1", "round.started")
                candidate["payload"] = payload
                with self.assertRaises(ValueError):
                    reduce_round_lifecycle(RoundLifecycleState(), candidate)

    def test_processed_event_ids_are_bounded(self):
        state = RoundLifecycleState()
        for index in range(MAX_PROCESSED_EVENT_IDS + 5):
            result = reduce_round_lifecycle(
                state, event(f"E{index}", "round.started",
                             match_id=f"M{index}", round_id=f"R{index}")
            )
            state = result.state
            # The first event starts; later conflicting starts abstain, so
            # advance the state only with the accepted event ID using semantic
            # duplicates for a single active round.
            if index > 0:
                state = reduce_round_lifecycle(
                    state, event(f"D{index}", "round.started")
                ).state
        self.assertLessEqual(len(state.processed_event_ids), MAX_PROCESSED_EVENT_IDS)


if __name__ == "__main__":
    unittest.main()
