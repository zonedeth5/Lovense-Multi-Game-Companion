"""Unit and adversarial tests for the OW2 ONNX screen watcher."""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ow2_onnx_screen_watcher as watcher  # noqa: E402


class ScreenWatcherTests(unittest.TestCase):
    def test_letterbox_preserves_shape_and_range(self) -> None:
        img = Image.new("RGB", (730, 453), (20, 40, 60))
        tensor, scale, (pad_x, pad_y) = watcher.letterbox_rgb(img, 640)
        self.assertEqual(tensor.shape, (1, 3, 640, 640))
        self.assertEqual(tensor.dtype, np.float32)
        self.assertGreaterEqual(float(tensor.min()), 0.0)
        self.assertLessEqual(float(tensor.max()), 1.0)
        self.assertAlmostEqual(scale, 640.0 / 730.0, places=5)
        self.assertEqual(pad_x, 0)
        self.assertGreater(pad_y, 100)

    def test_compute_roi_box_1080p(self) -> None:
        x1, y1, x2, y2 = watcher.compute_roi_box(1920, 1080)
        self.assertGreater(x1, 1000)
        self.assertLess(x2, 1921)
        self.assertGreater(y2 - y1, 200)

    def test_decode_yolov8_nms_suppresses_duplicates(self) -> None:
        raw = np.zeros((1, 5, 10), dtype=np.float32)
        # Two overlapping boxes at anchor 0 and 1, one separate box at anchor 2, one sub-threshold at 3.
        raw[0, :, 0] = [100.0, 50.0, 200.0, 40.0, 0.92]
        raw[0, :, 1] = [105.0, 52.0, 198.0, 38.0, 0.81]
        raw[0, :, 2] = [100.0, 140.0, 200.0, 40.0, 0.76]
        raw[0, :, 3] = [300.0, 300.0, 50.0, 20.0, 0.20]

        dets = watcher.decode_yolov8_output(raw, conf_threshold=0.45, iou_threshold=0.45)
        self.assertEqual(len(dets), 2)
        self.assertAlmostEqual(dets[0].confidence, 0.92, places=5)
        self.assertAlmostEqual(dets[1].confidence, 0.76, places=5)

    def test_tracker_rising_edge_and_hysteresis(self) -> None:
        tracker = watcher.KillfeedRowTracker(confirm_frames=2, refractory_sec=1.5)
        d1 = [watcher.Detection(0, 0, 10, 10, 0.90)]
        d2 = [watcher.Detection(0, 0, 10, 10, 0.90), watcher.Detection(0, 20, 10, 30, 0.88)]

        # Single-frame glitch must NOT fire.
        self.assertIsNone(tracker.update(d1, 0.0))
        self.assertIsNone(tracker.update([], 0.1))

        # Two consecutive frames confirm row 1 -> fires once.
        self.assertIsNone(tracker.update(d1, 1.0))
        self.assertAlmostEqual(tracker.update(d1, 1.1), 0.90)

        # Held row does NOT re-fire.
        for t in (1.2, 1.3, 2.0, 5.0):
            self.assertIsNone(tracker.update(d1, t))

        # Second row appearing inside refractory window suppresses trigger, updates stable count.
        self.assertIsNone(tracker.update(d2, 2.1))
        self.assertIsNone(tracker.update(d2, 2.2))

        # Dropping to 0 rows never triggers an elimination event.
        self.assertIsNone(tracker.update([], 3.0))
        self.assertIsNone(tracker.update([], 3.1))

        # New kill after refractory window triggers again.
        self.assertIsNone(tracker.update(d1, 4.0))
        self.assertAlmostEqual(tracker.update(d1, 4.1), 0.90)

    def test_optional_real_onnx_model_smoke(self) -> None:
        model_path = None
        for cand in watcher.DEFAULT_MODEL_CANDIDATES:
            if cand.is_file():
                model_path = cand
                break
        if model_path is None:
            self.skipTest("killfeed.onnx not present on this host")
        detector = watcher.OnnxKillfeedDetector(model_path, conf_threshold=0.45)
        blank = Image.new("RGB", (730, 453), (20, 20, 20))
        dets, ms = detector.detect(blank)
        self.assertEqual(dets, [])
        self.assertGreater(ms, 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
