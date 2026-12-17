"""Overwatch 2 Pixels-Only HUD Telemetry Hooks & Custom Plugin Engine.

Zero game-process contact: operates strictly on RGB desktop frames or offline
gameplay video frames using calibrated 16:9 HUD region-of-interest (ROI) crops
plus temporal state machines. Designed to run alongside the 2-stage killfeed
detector using only NumPy, Pillow, and the Python standard library.

Built-in hooks:
    1. SelfElimBannerHook    -> event_type="elimination" (center crimson skull pill)
    2. UltimateMeterHook     -> event_type="ult_ready" & "ultimate" (bottom-center ring)
    3. MultiKillComboHook    -> event_type="multikill" (sliding-window multi-kill burst)
    4. LowHealthWarningHook  -> event_type="low_health" (HP bar + edge vignette crimson)
    5. OnFirePortraitHook    -> event_type="on_fire" (portrait perimeter cyan/blue aura)
    6. OvertimeObjectiveHook -> event_type="overtime" (top-center amber Overtime wick)

Custom hooks:
    Drop any `.py` module exposing `register_hook()` (or `register_hooks()`) into
    `prototype/dl/hooks_custom/` to add experimental hooks without touching core code.
"""

from __future__ import annotations

import importlib.util
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from PIL import Image


CUSTOM_HOOKS_DIR = Path(__file__).resolve().parent / "hooks_custom"


@dataclass
class HookDetection:
    hook_name: str
    event_type: str
    roi_norm: tuple[float, float, float, float]
    score: float
    active: bool
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class HookEmission:
    event_type: str
    source: str
    confidence: float
    timestamp_sec: float
    intensity: int
    duration_sec: int
    roi_norm: tuple[float, float, float, float]
    detail: dict[str, Any] = field(default_factory=dict)


def to_rgb_array(frame: np.ndarray | Image.Image) -> np.ndarray:
    if isinstance(frame, Image.Image):
        return np.asarray(frame.convert("RGB"), dtype=np.uint8)
    arr = np.asarray(frame)
    if arr.ndim != 3 or arr.shape[2] < 3:
        raise ValueError(f"Expected HxWx3 RGB array, got shape {arr.shape}")
    return np.ascontiguousarray(arr[:, :, :3], dtype=np.uint8)


def crop_norm(rgb: np.ndarray, roi_norm: tuple[float, float, float, float]) -> np.ndarray:
    h, w = rgb.shape[:2]
    x1 = max(0, min(w - 1, int(round(roi_norm[0] * w))))
    y1 = max(0, min(h - 1, int(round(roi_norm[1] * h))))
    x2 = max(x1 + 1, min(w, int(round(roi_norm[2] * w))))
    y2 = max(y1 + 1, min(h, int(round(roi_norm[3] * h))))
    return rgb[y1:y2, x1:x2]


def rgb_to_hsv(rgb_u8: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Pure NumPy RGB (uint8) -> (H deg [0,360), S [0,1], V [0,1])."""
    arr = rgb_u8.astype(np.float32) / 255.0
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin

    h = np.zeros_like(cmax)
    nz = delta > 1e-6
    r_mask = nz & (cmax == r)
    g_mask = nz & (cmax == g) & (~r_mask)
    b_mask = nz & (~r_mask) & (~g_mask)

    h[r_mask] = (60.0 * (((g[r_mask] - b[r_mask]) / delta[r_mask]) % 6.0))
    h[g_mask] = (60.0 * (((b[g_mask] - r[g_mask]) / delta[g_mask]) + 2.0))
    h[b_mask] = (60.0 * (((r[b_mask] - g[b_mask]) / delta[b_mask]) + 4.0))
    h = np.mod(h, 360.0)

    s = np.where(cmax > 1e-6, delta / np.maximum(cmax, 1e-6), 0.0)
    return h, s, cmax


def _is_gameplay_frame(rgb: np.ndarray) -> bool:
    """Reject near-black transition/loading fades so state drops don't misfire."""
    step = max(1, rgb.shape[0] // 24)
    sample = rgb[::step, ::step, :]
    mean_lum = float(sample.mean()) / 255.0
    return mean_lum >= 0.055


class BaseHudHook:
    name: str = "base_hook"
    event_type: str = "elimination"
    roi_norm: tuple[float, float, float, float] = (0.0, 0.0, 1.0, 1.0)
    requires_full_frame: bool = True
    cooldown_sec: float = 3.0
    confirm_frames: int = 1
    default_intensity: int = 10
    default_duration_sec: int = 2

    def __init__(self) -> None:
        self._last_emit_ts: float = -1e9
        self._streak: int = 0
        self._was_active: bool = False

    def inspect(
        self,
        frame_rgb: np.ndarray,
        *,
        timestamp_sec: float,
        killfeed_emissions: Sequence[Any] = (),
    ) -> HookDetection:
        raise NotImplementedError

    def maybe_emit(
        self,
        detection: HookDetection,
        *,
        timestamp_sec: float,
    ) -> list[HookEmission]:
        if detection.active:
            self._streak += 1
        else:
            self._streak = 0
            self._was_active = False
            return []

        if self._streak < self.confirm_frames:
            return []
        if self._was_active and self.confirm_frames > 1:
            # Sustained state already emitted on rising edge; respect cooldown before re-pulsing.
            if (timestamp_sec - self._last_emit_ts) < self.cooldown_sec:
                return []
        elif (timestamp_sec - self._last_emit_ts) < self.cooldown_sec:
            return []

        self._last_emit_ts = timestamp_sec
        self._was_active = True
        intensity = int(detection.metadata.get("intensity", self.default_intensity))
        duration = int(detection.metadata.get("duration_sec", self.default_duration_sec))
        return [
            HookEmission(
                event_type=detection.event_type,
                source=f"hud_hook:{self.name}",
                confidence=round(float(detection.score), 4),
                timestamp_sec=round(float(timestamp_sec), 3),
                intensity=max(1, min(20, intensity)),
                duration_sec=max(1, min(10, duration)),
                roi_norm=detection.roi_norm,
                detail=dict(detection.metadata),
            )
        ]


class SelfElimBannerHook(BaseHudHook):
    """Detects center crimson/magenta self-elimination/assist skull pills."""

    name = "self_elim_banner"
    event_type = "elimination"
    roi_norm = (0.43, 0.65, 0.57, 0.77)
    cooldown_sec = 2.0
    confirm_frames = 1
    default_intensity = 10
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
        crimson_mask = ((h >= 325.0) | (h <= 18.0)) & (s >= 0.45) & (v >= 0.42)
        white_mask = (s <= 0.22) & (v >= 0.85)
        crimson_ratio = float(crimson_mask.mean())
        white_ratio = float(white_mask.mean())

        active = (crimson_ratio >= 0.045 and white_ratio >= 0.008) or (crimson_ratio >= 0.095)
        score = min(1.0, crimson_ratio / 0.12)
        return HookDetection(
            hook_name=self.name,
            event_type=self.event_type,
            roi_norm=self.roi_norm,
            score=round(score, 4),
            active=active,
            metadata={
                "crimson_ratio": round(crimson_ratio, 4),
                "white_ratio": round(white_ratio, 4),
            },
        )


class UltimateMeterHook(BaseHudHook):
    """Tracks bottom-center OW2 Ultimate ring for `ult_ready` and sudden `ultimate` cast."""

    name = "ultimate_meter"
    event_type = "ultimate"
    roi_norm = (0.455, 0.79, 0.545, 0.94)
    cooldown_sec = 8.0
    confirm_frames = 1
    default_intensity = 14
    default_duration_sec = 3

    def __init__(self) -> None:
        super().__init__()
        self._ready_streak = 0
        self._was_ready = False
        self._ready_last_ts = -1e9
        self._emitted_ready_cycle = False
        self._last_ready_emit_ts = -1e9
        self._last_cast_emit_ts = -1e9

    def inspect(
        self,
        frame_rgb: np.ndarray,
        *,
        timestamp_sec: float,
        killfeed_emissions: Sequence[Any] = (),
    ) -> HookDetection:
        crop = crop_norm(frame_rgb, self.roi_norm)
        h, s, v = rgb_to_hsv(crop)
        amber_mask = (h >= 16.0) & (h <= 54.0) & (s >= 0.50) & (v >= 0.52)
        bright_core = (s <= 0.35) & (v >= 0.88)
        amber_ratio = float(amber_mask.mean())
        bright_ratio = float(bright_core.mean())
        gameplay = _is_gameplay_frame(frame_rgb)

        is_ready_frame = gameplay and amber_ratio >= 0.13 and (amber_ratio + bright_ratio) >= 0.18
        if is_ready_frame:
            self._ready_streak += 1
            self._ready_last_ts = timestamp_sec
            if self._ready_streak >= 2:
                self._was_ready = True
        else:
            self._ready_streak = 0

        cast_detected = (
            gameplay
            and self._was_ready
            and (0.0 < (timestamp_sec - self._ready_last_ts) <= 3.0)
            and amber_ratio <= 0.035
        )
        if not self._was_ready and amber_ratio < 0.08:
            self._emitted_ready_cycle = False

        if cast_detected:
            event_type = "ultimate"
            active = True
            score = 0.92
            state = "cast"
        elif is_ready_frame and self._ready_streak >= 2:
            event_type = "ult_ready"
            active = True
            score = min(1.0, amber_ratio / 0.22)
            state = "ready"
        else:
            event_type = "ultimate"
            active = False
            score = min(0.85, amber_ratio / 0.22)
            state = "charging"

        return HookDetection(
            hook_name=self.name,
            event_type=event_type,
            roi_norm=self.roi_norm,
            score=round(score, 4),
            active=active,
            metadata={
                "state": state,
                "amber_ratio": round(amber_ratio, 4),
                "bright_ratio": round(bright_ratio, 4),
            },
        )

    def maybe_emit(
        self,
        detection: HookDetection,
        *,
        timestamp_sec: float,
    ) -> list[HookEmission]:
        if not detection.active:
            return []
        state = detection.metadata.get("state")
        if state == "cast":
            self._was_ready = False
            self._emitted_ready_cycle = False
            if (timestamp_sec - self._last_cast_emit_ts) < self.cooldown_sec:
                return []
            self._last_cast_emit_ts = timestamp_sec
            return [
                HookEmission(
                    event_type="ultimate",
                    source=f"hud_hook:{self.name}",
                    confidence=round(float(detection.score), 4),
                    timestamp_sec=round(float(timestamp_sec), 3),
                    intensity=15,
                    duration_sec=3,
                    roi_norm=self.roi_norm,
                    detail=dict(detection.metadata),
                )
            ]
        if state == "ready" and not self._emitted_ready_cycle:
            if (timestamp_sec - self._last_ready_emit_ts) < 15.0:
                return []
            self._emitted_ready_cycle = True
            self._last_ready_emit_ts = timestamp_sec
            return [
                HookEmission(
                    event_type="ult_ready",
                    source=f"hud_hook:{self.name}",
                    confidence=round(float(detection.score), 4),
                    timestamp_sec=round(float(timestamp_sec), 3),
                    intensity=7,
                    duration_sec=2,
                    roi_norm=self.roi_norm,
                    detail=dict(detection.metadata),
                )
            ]
        return []


class MultiKillComboHook(BaseHudHook):
    """Detects >=2 ally eliminations/final blows within a 6-second sliding window."""

    name = "multikill_combo"
    event_type = "multikill"
    roi_norm = (0.72, 0.06, 0.99, 0.30)
    requires_full_frame = False
    cooldown_sec = 2.5
    confirm_frames = 1
    default_intensity = 14
    default_duration_sec = 3

    def __init__(self, window_sec: float = 6.0) -> None:
        super().__init__()
        self.window_sec = window_sec
        self._kill_timestamps: list[float] = []
        self._last_reported_combo = 1

    def inspect(
        self,
        frame_rgb: np.ndarray,
        *,
        timestamp_sec: float,
        killfeed_emissions: Sequence[Any] = (),
    ) -> HookDetection:
        for em in killfeed_emissions:
            ev_type = em.get("event_type") if isinstance(em, dict) else getattr(em, "event_type", "")
            ev_ts = float(
                em.get("timestamp_sec", timestamp_sec)
                if isinstance(em, dict)
                else getattr(em, "timestamp_sec", timestamp_sec)
            )
            if ev_type in ("elimination", "final_blow"):
                self._kill_timestamps.append(ev_ts)

        cutoff = timestamp_sec - self.window_sec
        self._kill_timestamps = [t for t in self._kill_timestamps if t >= cutoff]
        count = len(self._kill_timestamps)
        if count <= 1:
            self._last_reported_combo = 1

        active = count >= 2 and count > self._last_reported_combo
        score = min(1.0, 0.65 + 0.1 * max(0, count - 1)) if count >= 2 else 0.0
        return HookDetection(
            hook_name=self.name,
            event_type=self.event_type,
            roi_norm=self.roi_norm,
            score=round(score, 4),
            active=active,
            metadata={
                "combo_count": count,
                "intensity": min(19, 8 + 2 * count),
                "duration_sec": 3 if count < 4 else 4,
            },
        )

    def maybe_emit(
        self,
        detection: HookDetection,
        *,
        timestamp_sec: float,
    ) -> list[HookEmission]:
        if not detection.active:
            return []
        combo = int(detection.metadata.get("combo_count", 2))
        if (timestamp_sec - self._last_emit_ts) < self.cooldown_sec and combo <= self._last_reported_combo:
            return []
        self._last_reported_combo = combo
        self._last_emit_ts = timestamp_sec
        return [
            HookEmission(
                event_type=self.event_type,
                source=f"hud_hook:{self.name}",
                confidence=round(float(detection.score), 4),
                timestamp_sec=round(float(timestamp_sec), 3),
                intensity=int(detection.metadata.get("intensity", self.default_intensity)),
                duration_sec=int(detection.metadata.get("duration_sec", self.default_duration_sec)),
                roi_norm=self.roi_norm,
                detail=dict(detection.metadata),
            )
        ]


class LowHealthWarningHook(BaseHudHook):
    """Detects critical red HP bar + edge vignette warning pixels on 16:9 HUD."""

    name = "low_health_warning"
    event_type = "low_health"
    roi_norm = (0.085, 0.845, 0.218, 0.890)
    cooldown_sec = 5.0
    confirm_frames = 2
    default_intensity = 7
    default_duration_sec = 2

    def inspect(
        self,
        frame_rgb: np.ndarray,
        *,
        timestamp_sec: float,
        killfeed_emissions: Sequence[Any] = (),
    ) -> HookDetection:
        hp_crop = crop_norm(frame_rgb, self.roi_norm)
        h, s, v = rgb_to_hsv(hp_crop)
        red_hp = ((h >= 342.0) | (h <= 14.0)) & (s >= 0.55) & (v >= 0.48)
        white_hp = (s <= 0.22) & (v >= 0.78)
        red_ratio = float(red_hp.mean())
        white_ratio = float(white_hp.mean())

        left_edge = crop_norm(frame_rgb, (0.005, 0.30, 0.035, 0.70))
        lh, ls, lv = rgb_to_hsv(left_edge)
        edge_red_ratio = float((((lh >= 342.0) | (lh <= 14.0)) & (ls >= 0.50) & (lv >= 0.35)).mean())

        active = _is_gameplay_frame(frame_rgb) and (
            (red_ratio >= 0.14 and white_ratio <= 0.16)
            or (red_ratio >= 0.08 and edge_red_ratio >= 0.12)
        )
        score = min(1.0, red_ratio / 0.25)
        return HookDetection(
            hook_name=self.name,
            event_type=self.event_type,
            roi_norm=self.roi_norm,
            score=round(score, 4),
            active=active,
            metadata={
                "red_hp_ratio": round(red_ratio, 4),
                "white_hp_ratio": round(white_ratio, 4),
                "edge_red_ratio": round(edge_red_ratio, 4),
            },
        )


class OnFirePortraitHook(BaseHudHook):
    """Detects cyan/electric-blue On-Fire ring around the bottom-left hero portrait."""

    name = "on_fire_portrait"
    event_type = "on_fire"
    roi_norm = (0.018, 0.78, 0.085, 0.93)
    cooldown_sec = 10.0
    confirm_frames = 3
    default_intensity = 9
    default_duration_sec = 2

    def inspect(
        self,
        frame_rgb: np.ndarray,
        *,
        timestamp_sec: float,
        killfeed_emissions: Sequence[Any] = (),
    ) -> HookDetection:
        crop = crop_norm(frame_rgb, self.roi_norm)
        ch, cw = crop.shape[:2]
        # Mask out center 45% of portrait so hero face colors don't trigger falsely.
        perimeter = np.ones((ch, cw), dtype=bool)
        y1, y2 = int(ch * 0.28), int(ch * 0.72)
        x1, x2 = int(cw * 0.28), int(cw * 0.72)
        if y2 > y1 and x2 > x1:
            perimeter[y1:y2, x1:x2] = False

        h, s, v = rgb_to_hsv(crop)
        cyan_aura = perimeter & (h >= 184.0) & (h <= 228.0) & (s >= 0.50) & (v >= 0.52)
        cyan_ratio = float(cyan_aura.sum()) / max(1, int(perimeter.sum()))

        active = _is_gameplay_frame(frame_rgb) and cyan_ratio >= 0.085
        score = min(1.0, cyan_ratio / 0.18)
        return HookDetection(
            hook_name=self.name,
            event_type=self.event_type,
            roi_norm=self.roi_norm,
            score=round(score, 4),
            active=active,
            metadata={"cyan_ring_ratio": round(cyan_ratio, 4)},
        )


class OvertimeObjectiveHook(BaseHudHook):
    """Detects top-center amber/orange OVERTIME wick bar."""

    name = "overtime_objective"
    event_type = "overtime"
    roi_norm = (0.455, 0.045, 0.545, 0.072)
    cooldown_sec = 8.0
    confirm_frames = 3
    default_intensity = 8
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
        amber_bar = (h >= 18.0) & (h <= 48.0) & (s >= 0.58) & (v >= 0.58)
        amber_ratio = float(amber_bar.mean())
        active = _is_gameplay_frame(frame_rgb) and amber_ratio >= 0.16
        score = min(1.0, amber_ratio / 0.32)
        return HookDetection(
            hook_name=self.name,
            event_type=self.event_type,
            roi_norm=self.roi_norm,
            score=round(score, 4),
            active=active,
            metadata={"amber_wick_ratio": round(amber_ratio, 4)},
        )


class CrosshairHitmarkerHook(BaseHudHook):
    """Universal FPS crosshair X-tick hitmarker & red/gold crit burst detector."""

    name = "crosshair_hitmarker"
    event_type = "crit_hit"
    roi_norm = (0.475, 0.465, 0.525, 0.535)
    cooldown_sec = 1.5
    confirm_frames = 1
    default_intensity = 10
    default_duration_sec = 2

    def inspect(
        self,
        frame_rgb: np.ndarray,
        *,
        timestamp_sec: float,
        killfeed_emissions: Sequence[Any] = (),
    ) -> HookDetection:
        crop = crop_norm(frame_rgb, self.roi_norm)
        ch, cw = crop.shape[:2]
        outer_ring = np.ones((ch, cw), dtype=bool)
        y1, y2 = int(ch * 0.38), int(ch * 0.62)
        x1, x2 = int(cw * 0.38), int(cw * 0.62)
        if y2 > y1 and x2 > x1:
            outer_ring[y1:y2, x1:x2] = False

        h, s, v = rgb_to_hsv(crop)
        denom = max(1, int(outer_ring.sum()))
        white_tick = outer_ring & (s <= 0.22) & (v >= 0.88)
        crit_tick = outer_ring & ((h >= 340.0) | (h <= 54.0)) & (s >= 0.55) & (v >= 0.65)
        white_ratio = float(white_tick.sum()) / denom
        crit_ratio = float(crit_tick.sum()) / denom

        if crit_ratio >= 0.045:
            ev_type = "crit_hit"
            active = True
            score = min(1.0, crit_ratio / 0.12)
        elif white_ratio >= 0.065:
            ev_type = "hitmarker"
            active = True
            score = min(1.0, white_ratio / 0.15)
        else:
            ev_type = self.event_type
            active = False
            score = max(crit_ratio / 0.12, white_ratio / 0.15)

        return HookDetection(
            hook_name=self.name,
            event_type=ev_type,
            roi_norm=self.roi_norm,
            score=round(min(1.0, score), 4),
            active=_is_gameplay_frame(frame_rgb) and active,
            metadata={
                "white_tick_ratio": round(white_ratio, 4),
                "crit_ratio": round(crit_ratio, 4),
            },
        )


class RespawnIdleSuppressorHook(BaseHudHook):
    """Suppresses HUD hook false triggers during letterbox cutscenes or flat loading screens."""

    name = "respawn_idle_suppressor"
    event_type = "idle_state"
    roi_norm = (0.0, 0.0, 1.0, 0.09)
    is_suppressor = True
    cooldown_sec = 9999.0

    def inspect(
        self,
        frame_rgb: np.ndarray,
        *,
        timestamp_sec: float,
        killfeed_emissions: Sequence[Any] = (),
    ) -> HookDetection:
        top_bar = crop_norm(frame_rgb, (0.0, 0.0, 1.0, 0.085))
        bot_bar = crop_norm(frame_rgb, (0.0, 0.915, 1.0, 1.0))
        letterbox = float(top_bar.mean()) < 12.0 and float(bot_bar.mean()) < 12.0
        sample = frame_rgb[::16, ::16, :]
        flat_screen = float(sample.mean()) < 14.0 and float(sample.std()) < 4.0
        suppressed = letterbox or flat_screen
        return HookDetection(
            hook_name=self.name,
            event_type=self.event_type,
            roi_norm=self.roi_norm,
            score=1.0 if suppressed else 0.0,
            active=suppressed,
            metadata={"letterbox": letterbox, "flat_screen": flat_screen},
        )

    def maybe_emit(self, detection: HookDetection, *, timestamp_sec: float) -> list[HookEmission]:
        return []


BUILTIN_HOOK_CLASSES: tuple[type[BaseHudHook], ...] = (
    SelfElimBannerHook,
    UltimateMeterHook,
    MultiKillComboHook,
    LowHealthWarningHook,
    OnFirePortraitHook,
    OvertimeObjectiveHook,
    CrosshairHitmarkerHook,
    RespawnIdleSuppressorHook,
)


def load_custom_hooks(custom_dir: Path | str | None = CUSTOM_HOOKS_DIR) -> list[BaseHudHook]:
    """Load user plugin hooks from `hooks_custom/*.py` exposing `register_hook(s)()`."""
    if custom_dir is None:
        return []
    path = Path(custom_dir)
    if not path.is_dir():
        return []

    loaded: list[BaseHudHook] = []
    for py_file in sorted(path.glob("*.py")):
        if py_file.name.startswith("_"):
            continue
        mod_name = f"lmgc_custom_hook_{py_file.stem}"
        try:
            spec = importlib.util.spec_from_file_location(mod_name, str(py_file))
            if spec is None or spec.loader is None:
                continue
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            if hasattr(mod, "register_hooks"):
                items = mod.register_hooks()
            elif hasattr(mod, "register_hook"):
                one = mod.register_hook()
                items = [one] if one is not None else []
            else:
                continue
            for item in items:
                if item is not None and hasattr(item, "inspect") and hasattr(item, "name"):
                    loaded.append(item)
        except Exception as exc:
            print(f"[hud_hooks] WARNING: failed loading custom hook {py_file.name}: {exc}")
    return loaded


class HudHookEngine:
    """Runs built-in + custom pixels-only OW2 HUD hooks on sampled frames."""

    def __init__(
        self,
        *,
        hooks: Sequence[BaseHudHook] | None = None,
        enabled_names: set[str] | None = None,
        custom_dir: Path | str | None = CUSTOM_HOOKS_DIR,
        load_custom: bool = True,
    ) -> None:
        if hooks is not None:
            all_hooks = list(hooks)
        else:
            all_hooks = [cls() for cls in BUILTIN_HOOK_CLASSES]
            if load_custom:
                all_hooks.extend(load_custom_hooks(custom_dir))

        if enabled_names is not None:
            self.hooks = [h for h in all_hooks if h.name in enabled_names]
        else:
            self.hooks = all_hooks

    def process_frame(
        self,
        frame: np.ndarray | Image.Image,
        *,
        timestamp_sec: float,
        killfeed_emissions: Sequence[Any] = (),
        full_frame: bool = True,
    ) -> tuple[list[HookDetection], list[HookEmission]]:
        rgb = to_rgb_array(frame)
        detections: list[HookDetection] = []
        emissions: list[HookEmission] = []

        suppressed = False
        for hook in self.hooks:
            if not full_frame and getattr(hook, "requires_full_frame", True):
                continue
            try:
                det = hook.inspect(
                    rgb,
                    timestamp_sec=timestamp_sec,
                    killfeed_emissions=killfeed_emissions,
                )
                detections.append(det)
                if getattr(hook, "is_suppressor", False):
                    if det.active:
                        suppressed = True
                    continue
                if suppressed:
                    continue
                emitted = hook.maybe_emit(det, timestamp_sec=timestamp_sec)
                emissions.extend(emitted)
            except Exception as exc:
                print(f"[hud_hooks] hook {getattr(hook, 'name', '?')} error: {exc}")

        return detections, emissions
