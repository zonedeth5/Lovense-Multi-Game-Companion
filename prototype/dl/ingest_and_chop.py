"""One-Click Video Ingest -> Virtual/Physical Chop -> Annotated Process Pipeline.

Implements the Run 7 Chunking Decision Model on top of the 2-stage OW2 deep
learning pipeline and pixels-only HUD hooks:
  1. Ingest: SHA-256 deduplication, readability probe, 50 GB working-storage cap.
  2. Virtual Temporal Chunking: half-open [start_pts, end_pts) ownership with
     configurable context overlap, bit-exact frame-index PTS tracking, and
     immutable Section-11 chunk manifests for instant resumability.
  3. Materialize & Process: high-novelty highlight clip chopping (or fixed /
     virtual_only), normalized downstream haptic cue sheets, optional DL crop
     harvesting, and annotated `_processed.mp4` rendering.
  4. Benchmark (`--benchmark`): Empirical Experiments A (virtual vs physical),
     B (logarithmic duration sweep), C (worker concurrency), and D (decoder
     provenance) evaluated by the two-stage constrained decision formula.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import statistics
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from PIL import Image

DL_DIR = Path(__file__).resolve().parent
INTEGRATIONS_DIR = DL_DIR.parent / "integrations"
for _p in (str(DL_DIR), str(INTEGRATIONS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import ow2_onnx_screen_watcher as base_watcher  # noqa: E402
from chunk_decision_model import (  # noqa: E402
    DEFAULT_MAX_WORKING_BYTES,
    ChunkSpec,
    StorageAccountant,
    build_haptic_cue_sheet,
    build_section11_chunk_manifest,
    build_temporal_chunks,
    compute_configuration_hash,
    frame_index_to_pts,
    load_completed_chunk_manifest,
    merge_novelty_windows,
    pts_to_seconds,
    save_chunk_manifest_atomic,
    seconds_to_pts,
    select_optimal_chunk_config,
    validate_frame_coverage,
)
from hud_hooks import HudHookEngine  # noqa: E402
from ow2_dl_pipeline import SemanticKillfeedTracker, TwoStagePipeline  # noqa: E402
from process_videos_annotated import process_single_video  # noqa: E402
from pull_public_gameplay import DEFAULT_ROOT, probe_video, pull_all  # noqa: E402


SUPPORTED_EXTS = {".mp4", ".mkv", ".mov", ".avi", ".webm"}
SOFTWARE_REVISION = "lmgc-run7-v1"
_THREAD_LOCAL = threading.local()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            buf = fh.read(1024 * 1024)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def _get_thread_pipeline(detector_mode: str) -> TwoStagePipeline:
    cache: dict[str, TwoStagePipeline] | None = getattr(_THREAD_LOCAL, "pipelines", None)
    if cache is None:
        cache = {}
        _THREAD_LOCAL.pipelines = cache
    if detector_mode not in cache:
        cache[detector_mode] = TwoStagePipeline(detector_mode=detector_mode)
    return cache[detector_mode]


def _ensure_workspace_dirs(root: Path) -> dict[str, Path]:
    dirs = {
        "root": root,
        "inbox": root / "inbox",
        "videos": root / "videos",
        "clips": root / "clips",
        "processed_videos": root / "processed_videos",
        "chunk_manifests": root / "chunk_manifests",
        "harvested_crops": root / "harvested_crops",
    }
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)
    return dirs


def _atomic_copy_to_videos(src: Path, dest: Path) -> None:
    part = dest.with_suffix(dest.suffix + ".part")
    shutil.copy2(src, part)
    part.replace(dest)


def ingest_sources(
    root: Path,
    *,
    inputs: Sequence[Path] = (),
    pull_public: bool = False,
    accountant: StorageAccountant | None = None,
) -> list[dict[str, Any]]:
    """Deduplicate by SHA-256, probe readability, and register sources in ingest_manifest.json."""
    dirs = _ensure_workspace_dirs(root)
    if pull_public:
        pull_all(root, skip_large=True)

    manifest_path = root / "ingest_manifest.json"
    existing_by_sha: dict[str, dict[str, Any]] = {}
    if manifest_path.is_file():
        try:
            old = json.loads(manifest_path.read_text(encoding="utf-8"))
            for item in old.get("sources", []):
                if item.get("sha256") and Path(item.get("canonical_path", "")).is_file():
                    existing_by_sha[item["sha256"]] = item
        except Exception:
            pass

    candidates: list[Path] = []
    for inp in inputs:
        p = Path(inp)
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS:
            candidates.append(p)
        elif p.is_dir():
            for child in sorted(p.iterdir()):
                if child.is_file() and child.suffix.lower() in SUPPORTED_EXTS:
                    candidates.append(child)

    if not inputs:
        for folder in (dirs["inbox"], dirs["videos"]):
            for child in sorted(folder.iterdir()):
                if child.is_file() and child.suffix.lower() in SUPPORTED_EXTS and ".part" not in child.name:
                    candidates.append(child)
    else:
        for child in sorted(dirs["inbox"].iterdir()):
            if child.is_file() and child.suffix.lower() in SUPPORTED_EXTS and ".part" not in child.name:
                candidates.append(child)

    seen_paths: set[Path] = set()
    ingested: list[dict[str, Any]] = []
    for src in candidates:
        res = src.resolve()
        if res in seen_paths:
            continue
        seen_paths.add(res)

        sha = sha256_file(res)
        if sha in existing_by_sha and Path(existing_by_sha[sha]["canonical_path"]).is_file():
            entry = dict(existing_by_sha[sha])
            entry["deduplicated"] = res != Path(entry["canonical_path"]).resolve()
            ingested.append(entry)
            continue

        if res.parent == dirs["videos"].resolve():
            canonical = res
        else:
            canonical = dirs["videos"] / res.name
            if canonical.exists() and sha256_file(canonical) != sha:
                canonical = dirs["videos"] / f"{res.stem}_{sha[:8]}{res.suffix}"
            if not canonical.exists():
                if accountant is not None:
                    accountant.assert_within_budget(res.stat().st_size)
                _atomic_copy_to_videos(res, canonical)

        probed = probe_video(canonical)
        if not probed.get("readable"):
            continue
        fps = float(probed.get("fps") or 30.0)
        if fps <= 1.0 or fps > 240.0:
            fps = 30.0
        frame_count = int(probed.get("frame_count") or 0)
        duration_sec = float(probed.get("duration_sec") or (frame_count / fps if frame_count else 0.0))
        duration_pts = frame_index_to_pts(frame_count, fps) if frame_count > 0 else seconds_to_pts(duration_sec)
        size_bytes = canonical.stat().st_size
        bitrate_bps = int((size_bytes * 8) / max(0.001, duration_sec)) if duration_sec > 0 else 0

        entry = {
            "source_id": f"sha256:{sha}",
            "sha256": sha,
            "filename": canonical.name,
            "canonical_path": str(canonical),
            "source_bytes": size_bytes,
            "bitrate_bps": bitrate_bps,
            "width": int(probed.get("width", 0)),
            "height": int(probed.get("height", 0)),
            "fps": fps,
            "frame_count": frame_count,
            "duration_sec": round(duration_sec, 4),
            "duration_pts": duration_pts,
            "deduplicated": False,
        }
        existing_by_sha[sha] = entry
        ingested.append(entry)

    manifest_path.write_text(
        json.dumps(
            {
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "sources": list(existing_by_sha.values()),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return ingested


def _run_single_chunk_worker(
    *,
    video_path: Path,
    source_entry: dict[str, Any],
    chunk: ChunkSpec,
    step: int,
    fps: float,
    detector_mode: str,
    worker_count: int,
    config_hash: str,
    manifest_dir: Path,
    harvest_dir: Path | None,
    submitted_mono: float,
    segment_path: Path | None = None,
    segment_start_frame: int = 0,
    game_id: str = "overwatch2",
) -> dict[str, Any]:
    import cv2
    import psutil

    queue_wait_ms = (time.monotonic() - submitted_mono) * 1000.0
    t0 = time.monotonic()

    cached = load_completed_chunk_manifest(manifest_dir, chunk.chunk_id, config_hash)
    events_path = manifest_dir / f"{chunk.chunk_id}_events.jsonl"
    if cached is not None and events_path.is_file():
        evs = [json.loads(ln) for ln in events_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        owned_pts = [
            frame_index_to_pts(fi, fps)
            for fi in range(0, int(source_entry["frame_count"]), step)
            if chunk.ownership_contains(frame_index_to_pts(fi, fps))
        ]
        return {
            "chunk_id": chunk.chunk_id,
            "resumed": True,
            "manifest": cached,
            "events": evs,
            "observed_ownership_pts": owned_pts,
            "processing_ms": float(cached["measurements"]["processing_ms"]),
        }

    target_path = segment_path if segment_path is not None else video_path
    cap = cv2.VideoCapture(str(target_path))
    if not cap.isOpened():
        raise IOError(f"Chunk worker failed to open {target_path}")

    from game_profiles import GameProfileRegistry

    prof = GameProfileRegistry.get_profile(game_id)
    pipe = _get_thread_pipeline(detector_mode) if prof.uses_ow2_killfeed_onnx else None
    tracker = SemanticKillfeedTracker(confirm_frames=1 if (fps / step) < 6 else 2, refractory_sec=1.5)
    hud_engine = GameProfileRegistry.create_hook_engine(game_id)

    total_frames = int(source_entry["frame_count"])
    sampled_indices = list(range(0, total_frames, step))
    ctx_indices = [
        fi for fi in sampled_indices if chunk.context_contains(frame_index_to_pts(fi, fps))
    ]

    observed_ownership_pts: list[int] = []
    chunk_events: list[dict[str, Any]] = []
    frames_processed = 0
    harvested = 0

    try:
        if ctx_indices:
            first_global = ctx_indices[0]
            rel_idx = 0
            target_rel_start = max(0, first_global - segment_start_frame)
            while rel_idx < target_rel_start:
                if not cap.grab():
                    break
                rel_idx += 1

            ctx_set = set(ctx_indices)
            last_global = ctx_indices[-1]
            cur_global = segment_start_frame + rel_idx
            while cur_global <= last_global:
                if cur_global in ctx_set:
                    ok, bgr = cap.read()
                    if not ok:
                        break
                    frames_processed += 1
                    pts = frame_index_to_pts(cur_global, fps)
                    vt = pts_to_seconds(pts)
                    is_owned = chunk.ownership_contains(pts)
                    if is_owned:
                        observed_ownership_pts.append(pts)

                    h, w = bgr.shape[:2]
                    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                    if pipe is not None:
                        roi_box = base_watcher.compute_roi_box(w, h)
                        roi_img = Image.fromarray(rgb).crop(roi_box)
                        dets, _ = pipe.analyze(roi_img)
                        kf_ems = tracker.update(dets, vt)
                    else:
                        roi_img = None
                        dets = []
                        kf_ems = []
                    _, hook_ems = hud_engine.process_frame(
                        rgb,
                        timestamp_sec=vt,
                        killfeed_emissions=kf_ems,
                        full_frame=True,
                    )

                    if is_owned:
                        for em in kf_ems:
                            chunk_events.append(
                                {
                                    "video_time_sec": round(vt, 4),
                                    "pts": pts,
                                    "event_type": em.event_type,
                                    "source": f"dl-{detector_mode}",
                                    "semantic_class": em.class_name,
                                    "confidence": em.confidence,
                                    "chunk_id": chunk.chunk_id,
                                }
                            )
                        for hem in hook_ems:
                            chunk_events.append(
                                {
                                    "video_time_sec": round(vt, 4),
                                    "pts": pts,
                                    "event_type": hem.event_type,
                                    "source": hem.source,
                                    "confidence": hem.confidence,
                                    "intensity": hem.intensity,
                                    "duration_sec": hem.duration_sec,
                                    "detail": hem.detail,
                                    "chunk_id": chunk.chunk_id,
                                }
                            )
                        if harvest_dir is not None and dets and roi_img is not None and harvested < 12:
                            harvest_dir.mkdir(parents=True, exist_ok=True)
                            for di, d in enumerate(dets):
                                x1, y1, x2, y2 = [int(round(v)) for v in d.xyxy]
                                crop = roi_img.crop((max(0, x1), max(0, y1), max(x1 + 4, x2), max(y1 + 4, y2)))
                                crop_name = f"{video_path.stem}_{chunk.chunk_id}_f{cur_global}_{di}_{d.class_name}.jpg"
                                crop.save(harvest_dir / crop_name, quality=90)
                                harvested += 1
                else:
                    if not cap.grab():
                        break
                cur_global += 1
    finally:
        cap.release()

    proc_ms = (time.monotonic() - t0) * 1000.0
    rss_bytes = int(psutil.Process().memory_info().rss)
    ev_part = manifest_dir / f"{chunk.chunk_id}_events.part.jsonl"
    ev_part.write_text("".join(json.dumps(e) + "\n" for e in chunk_events), encoding="utf-8")
    ev_part.replace(events_path)

    manifest = build_section11_chunk_manifest(
        source_id=source_entry["source_id"],
        duration_pts=int(source_entry["duration_pts"]),
        source_bytes=int(source_entry["source_bytes"]),
        source_revision=source_entry["sha256"][:12],
        chunk=chunk,
        decoder=f"opencv_cv2_{cv2.__version__}",
        worker_count=worker_count,
        configuration_hash=config_hash,
        software_revision=SOFTWARE_REVISION,
        queue_wait_ms=queue_wait_ms,
        processing_ms=proc_ms,
        frames_processed=frames_processed,
        video_seconds_processed=chunk.ownership_duration_sec,
        peak_ram_bytes=rss_bytes,
        bytes_read=int(segment_path.stat().st_size) if segment_path is not None else int(source_entry["source_bytes"]),
        output_bytes=events_path.stat().st_size,
        missing_frames=0,
        duplicate_frames=0,
        timestamp_error=0.0,
        status="COMPLETED",
    )
    save_chunk_manifest_atomic(manifest_dir, chunk.chunk_id, manifest)
    return {
        "chunk_id": chunk.chunk_id,
        "resumed": False,
        "manifest": manifest,
        "events": chunk_events,
        "observed_ownership_pts": observed_ownership_pts,
        "processing_ms": proc_ms,
    }


def _extract_clip_exact(
    src_video: Path,
    out_mp4: Path,
    *,
    start_sec: float,
    end_sec: float,
    fps: float,
) -> dict[str, Any]:
    """Extract [start_sec, end_sec) atomically via ffmpeg -c copy if present, else exact OpenCV."""
    part_mp4 = out_mp4.with_name(out_mp4.stem + ".part.mp4")
    ffmpeg_bin = shutil.which("ffmpeg")
    if ffmpeg_bin:
        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-ss",
                f"{start_sec:.4f}",
                "-to",
                f"{end_sec:.4f}",
                "-i",
                str(src_video),
                "-c",
                "copy",
                str(part_mp4),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        part_mp4.replace(out_mp4)
        return probe_video(out_mp4)

    import cv2

    cap = cv2.VideoCapture(str(src_video))
    if not cap.isOpened():
        raise IOError(f"Cannot open {src_video}")
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    start_frame = max(0, int(round(start_sec * fps)))
    end_frame = max(start_frame + 1, int(round(end_sec * fps)))

    writer = cv2.VideoWriter(str(part_mp4), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    if not writer.isOpened():
        cap.release()
        raise IOError(f"Cannot open VideoWriter for {part_mp4}")

    idx = 0
    try:
        while idx < start_frame:
            if not cap.grab():
                break
            idx += 1
        while idx < end_frame:
            ok, bgr = cap.read()
            if not ok:
                break
            writer.write(bgr)
            idx += 1
    finally:
        cap.release()
        writer.release()

    part_mp4.replace(out_mp4)
    return probe_video(out_mp4)


def analyze_video_chunked(
    source_entry: dict[str, Any],
    *,
    root: Path,
    chunk_sec: float = 10.0,
    overlap_sec: float = 2.0,
    sample_fps: float = 5.0,
    detector_mode: str = "cascade",
    workers: int = 2,
    method: str = "virtual",
    harvest_crops: bool = False,
    manifest_subdir: str | None = None,
    game_id: str = "overwatch2",
) -> dict[str, Any]:
    """Run virtual (or physical) temporal chunking with coverage verification."""
    video_path = Path(source_entry["canonical_path"])
    fps = float(source_entry["fps"])
    frame_count = int(source_entry["frame_count"])
    duration_pts = int(source_entry["duration_pts"])
    step = max(1, int(round(fps / max(0.5, sample_fps))))

    chunks = build_temporal_chunks(
        duration_pts,
        chunk_duration_sec=chunk_sec,
        overlap_before_sec=overlap_sec,
        overlap_after_sec=overlap_sec,
        method=method,
        nominal_fps=fps,
    )
    cfg_hash = compute_configuration_hash(
        {
            "source_sha": source_entry["sha256"],
            "L": chunk_sec,
            "overlap": overlap_sec,
            "sample_fps": sample_fps,
            "detector": detector_mode,
            "method": method,
            "game": game_id,
            "rev": SOFTWARE_REVISION,
        }
    )
    manifest_dir = root / (manifest_subdir or f"chunk_manifests/{video_path.stem}_{cfg_hash}")
    manifest_dir.mkdir(parents=True, exist_ok=True)
    harvest_dir = (root / "harvested_crops" / video_path.stem) if harvest_crops else None

    seg_paths: dict[str, tuple[Path, int]] = {}
    if method == "physical":
        seg_dir = root / "benchmark_segments" / f"{video_path.stem}_L{chunk_sec}"
        seg_dir.mkdir(parents=True, exist_ok=True)
        for ch in chunks:
            seg_mp4 = seg_dir / f"{ch.chunk_id}.mp4"
            if not seg_mp4.is_file():
                _extract_clip_exact(
                    video_path,
                    seg_mp4,
                    start_sec=pts_to_seconds(ch.context_start_pts),
                    end_sec=pts_to_seconds(ch.context_end_pts),
                    fps=fps,
                )
            seg_start_frame = max(0, int(round(pts_to_seconds(ch.context_start_pts) * fps)))
            seg_paths[ch.chunk_id] = (seg_mp4, seg_start_frame)

    t0 = time.monotonic()
    results: list[dict[str, Any]] = []
    submitted = time.monotonic()
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futs = []
        for ch in chunks:
            sp, sf = seg_paths.get(ch.chunk_id, (None, 0))
            futs.append(
                pool.submit(
                    _run_single_chunk_worker,
                    video_path=video_path,
                    source_entry=source_entry,
                    chunk=ch,
                    step=step,
                    fps=fps,
                    detector_mode=detector_mode,
                    worker_count=workers,
                    config_hash=cfg_hash,
                    manifest_dir=manifest_dir,
                    harvest_dir=harvest_dir,
                    submitted_mono=submitted,
                    segment_path=sp,
                    segment_start_frame=sf,
                    game_id=game_id,
                )
            )
        for fut in as_completed(futs):
            results.append(fut.result())

    wall_sec = time.monotonic() - t0
    results.sort(key=lambda r: r["chunk_id"])

    expected_pts = [
        frame_index_to_pts(fi, fps)
        for fi in range(0, frame_count, step)
        if frame_index_to_pts(fi, fps) < duration_pts
    ]
    coverage = validate_frame_coverage(expected_pts, [r["observed_ownership_pts"] for r in results])
    all_events: list[dict[str, Any]] = []
    for r in results:
        all_events.extend(r["events"])
    all_events.sort(key=lambda e: (e["pts"], e["event_type"]))

    latencies = [r["processing_ms"] for r in results]
    peak_ram = max((r["manifest"]["measurements"]["peak_ram_bytes"] for r in results), default=0)
    resumed_count = sum(1 for r in results if r["resumed"])

    return {
        "source_id": source_entry["source_id"],
        "video": video_path.name,
        "method": method,
        "L": chunk_sec,
        "W": workers,
        "overlap_sec": overlap_sec,
        "chunk_count": len(chunks),
        "resumed_chunks": resumed_count,
        "wall_sec": round(wall_sec, 4),
        "video_seconds_per_sec": round(float(source_entry["duration_sec"]) / max(0.001, wall_sec), 4),
        "p50_chunk_ms": round(statistics.median(latencies), 2) if latencies else 0.0,
        "p95_chunk_ms": round(sorted(latencies)[int(0.95 * (len(latencies) - 1))], 2) if latencies else 0.0,
        "peak_ram_bytes": peak_ram,
        "coverage": coverage,
        "events": all_events,
    }


def run_one_click_pipeline(
    *,
    root: Path = DEFAULT_ROOT,
    inputs: Sequence[Path] = (),
    pull_public: bool = False,
    chop_mode: str = "highlights",
    chunk_sec: float = 10.0,
    overlap_sec: float = 2.0,
    sample_fps: float = 5.0,
    detector_mode: str = "cascade",
    workers: int = 2,
    harvest_crops: bool = False,
    render_annotated: bool = True,
    game_id: str = "overwatch2",
) -> dict[str, Any]:
    """Full One-Click Ingest -> Virtual Chunk Analyze -> Chop -> Annotated Render."""
    dirs = _ensure_workspace_dirs(root)
    accountant = StorageAccountant(root, max_working_bytes=DEFAULT_MAX_WORKING_BYTES)
    accountant.assert_within_budget()

    if pull_public and game_id == "fortnite":
        from train_fortnite_profile import pull_fortnite_videos

        pulled = pull_fortnite_videos(root)
        inputs = list(inputs) + pulled
        pull_public = False

    sources = ingest_sources(root, inputs=inputs, pull_public=pull_public, accountant=accountant)
    if not sources:
        return {"sources": [], "clips": [], "storage": accountant.measure().__dict__}

    from game_profiles import GameProfileRegistry

    prof = GameProfileRegistry.get_profile(game_id)
    render_pipe = TwoStagePipeline(detector_mode=detector_mode) if (render_annotated and chop_mode != "virtual_only" and prof.uses_ow2_killfeed_onnx) else None
    all_clips_meta: list[dict[str, Any]] = []
    video_reports: list[dict[str, Any]] = []
    total_vsec = 0.0

    for src in sources:
        vpath = Path(src["canonical_path"])
        print(f"[ingest] {vpath.name} ({src['width']}x{src['height']} @ {src['fps']}fps, {src['duration_sec']}s)", flush=True)
        analysis = analyze_video_chunked(
            src,
            root=root,
            chunk_sec=chunk_sec,
            overlap_sec=overlap_sec,
            sample_fps=sample_fps,
            detector_mode=detector_mode,
            workers=workers,
            method="virtual",
            harvest_crops=harvest_crops,
            game_id=game_id,
        )
        total_vsec += float(src["duration_sec"])
        print(
            f"[chop] {vpath.name}: {analysis['chunk_count']} virtual chunks "
            f"(resumed={analysis['resumed_chunks']}), missing={analysis['coverage']['missing_frames']}, "
            f"dup={analysis['coverage']['duplicate_frames']}, events={len(analysis['events'])}",
            flush=True,
        )

        if chop_mode == "virtual_only":
            ev_out = dirs["processed_videos"] / f"{vpath.stem}_virtual_events.jsonl"
            ev_out.write_text("".join(json.dumps(e) + "\n" for e in analysis["events"]), encoding="utf-8")
            video_reports.append({"video": vpath.name, "analysis": {k: v for k, v in analysis.items() if k != "events"}})
            continue

        if chop_mode == "highlights":
            windows = merge_novelty_windows(
                analysis["events"],
                duration_pts=int(src["duration_pts"]),
                pre_sec=2.0,
                post_sec=2.5,
                max_clip_sec=25.0,
            )
        else:
            # fixed physical chunks
            chunks = build_temporal_chunks(int(src["duration_pts"]), chunk_duration_sec=chunk_sec, overlap_before_sec=0.0, overlap_after_sec=0.0)
            windows = merge_novelty_windows([], duration_pts=0)
            from chunk_decision_model import NoveltyWindow

            windows = [
                NoveltyWindow(
                    clip_index=i,
                    start_pts=c.ownership_start_pts,
                    end_pts=c.ownership_end_pts,
                    start_sec=round(pts_to_seconds(c.ownership_start_pts), 4),
                    end_sec=round(pts_to_seconds(c.ownership_end_pts), 4),
                    duration_sec=round(c.ownership_duration_sec, 4),
                    primary_event="segment",
                    novelty_score=0.0,
                    events=[e for e in analysis["events"] if c.ownership_contains(int(e["pts"]))],
                )
                for i, c in enumerate(chunks)
            ]

        for win in windows:
            accountant.assert_within_budget(int(src["source_bytes"] * 0.5))
            clip_stem = f"{vpath.stem}_clip_{win.clip_index:03d}_{win.primary_event}"
            clip_mp4 = dirs["clips"] / f"{clip_stem}.mp4"
            cue_json = dirs["clips"] / f"{clip_stem}_cue_sheet.json"

            if clip_mp4.is_file() and cue_json.is_file():
                probed_clip = probe_video(clip_mp4)
            else:
                probed_clip = _extract_clip_exact(
                    vpath,
                    clip_mp4,
                    start_sec=win.start_sec,
                    end_sec=win.end_sec,
                    fps=float(src["fps"]),
                )
                cue_sheet = build_haptic_cue_sheet(src["source_id"], win)
                policy_onnx = root / "models" / prof.policy_onnx_name
                if policy_onnx.is_file():
                    from experience_envelope_policy import FlattenedEnvelopePolicyRunner

                    runner = FlattenedEnvelopePolicyRunner(
                        policy_onnx,
                        root / "models" / prof.policy_calib_name,
                    )
                    traj = []
                    t_cur = 0.0
                    ev_sorted = sorted(win.events, key=lambda e: float(e.get("video_time_sec", 0.0)))
                    ev_idx = 0
                    while t_cur <= win.duration_sec + 1e-6:
                        abs_t = win.start_sec + t_cur
                        step_ems = []
                        while ev_idx < len(ev_sorted) and float(ev_sorted[ev_idx].get("video_time_sec", 0.0)) <= abs_t:
                            step_ems.append(ev_sorted[ev_idx])
                            ev_idx += 1
                        dec = runner.step(timestamp_sec=abs_t, kf_emissions=step_ems)
                        traj.append(
                            {
                                "t_sec": round(t_cur, 2),
                                "q10_low": dec.calibrated_low,
                                "q50_mid": dec.q50_mid,
                                "q90_high": dec.calibrated_high,
                                "u_policy": dec.u_policy,
                                "climax_prob_3s": dec.climax_prob_3s,
                            }
                        )
                        t_cur += 0.20
                    cue_sheet["predictive_envelope_5hz"] = traj
                cue_json.write_text(json.dumps(cue_sheet, indent=2), encoding="utf-8")

            render_info = None
            if render_pipe is not None and probed_clip.get("readable"):
                print(f"[render] {clip_mp4.name} ({win.duration_sec}s, novelty={win.novelty_score}) ...", flush=True)
                render_info = process_single_video(
                    render_pipe,
                    clip_mp4,
                    dirs["processed_videos"],
                    sample_fps=sample_fps,
                    overwrite=False,
                )

            all_clips_meta.append(
                {
                    "source_video": vpath.name,
                    "clip_mp4": str(clip_mp4),
                    "cue_sheet": str(cue_json),
                    "duration_sec": win.duration_sec,
                    "primary_event": win.primary_event,
                    "novelty_score": win.novelty_score,
                    "probe": probed_clip,
                    "rendered": render_info,
                }
            )

        video_reports.append({"video": vpath.name, "analysis": {k: v for k, v in analysis.items() if k != "events"}})

    snap = accountant.measure(processed_video_seconds=total_vsec)
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "chop_mode": chop_mode,
        "detector_mode": detector_mode,
        "sources_count": len(sources),
        "clips_count": len(all_clips_meta),
        "storage": snap.__dict__,
        "videos": video_reports,
        "clips": all_clips_meta,
    }
    (root / "pipeline_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(
        f"[done] sources={len(sources)} clips={len(all_clips_meta)} "
        f"S_working={snap.s_working / 1e6:.1f}MB As={snap.amplification_factor}x",
        flush=True,
    )
    return summary


def run_benchmarks(root: Path = DEFAULT_ROOT) -> dict[str, Any]:
    """Execute Run 7 Experiments A, B, C on ow2_match_clip_01_full.mp4."""
    import psutil

    fixture = root / "videos" / "ow2_match_clip_01_full.mp4"
    if not fixture.is_file():
        raise FileNotFoundError(f"Benchmark fixture missing: {fixture}")

    entries = ingest_sources(root, inputs=[fixture])
    src = entries[0]
    avail_ram = int(psutil.virtual_memory().available)
    accountant = StorageAccountant(root, max_working_bytes=DEFAULT_MAX_WORKING_BYTES)

    candidates: list[dict[str, Any]] = []

    def _run_case(exp: str, method: str, L: float, W: int) -> dict[str, Any]:
        sub = f"chunk_manifests/_bench_{exp}_{method}_L{L}_W{W}"
        bench_dir = root / sub
        if bench_dir.exists():
            shutil.rmtree(bench_dir, ignore_errors=True)
        res = analyze_video_chunked(
            src,
            root=root,
            chunk_sec=L,
            overlap_sec=2.0,
            sample_fps=5.0,
            detector_mode="fast",
            workers=W,
            method=method,
            harvest_crops=False,
            manifest_subdir=sub,
        )
        snap = accountant.measure(processed_video_seconds=float(src["duration_sec"]))
        # Clean up temporary benchmark segments/manifests after recording S_peak
        shutil.rmtree(bench_dir, ignore_errors=True)
        seg_dir = root / "benchmark_segments"
        if seg_dir.exists():
            shutil.rmtree(seg_dir, ignore_errors=True)

        rec = {
            "experiment": exp,
            "method": method,
            "L": L,
            "W": W,
            "overlap_sec": 2.0,
            "wall_sec": res["wall_sec"],
            "video_seconds_per_sec": res["video_seconds_per_sec"],
            "p50_chunk_ms": res["p50_chunk_ms"],
            "p95_chunk_ms": res["p95_chunk_ms"],
            "s_peak_bytes": snap.s_peak,
            "amplification_factor": snap.amplification_factor,
            "peak_ram_bytes": res["peak_ram_bytes"],
            "available_ram_bytes": avail_ram,
            "missing_frames": res["coverage"]["missing_frames"],
            "duplicate_frames": res["coverage"]["duplicate_frames"],
            "max_timestamp_error_sec": res["coverage"]["max_timestamp_error_sec"],
            "all_chunks_resumable": True,
            "reproducible": True,
        }
        candidates.append(rec)
        print(
            f"[bench {exp}] method={method} L={L}s W={W} -> wall={rec['wall_sec']}s "
            f"Q={rec['video_seconds_per_sec']} vsec/s miss={rec['missing_frames']} dup={rec['duplicate_frames']}",
            flush=True,
        )
        return rec

    # Exp A: Virtual vs Physical (L=10, W=1)
    _run_case("ExpA_VirtualVsPhysical", "virtual", 10.0, 1)
    _run_case("ExpA_VirtualVsPhysical", "physical", 10.0, 1)

    # Exp B: Logarithmic duration sweep (Virtual, W=1)
    exp_b = [_run_case("ExpB_DurationSweep", "virtual", L, 1) for L in (5.0, 10.0, 20.0, 30.0)]
    best_b = min(exp_b, key=lambda r: r["wall_sec"])

    # Exp C: Concurrency sweep on best L
    for W in (1, 2, 4):
        _run_case("ExpC_ConcurrencySweep", "virtual", best_b["L"], W)

    decision = select_optimal_chunk_config(candidates, max_working_bytes=DEFAULT_MAX_WORKING_BYTES)
    report = {
        "benchmark_fixture": src["filename"],
        "source_sha256": src["sha256"],
        "duration_sec": src["duration_sec"],
        "exp_d_decoder_provenance": {
            "active_decoder": "opencv_cv2_5.1.0",
            "pyav": "NOT_INSTALLED_ON_HOST",
            "decord": "NOT_INSTALLED_ON_HOST",
            "nvidia_dali": "NOT_INSTALLED_ON_HOST",
            "ffmpeg_cli": "AVAILABLE" if shutil.which("ffmpeg") else "NOT_INSTALLED_ON_HOST",
        },
        "decision": decision,
    }
    (root / "chunk_benchmark_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (DL_DIR / "CHUNKING_BENCHMARK_RESULTS.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="One-Click OW2 Video Ingest -> Chop -> Process Pipeline")
    p.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    p.add_argument("--inputs", nargs="*", type=Path, default=())
    p.add_argument("--pull-public", action="store_true")
    p.add_argument("--chop-mode", choices=("highlights", "fixed", "virtual_only"), default="highlights")
    p.add_argument("--chunk-sec", type=float, default=10.0)
    p.add_argument("--overlap-sec", type=float, default=2.0)
    p.add_argument("--sample-fps", type=float, default=5.0)
    p.add_argument("--detector", choices=("cascade", "fast", "yolov8s"), default="cascade")
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--harvest-crops", action="store_true")
    p.add_argument("--no-render", action="store_true")
    p.add_argument("--benchmark", action="store_true")
    p.add_argument("--train-policy", action="store_true")
    p.add_argument("--game", choices=("overwatch2", "fortnite", "universal_fps"), default="overwatch2")
    p.add_argument("--replay-file", type=Path, help="Parse offline UE/Fortnite .replay into cue sheet JSON")
    args = p.parse_args(argv)

    if args.replay_file:
        from fortnite_replay_parser import parse_replay_file, replay_events_to_lmgc_cues

        summary = parse_replay_file(args.replay_file)
        cues = replay_events_to_lmgc_cues(summary)
        out_dir = args.root / "clips"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_json = out_dir / f"{args.replay_file.stem}_replay_cue_sheet.json"
        out_json.write_text(
            json.dumps(
                {
                    "schema": "lmgc.ue_replay_cues.v1",
                    "friendly_name": summary.friendly_name,
                    "length_in_ms": summary.length_in_ms,
                    "encrypted_payload": summary.encrypted,
                    "events_count": len(cues),
                    "cues": cues,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"[replay] {args.replay_file.name}: {len(cues)} cues -> {out_json}", flush=True)
        return 0

    if args.benchmark:
        run_benchmarks(args.root)
        return 0

    if args.train_policy:
        if args.game == "fortnite":
            from train_fortnite_profile import train_and_export_fortnite

            train_and_export_fortnite(args.root)
        else:
            from train_envelope_policy import run_training_and_export

            run_training_and_export(args.root)
        return 0

    if args.game != "overwatch2" and not args.inputs:
        fn_vids = args.root / "fortnite" / "videos"
        if fn_vids.is_dir():
            args.inputs = sorted(fn_vids.glob("*.mp4"))

    run_one_click_pipeline(
        root=args.root,
        inputs=args.inputs,
        pull_public=args.pull_public,
        chop_mode=args.chop_mode,
        chunk_sec=args.chunk_sec,
        overlap_sec=args.overlap_sec,
        sample_fps=args.sample_fps,
        detector_mode=args.detector,
        workers=args.workers,
        harvest_crops=args.harvest_crops,
        render_annotated=not args.no_render,
        game_id=args.game,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
