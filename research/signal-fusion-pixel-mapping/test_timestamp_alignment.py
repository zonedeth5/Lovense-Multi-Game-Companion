import unittest

from timestamp_alignment import (
    TimedEvidence,
    assess_evidence,
    within_alignment_window,
)


class TimestampAlignmentTests(unittest.TestCase):
    def make(self, event_time=99.0, offset=0.0, uncertainty=0.01, domain="game_clock"):
        return TimedEvidence(
            source="screen",
            event_time=event_time,
            arrival_time=100.0,
            clock_domain=domain,
            offset_to_reference=offset,
            offset_uncertainty=uncertainty,
        )

    def assess(self, item, **overrides):
        args = {
            "now_reference_time": 100.0,
            "max_age_seconds": 2.0,
            "max_future_skew_seconds": 0.1,
            "max_offset_uncertainty_seconds": 0.05,
        }
        args.update(overrides)
        return assess_evidence(item, **args)

    def test_valid_offset_correction(self):
        result = self.assess(self.make(event_time=98.0, offset=1.0))
        self.assertTrue(result.eligible)
        self.assertEqual(99.0, result.corrected_event_time)
        self.assertEqual("eligible", result.reason)

    def test_unknown_clock_is_rejected(self):
        result = self.assess(self.make(domain=None))
        self.assertFalse(result.eligible)
        self.assertEqual("unknown_event_clock", result.reason)

    def test_missing_offset_calibration_is_rejected(self):
        item = self.make()
        item = TimedEvidence(item.source, item.event_time, item.arrival_time, item.clock_domain)
        self.assertEqual("uncalibrated_clock_offset", self.assess(item).reason)

    def test_stale_and_future_events_are_rejected(self):
        stale = self.assess(self.make(event_time=90.0))
        future = self.assess(self.make(event_time=101.0))
        self.assertEqual("stale_event", stale.reason)
        self.assertEqual("event_from_future", future.reason)

    def test_excessive_clock_uncertainty_is_rejected(self):
        result = self.assess(self.make(uncertainty=0.5))
        self.assertEqual("clock_uncertainty_too_high", result.reason)

    def test_alignment_requires_both_inputs_eligible(self):
        a = self.assess(self.make(event_time=99.0))
        b = self.assess(self.make(event_time=99.2, offset=-0.1))
        self.assertTrue(within_alignment_window(a, b, tolerance_seconds=0.11))
        self.assertFalse(within_alignment_window(a, b, tolerance_seconds=0.05))
        stale = self.assess(self.make(event_time=90.0))
        self.assertFalse(within_alignment_window(a, stale, tolerance_seconds=1.0))

    def test_invalid_limits_rejected(self):
        with self.assertRaises(ValueError):
            within_alignment_window(
                self.assess(self.make()), self.assess(self.make()), tolerance_seconds=-1
            )


if __name__ == "__main__":
    unittest.main()
