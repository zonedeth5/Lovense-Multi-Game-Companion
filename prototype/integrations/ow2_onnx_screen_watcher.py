"""Overwatch 2 Deep-Learning Screen-Watcher Worker (YOLOv8 ONNX Killfeed Detector).

Pixels-only desktop observation: never opens game process handles, never reads
process memory, never injects DLLs, never performs BattleTag OCR.

Connects to the Lovense Multi-Game Companion loopback API (`POST /event` with
`X-LMGC-Token`), leaving all safety gating (ARM, hard level cap, finite duration,
cooldown, duplicate suppression, and emergency stop) inside the Java Governor.

Default killfeed model metadata:
  tnguyen2002/overwatch2-killfeed-detector @ 192d5a7 (killfeed.onnx, input 640x640)

Usage:
  # Offline deterministic image test (no API call unless --post is set):
  python ow2_onnx_screen_watcher.py --model path/to/killfeed.onnx --image shot.png

  # Offline directory replay evaluation + latency benchmark:
  python ow2_onnx_screen_watcher.py --model path/to/killfeed.onnx --replay-dir path/to/frames

  # Live Windows screen-watch forwarding to Companion API:
  set LMGC_TOKEN=<token from Integrations tab>
  python ow2_onnx_screen_watcher.py --model path/to/killfeed.onnx --live
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
from PIL import Image, ImageGrab

DEFAULT_API = "http://127.0.0.1:47821"
DEFAULT_MODEL_CANDIDATES = (
    Path(__file__).resolve().parent / "models" / "killfeed.onnx",
    Path.home() / "Downloads" / "ow2-killfeed-baseline" / "assets" / "model" / "killfeed.onnx",
)
# Normalized [left, top, right, bottom] fractions for the 16:9 top-right Overwatch 2 killfeed band.
DEFAULT_ROI_FRAC = (0.62, 0.04, 0.99, 0.38)
INPUT_SIZE = 640


def lower_process_priority() -> None:
    """Lower worker priority on Windows so inference never starves the foreground game."""
    if os.name == "nt":
        try:
            import ctypes

            BELOW_NORMAL_PRIORITY_CLASS = 0x00004000
            handle = ctypes.windll.kernel32.GetCurrentProcess()
            ctypes.windll.kernel32.SetPriorityClass(handle, BELOW_NORMAL_PRIORITY_CLASS)
        except Exception:
            pass


def resolve_model_path(explicit: str | None) -> Path:
    if explicit:
        p = Path(explicit)
        if not p.is_file():
            raise FileNotFoundError(f"ONNX model not found: {p}")
        return p
    for cand in DEFAULT_MODEL_CANDIDATES:
        if cand.is_file():
            return cand
    searched = ", ".join(str(c) for c in DEFAULT_MODEL_CANDIDATES)
    raise FileNotFoundError(f"killfeed.onnx not found; pass --model <path>. Searched: {searched}")


def compute_roi_box(screen_w: int, screen_h: int, frac: tuple[float, float, float, float] = DEFAULT_ROI_FRAC) -> tuple[int, int, int, int]:
    """Convert normalized [0..1] ROI fractions to pixel (x1, y1, x2, y2)."""
    if screen_w < 16 or screen_h < 16:
        raise ValueError("invalid screen dimensions")
    x1 = max(0, min(screen_w - 4, int(round(screen_w * frac[0]))))
    y1 = max(0, min(screen_h - 4, int(round(screen_h * frac[1]))))
    x2 = max(x1 + 4, min(screen_w, int(round(screen_w * frac[2]))))
    y2 = max(y1 + 4, min(screen_h, int(round(screen_h * frac[3]))))
    return (x1, y1, x2, y2)


def letterbox_rgb(image: Image.Image, target_size: int = INPUT_SIZE) -> tuple[np.ndarray, float, tuple[int, int]]:
    """Resize preserving aspect ratio and pad to (1, 3, target_size, target_size) float32 [0..1]."""
    rgb = image.convert("RGB")
    orig_w, orig_h = rgb.size
    if orig_w <= 0 or orig_h <= 0:
        raise ValueError("empty image")
    scale = min(target_size / orig_w, target_size / orig_h)
    new_w = max(1, int(round(orig_w * scale)))
    new_h = max(1, int(round(orig_h * scale)))
    resized = rgb.resize((new_w, new_h), Image.Resampling.BILINEAR)

    canvas = Image.new("RGB", (target_size, target_size), (114, 114, 114))
    pad_x = (target_size - new_w) // 2
    pad_y = (target_size - new_h) // 2
    canvas.paste(resized, (pad_x, pad_y))

    arr = np.asarray(canvas, dtype=np.float32) / 255.0
    chw = np.transpose(arr, (2, 0, 1))[None, :, :, :]
    return np.ascontiguousarray(chw), scale, (pad_x, pad_y)


@dataclass(frozen=True)
class Detection:
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float


def nms_boxes(boxes: np.ndarray, scores: np.ndarray, iou_threshold: float = 0.45) -> list[int]:
    """Pure-NumPy greedy Non-Maximum Suppression."""
    if len(scores) == 0:
        return []
    order = np.argsort(-scores)
    keep: list[int] = []
    areas = np.maximum(0.0, boxes[:, 2] - boxes[:, 0]) * np.maximum(0.0, boxes[:, 3] - boxes[:, 1])

    while len(order) > 0:
        idx = int(order[0])
        keep.append(idx)
        if len(order) == 1:
            break
        rest = order[1:]
        xx1 = np.maximum(boxes[idx, 0], boxes[rest, 0])
        yy1 = np.maximum(boxes[idx, 1], boxes[rest, 1])
        xx2 = np.minimum(boxes[idx, 2], boxes[rest, 2])
        yy2 = np.minimum(boxes[idx, 3], boxes[rest, 3])
        inter = np.maximum(0.0, xx2 - xx1) * np.maximum(0.0, yy2 - yy1)
        union = areas[idx] + areas[rest] - inter
        iou = np.where(union > 0.0, inter / union, 0.0)
        order = rest[iou <= iou_threshold]
    return keep


def decode_yolov8_output(
    raw_output: np.ndarray,
    conf_threshold: float = 0.45,
    iou_threshold: float = 0.45,
) -> list[Detection]:
    """Decode single-class YOLOv8 output tensor of shape (1, 5, N) or (5, N)."""
    arr = np.asarray(raw_output, dtype=np.float32)
    if arr.ndim == 3:
        arr = arr[0]
    if arr.ndim != 2 or arr.shape[0] < 5:
        raise ValueError(f"unexpected YOLOv8 output shape: {raw_output.shape}")

    # Transpose to (N, 5+): [cx, cy, w, h, conf]
    preds = arr.T
    scores = preds[:, 4]
    mask = scores >= conf_threshold
    if not np.any(mask):
        return []

    kept_preds = preds[mask]
    kept_scores = scores[mask]
    cx, cy, w, h = kept_preds[:, 0], kept_preds[:, 1], kept_preds[:, 2], kept_preds[:, 3]
    boxes = np.stack([cx - w / 2.0, cy - h / 2.0, cx + w / 2.0, cy + h / 2.0], axis=1)

    keep_idx = nms_boxes(boxes, kept_scores, iou_threshold=iou_threshold)
    return [
        Detection(
            x1=float(boxes[i, 0]),
            y1=float(boxes[i, 1]),
            x2=float(boxes[i, 2]),
            y2=float(boxes[i, 3]),
            confidence=float(kept_scores[i]),
        )
        for i in keep_idx
    ]


class KillfeedRowTracker:
    """Turn per-frame killfeed row detections into rising-edge events without re-firing held rows."""

    def __init__(self, confirm_frames: int = 2, refractory_sec: float = 1.5):
        if confirm_frames < 1:
            raise ValueError("confirm_frames must be >= 1")
        if refractory_sec < 0.0:
            raise ValueError("refractory_sec must be >= 0")
        self.confirm_frames = confirm_frames
        self.refractory_sec = refractory_sec
        self._stable_count = 0
        self._pending_count: int | None = None
        self._pending_hits = 0
        self._last_fire_time = float("-inf")

    def update(self, detections: Sequence[Detection], now_sec: float) -> float | None:
        """Return max detection confidence when a new row appears, else None."""
        count = len(detections)
        if count == self._stable_count:
            self._pending_count = None
            self._pending_hits = 0
            return None

        if count == self._pending_count:
            self._pending_hits += 1
        else:
            self._pending_count = count
            self._pending_hits = 1

        if self._pending_hits < self.confirm_frames:
            return None

        prev = self._stable_count
        self._stable_count = count
        self._pending_count = None
        self._pending_hits = 0

        if count > prev and (now_sec - self._last_fire_time) >= self.refractory_sec:
            self._last_fire_time = now_sec
            return max(d.confidence for d in detections)
        return None


class OnnxKillfeedDetector:
    """Lazy-loaded ONNX Runtime session for YOLOv8 single-class killfeed detection."""

    def __init__(self, model_path: Path, conf_threshold: float = 0.45, iou_threshold: float = 0.45):
        import onnxruntime as ort

        self.model_path = Path(model_path)
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 2
        self.session = ort.InferenceSession(
            str(self.model_path), sess_options=opts, providers=["CPUExecutionProvider"]
        )
        self.input_name = self.session.get_inputs()[0].name
        self.output_name = self.session.get_outputs()[0].name

    def detect(self, image: Image.Image) -> tuple[list[Detection], float]:
        tensor, _, _ = letterbox_rgb(image, INPUT_SIZE)
        t0 = time.perf_counter()
        raw = self.session.run([self.output_name], {self.input_name: tensor})[0]
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return decode_yolov8_output(raw, self.conf_threshold, self.iou_threshold), elapsed_ms


def post_event(api_url: str, token: str, confidence: float, event_type: str = "elimination", source: str = "onnx-killfeed") -> str:
    payload = json.dumps({"type": event_type, "confidence": round(float(confidence), 4), "source": source}).encode("utf-8")
    req = urllib.request.Request(
        f"{api_url.rstrip('/')}/event",
        data=payload,
        method="POST",
        headers={"X-LMGC-Token": token, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=1.0) as resp:
        body = json.loads(resp.read().decode("utf-8") or "{}")
        return str(body.get("decision", "?"))


def run_offline_images(detector: OnnxKillfeedDetector, paths: Iterable[Path], api_url: str | None, token: str | None) -> int:
    latencies: list[float] = []
    tracker = KillfeedRowTracker(confirm_frames=1, refractory_sec=0.0)
    total_rows = 0
    for idx, img_path in enumerate(paths):
        with Image.open(img_path) as img:
            dets, ms = detector.detect(img)
        latencies.append(ms)
        total_rows += len(dets)
        fired_conf = tracker.update(dets, float(idx))
        decision = ""
        if fired_conf is not None and api_url and token:
            decision = f" -> API:{post_event(api_url, token, fired_conf)}"
        print(f"{img_path.name}: rows={len(dets)} conf={[round(d.confidence, 3) for d in dets]} {ms:.1f}ms{decision}")
    if latencies:
        p50 = statistics.median(latencies)
        print(f"Summary: images={len(latencies)} total_rows={total_rows} p50_ms={p50:.2f}")
    return 0


def run_live(detector: OnnxKillfeedDetector, api_url: str, token: str, fps: float, conf_threshold: float, dry_run: bool) -> int:
    lower_process_priority()
    tracker = KillfeedRowTracker(confirm_frames=2, refractory_sec=1.5)
    screen = ImageGrab.grab()
    roi = compute_roi_box(screen.width, screen.height)
    print(f"Watching screen ROI {roi} on {screen.width}x{screen.height} at {fps:.1f} FPS (conf>={conf_threshold}, dry_run={dry_run})")
    period = 1.0 / max(1.0, fps)
    while True:
        t0 = time.monotonic()
        crop = ImageGrab.grab(bbox=roi)
        dets, ms = detector.detect(crop)
        fired_conf = tracker.update(dets, t0)
        if fired_conf is not None:
            if dry_run:
                print(f"[dry-run] elimination conf={fired_conf:.3f} rows={len(dets)} ({ms:.1f}ms)")
            else:
                try:
                    decision = post_event(api_url, token, fired_conf)
                    print(f"elimination conf={fired_conf:.3f} rows={len(dets)} ({ms:.1f}ms) -> {decision}")
                except Exception as exc:
                    print(f"API error: {exc}", file=sys.stderr)
        elapsed = time.monotonic() - t0
        time.sleep(max(0.01, period - elapsed))


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="OW2 ONNX killfeed screen watcher for Lovense Multi-Game Companion")
    p.add_argument("--model", help="Path to killfeed.onnx")
    p.add_argument("--image", help="Run offline on one image")
    p.add_argument("--replay-dir", help="Run offline on a directory of images")
    p.add_argument("--live", action="store_true", help="Watch top-right screen ROI continuously")
    p.add_argument("--fps", type=float, default=10.0, help="Live capture rate (default 10)")
    p.add_argument("--conf", type=float, default=0.45, help="Detection confidence threshold")
    p.add_argument("--api", default=os.environ.get("LMGC_API", DEFAULT_API))
    p.add_argument("--token", default=os.environ.get("LMGC_TOKEN", ""))
    p.add_argument("--post", action="store_true", help="Forward offline detections to Companion API")
    p.add_argument("--dry-run", action="store_true", help="Log live detections without POSTing")
    args = p.parse_args(argv)

    model_path = resolve_model_path(args.model)
    detector = OnnxKillfeedDetector(model_path, conf_threshold=args.conf)

    if args.image:
        return run_offline_images(detector, [Path(args.image)], args.api if args.post else None, args.token)
    if args.replay_dir:
        d = Path(args.replay_dir)
        imgs = sorted(f for f in d.iterdir() if f.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp"})
        return run_offline_images(detector, imgs, args.api if args.post else None, args.token)
    if args.live:
        if not args.dry_run and not args.token:
            print("Error: set LMGC_TOKEN or pass --token (or use --dry-run)", file=sys.stderr)
            return 2
        return run_live(detector, args.api, args.token, args.fps, args.conf, args.dry_run)

    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
