"""Unit and adversarial tests for the two-stage OW2 deep learning pipeline."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ow2_dl_pipeline as dlp  # noqa: E402


class TwoStagePipelineTests(unittest.TestCase):
    def test_decode_fast_detector_extracts_peak_and_suppresses_neighbors(self) -> None:
        raw = np.full((1, 5, dlp.DET_GRID_H, dlp.DET_GRID_W), -8.0, dtype=np.float32)
        # Peak at (gy=6, gx=20) -> center near (0.51 * 730, 0.27 * 453)
        raw[0, 0, 6, 20] = 3.0   # sigmoid ~ 0.95
        raw[0, 1, 6, 20] = 0.0   # +0.5 cell offset
        raw[0, 2, 6, 20] = 0.0
        raw[0, 3, 6, 20] = 0.0   # width = 0.5 * orig_w
        raw[0, 4, 6, 20] = -2.0  # height = sigmoid(-2) ~ 0.119 * orig_h
        # Adjacent weaker shoulder should be suppressed by 3x3 peak NMS
        raw[0, 0, 6, 21] = 1.5

        dets = dlp.decode_fast_detector(raw, 730, 453, score_thresh=0.35)
        self.assertEqual(len(dets), 1)
        self.assertGreater(dets[0]["confidence"], 0.90)
        x1, y1, x2, y2 = dets[0]["xyxy"]
        self.assertGreater(x2 - x1, 300.0)
        self.assertGreater(y2 - y1, 40.0)

    def test_prepare_row_crop_tensor_shape_and_bounds(self) -> None:
        img = Image.new("RGB", (730, 453), (40, 100, 180))
        tensor = dlp.prepare_row_crop_tensor(img, [200.0, 40.0, 560.0, 90.0])
        self.assertEqual(tensor.shape, (3, dlp.SEM_IN_H, dlp.SEM_IN_W))
        self.assertEqual(tensor.dtype, np.float32)
        self.assertGreaterEqual(float(tensor.min()), 0.0)
        self.assertLessEqual(float(tensor.max()), 1.0)

    def test_semantic_tracker_routes_ally_ult_and_enemy_independently(self) -> None:
        tracker = dlp.SemanticKillfeedTracker(confirm_frames=2, refractory_sec=1.5, min_sem_conf=0.55)
        ally = dlp.SemanticDetection((10, 10, 200, 40), 0.9, 1, "ally_elimination", 0.91, 0.2, "elimination")
        ult = dlp.SemanticDetection((10, 50, 200, 80), 0.9, 2, "ultimate_or_crit_elim", 0.88, 0.8, "final_blow")
        enemy = dlp.SemanticDetection((10, 90, 200, 120), 0.9, 3, "enemy_kill", 0.94, 0.1, "death")
        env = dlp.SemanticDetection((100, 130, 200, 160), 0.9, 4, "environmental_or_self_fall", 0.95, 0.0, None)

        # Single frame does not emit
        self.assertEqual(tracker.update([ally, enemy, env], 0.0), [])
        # Second frame emits both elimination (for ally) and death (for enemy), never environmental
        ems = tracker.update([ally, enemy, env], 0.1)
        types = {e.event_type for e in ems}
        self.assertEqual(types, {"elimination", "death"})

        # Ultimate appears cleanly alongside existing ally kill without being blocked by elimination cooldown
        self.assertEqual(tracker.update([ally, ult, enemy], 0.2), [])
        ems2 = tracker.update([ally, ult, enemy], 0.3)
        self.assertEqual([e.event_type for e in ems2], ["final_blow"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
