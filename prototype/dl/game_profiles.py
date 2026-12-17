"""Multi-game lazy profile registry & Fortnite pixels-only HUD hooks.

Keeps memory minimal by lazy-instantiating ONLY the selected game's hooks and
optional ONNX models (`overwatch2`, `fortnite`, `universal_fps`).
Zero game-process contact; safe for Easy Anti-Cheat and Overwatch 2.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

import numpy as np

from hud_hooks import (
    BaseHudHook,
    CrosshairHitmarkerHook,
    HookDetection,
    HookEmission,
    HudHookEngine,
    RespawnIdleSuppressorHook,
    _is_gameplay_frame,
    crop_norm,
    rgb_to_hsv,
)


class FortniteHealthShieldHook(BaseHudHook):
    """Tracks Fortnite bottom-left Blue Shield + Green/Red HP bars for shield_crack & low_health."""

    name = "fn_health_shield"
    event_type = "shield_crack"
    roi_norm = (0.030, 0.870, 0.215, 0.945)
    cooldown_sec = 4.0
    confirm_frames = 1
    default_intensity = 14
    default_duration_sec = 2

    def __init__(self) -> None:
        super().__init__()
        self._had_shield_ts: float = -1e9
        self._had_shield_val: float = 0.0
        self._last_low_hp_ts: float = -1e9

    def inspect(
        self,
        frame_rgb: np.ndarray,
        *,
        timestamp_sec: float,
        killfeed_emissions: Sequence[Any] = (),
    ) -> HookDetection:
        # Support both modern bottom-left HUD and OG/Reload bottom-center HUD
        rois = (self.roi_norm, (0.310, 0.720, 0.520, 0.775))
        shield_ratio = 0.0
        green_ratio = 0.0
        red_ratio = 0.0
        for roi in rois:
            crop = crop_norm(frame_rgb, roi)
            mid_y = max(1, crop.shape[0] // 2)
            sh, ss, sv = rgb_to_hsv(crop[:mid_y, :, :])
            blue_shield = (sh >= 185.0) & (sh <= 235.0) & (ss >= 0.50) & (sv >= 0.48)
            shield_ratio = max(shield_ratio, float(blue_shield.mean()))

            hh, hs, hv = rgb_to_hsv(crop[mid_y:, :, :])
            green_hp = (hh >= 85.0) & (hh <= 155.0) & (hs >= 0.45) & (hv >= 0.42)
            red_hp = ((hh >= 340.0) | (hh <= 25.0)) & (hs >= 0.52) & (hv >= 0.45)
            green_ratio = max(green_ratio, float(green_hp.mean()))
            red_ratio = max(red_ratio, float(red_hp.mean()))

        gameplay = _is_gameplay_frame(frame_rgb)
        if gameplay and shield_ratio >= 0.22:
            self._had_shield_ts = timestamp_sec
            self._had_shield_val = shield_ratio

        shield_cracked = (
            gameplay
            and (0.0 < (timestamp_sec - self._had_shield_ts) <= 1.6)
            and self._had_shield_val >= 0.22
            and shield_ratio <= 0.04
        )
        low_hp = gameplay and red_ratio >= 0.14 and green_ratio <= 0.08

        if shield_cracked:
            ev_type = "shield_crack"
            active = True
            score = 0.92
        elif low_hp:
            ev_type = "low_health"
            active = True
            score = min(1.0, red_ratio / 0.28)
        else:
            ev_type = self.event_type
            active = False
            score = shield_ratio

        return HookDetection(
            hook_name=self.name,
            event_type=ev_type,
            roi_norm=self.roi_norm,
            score=round(float(score), 4),
            active=active,
            metadata={
                "shield_ratio": round(shield_ratio, 4),
                "green_hp_ratio": round(green_ratio, 4),
                "red_hp_ratio": round(red_ratio, 4),
            },
        )

    def maybe_emit(self, detection: HookDetection, *, timestamp_sec: float) -> list[HookEmission]:
        if not detection.active:
            return []
        if detection.event_type == "shield_crack":
            self._had_shield_val = 0.0
            if (timestamp_sec - self._last_emit_ts) < self.cooldown_sec:
                return []
            self._last_emit_ts = timestamp_sec
            return [
                HookEmission(
                    event_type="shield_crack",
                    source=f"hud_hook:{self.name}",
                    confidence=detection.score,
                    timestamp_sec=round(timestamp_sec, 3),
                    intensity=14,
                    duration_sec=2,
                    roi_norm=self.roi_norm,
                    detail=dict(detection.metadata),
                )
            ]
        if detection.event_type == "low_health":
            if (timestamp_sec - self._last_low_hp_ts) < 5.0:
                return []
            self._last_low_hp_ts = timestamp_sec
            return [
                HookEmission(
                    event_type="low_health",
                    source=f"hud_hook:{self.name}",
                    confidence=detection.score,
                    timestamp_sec=round(timestamp_sec, 3),
                    intensity=7,
                    duration_sec=2,
                    roi_norm=self.roi_norm,
                    detail=dict(detection.metadata),
                )
            ]
        return []


class FortniteStormAlertHook(BaseHudHook):
    """Detects purple Storm-edge vignette tension on left/right screen borders."""

    name = "fn_storm_alert"
    event_type = "overtime"
    roi_norm = (0.005, 0.25, 0.035, 0.75)
    cooldown_sec = 8.0
    confirm_frames = 3
    default_intensity = 7
    default_duration_sec = 2

    def inspect(
        self,
        frame_rgb: np.ndarray,
        *,
        timestamp_sec: float,
        killfeed_emissions: Sequence[Any] = (),
    ) -> HookDetection:
        crop = crop_norm(frame_rgb, self.roi_norm)
        h, s, v = rgb_to_hsv(crop)
        purple = (h >= 265.0) & (h <= 315.0) & (s >= 0.42) & (v >= 0.38)
        pr = float(purple.mean())
        return HookDetection(
            hook_name=self.name,
            event_type=self.event_type,
            roi_norm=self.roi_norm,
            score=round(min(1.0, pr / 0.25), 4),
            active=_is_gameplay_frame(frame_rgb) and pr >= 0.12,
            metadata={"storm_purple_ratio": round(pr, 4)},
        )


class FortniteCombatPopupHook(BaseHudHook):
    """Detects center-lower ELIMINATED/KNOCKED red-white banners and gold headshot bursts."""

    name = "fn_combat_popup"
    event_type = "elimination"
    roi_norm = (0.38, 0.58, 0.62, 0.76)
    cooldown_sec = 2.5
    confirm_frames = 1
    default_intensity = 12
    default_duration_sec = 2

    def inspect(
        self,
        frame_rgb: np.ndarray,
        *,
        timestamp_sec: float,
        killfeed_emissions: Sequence[Any] = (),
    ) -> HookDetection:
        crop = crop_norm(frame_rgb, self.roi_norm)
        h, s, v = rgb_to_hsv(crop)
        red_banner = ((h >= 340.0) | (h <= 18.0)) & (s >= 0.50) & (v >= 0.48)
        white_txt = (s <= 0.22) & (v >= 0.86)
        gold_crit = (h >= 36.0) & (h <= 56.0) & (s >= 0.58) & (v >= 0.70)

        red_r = float(red_banner.mean())
        white_r = float(white_txt.mean())
        gold_r = float(gold_crit.mean())

        active = _is_gameplay_frame(frame_rgb) and (
            (red_r >= 0.05 and white_r >= 0.012) or gold_r >= 0.055
        )
        ev_type = "crit_hit" if (gold_r >= 0.055 and red_r < 0.05) else "elimination"
        score = min(1.0, max(red_r / 0.12, gold_r / 0.10))
        return HookDetection(
            hook_name=self.name,
            event_type=ev_type,
            roi_norm=self.roi_norm,
            score=round(score, 4),
            active=active,
            metadata={"red_ratio": round(red_r, 4), "white_ratio": round(white_r, 4), "gold_ratio": round(gold_r, 4)},
        )


class FortniteVictoryRoyaleHook(BaseHudHook):
    """Detects top-center cyan-blue + gold #1 VICTORY ROYALE banner."""

    name = "fn_victory_royale"
    event_type = "victory"
    roi_norm = (0.25, 0.10, 0.75, 0.26)
    cooldown_sec = 20.0
    confirm_frames = 3
    default_intensity = 18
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
        cyan_bg = (h >= 185.0) & (h <= 228.0) & (s >= 0.50) & (v >= 0.55)
        gold_crown = (h >= 34.0) & (h <= 56.0) & (s >= 0.55) & (v >= 0.65)
        cyan_r = float(cyan_bg.mean())
        gold_r = float(gold_crown.mean())
        active = _is_gameplay_frame(frame_rgb) and cyan_r >= 0.12 and gold_r >= 0.025
        score = min(1.0, (cyan_r + gold_r) / 0.25)
        return HookDetection(
            hook_name=self.name,
            event_type=self.event_type,
            roi_norm=self.roi_norm,
            score=round(score, 4),
            active=active,
            metadata={"cyan_ratio": round(cyan_r, 4), "gold_ratio": round(gold_r, 4)},
        )


def extract_fortnite_step_features(
    *,
    hook_dets: Sequence[HookDetection],
    prev_shield_ratio: float = 0.0,
    habituation_state: float = 0.0,
) -> tuple[np.ndarray, float]:
    """Map Fortnite HUD hook precursors into the shared 16-D causal feature schema."""
    shield_r = 0.0
    green_r = 0.0
    red_hp_r = 0.0
    popup_red = 0.0
    popup_white = 0.0
    popup_gold = 0.0
    hit_white = 0.0
    hit_crit = 0.0
    victory_cyan = 0.0

    for hd in hook_dets:
        m = hd.metadata
        if hd.hook_name == "fn_health_shield":
            shield_r = float(m.get("shield_ratio", 0.0))
            green_r = float(m.get("green_hp_ratio", 0.0))
            red_hp_r = float(m.get("red_hp_ratio", 0.0))
        elif hd.hook_name == "fn_combat_popup":
            popup_red = float(m.get("red_ratio", 0.0))
            popup_white = float(m.get("white_ratio", 0.0))
            popup_gold = float(m.get("gold_ratio", 0.0))
        elif hd.hook_name == "crosshair_hitmarker":
            hit_white = float(m.get("white_tick_ratio", 0.0))
            hit_crit = float(m.get("crit_ratio", 0.0))
        elif hd.hook_name == "fn_victory_royale":
            victory_cyan = float(m.get("cyan_ratio", 0.0))

    shield_delta = float(np.clip(shield_r - prev_shield_ratio, -1.0, 1.0))
    vec = np.array(
        [
            min(1.0, popup_red * 4.0),
            min(1.0, popup_gold * 5.0),
            0.0,
            min(1.0, hit_white * 4.0),
            min(1.0, popup_red * 4.0),
            min(1.0, popup_white * 4.0),
            min(1.0, shield_r * 2.5),
            min(1.0, green_r * 2.5),
            shield_delta,
            min(1.0, victory_cyan * 3.0),
            min(1.0, red_hp_r * 3.0),
            min(1.0, hit_crit * 5.0),
            0.0,
            min(1.0, (hit_crit + popup_red) * 3.0),
            min(1.0, (hit_white + shield_r) * 2.0),
            float(np.clip(habituation_state, 0.0, 1.0)),
        ],
        dtype=np.float32,
    )
    return vec, shield_r


@dataclass(frozen=True)
class GameProfile:
    game_id: str
    uses_ow2_killfeed_onnx: bool
    policy_onnx_name: str
    policy_calib_name: str
    hook_classes: tuple[type[BaseHudHook], ...]


class GameProfileRegistry:
    """Lazy registry isolating per-game hooks and ONNX model paths."""

    PROFILES: dict[str, GameProfile] = {
        "overwatch2": GameProfile(
            game_id="overwatch2",
            uses_ow2_killfeed_onnx=True,
            policy_onnx_name="ow2_predictive_envelope_policy.onnx",
            policy_calib_name="ow2_predictive_envelope_calib.json",
            hook_classes=(),  # uses default HudHookEngine built-ins + custom
        ),
        "fortnite": GameProfile(
            game_id="fortnite",
            uses_ow2_killfeed_onnx=False,
            policy_onnx_name="fortnite_predictive_envelope_policy.onnx",
            policy_calib_name="fortnite_predictive_envelope_calib.json",
            hook_classes=(
                RespawnIdleSuppressorHook,
                FortniteHealthShieldHook,
                FortniteStormAlertHook,
                FortniteCombatPopupHook,
                FortniteVictoryRoyaleHook,
                CrosshairHitmarkerHook,
            ),
        ),
        "universal_fps": GameProfile(
            game_id="universal_fps",
            uses_ow2_killfeed_onnx=False,
            policy_onnx_name="ow2_predictive_envelope_policy.onnx",
            policy_calib_name="ow2_predictive_envelope_calib.json",
            hook_classes=(
                RespawnIdleSuppressorHook,
                CrosshairHitmarkerHook,
            ),
        ),
    }

    @classmethod
    def get_profile(cls, game_id: str) -> GameProfile:
        key = game_id.strip().lower()
        if key not in cls.PROFILES:
            raise ValueError(f"Unknown game profile: {game_id!r} (expected one of {sorted(cls.PROFILES)})")
        return cls.PROFILES[key]

    @classmethod
    def create_hook_engine(cls, game_id: str) -> HudHookEngine:
        prof = cls.get_profile(game_id)
        if not prof.hook_classes:
            return HudHookEngine()
        return HudHookEngine(hooks=[c() for c in prof.hook_classes], load_custom=True)
