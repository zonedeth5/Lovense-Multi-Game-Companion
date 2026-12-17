"""CI-safe unit tests for clean-room UE / Fortnite `.replay` parser."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from fortnite_replay_parser import (  # noqa: E402
    ReplayParseError,
    build_synthetic_replay_bytes,
    parse_replay_bytes,
    replay_events_to_lmgc_cues,
)


class FortniteReplayParserTests(unittest.TestCase):
    def test_v7_encrypted_replay_parses_plaintext_events(self) -> None:
        raw = build_synthetic_replay_bytes(
            friendly_name="FN_ZeroBuild_Match01",
            length_in_ms=180_000,
            encrypted=True,
            events=[
                ("ev_1", "playerElim", "elim_opponent", 12_500, 12_500),
                ("ev_2", "combat", "shieldBreak", 24_250, 24_250),
                ("ev_3", "combat", "playerKnocked_DBNO", 25_000, 25_000),
                ("ev_4", "matchEnd", "VictoryRoyale", 175_000, 175_000),
            ],
        )
        summary = parse_replay_bytes(raw)
        self.assertEqual(summary.friendly_name, "FN_ZeroBuild_Match01")
        self.assertTrue(summary.encrypted)
        self.assertEqual(len(summary.events), 4)

        cues = replay_events_to_lmgc_cues(summary)
        self.assertEqual([c["event_type"] for c in cues], ["elimination", "shield_crack", "knocked", "victory"])
        self.assertAlmostEqual(cues[1]["video_time_sec"], 24.25, places=3)

    def test_utf16_fstrings_and_corrupt_rejection(self) -> None:
        raw = build_synthetic_replay_bytes(
            friendly_name="FN_UTF16",
            encrypted=False,
            utf16_strings=True,
            events=[("e1", "playerElim", "elim", 5000, 5000)],
        )
        summary = parse_replay_bytes(raw)
        self.assertEqual(summary.friendly_name, "FN_UTF16")
        self.assertEqual(len(summary.events), 1)

        with self.assertRaises(ReplayParseError):
            parse_replay_bytes(b"BAD_MAGIC_BYTES_1234")
        with self.assertRaises(ReplayParseError):
            parse_replay_bytes(raw[:12])


if __name__ == "__main__":
    unittest.main()
