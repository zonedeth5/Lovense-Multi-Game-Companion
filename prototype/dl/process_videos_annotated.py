"""Render annotated OW2 gameplay videos with 2-stage DL + HUD hook overlays.

Reads downloaded `.mp4` videos, runs `TwoStagePipeline` (ONNX killfeed
detector + semantic classifier) and `HudHookEngine` (6 built-in OW2 HUD hooks
plus any `hooks_custom/*.py` user hooks), and renders:
  - `<stem>_processed.mp4`: Full-resolution video with killfeed bounding boxes,
    semantic labels, calibrated HUD hook ROI indicators, and a top-left LMGC
    Haptic Telemetry Dashboard overlay.
  - `<stem>_events.jsonl`: Timestamped killfeed + HUD hook emissions.
  - `processed_summary.json`: Batch statistics + `probe_video` verification.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any, Sequence

from PIL import Image

DL_DIR = Path(__file__).resolve().parent
INTEGRATIONS_DIR = DL_DIR.parent / "integrations"
for _p in (str(DL_DIR), str(INTEGRATIONS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import ow2_onnx_screen_watcher as base_watcher  # noqa: E402
from hud_hooks import HookDetection, HudHookEngine  # noqa: E402
from ow2_dl_pipeline import SemanticDetection, SemanticKillfeedTracker, TwoStagePipeline  # noqa: E402
from pull_public_gameplay import DEFAULT_ROOT, probe_video  # noqa: E402


DEFAULT_VIDEOS_DIR = DEFAULT_ROOT / "videos"
DEFAULT_PROCESSED_DIR = DEFAULT_ROOT / "processed_videos"

# BGR colors for OpenCV drawing
CLASS_COLORS_BGR: dict[str, tuple[int, int, int]] = {
    "ally_elimination": (70, 230, 100),
    "ultimate_or_crit_elim": (255, 220, 40),
    "enemy_kill": (60, 70, 245),
    "environmental_or_self_fall": (40, 175, 255),
}


def _draw_overlay(
    bgr: Any,
    *,
    roi_box: tuple[int, int, int, int],
    kf_dets: Sequence[SemanticDetection],
    hook_dets: Sequence[HookDetection],
    event_counts: Counter[str],
    recent_events: list[tuple[float, str, str]],
    vt: float,
    detector_mode: str,
    last_ms: float,
) -> Any:
    import cv2

    h, w = bgr.shape[:2]
    rx1, ry1, rx2, ry2 = roi_box

    # Killfeed ROI outline
    cv2.rectangle(bgr, (rx1, ry1), (rx2, ry2), (90, 120, 145), 1)
    scale = max(0.42, min(0.75, w / 1920.0 * 0.6))
    thick = 2 if w >= 1280 else 1

    # Stage 1 + 2 killfeed bounding boxes
    for d in kf_dets:
        x1 = rx1 + int(round(d.xyxy[0]))
        y1 = ry1 + int(round(d.xyxy[1]))
        x2 = rx1 + int(round(d.xyxy[2]))
        y2 = ry1 + int(round(d.xyxy[3]))
        color = CLASS_COLORS_BGR.get(d.class_name, (200, 200, 200))
        cv2.rectangle(bgr, (x1, y1), (x2, y2), color, 2)
        tag = f"{d.class_name} {d.sem_conf:.2f}"
        if d.self_highlight >= 0.45:
            tag += " [SELF]"
        cv2.putText(bgr, tag, (max(4, x1 - 4), max(16, y1 - 5)), cv2.FONT_HERSHEY_SIMPLEX, scale * 0.85, color, thick, cv2.LINE_AA)

    # HUD hook ROI indicators
    for hd in hook_dets:
        hx1 = int(round(hd.roi_norm[0] * w))
        hy1 = int(round(hd.roi_norm[1] * h))
        hx2 = int(round(hd.roi_norm[2] * w))
        hy2 = int(round(hd.roi_norm[3] * h))
        if hd.hook_name == "multikill_combo":
            continue
        if hd.active:
            cv2.rectangle(bgr, (hx1, hy1), (hx2, hy2), (255, 195, 45), 2)
            cv2.putText(
                bgr,
                f"{hd.event_type.upper()} {hd.score:.2f}",
                (hx1, max(16, hy1 - 5)),
                cv2.FONT_HERSHEY_SIMPLEX,
                scale * 0.82,
                (255, 220, 80),
                thick,
                cv2.LINE_AA,
            )
        else:
            cv2.rectangle(bgr, (hx1, hy1), (hx2, hy2), (65, 80, 95), 1)

    # Translucent top-left telemetry dashboard
    panel_w = min(int(w * 0.36), 440)
    panel_h = min(int(h * 0.40), 210)
    overlay = bgr.copy()
    cv2.rectangle(overlay, (10, 10), (10 + panel_w, 10 + panel_h), (14, 18, 24), -1)
    cv2.addWeighted(overlay, 0.72, bgr, 0.28, 0.0, bgr)
    cv2.rectangle(bgr, (10, 10), (10 + panel_w, 10 + panel_h), (70, 145, 220), 1)

    line_h = max(16, int(panel_h / 9.5))
    cv2.putText(
        bgr,
        f"LMGC DL + HUD Hooks ({detector_mode}) t={vt:5.1f}s ({last_ms:.1f}ms)",
        (18, 10 + line_h),
        cv2.FONT_HERSHEY_SIMPLEX,
        scale * 0.84,
        (135, 225, 255),
        thick,
        cv2.LINE_AA,
    )

    keys = ("elimination", "final_blow", "death", "ult_ready", "ultimate", "multikill", "on_fire", "low_health", "overtime")
    summary_line1 = " ".join(f"{k[:4]}:{event_counts.get(k, 0)}" for k in keys[:5])
    summary_line2 = " ".join(f"{k[:4]}:{event_counts.get(k, 0)}" for k in keys[5:])
    cv2.putText(bgr, summary_line1, (18, 10 + 2 * line_h), cv2.FONT_HERSHEY_SIMPLEX, scale * 0.78, (220, 235, 245), 1, cv2.LINE_AA)
    cv2.putText(bgr, summary_line2, (18, 10 + 3 * line_h), cv2.FONT_HERSHEY_SIMPLEX, scale * 0.78, (220, 235, 245), 1, cv2.LINE_AA)

    cv2.putText(bgr, "Recent Hook Emissions:", (18, 10 + 4 * line_h + 2), cv2.FONT_HERSHEY_SIMPLEX, scale * 0.76, (165, 195, 215), 1, cv2.LINE_AA)
    visible_recent = [ev for ev in recent_events if (vt - ev[0]) <= 3.0][-4:]
    for idx, (ets, etype, src) in enumerate(reversed(visible_recent)):
        y = 10 + (5 + idx) * line_h + 4
        if y < 10 + panel_h - 6:
            cv2.putText(
                bgr,
                f"[{ets:5.1f}s] {etype} ({src})",
                (22, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                scale * 0.74,
                (110, 255, 165),
                1,
                cv2.LINE_AA,
            )
    return bgr


def process_single_video(
    pipe: TwoStagePipeline,
    video_path: Path,
    output_dir: Path,
    *,
    sample_fps: float = 5.0,
    overwrite: bool = False,
) -> dict[str, Any]:
    import cv2

    output_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = output_dir / f"{video_path.stem}_processed.mp4"
    out_jsonl = output_dir / f"{video_path.stem}_events.jsonl"
    part_mp4 = output_dir / f"{video_path.stem}_processed.part.mp4"
    part_jsonl = output_dir / f"{video_path.stem}_events.part.jsonl"

    if out_mp4.exists() and out_jsonl.exists() and not overwrite:
        probed = probe_video(out_mp4)
        if probed.get("readable") and probed.get("frame_count", 0) > 0:
            cached_counts: Counter[str] = Counter()
            cached_total = 0
            for raw_line in out_jsonl.read_text(encoding="utf-8").splitlines():
                if not raw_line.strip():
                    continue
                rec = json.loads(raw_line)
                cached_counts[str(rec.get("event_type", ""))] += 1
                cached_total += 1
            return {
                "source_video": video_path.name,
                "processed_video": out_mp4.name,
                "processed_path": str(out_mp4),
                "events_jsonl": str(out_jsonl),
                "frames_written": probed.get("frame_count", 0),
                "event_counts": dict(cached_counts),
                "total_events": cached_total,
                "skipped_cached": True,
                "probe": probed,
            }

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise IOError(f"Cannot open video: {video_path}")

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    native_fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    if native_fps <= 1.0 or native_fps > 240.0:
        native_fps = 30.0
    step = max(1, int(round(native_fps / max(0.5, sample_fps))))

    writer = cv2.VideoWriter(
        str(part_mp4),
        cv2.VideoWriter_fourcc(*"mp4v"),
        native_fps,
        (w, h),
    )
    if not writer.isOpened():
        cap.release()
        raise IOError(f"Could not open VideoWriter for: {part_mp4}")

    roi_box = base_watcher.compute_roi_box(w, h)
    tracker = SemanticKillfeedTracker(confirm_frames=1 if sample_fps < 6 else 2, refractory_sec=1.5)
    hud_engine = HudHookEngine()

    event_counts: Counter[str] = Counter()
    recent_events: list[tuple[float, str, str]] = []
    event_records: list[dict[str, Any]] = []
    last_kf_dets: list[SemanticDetection] = []
    last_hook_dets: list[HookDetection] = []
    last_ms = 0.0
    frame_idx = 0
    sampled = 0
    t_wall0 = time.monotonic()

    try:
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            vt = frame_idx / native_fps
            if frame_idx % step == 0:
                sampled += 1
                rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                roi_img = Image.fromarray(rgb).crop(roi_box)
                last_kf_dets, last_ms = pipe.analyze(roi_img)
                kf_ems = tracker.update(last_kf_dets, vt)
                for em in kf_ems:
                    event_counts[em.event_type] += 1
                    src = f"dl-{pipe.detector_mode}"
                    recent_events.append((vt, em.event_type, src))
                    event_records.append(
                        {
                            "video_time_sec": round(vt, 3),
                            "event_type": em.event_type,
                            "source": src,
                            "semantic_class": em.class_name,
                            "confidence": em.confidence,
                            "self_highlight": em.self_highlight,
                        }
                    )

                last_hook_dets, hook_ems = hud_engine.process_frame(
                    rgb,
                    timestamp_sec=vt,
                    killfeed_emissions=kf_ems,
                    full_frame=True,
                )
                for hem in hook_ems:
                    event_counts[hem.event_type] += 1
                    recent_events.append((vt, hem.event_type, hem.source))
                    event_records.append(
                        {
                            "video_time_sec": round(vt, 3),
                            "event_type": hem.event_type,
                            "source": hem.source,
                            "confidence": hem.confidence,
                            "intensity": hem.intensity,
                            "duration_sec": hem.duration_sec,
                            "detail": hem.detail,
                        }
                    )

            annotated = _draw_overlay(
                bgr,
                roi_box=roi_box,
                kf_dets=last_kf_dets,
                hook_dets=last_hook_dets,
                event_counts=event_counts,
                recent_events=recent_events,
                vt=vt,
                detector_mode=pipe.detector_mode,
                last_ms=last_ms,
            )
            writer.write(annotated)
            frame_idx += 1
    finally:
        cap.release()
        writer.release()

    with part_jsonl.open("w", encoding="utf-8") as fh:
        for rec in event_records:
            fh.write(json.dumps(rec) + "\n")
    part_mp4.replace(out_mp4)
    part_jsonl.replace(out_jsonl)

    probed = probe_video(out_mp4)
    return {
        "source_video": video_path.name,
        "processed_video": out_mp4.name,
        "processed_path": str(out_mp4),
        "events_jsonl": str(out_jsonl),
        "frames_written": frame_idx,
        "frames_sampled": sampled,
        "elapsed_sec": round(time.monotonic() - t_wall0, 2),
        "event_counts": dict(event_counts),
        "total_events": len(event_records),
        "skipped_cached": False,
        "probe": probed,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render annotated OW2 gameplay videos with DL + HUD hooks")
    parser.add_argument("--videos-dir", type=Path, default=DEFAULT_VIDEOS_DIR)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_PROCESSED_DIR)
    parser.add_argument("--video-file", type=Path, help="Optional single video to process")
    parser.add_argument("--detector", choices=("cascade", "fast", "yolov8s"), default="cascade")
    parser.add_argument("--sample-fps", type=float, default=5.0)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)

    pipe = TwoStagePipeline(detector_mode=args.detector)
    targets = [args.video_file] if args.video_file else sorted(args.videos_dir.glob("*.mp4"))
    if not targets:
        print(f"No .mp4 videos found in {args.videos_dir}", file=sys.stderr)
        return 1

    summaries: list[dict[str, Any]] = []
    for mp4 in targets:
        print(f"Processing {mp4.name} ...", flush=True)
        res = process_single_video(
            pipe,
            mp4,
            args.output_dir,
            sample_fps=args.sample_fps,
            overwrite=args.overwrite,
        )
        summaries.append(res)
        print(
            f"  -> {res['processed_video']} readable={res.get('probe', {}).get('readable')} "
            f"events={res.get('total_events', 'cached')} counts={res.get('event_counts', {})}",
            flush=True,
        )

    summary_path = args.output_dir / "processed_summary.json"
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    print(f"Processed summary written -> {summary_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
