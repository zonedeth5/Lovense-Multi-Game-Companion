"""CI-safe unit tests for prototype.dl.demo_visualizer."""

from __future__ import annotations

import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

try:
    from prototype.dl import demo_visualizer as dv
except ImportError:
    import demo_visualizer as dv  # type: ignore[no-redef]


class TestDemoVisualizer(unittest.TestCase):
    def _sample_cue_sheet(self, *, with_envelope: bool = True) -> dict:
        data = {
            "schema": "lmgc.haptic_cue_sheet.v1",
            "clip_duration_sec": 6.0,
            "primary_event": "multikill",
            "novelty_score": 18.5,
            "cues": [
                {
                    "offset_sec": 1.2,
                    "event_type": "elimination",
                    "source": "dl-cascade",
                    "confidence": 0.91,
                    "recommended_intensity_0_20": 10,
                    "recommended_duration_sec": 2,
                },
                {
                    "offset_sec": 3.4,
                    "event_type": "multikill",
                    "source": "hud_hook:multikill_combo",
                    "confidence": 0.88,
                    "recommended_intensity_0_20": 20,
                    "recommended_duration_sec": 3,
                },
            ],
        }
        if with_envelope:
            data["predictive_envelope_5hz"] = [
                {
                    "t_sec": 0.0,
                    "q10_low": 0.05,
                    "q50_mid": 0.15,
                    "q90_high": 0.30,
                    "u_policy": 0.14,
                    "climax_prob_3s": 0.42,
                },
                {
                    "t_sec": 0.2,
                    "q10_low": 0.10,
                    "q50_mid": 0.35,
                    "q90_high": 0.65,
                    "u_policy": 0.38,
                    "climax_prob_3s": 0.81,
                },
            ]
        return data

    def test_infer_game_from_name(self) -> None:
        self.assertEqual(dv.infer_game_from_name("ow2_match_clip_01_cue_sheet.json"), "Overwatch 2")
        self.assertEqual(dv.infer_game_from_name("fn_ch4s4_gameplay_clip_000_cue_sheet.json"), "Fortnite")
        self.assertEqual(dv.infer_game_from_name("unknown_game_clip_cue_sheet.json"), "Other")

    def test_governor_cap_pulse(self) -> None:
        self.assertEqual(dv.governor_cap_pulse(0), 0)
        self.assertEqual(dv.governor_cap_pulse(-5), 0)
        self.assertEqual(dv.governor_cap_pulse(math.nan), 0)
        self.assertEqual(dv.governor_cap_pulse(1), 1)
        self.assertEqual(dv.governor_cap_pulse(4), 1)
        self.assertEqual(dv.governor_cap_pulse(8), 2)
        self.assertEqual(dv.governor_cap_pulse(10), 3)
        self.assertEqual(dv.governor_cap_pulse(16), 4)
        self.assertEqual(dv.governor_cap_pulse(20), 5)
        self.assertEqual(dv.governor_cap_pulse(99), 5)

    def test_load_cue_sheet_with_and_without_envelope(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p_env = Path(tmp) / "ow2_clip_01_cue_sheet.json"
            p_env.write_text(json.dumps(self._sample_cue_sheet(with_envelope=True)), encoding="utf-8")
            clip = dv.load_cue_sheet(p_env)
            self.assertEqual(clip["game"], "Overwatch 2")
            self.assertTrue(clip["has_envelope"])
            self.assertEqual(clip["envelope_points"], 2)
            self.assertAlmostEqual(clip["peak_u_policy"], 0.38, places=4)
            self.assertAlmostEqual(clip["peak_climax_prob"], 0.81, places=4)
            self.assertEqual(clip["max_governor_level"], 5)

            p_no_env = Path(tmp) / "fn_clip_02_cue_sheet.json"
            p_no_env.write_text(json.dumps(self._sample_cue_sheet(with_envelope=False)), encoding="utf-8")
            clip2 = dv.load_cue_sheet(p_no_env)
            self.assertEqual(clip2["game"], "Fortnite")
            self.assertFalse(clip2["has_envelope"])
            self.assertEqual(clip2["envelope_points"], 0)
            self.assertEqual(clip2["cue_count"], 2)

    def test_build_showcase_and_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            (tmp_dir / "ow2_demo_cue_sheet.json").write_text(
                json.dumps(self._sample_cue_sheet(with_envelope=True)), encoding="utf-8"
            )
            (tmp_dir / "fn_demo_cue_sheet.json").write_text(
                json.dumps(self._sample_cue_sheet(with_envelope=False)), encoding="utf-8"
            )
            out_html = tmp_dir / "showcase.html"
            rc = dv.main(["--input", str(tmp_dir), "--output", str(out_html), "--title", "LMGC <Demo>"])
            self.assertEqual(rc, 0)
            self.assertTrue(out_html.is_file())
            content = out_html.read_text(encoding="utf-8")
            self.assertIn("<!DOCTYPE html>", content)
            self.assertIn("<svg", content)
            self.assertIn("q10_low", content)
            self.assertIn("q50_mid", content)
            self.assertIn("q90_high", content)
            self.assertIn("u_policy", content)
            self.assertIn("climax_prob_3s", content)
            self.assertIn("Governor-Capped 1..5", content)
            self.assertIn("LMGC &lt;Demo&gt;", content)
            self.assertIn("ow2_demo", content)
            self.assertIn("fn_demo", content)

    def test_build_showcase_raises_when_empty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                dv.build_showcase([tmp], output_path=Path(tmp) / "out.html")


if __name__ == "__main__":
    unittest.main()
