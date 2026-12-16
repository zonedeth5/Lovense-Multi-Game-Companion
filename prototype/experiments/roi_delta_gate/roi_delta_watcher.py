"""Hypothesis H5: ROI Structural Delta & dHash Pre-Filter Gate for ONNX Screen Watching.

Runs a cheap (<0.5 ms) mean-centered L1 + 64-bit dHash check on the top-right killfeed
ROI crop before invoking 640x640 ONNX neural inference. Cuts idle CPU/GPU inference
calls dramatically while preserving periodic heartbeat refreshes and immunity to uniform
background brightness drift.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Sequence, TypeVar

import numpy as np
from PIL import Image, ImageGrab

T = TypeVar("T")


def downsample_gray(image: Image.Image, width: int = 32, height: int = 16) -> np.ndarray:
    """Convert image to float32 grayscale thumbnail in [0, 255]."""
    thumb = image.convert("L").resize((width, height), Image.Resampling.BILINEAR)
    return np.asarray(thumb, dtype=np.float32)


def dhash64(image: Image.Image) -> int:
    """Compute a 64-bit horizontal difference hash (9x8 grayscale)."""
    grid = np.asarray(image.convert("L").resize((9, 8), Image.Resampling.BILINEAR), dtype=np.int16)
    diff = grid[:, 1:] > grid[:, :-1]
    bits = 0
    for val in diff.flatten():
        bits = (bits << 1) | int(bool(val))
    return bits


def hamming_distance(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def zero_mean_l1(a: np.ndarray, b: np.ndarray) -> float:
    """Mean-centered L1 delta so uniform global brightness shifts produce ~0 delta."""
    za = a - float(np.mean(a))
    zb = b - float(np.mean(b))
    return float(np.mean(np.abs(za - zb)))


@dataclass
class GateStats:
    frames_seen: int = 0
    inferences_run: int = 0
    frames_skipped: int = 0

    @property
    def skip_rate(self) -> float:
        return self.frames_skipped / self.frames_seen if self.frames_seen else 0.0


class RoiDeltaGate:
    """Stateful pre-filter that skips neural inference when ROI structure is unchanged."""

    def __init__(
        self,
        l1_threshold: float = 4.5,
        dhash_threshold: int = 3,
        max_skip_frames: int = 20,
    ):
        if max_skip_frames < 1:
            raise ValueError("max_skip_frames must be >= 1")
        self.l1_threshold = l1_threshold
        self.dhash_threshold = dhash_threshold
        self.max_skip_frames = max_skip_frames
        self._prev_thumb: np.ndarray | None = None
        self._prev_hash: int | None = None
        self._skipped_streak = 0
        self.stats = GateStats()

    def should_infer(self, image: Image.Image) -> bool:
        self.stats.frames_seen += 1
        thumb = downsample_gray(image)
        h = dhash64(image)

        if self._prev_thumb is None or self._prev_hash is None:
            self._prev_thumb = thumb
            self._prev_hash = h
            self._skipped_streak = 0
            self.stats.inferences_run += 1
            return True

        l1 = zero_mean_l1(self._prev_thumb, thumb)
        dist = hamming_distance(self._prev_hash, h)
        if l1 >= self.l1_threshold or dist >= self.dhash_threshold or self._skipped_streak >= self.max_skip_frames:
            self._prev_thumb = thumb
            self._prev_hash = h
            self._skipped_streak = 0
            self.stats.inferences_run += 1
            return True

        self._skipped_streak += 1
        self.stats.frames_skipped += 1
        return False


def run_gated_sequence(
    frames: Sequence[Image.Image],
    detector_fn: Callable[[Image.Image], T],
    gate: RoiDeltaGate,
) -> list[T | None]:
    """Run detector_fn only on frames accepted by the ROI delta gate."""
    out: list[T | None] = []
    for frame in frames:
        if gate.should_infer(frame):
            out.append(detector_fn(frame))
        else:
            out.append(None)
    return out


def main(argv: Sequence[str] | None = None) -> int:
    integrations_dir = Path(__file__).resolve().parents[2] / "integrations"
    sys.path.insert(0, str(integrations_dir))
    import ow2_onnx_screen_watcher as watcher  # type: ignore

    p = argparse.ArgumentParser(description="ROI-gated live OW2 ONNX screen watcher")
    p.add_argument("--model", help="Path to killfeed.onnx")
    p.add_argument("--fps", type=float, default=15.0)
    p.add_argument("--conf", type=float, default=0.45)
    p.add_argument("--api", default=os.environ.get("LMGC_API", watcher.DEFAULT_API))
    p.add_argument("--token", default=os.environ.get("LMGC_TOKEN", ""))
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args(argv)

    if not args.dry_run and not args.token:
        print("Error: set LMGC_TOKEN or pass --token (or use --dry-run)", file=sys.stderr)
        return 2

    watcher.lower_process_priority()
    detector = watcher.OnnxKillfeedDetector(watcher.resolve_model_path(args.model), conf_threshold=args.conf)
    tracker = watcher.KillfeedRowTracker(confirm_frames=2, refractory_sec=1.5)
    gate = RoiDeltaGate()
    screen = ImageGrab.grab()
    roi = watcher.compute_roi_box(screen.width, screen.height)
    period = 1.0 / max(1.0, args.fps)
    print(f"ROI-gated watch on {roi} @ {args.fps:.1f} FPS (dry_run={args.dry_run})")

    while True:
        t0 = time.monotonic()
        crop = ImageGrab.grab(bbox=roi)
        if gate.should_infer(crop):
            dets, ms = detector.detect(crop)
            fired = tracker.update(dets, t0)
            if fired is not None:
                if args.dry_run:
                    print(f"[dry-run] elimination conf={fired:.3f} skip_rate={gate.stats.skip_rate:.1%} ({ms:.1f}ms)")
                else:
                    print(f"elimination -> {watcher.post_event(args.api, args.token, fired, source='onnx-roi-gated')}")
        time.sleep(max(0.01, period - (time.monotonic() - t0)))


if __name__ == "__main__":
    raise SystemExit(main())
