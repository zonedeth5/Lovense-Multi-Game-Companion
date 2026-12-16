"""Unit and adversarial tests for the OW2 Workshop Inspector log tailer."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from prototype.experiments.workshop_log_tailer import ow2_workshop_tailer as tailer


class WorkshopTailerTests(unittest.TestCase):
    def test_whitelisted_parser_ignores_arbitrary_lines_and_pii(self) -> None:
        self.assertEqual(
            tailer.parse_inspector_line("[12:34:56] LMGC:EVENT:elimination:0.95"),
            tailer.WorkshopEvent("elimination", 0.95),
        )
        self.assertEqual(
            tailer.parse_inspector_line("LMGC:EVENT:final_blow:1.0"),
            tailer.WorkshopEvent("final_blow", 1.0),
        )
        # Adversarial / non-matching lines must return None.
        for bad in (
            "[12:34:56] Player BattleTag#1234 joined the game",
            "LMGC:EVENT:InvalidUpper:1.0",
            "LMGC:EVENT:elimination:1.5",
            "LMGC:EVENT:elimination:-0.1",
            "LMGC:EVENT:elimination:nan",
            "LMGC:EVENT:kill;rm -rf:1.0",
        ):
            self.assertIsNone(tailer.parse_inspector_line(bad), bad)

    def test_shared_write_and_truncation_recovery(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "Overwatch.log"
            log_file.write_text("[00:00:01] startup\n", encoding="utf-8")

            # Keep writer handle open concurrently (simulates Overwatch.exe holding file open).
            with log_file.open("a", encoding="utf-8") as writer:
                t = tailer.LogTailer(log_file, from_end=True)
                self.assertEqual(t.poll_events(), [])

                writer.write("[00:00:02] LMGC:EVENT:elimination:1.0\n")
                writer.write("[00:00:02] unrelated battle tag info\n")
                writer.flush()
                events = t.poll_events()
                self.assertEqual(events, [tailer.WorkshopEvent("elimination", 1.0)])
                self.assertEqual(t.poll_events(), [])

            # Simulate game restart / log truncation.
            log_file.write_text("[00:00:00] LMGC:EVENT:assist:0.85\n", encoding="utf-8")
            self.assertEqual(t.poll_events(), [tailer.WorkshopEvent("assist", 0.85)])


if __name__ == "__main__":
    unittest.main(verbosity=2)
