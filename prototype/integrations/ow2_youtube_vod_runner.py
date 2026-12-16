"""Overwatch 2 YouTube Browser & Local VOD Runner for Lovense Multi-Game Companion.

Zero Overwatch ban risk & YouTube ToS compliant:
  - Overwatch.exe / Battle.net stay completely closed.
  - Never downloads, rips, or caches YouTube video streams (no yt-dlp / stream scraping).
  - Opens or watches YouTube's official browser player in memory using pixels-only
    screen capture, forwards rising-edge detections to LMGC.exe over loopback, and
    writes only frame-free JSONL event telemetry.
  - Also supports user-owned local MP4/MKV/AVI gameplay files via OpenCV VideoCapture
    and image replay directories.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import sys
import time
import urllib.parse
import urllib.request
import webbrowser
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from PIL import Image, ImageGrab

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ow2_onnx_screen_watcher as watcher  # noqa: E402

YOUTUBE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
ALLOWED_YT_HOSTS = frozenset({"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"})

PRESETS: dict[str, dict[str, Any]] = {
    "leave-pov-owcs": {
        "video_id": "xN0W05hOtao",
        "start_sec": 60,
        "label": "Leave 1st-Person POV — OWCS Weibo vs Team Falcons (xN0W05hOtao)",
    },
    "owwc-finals": {
        "video_id": "oBcta85_RMA",
        "start_sec": 900,
        "label": "OW World Cup 2026 Finals Day 1 (oBcta85_RMA)",
    },
    "creator-match": {
        "video_id": "vwaqHBBSRsY",
        "start_sec": 1030,
        "label": "Overwatch Creator Special Match Full Video (vwaqHBBSRsY)",
    },
}


def parse_youtube_video_id(value: str) -> str:
    """Validate preset name, bare 11-char ID, or official youtube.com/youtu.be URL."""
    raw = (value or "").strip()
    if not raw:
        raise ValueError("YouTube preset, video ID, or URL is required")
    if raw in PRESETS:
        return str(PRESETS[raw]["video_id"])
    if YOUTUBE_ID_RE.match(raw):
        return raw

    parsed = urllib.parse.urlparse(raw)
    if parsed.scheme.lower() != "https" or parsed.netloc.lower() not in ALLOWED_YT_HOSTS:
        raise ValueError(f"Only official https://youtube.com or https://youtu.be URLs are allowed: {raw}")

    host = parsed.netloc.lower()
    path_parts = [p for p in parsed.path.split("/") if p]
    vid = ""
    if host == "youtu.be":
        vid = path_parts[0] if path_parts else ""
    elif path_parts and path_parts[0] in {"live", "shorts", "embed"} and len(path_parts) >= 2:
        vid = path_parts[1]
    elif parsed.path == "/watch":
        vid = urllib.parse.parse_qs(parsed.query).get("v", [""])[0]

    if not YOUTUBE_ID_RE.match(vid):
        raise ValueError(f"Could not extract a valid 11-character YouTube video ID from: {raw}")
    return vid


def build_youtube_watch_url(video_id: str, start_sec: int = 0) -> str:
    vid = parse_youtube_video_id(video_id)
    base = f"https://www.youtube.com/watch?v={vid}"
    if start_sec > 0:
        return f"{base}&t={int(start_sec)}s"
    return base


def fetch_youtube_oembed(value: str, timeout_sec: float = 5.0) -> dict[str, str]:
    """Retrieve official YouTube oEmbed metadata only (never downloads media)."""
    vid = parse_youtube_video_id(value)
    watch_url = build_youtube_watch_url(vid, 0)
    oembed_url = "https://www.youtube.com/oembed?" + urllib.parse.urlencode({"url": watch_url, "format": "json"})
    req = urllib.request.Request(oembed_url, headers={"User-Agent": "LMGC-VOD-MetadataCheck/0.1"})
    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return {
        "video_id": vid,
        "title": str(data.get("title", "")),
        "author_name": str(data.get("author_name", "")),
        "watch_url": watch_url,
    }


def parse_bbox(text: str) -> tuple[int, int, int, int]:
    parts = [int(p.strip()) for p in text.split(",")]
    if len(parts) != 4:
        raise ValueError("bbox must be x1,y1,x2,y2")
    x1, y1, x2, y2 = parts
    if x1 < 0 or y1 < 0 or x2 - x1 < 16 or y2 - y1 < 16:
        raise ValueError(f"invalid bbox dimensions: {parts}")
    return (x1, y1, x2, y2)


def default_jsonl_path(tag: str) -> Path:
    appdata = os.environ.get("APPDATA")
    base = Path(appdata, "LMGC", "vod-runs") if appdata else (Path.home() / ".lmgc" / "vod-runs")
    base.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    safe_tag = re.sub(r"[^A-Za-z0-9_-]", "_", tag)[:32] or "vod"
    return base / f"vod-{safe_tag}-{stamp}.jsonl"


def write_jsonl_event(
    path: Path,
    *,
    source_id: str,
    event_type: str,
    rows: int,
    confidence: float,
    infer_ms: float,
    decision: str,
    video_time_sec: float | None = None,
) -> dict[str, Any]:
    path.parent.mkdir(parents=True, exist_ok=True)
    rec: dict[str, Any] = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "source_id": source_id,
        "event_type": event_type,
        "rows": int(rows),
        "confidence": round(float(confidence), 4),
        "infer_ms": round(float(infer_ms), 2),
        "decision": decision,
    }
    if video_time_sec is not None:
        rec["video_time_sec"] = round(float(video_time_sec), 3)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")
    return rec


def run_youtube_browser_watch(
    detector: watcher.OnnxKillfeedDetector,
    *,
    target: str,
    start_sec: int,
    open_browser: bool,
    countdown: int,
    bbox: tuple[int, int, int, int] | None,
    fps: float,
    duration_sec: float,
    api_url: str,
    token: str,
    dry_run: bool,
    jsonl_path: Path,
) -> int:
    watcher.lower_process_priority()
    vid = parse_youtube_video_id(target)
    if start_sec == 0 and target in PRESETS:
        start_sec = int(PRESETS[target]["start_sec"])
    watch_url = build_youtube_watch_url(vid, start_sec)

    if open_browser:
        print(f"Opening official YouTube player: {watch_url}", flush=True)
        webbrowser.open(watch_url, new=2)

    for rem in range(max(0, countdown), 0, -1):
        print(f"Starting YouTube VOD watcher in {rem}s (press F in YouTube for Fullscreen if using auto-ROI)...", flush=True)
        time.sleep(1.0)

    screen = ImageGrab.grab()
    roi = bbox if bbox is not None else watcher.compute_roi_box(screen.width, screen.height)
    tracker = watcher.KillfeedRowTracker(confirm_frames=2, refractory_sec=1.5)
    print(f"Watching YouTube {vid} ROI={roi} at {fps:.1f} FPS (dry_run={dry_run}) | log={jsonl_path}", flush=True)

    period = 1.0 / max(1.0, fps)
    started = time.monotonic()
    while duration_sec <= 0 or (time.monotonic() - started) < duration_sec:
        t0 = time.monotonic()
        crop = ImageGrab.grab(bbox=roi)
        dets, ms = detector.detect(crop)
        fired = tracker.update(dets, t0)
        if fired is not None:
            decision = "DRY_RUN"
            if not dry_run:
                try:
                    decision = watcher.post_event(api_url, token, fired, source="youtube-vod")
                except Exception as exc:
                    decision = f"API_ERR:{exc}"
            write_jsonl_event(
                jsonl_path,
                source_id=vid,
                event_type="elimination",
                rows=len(dets),
                confidence=fired,
                infer_ms=ms,
                decision=decision,
                video_time_sec=t0 - started,
            )
            print(f"[VOD {vid}] elimination rows={len(dets)} conf={fired:.3f} ({ms:.1f}ms) -> {decision}", flush=True)
        time.sleep(max(0.01, period - (time.monotonic() - t0)))
    return 0


def run_local_video_file(
    detector: watcher.OnnxKillfeedDetector,
    *,
    video_path: Path,
    sample_fps: float,
    full_crop: bool,
    realtime: bool,
    api_url: str,
    token: str,
    post: bool,
    jsonl_path: Path,
) -> int:
    import cv2  # lazy import so CI without opencv-python stays clean

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise IOError(f"Could not open video file: {video_path}")
    native_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(native_fps / max(0.5, sample_fps))))
    tracker = watcher.KillfeedRowTracker(confirm_frames=2 if sample_fps >= 4 else 1, refractory_sec=1.5)
    latencies: list[float] = []
    events_emitted = 0
    frame_idx = 0
    wall_start = time.monotonic()

    try:
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            if frame_idx % step == 0:
                video_t = frame_idx / native_fps
                if realtime:
                    wait = video_t - (time.monotonic() - wall_start)
                    if wait > 0:
                        time.sleep(wait)
                h, w = bgr.shape[:2]
                rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb)
                if not full_crop:
                    img = img.crop(watcher.compute_roi_box(w, h))
                dets, ms = detector.detect(img)
                latencies.append(ms)
                fired = tracker.update(dets, video_t)
                if fired is not None:
                    events_emitted += 1
                    decision = "LOCAL_ONLY"
                    if post and token:
                        decision = watcher.post_event(api_url, token, fired, source="local-vod")
                    write_jsonl_event(
                        jsonl_path,
                        source_id=video_path.name,
                        event_type="elimination",
                        rows=len(dets),
                        confidence=fired,
                        infer_ms=ms,
                        decision=decision,
                        video_time_sec=video_t,
                    )
                    print(f"[{video_t:6.2f}s] elimination rows={len(dets)} conf={fired:.3f} ({ms:.1f}ms) -> {decision}", flush=True)
            frame_idx += 1
    finally:
        cap.release()

    p50 = statistics.median(latencies) if latencies else 0.0
    print(f"Video complete: frames_sampled={len(latencies)} events={events_emitted} p50_ms={p50:.2f} log={jsonl_path}", flush=True)
    return 0


def run_replay_dir(
    detector: watcher.OnnxKillfeedDetector,
    *,
    replay_dir: Path,
    sim_step_sec: float,
    sleep_sec: float,
    api_url: str,
    token: str,
    post: bool,
    jsonl_path: Path,
) -> dict[str, Any]:
    imgs = sorted(f for f in replay_dir.iterdir() if f.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp"})
    tracker = watcher.KillfeedRowTracker(confirm_frames=1, refractory_sec=1.5)
    latencies: list[float] = []
    decisions: dict[str, int] = {}
    detected_frames = 0
    total_boxes = 0
    events_emitted = 0

    for idx, img_path in enumerate(imgs):
        sim_t = idx * sim_step_sec
        with Image.open(img_path) as img:
            dets, ms = detector.detect(img)
        latencies.append(ms)
        if dets:
            detected_frames += 1
            total_boxes += len(dets)
        fired = tracker.update(dets, sim_t)
        if fired is not None:
            events_emitted += 1
            decision = "REPLAY_ONLY"
            if post and token:
                decision = watcher.post_event(api_url, token, fired, source="vod-replay")
                if sleep_sec > 0:
                    time.sleep(sleep_sec)
            decisions[decision] = decisions.get(decision, 0) + 1
            write_jsonl_event(
                jsonl_path,
                source_id=replay_dir.name,
                event_type="elimination",
                rows=len(dets),
                confidence=fired,
                infer_ms=ms,
                decision=decision,
                video_time_sec=sim_t,
            )

    summary = {
        "images": len(imgs),
        "frames_with_rows": detected_frames,
        "total_boxes": total_boxes,
        "events_emitted": events_emitted,
        "decisions": decisions,
        "p50_ms": round(statistics.median(latencies), 2) if latencies else 0.0,
        "p95_ms": round(sorted(latencies)[int(0.95 * (len(latencies) - 1))], 2) if latencies else 0.0,
        "jsonl_path": str(jsonl_path),
    }
    print(json.dumps(summary, indent=2), flush=True)
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="OW2 YouTube browser & local VOD runner for Lovense Multi-Game Companion")
    p.add_argument("--model", help="Path to killfeed.onnx")
    p.add_argument("--verify-youtube", help="Verify preset/ID/URL via official YouTube oEmbed API and exit")
    p.add_argument("--youtube", help="Preset name, 11-char video ID, or YouTube URL to watch in browser")
    p.add_argument("--start-sec", type=int, default=0, help="Start timestamp in seconds")
    p.add_argument("--open-browser", action="store_true", help="Open official YouTube URL in default browser")
    p.add_argument("--countdown", type=int, default=3, help="Seconds before screen capture begins")
    p.add_argument("--bbox", help="Explicit capture box x1,y1,x2,y2 (default: fullscreen 16:9 top-right killfeed)")
    p.add_argument("--fps", type=float, default=10.0, help="Screen capture FPS (default 10)")
    p.add_argument("--conf", type=float, default=0.45, help="Detection confidence threshold")
    p.add_argument("--duration-sec", type=float, default=0.0, help="Stop after N seconds (0 = run until stopped)")
    p.add_argument("--video-file", help="Analyze a local user-owned MP4/MKV gameplay recording")
    p.add_argument("--sample-fps", type=float, default=4.0, help="Sampling rate for --video-file")
    p.add_argument("--full-crop", action="store_true", help="Use entire image as killfeed band for --video-file")
    p.add_argument("--realtime", action="store_true", help="Pace --video-file at playback speed")
    p.add_argument("--replay-dir", help="Run offline on a directory of gameplay frames")
    p.add_argument("--sim-step-sec", type=float, default=2.2, help="Simulated seconds per frame in --replay-dir")
    p.add_argument("--sleep-sec", type=float, default=0.0, help="Optional delay between POSTs in --replay-dir")
    p.add_argument("--post", action="store_true", help="POST offline/video detections to Companion API")
    p.add_argument("--dry-run", action="store_true", help="Watch without POSTing to Companion API")
    p.add_argument("--api", default=os.environ.get("LMGC_API", watcher.DEFAULT_API))
    p.add_argument("--token", default=os.environ.get("LMGC_TOKEN", ""))
    p.add_argument("--jsonl-out", help="Override output JSONL telemetry path")
    args = p.parse_args(argv)

    if args.verify_youtube:
        print(json.dumps(fetch_youtube_oembed(args.verify_youtube), indent=2))
        return 0

    model_path = watcher.resolve_model_path(args.model)
    detector = watcher.OnnxKillfeedDetector(model_path, conf_threshold=args.conf)

    if args.youtube:
        if not args.dry_run and not args.token:
            print("Error: set LMGC_TOKEN or pass --token (or use --dry-run)", file=sys.stderr)
            return 2
        bbox = parse_bbox(args.bbox) if args.bbox else None
        out = Path(args.jsonl_out) if args.jsonl_out else default_jsonl_path(parse_youtube_video_id(args.youtube))
        return run_youtube_browser_watch(
            detector,
            target=args.youtube,
            start_sec=args.start_sec,
            open_browser=args.open_browser,
            countdown=args.countdown,
            bbox=bbox,
            fps=args.fps,
            duration_sec=args.duration_sec,
            api_url=args.api,
            token=args.token,
            dry_run=args.dry_run,
            jsonl_path=out,
        )

    if args.video_file:
        vp = Path(args.video_file)
        out = Path(args.jsonl_out) if args.jsonl_out else default_jsonl_path(vp.stem)
        return run_local_video_file(
            detector,
            video_path=vp,
            sample_fps=args.sample_fps,
            full_crop=args.full_crop,
            realtime=args.realtime,
            api_url=args.api,
            token=args.token,
            post=args.post,
            jsonl_path=out,
        )

    if args.replay_dir:
        rd = Path(args.replay_dir)
        out = Path(args.jsonl_out) if args.jsonl_out else default_jsonl_path(rd.name)
        run_replay_dir(
            detector,
            replay_dir=rd,
            sim_step_sec=args.sim_step_sec,
            sleep_sec=args.sleep_sec,
            api_url=args.api,
            token=args.token,
            post=args.post,
            jsonl_path=out,
        )
        return 0

    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
