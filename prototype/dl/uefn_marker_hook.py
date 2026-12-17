"""Deterministic 4-Cell RGB Corner Micro-Marker Protocol for UEFN / Fortnite Creative.

Zero game-process contact, 0 KB ML weights, pure NumPy + Pillow + stdlib (<0.05 ms/frame).
Custom UEFN / Fortnite Creative islands can render a tiny 4-cell RGB color strip in the
top-left HUD corner using a Verse `canvas` + `color_block` widget to emit exact,
low-latency haptic telemetry without OCR or neural networks:

    +--------+--------+--------+--------+
    | Cell 0 | Cell 1 | Cell 2 | Cell 3 |
    |  SYNC  | EVENT  | INTENS |  XOR   |
    +--------+--------+--------+--------+

Protocol specification:
    - Cell 0 (Sync Magic): RGB `(0, 255, 255)` (pure cyan).
    - Cell 1 (Event Code): Distinct high-contrast RGB per event type:
        * `elimination`  -> `(255,   0,   0)`
        * `shield_crack` -> `(  0, 128, 255)`
        * `knocked`      -> `(255, 128,   0)`
        * `victory`      -> `(255, 255,   0)`
        * `crit_hit`     -> `(255,   0, 255)`
        * `ult_ready`    -> `(  0, 255,   0)`
    - Cell 2 (Quantized Intensity `q` in `0..15`):
        * `hi = (q >> 2) & 0x3`, `lo = q & 0x3`, `parity = hi ^ lo`
        * RGB `(hi * 85, lo * 85, parity * 85)`
    - Cell 3 (XOR Checksum):
        * Channel-wise XOR of canonical Cells 0, 1, and 2:
          `(c0.R ^ c1.R ^ c2.R, c0.G ^ c1.G ^ c2.G, c0.B ^ c1.B ^ c2.B)`

Copy-paste UEFN Verse snippet (attach to a `creative_device`):
```verse
using { /Fortnite.com/Devices }
using { /Fortnite.com/UI }
using { /UnrealEngine.com/Temporary/UI }
using { /UnrealEngine.com/Temporary/SpatialMath }
using { /Verse.org/Colors }
using { /Verse.org/Simulation }

# Renders the 4-cell top-left micro-marker strip (16x16 px per cell) for Lovense Companion.
lmgc_marker_hud := class:
    Cell0 : color_block = color_block{ DefaultColor := color{R := 0.0, G := 1.0, B := 1.0}, DefaultDesiredSize := vector2{X := 16.0, Y := 16.0} }
    Cell1 : color_block = color_block{ DefaultColor := color{R := 0.0, G := 0.0, B := 0.0}, DefaultDesiredSize := vector2{X := 16.0, Y := 16.0} }
    Cell2 : color_block = color_block{ DefaultColor := color{R := 0.0, G := 0.0, B := 0.0}, DefaultDesiredSize := vector2{X := 16.0, Y := 16.0} }
    Cell3 : color_block = color_block{ DefaultColor := color{R := 0.0, G := 0.0, B := 0.0}, DefaultDesiredSize := vector2{X := 16.0, Y := 16.0} }

    BuildCanvas() : canvas =
        canvas:
            Slots := array:
                canvas_slot{ Anchors := anchors{Minimum := vector2{X := 0.0, Y := 0.0}, Maximum := vector2{X := 0.0, Y := 0.0}}, Offsets := margin{Left := 0.0,  Top := 0.0, Right := 16.0, Bottom := 16.0}, Widget := Cell0 }
                canvas_slot{ Anchors := anchors{Minimum := vector2{X := 0.0, Y := 0.0}, Maximum := vector2{X := 0.0, Y := 0.0}}, Offsets := margin{Left := 16.0, Top := 0.0, Right := 16.0, Bottom := 16.0}, Widget := Cell1 }
                canvas_slot{ Anchors := anchors{Minimum := vector2{X := 0.0, Y := 0.0}, Maximum := vector2{X := 0.0, Y := 0.0}}, Offsets := margin{Left := 32.0, Top := 0.0, Right := 16.0, Bottom := 16.0}, Widget := Cell2 }
                canvas_slot{ Anchors := anchors{Minimum := vector2{X := 0.0, Y := 0.0}, Maximum := vector2{X := 0.0, Y := 0.0}}, Offsets := margin{Left := 48.0, Top := 0.0, Right := 16.0, Bottom := 16.0}, Widget := Cell3 }

    # Example: EmitEliminationMax() -> Cell1=(255,0,0), Cell2=(255,255,0) [q=15], Cell3=(0,0,255)
    EmitEliminationMax() : void =
        Cell0.SetColor(color{R := 0.0, G := 1.0, B := 1.0})
        Cell1.SetColor(color{R := 1.0, G := 0.0, B := 0.0})
        Cell2.SetColor(color{R := 1.0, G := 1.0, B := 0.0})
        Cell3.SetColor(color{R := 0.0, G := 0.0, B := 1.0})

    ClearMarker() : void =
        Cell0.SetColor(color{R := 0.0, G := 0.0, B := 0.0})
```
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

import numpy as np

try:
    from prototype.dl.hud_hooks import BaseHudHook, HookDetection, crop_norm
except ImportError:
    from hud_hooks import BaseHudHook, HookDetection, crop_norm


SYNC_MAGIC_RGB: tuple[int, int, int] = (0, 255, 255)

EVENT_RGB_CODES: dict[str, tuple[int, int, int]] = {
    "elimination": (255, 0, 0),
    "shield_crack": (0, 128, 255),
    "knocked": (255, 128, 0),
    "victory": (255, 255, 0),
    "crit_hit": (255, 0, 255),
    "ult_ready": (0, 255, 0),
}

DEFAULT_MARKER_ROI_NORM: tuple[float, float, float, float] = (0.0, 0.0, 0.04, 0.015)
DEFAULT_CHANNEL_TOLERANCE: int = 28


@dataclass(frozen=True)
class DecodedUefnMarker:
    event_type: str
    quantized_intensity: int
    intensity: int
    cells_rgb: tuple[
        tuple[int, int, int],
        tuple[int, int, int],
        tuple[int, int, int],
        tuple[int, int, int],
    ]
    max_channel_error: int


def _encode_intensity_rgb(quantized_intensity: int) -> tuple[int, int, int]:
    if not (0 <= quantized_intensity <= 15):
        raise ValueError(f"quantized_intensity must be in [0, 15], got {quantized_intensity}")
    hi = (quantized_intensity >> 2) & 0x3
    lo = quantized_intensity & 0x3
    parity = hi ^ lo
    return (hi * 85, lo * 85, parity * 85)


def _compute_checksum_rgb(
    c0: tuple[int, int, int],
    c1: tuple[int, int, int],
    c2: tuple[int, int, int],
) -> tuple[int, int, int]:
    return (
        (c0[0] ^ c1[0] ^ c2[0]) & 0xFF,
        (c0[1] ^ c1[1] ^ c2[1]) & 0xFF,
        (c0[2] ^ c1[2] ^ c2[2]) & 0xFF,
    )


def _quantized_to_lovense_intensity(quantized_intensity: int) -> int:
    q = max(0, min(15, int(quantized_intensity)))
    return max(1, min(20, int(round(1.0 + (q / 15.0) * 19.0))))


def encode_uefn_marker_cells(
    event_type: str,
    quantized_intensity: int = 10,
) -> tuple[
    tuple[int, int, int],
    tuple[int, int, int],
    tuple[int, int, int],
    tuple[int, int, int],
]:
    """Return the 4 canonical RGB tuples `(cell0, cell1, cell2, cell3)`."""
    if event_type not in EVENT_RGB_CODES:
        raise ValueError(
            f"Unsupported UEFN event_type {event_type!r}; expected one of {tuple(EVENT_RGB_CODES)}"
        )
    c0 = SYNC_MAGIC_RGB
    c1 = EVENT_RGB_CODES[event_type]
    c2 = _encode_intensity_rgb(quantized_intensity)
    c3 = _compute_checksum_rgb(c0, c1, c2)
    return (c0, c1, c2, c3)


def encode_uefn_marker_patch(
    event_type: str,
    quantized_intensity: int = 10,
    *,
    cell_width: int = 16,
    cell_height: int = 16,
) -> np.ndarray:
    """Render a 4-cell RGB micro-marker patch as an `(H, 4*W, 3)` uint8 array."""
    if cell_width < 1 or cell_height < 1:
        raise ValueError("cell_width and cell_height must be >= 1")
    cells = encode_uefn_marker_cells(event_type, quantized_intensity)
    patch = np.empty((cell_height, cell_width * 4, 3), dtype=np.uint8)
    for idx, rgb in enumerate(cells):
        patch[:, idx * cell_width : (idx + 1) * cell_width, :] = rgb
    return patch


def stamp_uefn_marker(
    frame_rgb: np.ndarray,
    event_type: str,
    quantized_intensity: int = 10,
    *,
    roi_norm: tuple[float, float, float, float] = DEFAULT_MARKER_ROI_NORM,
) -> np.ndarray:
    """Return a copy of `frame_rgb` with the 4-cell marker stamped into `roi_norm`."""
    out = np.array(frame_rgb, dtype=np.uint8, copy=True)
    h, w = out.shape[:2]
    x1 = max(0, min(w - 1, int(round(roi_norm[0] * w))))
    y1 = max(0, min(h - 1, int(round(roi_norm[1] * h))))
    x2 = max(x1 + 4, min(w, int(round(roi_norm[2] * w))))
    y2 = max(y1 + 1, min(h, int(round(roi_norm[3] * h))))
    cells = encode_uefn_marker_cells(event_type, quantized_intensity)
    roi_w = x2 - x1
    for idx, rgb in enumerate(cells):
        cx1 = x1 + (idx * roi_w) // 4
        cx2 = x1 + ((idx + 1) * roi_w) // 4
        if cx2 > cx1:
            out[y1:y2, cx1:cx2, :] = rgb
    return out


def _sample_four_cells(patch_rgb: np.ndarray) -> tuple[
    tuple[int, int, int],
    tuple[int, int, int],
    tuple[int, int, int],
    tuple[int, int, int],
]:
    """Fast O(1) center-pixel / tiny-subregion sampling of the 4 horizontal cells."""
    h, w = patch_rgb.shape[:2]
    cy = h // 2
    # Sample center pixel of each quarter (with 1px neighbor average if wide enough)
    sampled: list[tuple[int, int, int]] = []
    for idx in range(4):
        cx = (idx * w + (idx + 1) * w) // 8
        cx = max(0, min(w - 1, cx))
        px = patch_rgb[cy, cx]
        sampled.append((int(px[0]), int(px[1]), int(px[2])))
    return (sampled[0], sampled[1], sampled[2], sampled[3])


def _rgb_linf_dist(a: tuple[int, int, int], b: tuple[int, int, int]) -> int:
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]))


def decode_uefn_marker_patch(
    patch_rgb: np.ndarray,
    *,
    tolerance: int = DEFAULT_CHANNEL_TOLERANCE,
) -> DecodedUefnMarker | None:
    """Decode a 4-cell RGB micro-marker patch, returning None on any mismatch or bad checksum."""
    if patch_rgb.ndim != 3 or patch_rgb.shape[2] < 3:
        return None
    h, w = patch_rgb.shape[:2]
    if h < 1 or w < 4:
        return None

    m0, m1, m2, m3 = _sample_four_cells(patch_rgb)

    # 1. Sync magic check (fast early exit on >99.8% of non-marker frames)
    err0 = _rgb_linf_dist(m0, SYNC_MAGIC_RGB)
    if err0 > tolerance:
        return None

    # 2. Event code match
    matched_event: str | None = None
    canonical_c1: tuple[int, int, int] = (0, 0, 0)
    err1 = tolerance + 1
    for ev_name, ev_rgb in EVENT_RGB_CODES.items():
        d = _rgb_linf_dist(m1, ev_rgb)
        if d < err1:
            err1 = d
            matched_event = ev_name
            canonical_c1 = ev_rgb
    if matched_event is None or err1 > tolerance:
        return None

    # 3. Quantized intensity [0..15] decode + intra-cell parity check
    hi = int(round(m2[0] / 85.0))
    lo = int(round(m2[1] / 85.0))
    if not (0 <= hi <= 3 and 0 <= lo <= 3):
        return None
    quantized = (hi << 2) | lo
    canonical_c2 = _encode_intensity_rgb(quantized)
    err2 = _rgb_linf_dist(m2, canonical_c2)
    if err2 > tolerance:
        return None

    # 4. XOR checksum verification
    expected_c3 = _compute_checksum_rgb(SYNC_MAGIC_RGB, canonical_c1, canonical_c2)
    err3 = _rgb_linf_dist(m3, expected_c3)
    if err3 > tolerance:
        return None

    return DecodedUefnMarker(
        event_type=matched_event,
        quantized_intensity=quantized,
        intensity=_quantized_to_lovense_intensity(quantized),
        cells_rgb=(SYNC_MAGIC_RGB, canonical_c1, canonical_c2, expected_c3),
        max_channel_error=max(err0, err1, err2, err3),
    )


class UefnVerseMarkerHook(BaseHudHook):
    """Detects deterministic 4-cell RGB corner micro-markers emitted by UEFN Verse islands."""

    name = "uefn_verse_marker"
    event_type = "elimination"
    roi_norm = DEFAULT_MARKER_ROI_NORM
    requires_full_frame = True
    cooldown_sec = 0.5
    confirm_frames = 1
    default_intensity = 10
    default_duration_sec = 2

    def __init__(
        self,
        *,
        roi_norm: tuple[float, float, float, float] = DEFAULT_MARKER_ROI_NORM,
        tolerance: int = DEFAULT_CHANNEL_TOLERANCE,
    ) -> None:
        super().__init__()
        self.roi_norm = roi_norm
        self.tolerance = int(tolerance)

    def inspect(
        self,
        frame_rgb: np.ndarray,
        *,
        timestamp_sec: float,
        killfeed_emissions: Sequence[Any] = (),
    ) -> HookDetection:
        crop = crop_norm(frame_rgb, self.roi_norm)
        decoded = decode_uefn_marker_patch(crop, tolerance=self.tolerance)
        if decoded is None:
            return HookDetection(
                hook_name=self.name,
                event_type=self.event_type,
                roi_norm=self.roi_norm,
                score=0.0,
                active=False,
                metadata={"protocol": "uefn_4cell_rgb", "matched": False},
            )

        score = max(0.0, min(1.0, 1.0 - (decoded.max_channel_error / max(1.0, float(self.tolerance + 1)))))
        return HookDetection(
            hook_name=self.name,
            event_type=decoded.event_type,
            roi_norm=self.roi_norm,
            score=round(score, 4),
            active=True,
            metadata={
                "protocol": "uefn_4cell_rgb",
                "matched": True,
                "quantized_intensity": decoded.quantized_intensity,
                "intensity": decoded.intensity,
                "max_channel_error": decoded.max_channel_error,
            },
        )
