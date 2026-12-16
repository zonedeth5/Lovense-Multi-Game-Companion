"""Example template for a user-created OW2 HUD hook.

By default `ENABLED = False` so it serves as a clean, documented starting point
without altering production detections. Set `ENABLED = True` (or duplicate this
file with your own logic) and `HudHookEngine` will automatically discover and
run it on live screen captures and video processing!
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np

from hud_hooks import BaseHudHook, HookDetection, crop_norm, rgb_to_hsv


ENABLED = False


class ExamplePotgGoldOverlayHook(BaseHudHook):
    """Template hook watching top-center Play of the Game banner brightness."""

    name = "custom_potg_banner"
    event_type = "potg"
    roi_norm = (0.04, 0.08, 0.42, 0.20)
    cooldown_sec = 20.0
    confirm_frames = 3
    default_intensity = 12
    default_duration_sec = 3

    def inspect(
        self,
        frame_rgb: np.ndarray,
        *,
        timestamp_sec: float,
        killfeed_emissions: Sequence[Any] = (),
    ) -> HookDetection:
        crop = crop_norm(frame_rgb, self.roi_norm)
        h, s, v = rgb_to_hsv(crop)
        gold = (h >= 24.0) & (h <= 52.0) & (s >= 0.45) & (v >= 0.65)
        gold_ratio = float(gold.mean())
        return HookDetection(
            hook_name=self.name,
            event_type=self.event_type,
            roi_norm=self.roi_norm,
            score=min(1.0, gold_ratio / 0.15),
            active=gold_ratio >= 0.09,
            metadata={"gold_ratio": round(gold_ratio, 4)},
        )


def register_hook() -> BaseHudHook | None:
    if not ENABLED:
        return None
    return ExamplePotgGoldOverlayHook()
