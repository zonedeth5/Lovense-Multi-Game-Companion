"""Unit tests for Overwatch 2 pixels-only HUD hooks and custom hook plugin loader."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from hud_hooks import (  # noqa: E402
    HudHookEngine,
    LowHealthWarningHook,
    MultiKillComboHook,
    OnFirePortraitHook,
    OvertimeObjectiveHook,
    SelfElimBannerHook,
    UltimateMeterHook,
)


def _blank_gameplay_frame(h: int = 360, w: int = 640) -> np.ndarray:
    # Mid-tone background so `_is_gameplay_frame` returns True without false colors.
    return np.full((h, w, 3), 64, dtype=np.uint8)


def _paint_roi(
    frame: np.ndarray,
    roi_norm: tuple[float, float, float, float],
    rgb: tuple[int, int, int],
    *,
    inner_hole: bool = False,
) -> None:
    h, w = frame.shape[:2]
    x1 = int(round(roi_norm[0] * w))
    y1 = int(round(roi_norm[1] * h))
    x2 = int(round(roi_norm[2] * w))
    y2 = int(round(roi_norm[3] * h))
    frame[y1:y2, x1:x2] = rgb
    if inner_hole:
        mx1 = x1 + (x2 - x1) // 3
        mx2 = x2 - (x2 - x1) // 3
        my1 = y1 + (y2 - y1) // 3
        my2 = y2 - (y2 - y1) // 3
        frame[my1:my2, mx1:mx2] = (70, 70, 70)


class HudHooksTest(unittest.TestCase):
    def test_self_elim_banner_fires_with_cooldown(self) -> None:
        hook = SelfElimBannerHook()
        f = _blank_gameplay_frame()
        _paint_roi(f, hook.roi_norm, (220, 28, 60))
        # Paint small white skull highlight inside ROI.
        _paint_roi(f, (0.49, 0.69, 0.51, 0.72), (245, 245, 245))

        det = hook.inspect(f, timestamp_sec=1.0)
        self.assertTrue(det.active)
        em1 = hook.maybe_emit(det, timestamp_sec=1.0)
        em2 = hook.maybe_emit(det, timestamp_sec=1.8)
        em3 = hook.maybe_emit(det, timestamp_sec=3.5)
        self.assertEqual(len(em1), 1)
        self.assertEqual(em1[0].event_type, "elimination")
        self.assertEqual(len(em2), 0)
        self.assertEqual(len(em3), 1)

    def test_ultimate_ready_and_cast_drop_sequence(self) -> None:
        hook = UltimateMeterHook()
        ready_f = _blank_gameplay_frame()
        _paint_roi(ready_f, hook.roi_norm, (245, 165, 25))
        _paint_roi(ready_f, (0.49, 0.84, 0.51, 0.89), (250, 250, 250))

        # 2 frames confirm ult_ready
        em1 = hook.maybe_emit(hook.inspect(ready_f, timestamp_sec=1.0), timestamp_sec=1.0)
        em2 = hook.maybe_emit(hook.inspect(ready_f, timestamp_sec=1.2), timestamp_sec=1.2)
        self.assertEqual(em1, [])
        self.assertEqual(len(em2), 1)
        self.assertEqual(em2[0].event_type, "ult_ready")

        # Sudden drop to dark gameplay meter triggers `ultimate` cast
        cast_f = _blank_gameplay_frame()
        _paint_roi(cast_f, hook.roi_norm, (35, 45, 55))
        em3 = hook.maybe_emit(hook.inspect(cast_f, timestamp_sec=1.6), timestamp_sec=1.6)
        self.assertEqual(len(em3), 1)
        self.assertEqual(em3[0].event_type, "ultimate")

    def test_multikill_combo_sliding_window(self) -> None:
        hook = MultiKillComboHook(window_sec=6.0)
        f = _blank_gameplay_frame(48, 64)
        det1 = hook.inspect(f, timestamp_sec=1.0, killfeed_emissions=[{"event_type": "final_blow", "timestamp_sec": 1.0}])
        self.assertFalse(det1.active)
        det2 = hook.inspect(f, timestamp_sec=2.5, killfeed_emissions=[{"event_type": "elimination", "timestamp_sec": 2.5}])
        self.assertTrue(det2.active)
        ems = hook.maybe_emit(det2, timestamp_sec=2.5)
        self.assertEqual(len(ems), 1)
        self.assertEqual(ems[0].event_type, "multikill")
        self.assertEqual(ems[0].detail["combo_count"], 2)

    def test_on_fire_ignores_center_blue_portrait_but_triggers_on_perimeter(self) -> None:
        hook = OnFirePortraitHook()
        # Only center face painted blue -> must NOT fire
        face_only = _blank_gameplay_frame()
        _paint_roi(face_only, (0.04, 0.83, 0.062, 0.88), (40, 180, 250))
        self.assertFalse(hook.inspect(face_only, timestamp_sec=1.0).active)

        # Perimeter painted electric blue for 3 frames -> MUST fire
        ring = _blank_gameplay_frame()
        _paint_roi(ring, hook.roi_norm, (30, 175, 255), inner_hole=True)
        for idx, ts in enumerate((2.0, 2.2, 2.4)):
            ems = hook.maybe_emit(hook.inspect(ring, timestamp_sec=ts), timestamp_sec=ts)
            if idx < 2:
                self.assertEqual(ems, [])
            else:
                self.assertEqual(len(ems), 1)
                self.assertEqual(ems[0].event_type, "on_fire")

    def test_low_health_and_overtime_hooks(self) -> None:
        low = LowHealthWarningHook()
        lf = _blank_gameplay_frame()
        _paint_roi(lf, low.roi_norm, (230, 35, 35))
        _paint_roi(lf, (0.005, 0.30, 0.035, 0.70), (220, 30, 30))
        self.assertEqual(low.maybe_emit(low.inspect(lf, timestamp_sec=1.0), timestamp_sec=1.0), [])
        ems_low = low.maybe_emit(low.inspect(lf, timestamp_sec=1.2), timestamp_sec=1.2)
        self.assertEqual(len(ems_low), 1)
        self.assertEqual(ems_low[0].event_type, "low_health")

        ot = OvertimeObjectiveHook()
        of = _blank_gameplay_frame()
        _paint_roi(of, ot.roi_norm, (245, 155, 20))
        for ts in (1.0, 1.2):
            self.assertEqual(ot.maybe_emit(ot.inspect(of, timestamp_sec=ts), timestamp_sec=ts), [])
        ems_ot = ot.maybe_emit(ot.inspect(of, timestamp_sec=1.4), timestamp_sec=1.4)
        self.assertEqual(len(ems_ot), 1)
        self.assertEqual(ems_ot[0].event_type, "overtime")

    def test_custom_hook_loader_from_temp_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            plugin = Path(tmp) / "my_custom_hook.py"
            plugin.write_text(
                "\n".join(
                    [
                        "from hud_hooks import BaseHudHook, HookDetection",
                        "class CustomSparkHook(BaseHudHook):",
                        "    name = 'custom_spark'",
                        "    event_type = 'potg'",
                        "    roi_norm = (0.1, 0.1, 0.2, 0.2)",
                        "    def inspect(self, frame_rgb, *, timestamp_sec, killfeed_emissions=()):",
                        "        return HookDetection(self.name, self.event_type, self.roi_norm, 0.99, True, {})",
                        "def register_hook():",
                        "    return CustomSparkHook()",
                    ]
                ),
                encoding="utf-8",
            )
            engine = HudHookEngine(custom_dir=Path(tmp), load_custom=True)
            names = [h.name for h in engine.hooks]
            self.assertIn("custom_spark", names)
            dets, ems = engine.process_frame(_blank_gameplay_frame(), timestamp_sec=0.5, full_frame=True)
            self.assertTrue(any(d.hook_name == "custom_spark" and d.active for d in dets))
            self.assertTrue(any(e.event_type == "potg" and e.source == "hud_hook:custom_spark" for e in ems))

            # `--bbox` mode (full_frame=False) only runs MultiKillComboHook / requires_full_frame=False
            dets_bbox, _ = engine.process_frame(_blank_gameplay_frame(80, 160), timestamp_sec=1.0, full_frame=False)
            self.assertEqual([d.hook_name for d in dets_bbox], ["multikill_combo"])


if __name__ == "__main__":
    unittest.main()
