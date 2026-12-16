import unittest

from haptic_intent_mapping import HapticIntent, HapticIntentBatch
from intent_queue_simulator import (
    MAX_QUEUE_CAPACITY,
    simulate_intent_queue,
)


def intent(event_id, order, profile=None, event_type="combat.kill", duration=180):
    return HapticIntent(
        event_id=event_id,
        event_type=event_type,
        timeline_order=order,
        profile=profile or "OW2_KILL_CONFIRM",
        intensity_class="MEDIUM",
        duration_ms=duration,
    )


def batch(*intents, disposition="APPLIED", policy_status="LIVE_DISABLED"):
    return HapticIntentBatch(tuple(intents), disposition, None, policy_status)


class IntentQueueSimulatorTests(unittest.TestCase):
    def test_fifo_execution_preserves_input_order(self):
        result = simulate_intent_queue(batch(intent("a", 2), intent("b", 3), intent("c", 4)))
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual([x.event_id for x in result.trace], ["a", "b", "c"])
        self.assertTrue(all(x.disposition == "SIMULATED_EXECUTION" for x in result.trace))

    def test_cooldown_separates_execution_ticks(self):
        result = simulate_intent_queue(
            batch(intent("a", 1), intent("b", 2), intent("c", 3)),
            cooldown_ticks=3,
        )
        ticks = [x.simulated_tick for x in result.trace]
        self.assertEqual(ticks, [1, 4, 7])

    def test_zero_cooldown_allows_same_tick_drain(self):
        result = simulate_intent_queue(
            batch(intent("a", 5), intent("b", 6), intent("c", 7)),
            cooldown_ticks=0,
        )
        self.assertEqual([x.simulated_tick for x in result.trace], [5, 6, 7])

    def test_exact_duplicate_event_id_is_ignored(self):
        result = simulate_intent_queue(
            batch(intent("a", 1), intent("a", 2))
        )
        self.assertEqual(result.accepted_count, 1)
        self.assertEqual(result.simulated_count, 1)
        self.assertEqual(result.duplicate_count, 1)
        self.assertEqual(result.trace[-1].disposition, "DUPLICATE_IGNORED")

    def test_conflicting_duplicate_event_id_rejects_batch(self):
        result = simulate_intent_queue(
            batch(intent("a", 1), intent("a", 2, profile="DIFFERENT"))
        )
        self.assertEqual(result.disposition, "REJECTED")
        self.assertEqual(result.reason, "CONFLICTING_DUPLICATE_EVENT_ID")

    def test_queue_capacity_overflow_is_traced(self):
        result = simulate_intent_queue(
            batch(intent("a", 1), intent("b", 2), intent("c", 3), intent("d", 4)),
            queue_capacity=1,
            cooldown_ticks=10,
        )
        self.assertEqual(result.accepted_count, 2)
        self.assertEqual(result.overflow_count, 2)
        self.assertEqual(result.simulated_count, 2)
        self.assertEqual(
            [x.disposition for x in result.trace],
            ["SIMULATED_EXECUTION", "QUEUE_OVERFLOW", "QUEUE_OVERFLOW", "SIMULATED_EXECUTION"],
        )

    def test_queue_drains_before_admission_when_cooldown_expires(self):
        result = simulate_intent_queue(
            batch(intent("a", 1), intent("b", 2), intent("c", 12)),
            queue_capacity=1,
            cooldown_ticks=5,
        )
        self.assertEqual(result.overflow_count, 0)
        self.assertEqual(result.simulated_count, 3)

    def test_out_of_order_timeline_is_rejected(self):
        result = simulate_intent_queue(batch(intent("a", 3), intent("b", 2)))
        self.assertEqual(result.reason, "INTENT_ORDER_NOT_STRICTLY_INCREASING")

    def test_negative_or_boolean_order_is_rejected(self):
        self.assertEqual(
            simulate_intent_queue(batch(intent("a", -1))).reason,
            "MISSING_OR_INVALID_TIMELINE_ORDER",
        )
        self.assertEqual(
            simulate_intent_queue(batch(intent("a", True))).reason,
            "MISSING_OR_INVALID_TIMELINE_ORDER",
        )

    def test_non_applied_batch_is_rejected(self):
        result = simulate_intent_queue(batch(intent("a", 1), disposition="REJECTED"))
        self.assertEqual(result.reason, "INTENT_BATCH_NOT_APPLIED")

    def test_live_enabled_policy_is_rejected(self):
        result = simulate_intent_queue(
            batch(intent("a", 1), policy_status="LIVE_ENABLED")
        )
        self.assertEqual(result.reason, "INTENT_BATCH_POLICY_NOT_LIVE_DISABLED")

    def test_intent_must_be_offline_only(self):
        unsafe = HapticIntent("a", "combat.kill", 1, "P", "LOW", 100, "LIVE")
        result = simulate_intent_queue(batch(unsafe))
        self.assertEqual(result.reason, "INTENT_NOT_OFFLINE_ONLY")

    def test_invalid_capacity_and_cooldown_are_rejected(self):
        with self.assertRaises(ValueError):
            simulate_intent_queue(batch(), queue_capacity=0)
        with self.assertRaises(ValueError):
            simulate_intent_queue(batch(), cooldown_ticks=-1)
        with self.assertRaises(ValueError):
            simulate_intent_queue(batch(), queue_capacity=MAX_QUEUE_CAPACITY + 1)

    def test_trace_contains_only_abstract_intent_metadata(self):
        result = simulate_intent_queue(batch(intent("private-event", 1)))
        rendered = repr(result)
        self.assertNotIn("device", rendered.lower())
        self.assertNotIn("recipient", rendered.lower())
        self.assertNotIn("transport", rendered.lower())
        self.assertEqual(result.policy_status, "LIVE_DISABLED")

    def test_empty_batch_is_valid(self):
        result = simulate_intent_queue(batch())
        self.assertEqual(result.disposition, "APPLIED")
        self.assertEqual(result.trace, ())
        self.assertEqual(result.simulated_count, 0)

    def test_input_batch_is_not_mutated(self):
        original = batch(intent("a", 1), intent("b", 2))
        before = original.intents
        simulate_intent_queue(original, cooldown_ticks=2)
        self.assertEqual(original.intents, before)


if __name__ == "__main__":
    unittest.main()
