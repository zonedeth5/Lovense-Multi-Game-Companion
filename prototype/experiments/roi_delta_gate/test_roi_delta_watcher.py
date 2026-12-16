"""Unit and benchmark tests for ROI structural delta & dHash pre-filter gate."""
from __future__ import annotations

import unittest

from PIL import Image, ImageDraw

from prototype.experiments.roi_delta_gate import roi_delta_watcher as rdw


class RoiDeltaGateTests(unittest.TestCase):
    def _hud_frame(self, bg: int, kill_row: bool) -> Image.Image:
        img = Image.new("RGB", (320, 180), (bg, bg, bg + 5))
        draw = ImageDraw.Draw(img)
        # Subtle static HUD corner border
        draw.rectangle([10, 10, 310, 40], outline=(80, 85, 95), width=2)
        if kill_row:
            draw.rectangle([20, 55, 300, 95], fill=(220, 45, 45))
            draw.rectangle([230, 62, 290, 88], fill=(245, 245, 245))
        return img

    def test_uniform_brightness_drift_is_skipped_while_kill_row_triggers(self) -> None:
        gate = rdw.RoiDeltaGate(l1_threshold=4.5, dhash_threshold=3, max_skip_frames=20)
        # First frame always runs.
        self.assertTrue(gate.should_infer(self._hud_frame(30, False)))
        # Uniform brightness drift (+12 across whole ROI) should NOT trigger inference.
        self.assertFalse(gate.should_infer(self._hud_frame(42, False)))
        # Appearance of structural kill row MUST trigger immediately.
        self.assertTrue(gate.should_infer(self._hud_frame(42, True)))

    def test_100_frame_benchmark_achieves_over_80pct_skip_with_100pct_recall(self) -> None:
        frames: list[Image.Image] = []
        expected_events: list[int] = []
        for i in range(100):
            # Two brief killfeed bursts: frames 20..25 and 70..75; subtle brightness drift otherwise.
            is_kill = (20 <= i <= 25) or (70 <= i <= 75)
            frames.append(self._hud_frame(25 + (i % 8), is_kill))
            if i in (20, 70):
                expected_events.append(i)

        calls = 0

        def fake_detector(img: Image.Image) -> bool:
            nonlocal calls
            calls += 1
            # Detect red kill bar presence
            return img.getpixel((100, 75))[0] > 180

        gate = rdw.RoiDeltaGate(l1_threshold=4.5, dhash_threshold=3, max_skip_frames=20)
        results = rdw.run_gated_sequence(frames, fake_detector, gate)

        self.assertGreater(gate.stats.skip_rate, 0.80)
        self.assertLess(calls, 20)
        for idx in expected_events:
            self.assertTrue(results[idx], f"missed event onset at frame {idx}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
