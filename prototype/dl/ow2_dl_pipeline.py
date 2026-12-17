"""Two-Stage Multi-Class Overwatch 2 Deep Learning Pipeline (Pure ONNX Runtime).

Stage 1 (Killfeed Row Localization):
  - `fast`:    Project-authored Ow2FastKillfeedDetector (ow2_fast_detector.onnx, 192x320)
  - `yolov8s`: Baseline YOLOv8s killfeed detector (killfeed.onnx, 640x640)
  - `cascade`: Fast detector pre-screens every frame; refines with YOLOv8s only when candidate
               rows appear (fast idle scanning + YOLOv8s box precision).

Stage 2 (Row Semantic Classification):
  - Project-authored Ow2RowSemanticsNet (ow2_row_semantics.onnx, 48x224 CoordConv CNN):
      0: not_kill_row               -> dropped (false-positive filter)
      1: ally_elimination           -> Companion event `elimination`
      2: ultimate_or_crit_elim      -> Companion event `final_blow`
      3: enemy_kill                 -> Companion event `death`
      4: environmental_or_self_fall -> ignored (logged only)
    + `self_highlight` probability head.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import time
import urllib.request
import webbrowser
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageGrab

INTEGRATIONS_DIR = Path(__file__).resolve().parents[1] / "integrations"
DL_DIR = Path(__file__).resolve().parent
for _p in (str(INTEGRATIONS_DIR), str(DL_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import ow2_onnx_screen_watcher as base_watcher  # noqa: E402
import ow2_youtube_vod_runner as vod_helper  # noqa: E402
from hud_hooks import HudHookEngine  # noqa: E402

CLASS_NAMES = [
    "not_kill_row",
    "ally_elimination",
    "ultimate_or_crit_elim",
    "enemy_kill",
    "environmental_or_self_fall",
]
CLASS_TO_EVENT = {
    "ally_elimination": "elimination",
    "ultimate_or_crit_elim": "final_blow",
    "enemy_kill": "death",
}
CLASS_COLORS = {
    "not_kill_row": (120, 120, 120),
    "ally_elimination": (40, 210, 120),
    "ultimate_or_crit_elim": (255, 200, 40),
    "enemy_kill": (235, 65, 65),
    "environmental_or_self_fall": (170, 140, 255),
}

DET_IN_W, DET_IN_H = 320, 192
DET_GRID_W, DET_GRID_H = 40, 24
SEM_IN_W, SEM_IN_H = 224, 48

DEFAULT_MODELS_DIR = Path.home() / "Downloads" / "ow2-public-gameplay" / "models"
DEFAULT_VIDEOS_DIR = Path.home() / "Downloads" / "ow2-public-gameplay" / "videos"
DEFAULT_DETECTIONS_DIR = Path.home() / "Downloads" / "ow2-public-gameplay" / "detections"


def _sigmoid(z: np.ndarray | float) -> np.ndarray | float:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -20.0, 20.0)))


def _softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - np.max(logits, axis=-1, keepdims=True)
    ex = np.exp(shifted)
    return ex / np.sum(ex, axis=-1, keepdims=True)


def decode_fast_detector(
    raw: np.ndarray,
    orig_w: int,
    orig_h: int,
    score_thresh: float = 0.35,
    iou_thresh: float = 0.45,
) -> list[dict[str, Any]]:
    """Decode (1, 5, 24, 40) CenterNet heatmap+boxes into image coordinates."""
    arr = raw[0] if raw.ndim == 4 else raw
    hm = _sigmoid(arr[0])
    padded = np.pad(hm, 1, mode="constant", constant_values=0.0)
    is_peak = np.ones_like(hm, dtype=bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            is_peak &= hm >= padded[1 + dy : 1 + dy + DET_GRID_H, 1 + dx : 1 + dx + DET_GRID_W]

    ys, xs = np.where((hm >= score_thresh) & is_peak)
    if len(xs) == 0:
        return []

    boxes: list[list[float]] = []
    scores: list[float] = []
    for gy, gx in zip(ys, xs):
        sc = float(hm[gy, gx])
        off_x = float(_sigmoid(arr[1, gy, gx]))
        off_y = float(_sigmoid(arr[2, gy, gx]))
        wn = float(_sigmoid(arr[3, gy, gx]))
        hn = float(_sigmoid(arr[4, gy, gx]))
        cx = ((gx + off_x) / DET_GRID_W) * orig_w
        cy = ((gy + off_y) / DET_GRID_H) * orig_h
        bw = wn * orig_w
        bh = hn * orig_h
        boxes.append([
            max(0.0, cx - bw / 2.0),
            max(0.0, cy - bh / 2.0),
            min(float(orig_w), cx + bw / 2.0),
            min(float(orig_h), cy + bh / 2.0),
        ])
        scores.append(sc)

    b_arr = np.asarray(boxes, dtype=np.float32)
    s_arr = np.asarray(scores, dtype=np.float32)
    keep = base_watcher.nms_boxes(b_arr, s_arr, iou_threshold=iou_thresh)
    return [{"xyxy": boxes[i], "confidence": scores[i]} for i in keep]


def prepare_row_crop_tensor(img: Image.Image, xyxy: Sequence[float], pad_frac: float = 0.04) -> np.ndarray:
    """Extract padded row crop resized to (3, 48, 224) float32 [0..1]."""
    w_img, h_img = img.size
    x1, y1, x2, y2 = float(xyxy[0]), float(xyxy[1]), float(xyxy[2]), float(xyxy[3])
    px = (x2 - x1) * pad_frac
    py = (y2 - y1) * pad_frac
    cx1 = max(0, int(round(x1 - px)))
    cy1 = max(0, int(round(y1 - py)))
    cx2 = min(w_img, max(cx1 + 4, int(round(x2 + px))))
    cy2 = min(h_img, max(cy1 + 4, int(round(y2 + py))))
    crop = img.crop((cx1, cy1, cx2, cy2)).convert("RGB").resize((SEM_IN_W, SEM_IN_H), Image.Resampling.BILINEAR)
    arr = np.asarray(crop, dtype=np.float32) / 255.0
    return np.transpose(arr, (2, 0, 1))


@dataclass(frozen=True)
class SemanticDetection:
    xyxy: tuple[float, float, float, float]
    det_conf: float
    class_id: int
    class_name: str
    sem_conf: float
    self_highlight: float
    event_type: str | None


@dataclass(frozen=True)
class SemanticEmission:
    event_type: str
    class_name: str
    confidence: float
    self_highlight: float
    row_count: int


class SemanticKillfeedTracker:
    """Per-class rising-edge hysteresis tracker so enemy kills & ally kills track independently."""

    def __init__(self, confirm_frames: int = 2, refractory_sec: float = 1.5, min_sem_conf: float = 0.55):
        self.confirm_frames = max(1, confirm_frames)
        self.refractory_sec = max(0.0, refractory_sec)
        self.min_sem_conf = min_sem_conf
        self._stable: dict[str, int] = {}
        self._pending: dict[str, tuple[int, int]] = {}
        self._last_fire: dict[str, float] = {}

    def update(self, detections: Sequence[SemanticDetection], now_sec: float) -> list[SemanticEmission]:
        grouped: dict[str, list[SemanticDetection]] = {}
        for d in detections:
            if d.event_type is not None and d.sem_conf >= self.min_sem_conf:
                grouped.setdefault(d.event_type, []).append(d)

        emissions: list[SemanticEmission] = []
        tracked_types = set(self._stable) | set(grouped) | set(self._pending)
        for ev_type in sorted(tracked_types):
            items = grouped.get(ev_type, [])
            count = len(items)
            prev = self._stable.get(ev_type, 0)
            if count == prev:
                self._pending.pop(ev_type, None)
                continue

            pend_cnt, pend_hits = self._pending.get(ev_type, (None, 0))
            if count == pend_cnt:
                pend_hits += 1
            else:
                pend_hits = 1
            self._pending[ev_type] = (count, pend_hits)

            if pend_hits < self.confirm_frames:
                continue

            self._stable[ev_type] = count
            self._pending.pop(ev_type, None)
            last = self._last_fire.get(ev_type, float("-inf"))
            if count > prev and (now_sec - last) >= self.refractory_sec and items:
                self._last_fire[ev_type] = now_sec
                best = max(items, key=lambda x: x.sem_conf)
                emissions.append(
                    SemanticEmission(
                        event_type=ev_type,
                        class_name=best.class_name,
                        confidence=round(float(best.sem_conf), 4),
                        self_highlight=round(float(best.self_highlight), 4),
                        row_count=count,
                    )
                )
        return emissions


class TwoStagePipeline:
    """Pure-ONNX Runtime two-stage killfeed localizer + semantic classifier."""

    def __init__(
        self,
        *,
        detector_mode: str = "cascade",
        fast_model_path: Path | None = None,
        yolov8_model_path: Path | None = None,
        semantics_model_path: Path | None = None,
        fast_thresh: float = 0.28,
        yolo_thresh: float = 0.42,
    ) -> None:
        import onnxruntime as ort

        self.detector_mode = detector_mode
        self.fast_thresh = fast_thresh
        self.yolo_thresh = yolo_thresh

        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 2

        fast_p = fast_model_path or (DEFAULT_MODELS_DIR / "ow2_fast_detector.onnx")
        sem_p = semantics_model_path or (DEFAULT_MODELS_DIR / "ow2_row_semantics.onnx")
        yolo_p = yolov8_model_path
        if yolo_p is None:
            for cand in base_watcher.DEFAULT_MODEL_CANDIDATES:
                if cand.is_file():
                    yolo_p = cand
                    break

        self.fast_sess = ort.InferenceSession(str(fast_p), sess_options=opts, providers=["CPUExecutionProvider"]) if fast_p.is_file() else None
        self.yolo_sess = ort.InferenceSession(str(yolo_p), sess_options=opts, providers=["CPUExecutionProvider"]) if (yolo_p and yolo_p.is_file()) else None
        self.sem_sess = ort.InferenceSession(str(sem_p), sess_options=opts, providers=["CPUExecutionProvider"]) if sem_p.is_file() else None

        if self.fast_sess is None and self.yolo_sess is None:
            raise FileNotFoundError("No Stage-1 detector ONNX model found")
        if self.sem_sess is None:
            raise FileNotFoundError(f"Stage-2 semantics model not found: {sem_p}")

    def _run_fast(self, img: Image.Image, thresh: float) -> list[dict[str, Any]]:
        assert self.fast_sess is not None
        w, h = img.size
        arr = np.asarray(img.convert("RGB").resize((DET_IN_W, DET_IN_H), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0
        raw = self.fast_sess.run(None, {"image_rgb": np.transpose(arr, (2, 0, 1))[None]})[0]
        return decode_fast_detector(raw, w, h, score_thresh=thresh)

    def _run_yolo(self, img: Image.Image) -> list[dict[str, Any]]:
        assert self.yolo_sess is not None
        w, h = img.size
        tensor, scale, (pad_x, pad_y) = base_watcher.letterbox_rgb(img, 640)
        in_name = self.yolo_sess.get_inputs()[0].name
        out_name = self.yolo_sess.get_outputs()[0].name
        raw = self.yolo_sess.run([out_name], {in_name: tensor})[0]
        dets = base_watcher.decode_yolov8_output(raw, conf_threshold=self.yolo_thresh, iou_threshold=0.45)
        return [
            {
                "xyxy": [
                    max(0.0, (d.x1 - pad_x) / scale),
                    max(0.0, (d.y1 - pad_y) / scale),
                    min(float(w), (d.x2 - pad_x) / scale),
                    min(float(h), (d.y2 - pad_y) / scale),
                ],
                "confidence": d.confidence,
            }
            for d in dets
        ]

    def analyze(self, img: Image.Image) -> tuple[list[SemanticDetection], float]:
        t0 = time.perf_counter()
        if self.detector_mode == "fast":
            proposals = self._run_fast(img, self.fast_thresh)
        elif self.detector_mode == "yolov8s":
            proposals = self._run_yolo(img)
        else:
            # Cascade: fast detector pre-screens every frame; YOLOv8s refines active frames.
            if self.fast_sess is not None:
                proposals = self._run_fast(img, max(0.22, self.fast_thresh - 0.08))
                if proposals and self.yolo_sess is not None:
                    proposals = self._run_yolo(img)
            else:
                proposals = self._run_yolo(img)

        if not proposals:
            return [], (time.perf_counter() - t0) * 1000.0

        batch = np.stack([prepare_row_crop_tensor(img, p["xyxy"]) for p in proposals], axis=0).astype(np.float32)
        sem_logits, self_logits = self.sem_sess.run(None, {"row_rgb": batch})
        probs = _softmax(sem_logits)
        self_probs = _sigmoid(self_logits[:, 0])

        results: list[SemanticDetection] = []
        for idx, p in enumerate(proposals):
            cid = int(np.argmax(probs[idx]))
            cname = CLASS_NAMES[cid]
            sconf = float(probs[idx, cid])
            if cid == 0:
                # Hard-negative filter drops false-positive boxes
                continue
            b = p["xyxy"]
            results.append(
                SemanticDetection(
                    xyxy=(float(b[0]), float(b[1]), float(b[2]), float(b[3])),
                    det_conf=float(p["confidence"]),
                    class_id=cid,
                    class_name=cname,
                    sem_conf=sconf,
                    self_highlight=float(self_probs[idx]),
                    event_type=CLASS_TO_EVENT.get(cname),
                )
            )
        return results, (time.perf_counter() - t0) * 1000.0


def annotate_image(img: Image.Image, dets: Sequence[SemanticDetection]) -> Image.Image:
    out = img.convert("RGB").copy()
    draw = ImageDraw.Draw(out)
    font = ImageFont.load_default()
    for d in dets:
        col = CLASS_COLORS.get(d.class_name, (255, 255, 255))
        x1, y1, x2, y2 = [int(round(v)) for v in d.xyxy]
        draw.rectangle([x1, y1, x2, y2], outline=col, width=2)
        tag = f"{d.class_name} {d.sem_conf:.2f}"
        draw.text((x1 + 2, max(0, y1 - 12)), tag, fill=col, font=font)
    return out


def run_video_file(
    pipe: TwoStagePipeline,
    *,
    video_path: Path,
    sample_fps: float = 5.0,
    realtime: bool = False,
    save_keyframes_dir: Path | None = None,
    max_keyframes: int = 8,
    post: bool = False,
    api_url: str = base_watcher.DEFAULT_API,
    token: str = "",
    hud_engine: HudHookEngine | None = None,
) -> dict[str, Any]:
    import cv2

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise IOError(f"Could not open video: {video_path}")
    native_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(native_fps / max(0.5, sample_fps))))
    tracker = SemanticKillfeedTracker(confirm_frames=1 if sample_fps < 6 else 2, refractory_sec=1.5)

    lats: list[float] = []
    class_counts = {c: 0 for c in CLASS_NAMES[1:]}
    emissions_log: list[dict[str, Any]] = []
    saved_kf = 0
    frame_idx = 0
    sampled = 0
    wall_start = time.monotonic()

    if save_keyframes_dir is not None:
        save_keyframes_dir.mkdir(parents=True, exist_ok=True)

    try:
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            if frame_idx % step == 0:
                sampled += 1
                vt = frame_idx / native_fps
                if realtime:
                    wait = vt - (time.monotonic() - wall_start)
                    if wait > 0:
                        time.sleep(wait)
                h, w = bgr.shape[:2]
                rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                roi_box = base_watcher.compute_roi_box(w, h)
                roi_img = Image.fromarray(rgb).crop(roi_box)
                dets, ms = pipe.analyze(roi_img)
                lats.append(ms)
                for d in dets:
                    class_counts[d.class_name] = class_counts.get(d.class_name, 0) + 1

                if dets and save_keyframes_dir is not None and saved_kf < max_keyframes:
                    kf_path = save_keyframes_dir / f"{video_path.stem}_t{int(vt*1000):07d}.jpg"
                    annotate_image(roi_img, dets).save(kf_path, quality=92)
                    saved_kf += 1

                kf_emissions = tracker.update(dets, vt)
                for em in kf_emissions:
                    decision = "LOCAL_ONLY"
                    if post and token:
                        try:
                            decision = base_watcher.post_event(
                                api_url, token, em.confidence, event_type=em.event_type, source=f"dl-{pipe.detector_mode}"
                            )
                        except Exception as exc:
                            decision = f"API_ERR:{exc}"
                    rec = {
                        "video_time_sec": round(vt, 2),
                        "event_type": em.event_type,
                        "semantic_class": em.class_name,
                        "confidence": em.confidence,
                        "self_highlight": em.self_highlight,
                        "source": f"dl-{pipe.detector_mode}",
                        "decision": decision,
                    }
                    emissions_log.append(rec)
                    print(
                        f"[{video_path.name} @ {vt:6.2f}s] {em.class_name} -> {em.event_type} "
                        f"(conf={em.confidence:.2f}, self={em.self_highlight:.2f}) -> {decision}",
                        flush=True,
                    )

                if hud_engine is not None:
                    _, hook_emissions = hud_engine.process_frame(
                        rgb,
                        timestamp_sec=vt,
                        killfeed_emissions=kf_emissions,
                        full_frame=True,
                    )
                    for hem in hook_emissions:
                        decision = "LOCAL_ONLY"
                        if post and token:
                            try:
                                decision = base_watcher.post_event(
                                    api_url, token, hem.confidence, event_type=hem.event_type, source=hem.source
                                )
                            except Exception as exc:
                                decision = f"API_ERR:{exc}"
                        hrec = {
                            "video_time_sec": round(vt, 2),
                            "event_type": hem.event_type,
                            "semantic_class": hem.source,
                            "confidence": hem.confidence,
                            "self_highlight": 1.0,
                            "source": hem.source,
                            "detail": hem.detail,
                            "decision": decision,
                        }
                        emissions_log.append(hrec)
                        print(
                            f"[{video_path.name} @ {vt:6.2f}s] {hem.source} -> {hem.event_type} "
                            f"(conf={hem.confidence:.2f}) -> {decision}",
                            flush=True,
                        )
            frame_idx += 1
    finally:
        cap.release()

    return {
        "video": video_path.name,
        "detector_mode": pipe.detector_mode,
        "frames_sampled": sampled,
        "p50_ms": round(statistics.median(lats), 2) if lats else 0.0,
        "p95_ms": round(sorted(lats)[int(0.95 * (len(lats) - 1))], 2) if lats else 0.0,
        "class_detections": class_counts,
        "emissions_count": len(emissions_log),
        "emissions": emissions_log,
        "keyframes_saved": saved_kf,
    }


def run_live_watch(
    pipe: TwoStagePipeline,
    *,
    youtube_target: str | None,
    start_sec: int,
    open_browser: bool,
    countdown: int,
    bbox: tuple[int, int, int, int] | None,
    fps: float,
    api_url: str,
    token: str,
    dry_run: bool,
    hud_engine: HudHookEngine | None = None,
) -> int:
    base_watcher.lower_process_priority()
    if youtube_target:
        vid = vod_helper.parse_youtube_video_id(youtube_target)
        url = vod_helper.build_youtube_watch_url(vid, start_sec)
        if open_browser:
            webbrowser.open(url, new=2)
        for rem in range(max(0, countdown), 0, -1):
            print(f"Starting 2-stage DL watcher in {rem}s...", flush=True)
            time.sleep(1.0)

    screen = ImageGrab.grab()
    roi = bbox if bbox is not None else base_watcher.compute_roi_box(screen.width, screen.height)
    tracker = SemanticKillfeedTracker(confirm_frames=2, refractory_sec=1.5)
    period = 1.0 / max(1.0, fps)
    hook_count = len(hud_engine.hooks) if hud_engine is not None else 0
    print(
        f"2-Stage DL watching ROI={roi} ({pipe.detector_mode}, hud_hooks={hook_count}) at {fps:.1f} FPS (dry_run={dry_run})",
        flush=True,
    )

    while True:
        t0 = time.monotonic()
        if bbox is None and hud_engine is not None:
            full_frame_img = ImageGrab.grab()
            crop = full_frame_img.crop(roi)
            hook_frame = full_frame_img
            has_full = True
        else:
            crop = ImageGrab.grab(bbox=roi)
            hook_frame = crop
            has_full = False

        dets, ms = pipe.analyze(crop)
        kf_emissions = tracker.update(dets, t0)
        for em in kf_emissions:
            if dry_run:
                print(f"[dry-run] {em.class_name} -> {em.event_type} conf={em.confidence:.2f} ({ms:.1f}ms)", flush=True)
            else:
                try:
                    dec = base_watcher.post_event(
                        api_url, token, em.confidence, event_type=em.event_type, source=f"dl-{pipe.detector_mode}"
                    )
                    print(f"{em.class_name} -> {em.event_type} conf={em.confidence:.2f} ({ms:.1f}ms) -> {dec}", flush=True)
                except Exception as exc:
                    print(f"API error: {exc}", file=sys.stderr, flush=True)

        if hud_engine is not None:
            _, hook_emissions = hud_engine.process_frame(
                hook_frame,
                timestamp_sec=t0,
                killfeed_emissions=kf_emissions,
                full_frame=has_full,
            )
            for hem in hook_emissions:
                if dry_run:
                    print(f"[dry-run] {hem.source} -> {hem.event_type} conf={hem.confidence:.2f}", flush=True)
                else:
                    try:
                        dec = base_watcher.post_event(
                            api_url, token, hem.confidence, event_type=hem.event_type, source=hem.source
                        )
                        print(f"{hem.source} -> {hem.event_type} conf={hem.confidence:.2f} -> {dec}", flush=True)
                    except Exception as exc:
                        print(f"API error: {exc}", file=sys.stderr, flush=True)
        time.sleep(max(0.01, period - (time.monotonic() - t0)))


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Two-stage multi-class OW2 ONNX pipeline")
    p.add_argument("--detector", choices=("cascade", "fast", "yolov8s"), default="cascade")
    p.add_argument("--fast-model", type=Path)
    p.add_argument("--yolov8-model", type=Path)
    p.add_argument("--semantics-model", type=Path)
    p.add_argument("--video-file", type=Path)
    p.add_argument("--batch-videos", type=Path, help="Analyze all .mp4 files in directory")
    p.add_argument("--sample-fps", type=float, default=5.0)
    p.add_argument("--realtime", action="store_true")
    p.add_argument("--save-keyframes", type=Path)
    p.add_argument("--youtube", help="Watch YouTube browser VOD")
    p.add_argument("--start-sec", type=int, default=0)
    p.add_argument("--open-browser", action="store_true")
    p.add_argument("--countdown", type=int, default=3)
    p.add_argument("--live", action="store_true")
    p.add_argument("--bbox")
    p.add_argument("--fps", type=float, default=10.0)
    p.add_argument("--post", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--api", default=os.environ.get("LMGC_API", base_watcher.DEFAULT_API))
    p.add_argument("--token", default=os.environ.get("LMGC_TOKEN", ""))
    p.add_argument("--hud-hooks", dest="hud_hooks", action="store_true", help="Enable HUD telemetry & custom hooks (default)")
    p.add_argument("--no-hud-hooks", dest="hud_hooks", action="store_false", help="Disable extra HUD telemetry hooks")
    p.add_argument("--envelope-policy", dest="envelope_policy", action="store_true", help="Enable predictive ONNX envelope policy (default if model exists)")
    p.add_argument("--no-envelope-policy", dest="envelope_policy", action="store_false")
    p.add_argument("--game", choices=("overwatch2", "fortnite", "universal_fps"), default="overwatch2")
    p.set_defaults(hud_hooks=True, envelope_policy=True)
    args = p.parse_args(argv)

    from game_profiles import GameProfileRegistry

    prof = GameProfileRegistry.get_profile(args.game)
    if prof.uses_ow2_killfeed_onnx:
        pipe = TwoStagePipeline(
            detector_mode=args.detector,
            fast_model_path=args.fast_model,
            yolov8_model_path=args.yolov8_model,
            semantics_model_path=args.semantics_model,
        )
    else:
        class _NullKillfeedPipe:
            detector_mode = args.game
            def analyze(self, _img):
                return [], 0.0
        pipe = _NullKillfeedPipe()  # type: ignore[assignment]
    hud_engine = GameProfileRegistry.create_hook_engine(args.game) if args.hud_hooks else None

    if args.video_file:
        summary = run_video_file(
            pipe,
            video_path=args.video_file,
            sample_fps=args.sample_fps,
            realtime=args.realtime,
            save_keyframes_dir=args.save_keyframes,
            post=args.post,
            api_url=args.api,
            token=args.token,
            hud_engine=hud_engine,
        )
        print(json.dumps(summary, indent=2))
        return 0

    if args.batch_videos:
        summaries = []
        for mp4 in sorted(args.batch_videos.glob("*.mp4")):
            summaries.append(
                run_video_file(
                    pipe,
                    video_path=mp4,
                    sample_fps=args.sample_fps,
                    save_keyframes_dir=args.save_keyframes,
                    post=args.post,
                    api_url=args.api,
                    token=args.token,
                    hud_engine=hud_engine,
                )
            )
        out = DEFAULT_DETECTIONS_DIR / "batch_video_report.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(summaries, indent=2), encoding="utf-8")
        print(f"Batch report -> {out}")
        return 0

    if args.live or args.youtube:
        if not args.dry_run and not args.token:
            print("Error: set LMGC_TOKEN or pass --token (or --dry-run)", file=sys.stderr)
            return 2
        bbox = vod_helper.parse_bbox(args.bbox) if args.bbox else None
        return run_live_watch(
            pipe,
            youtube_target=args.youtube,
            start_sec=args.start_sec,
            open_browser=args.open_browser,
            countdown=args.countdown,
            bbox=bbox,
            fps=args.fps,
            api_url=args.api,
            token=args.token,
            dry_run=args.dry_run,
            hud_engine=hud_engine,
        )

    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
