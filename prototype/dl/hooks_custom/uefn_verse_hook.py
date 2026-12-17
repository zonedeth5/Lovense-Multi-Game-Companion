"""Auto-loaded custom HUD hook for UEFN / Fortnite Creative 4-cell RGB micro-markers.

Enabled by default because every trigger requires an exact 4-cell cyan sync magic,
valid event code, parity-checked quantized intensity, and matching RGB XOR checksum,
preventing false positives on normal gameplay frames.
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    from prototype.dl.hud_hooks import BaseHudHook
    from prototype.dl.uefn_marker_hook import UefnVerseMarkerHook
except ImportError:
    _dl_dir = str(Path(__file__).resolve().parent.parent)
    if _dl_dir not in sys.path:
        sys.path.insert(0, _dl_dir)
    from hud_hooks import BaseHudHook
    from uefn_marker_hook import UefnVerseMarkerHook


ENABLED = True


def register_hook() -> BaseHudHook | None:
    if not ENABLED:
        return None
    return UefnVerseMarkerHook()
