"""CI-safe unit tests for universal FPS hooks, audio precursors, and Fortnite profile."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from audio_precursors import extract_audio_transient_features  # noqa: E402
from game_profiles import (  # noqa: E402
    FortniteHealthShieldHook,
    FortniteVictoryRoyaleHook,
    GameProfileRegistry,
)
from hud_hooks import (  # noqa: E402
    CrosshairHitmarkerHook,
    HudHookEngine,
    RespawnIdleSuppressorHook,
    SelfElimBannerHook,
)


def _blank_gameplay(h: int = 360, w: int = 640) -> np.ndarray:
    rng = np.random.default_rng(1)
    return rng.integers(45, 85, size=(h, w, 3), dtype=np.uint8)


def _paint_roi(frame: np.ndarray, roi_norm: tuple[float, float, float, float], rgb: tuple[int, int, int]) -> None:
    h, w = frame.shape[:2]
    x1, y1 = int(round(roi_norm[0] * w)), int(round(roi_norm[1] * h))
    x2, y2 = int(round(roi_norm[2] * w)), int(round(roi_norm[3] * h))
    frame[y1:y2, x1:x2] = rgb


class GameProfilesAndUniversalHooksTests(unittest.TestCase):
    def test_crosshair_hitmarker_ignores_center_dot_fires_on_outer_crit(self) -> None:
        hook = CrosshairHitmarkerHook()
        dot_only = _blank_gameplay()
        _paint_roi(dot_only, (0.495, 0.495, 0.505, 0.505), (255, 255, 255))
        self.assertFalse(hook.inspect(dot_only, timestamp_sec=1.0).active)

        crit = _blank_gameplay()
        _paint_roi(crit, hook.roi_norm, (245, 45, 45))
        det = hook.inspect(crit, timestamp_sec=1.2)
        self.assertTrue(det.active)
        self.assertEqual(det.event_type, "crit_hit")

    def test_letterbox_suppressor_blocks_other_hud_emissions(self) -> None:
        engine = HudHookEngine(hooks=[RespawnIdleSuppressorHook(), SelfElimBannerHook()], load_custom=False)
        frame = _blank_gameplay()
        _paint_roi(frame, SelfElimBannerHook.roi_norm, (220, 25, 60))
        _paint_roi(frame, (0.49, 0.69, 0.51, 0.72), (250, 250, 250))
        # Paint black letterbox bars top & bottom
        _paint_roi(frame, (0.0, 0.0, 1.0, 0.09), (0, 0, 0))
        _paint_roi(frame, (0.0, 0.91, 1.0, 1.0), (0, 0, 0))
        _, ems = engine.process_frame(frame, timestamp_sec=1.0, full_frame=True)
        self.assertEqual(ems, [])

    def test_audio_precursors_distinguish_dink_from_bass(self) -> None:
        sr = 44100
        t = np.linspace(0.0, 0.2, int(sr * 0.2), endpoint=False, dtype=np.float32)
        dink = np.sin(2 * np.pi * 4000.0 * t).astype(np.float32)
        bass = np.sin(2 * np.pi * 150.0 * t).astype(np.float32)
        f_dink = extract_audio_transient_features(dink, sr)
        f_bass = extract_audio_transient_features(bass, sr)
        self.assertGreater(f_dink["dink_band_ratio"], 0.85)
        self.assertLess(f_bass["dink_band_ratio"], 0.05)

    def test_fortnite_shield_crack_and_victory_royale(self) -> None:
        hs = FortniteHealthShieldHook()
        f1 = _blank_gameplay()
        # Top half blue shield
        _paint_roi(f1, (0.030, 0.870, 0.215, 0.907), (35, 175, 255))
        self.assertEqual(hs.maybe_emit(hs.inspect(f1, timestamp_sec=1.0), timestamp_sec=1.0), [])

        # Sudden shield drop + red low HP
        f2 = _blank_gameplay()
        _paint_roi(f2, (0.030, 0.908, 0.215, 0.945), (235, 35, 35))
        ems = hs.maybe_emit(hs.inspect(f2, timestamp_sec=1.4), timestamp_sec=1.4)
        self.assertEqual(len(ems), 1)
        self.assertEqual(ems[0].event_type, "shield_crack")

        vr = FortniteVictoryRoyaleHook()
        fv = _blank_gameplay()
        _paint_roi(fv, vr.roi_norm, (30, 185, 250))
        _paint_roi(fv, (0.45, 0.14, 0.55, 0.20), (245, 200, 35))
        for idx, ts in enumerate((1.0, 1.2, 1.4)):
            v_ems = vr.maybe_emit(vr.inspect(fv, timestamp_sec=ts), timestamp_sec=ts)
            if idx < 2:
                self.assertEqual(v_ems, [])
            else:
                self.assertEqual(len(v_ems), 1)
                self.assertEqual(v_ems[0].event_type, "victory")

    def test_game_profile_registry_lazy_isolation(self) -> None:
        fn = GameProfileRegistry.get_profile("fortnite")
        ow = GameProfileRegistry.get_profile("overwatch2")
        self.assertFalse(fn.uses_ow2_killfeed_onnx)
        self.assertTrue(ow.uses_ow2_killfeed_onnx)
        eng = GameProfileRegistry.create_hook_engine("fortnite")
        names = [h.name for h in eng.hooks]
        self.assertIn("fn_health_shield", names)
        self.assertNotIn("ultimate_meter", names)


if __name__ == "__main__":
    unittest.main()
