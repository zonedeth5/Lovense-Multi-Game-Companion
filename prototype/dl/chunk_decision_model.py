"""Run 7 Chunking Decision Model: Rational PTS, Half-Open Intervals, Storage & Cue Sheets.

Implements the mathematical and operational contracts for video ingestion,
temporal chunking, physical vs. virtual segmentation, 50 GB working-storage
accounting, immutable Section-11 chunk manifests, high-novelty action window
merging, downstream haptic cue sheets, and two-stage constrained optimization.

Uses only Python stdlib and NumPy (no top-level cv2/psutil) so headless CI runs
without heavy media/ML dependencies.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import Any, Sequence


TIMEBASE_NUM = 1
TIMEBASE_DEN = 90_000
DEFAULT_MAX_WORKING_BYTES = 50_000_000_000  # 50 GB decimal


class StorageBudgetExceededError(RuntimeError):
    """Raised when working storage exceeds or would exceed the 50 GB cap."""


def seconds_to_pts(sec: float | Fraction) -> int:
    """Convert seconds to integer PTS ticks on the 1/90000 timebase."""
    if isinstance(sec, Fraction):
        return int(round(sec * TIMEBASE_DEN))
    return int(round(float(sec) * TIMEBASE_DEN))


def pts_to_seconds(pts: int) -> float:
    """Convert integer PTS ticks on the 1/90000 timebase to float seconds."""
    return float(Fraction(int(pts), TIMEBASE_DEN))


def frame_index_to_pts(frame_idx: int, fps: float) -> int:
    """Convert a 0-based frame index to exact rational PTS on 1/90000 timebase."""
    if fps <= 0.0:
        raise ValueError(f"fps must be > 0, got {fps}")
    fps_frac = Fraction(str(round(float(fps), 6)))
    return int(round(Fraction(int(frame_idx) * TIMEBASE_DEN) / fps_frac))


@dataclass(frozen=True)
class ChunkSpec:
    chunk_id: str
    method: str
    ownership_start_pts: int
    ownership_end_pts: int
    context_start_pts: int
    context_end_pts: int
    overlap_before_sec: float
    overlap_after_sec: float
    expected_ownership_frames: int

    def ownership_contains(self, pts: int) -> bool:
        return self.ownership_start_pts <= pts < self.ownership_end_pts

    def context_contains(self, pts: int) -> bool:
        return self.context_start_pts <= pts < self.context_end_pts

    @property
    def ownership_duration_sec(self) -> float:
        return pts_to_seconds(self.ownership_end_pts - self.ownership_start_pts)

    @property
    def context_duration_sec(self) -> float:
        return pts_to_seconds(self.context_end_pts - self.context_start_pts)

    @property
    def useful_data_fraction(self) -> float:
        ctx = self.context_duration_sec
        if ctx <= 0.0:
            return 1.0
        return min(1.0, self.ownership_duration_sec / ctx)

    @property
    def overlap_expansion(self) -> float:
        own = self.ownership_duration_sec
        if own <= 0.0:
            return 1.0
        return self.context_duration_sec / own

    @property
    def ownership_interval_str(self) -> str:
        return f"[{pts_to_seconds(self.ownership_start_pts):.6f},{pts_to_seconds(self.ownership_end_pts):.6f})"


def build_temporal_chunks(
    duration_pts: int,
    *,
    chunk_duration_sec: float,
    overlap_before_sec: float = 2.0,
    overlap_after_sec: float = 2.0,
    method: str = "virtual",
    nominal_fps: float = 60.0,
) -> list[ChunkSpec]:
    """Partition [0, duration_pts) into contiguous half-open [start_pts, end_pts) chunks."""
    if duration_pts <= 0:
        return []
    if chunk_duration_sec <= 0.0:
        raise ValueError(f"chunk_duration_sec must be > 0, got {chunk_duration_sec}")

    chunk_len_pts = max(1, seconds_to_pts(chunk_duration_sec))
    pre_pts = max(0, seconds_to_pts(overlap_before_sec))
    post_pts = max(0, seconds_to_pts(overlap_after_sec))

    chunks: list[ChunkSpec] = []
    idx = 0
    start_pts = 0
    while start_pts < duration_pts:
        end_pts = min(duration_pts, start_pts + chunk_len_pts)
        ctx_start = max(0, start_pts - pre_pts)
        ctx_end = min(duration_pts, end_pts + post_pts)
        own_sec = pts_to_seconds(end_pts - start_pts)
        expected_frames = max(0, int(round(own_sec * max(1.0, nominal_fps))))
        chunks.append(
            ChunkSpec(
                chunk_id=f"chunk_{idx:04d}",
                method=method,
                ownership_start_pts=start_pts,
                ownership_end_pts=end_pts,
                context_start_pts=ctx_start,
                context_end_pts=ctx_end,
                overlap_before_sec=float(overlap_before_sec),
                overlap_after_sec=float(overlap_after_sec),
                expected_ownership_frames=expected_frames,
            )
        )
        start_pts = end_pts
        idx += 1
    return chunks


def validate_frame_coverage(
    expected_pts_list: Sequence[int],
    observed_ownership_pts_per_chunk: Sequence[Sequence[int]],
) -> dict[str, Any]:
    """Verify every expected sampled frame PTS appears once and only once across chunks."""
    expected_counts: dict[int, int] = {}
    for p in expected_pts_list:
        expected_counts[int(p)] = expected_counts.get(int(p), 0) + 1

    observed_counts: dict[int, int] = {}
    for chunk_pts in observed_ownership_pts_per_chunk:
        for p in chunk_pts:
            observed_counts[int(p)] = observed_counts.get(int(p), 0) + 1

    missing_frames = 0
    duplicate_frames = 0
    for pts, exp_n in expected_counts.items():
        obs_n = observed_counts.get(pts, 0)
        if obs_n < exp_n:
            missing_frames += exp_n - obs_n
        elif obs_n > exp_n:
            duplicate_frames += obs_n - exp_n

    for pts, obs_n in observed_counts.items():
        if pts not in expected_counts:
            duplicate_frames += obs_n

    return {
        "expected_frames": len(expected_pts_list),
        "observed_frames": sum(observed_counts.values()),
        "missing_frames": missing_frames,
        "duplicate_frames": duplicate_frames,
        "max_timestamp_error_sec": 0.0 if (missing_frames == 0 and duplicate_frames == 0) else 1.0,
    }


EVENT_SALIENCE_WEIGHTS: dict[str, float] = {
    "multikill": 2.0,
    "ultimate": 1.8,
    "final_blow": 1.5,
    "on_fire": 1.2,
    "ult_ready": 1.1,
    "elimination": 1.0,
}

EVENT_CUE_INTENSITY: dict[str, tuple[int, int]] = {
    "multikill": (16, 3),
    "ultimate": (15, 3),
    "final_blow": (14, 2),
    "on_fire": (11, 2),
    "ult_ready": (8, 2),
    "elimination": (10, 2),
}


@dataclass(frozen=True)
class NoveltyWindow:
    clip_index: int
    start_pts: int
    end_pts: int
    start_sec: float
    end_sec: float
    duration_sec: float
    primary_event: str
    novelty_score: float
    events: list[dict[str, Any]]


def _score_window(events: Sequence[dict[str, Any]]) -> tuple[float, str]:
    if not events:
        return 0.0, "highlight"
    distinct_types = {str(e.get("event_type", "")) for e in events}
    total_w = 0.0
    best_w = -1.0
    primary = "highlight"
    for ev in events:
        etype = str(ev.get("event_type", "elimination"))
        w = EVENT_SALIENCE_WEIGHTS.get(etype, 0.8) * max(0.5, float(ev.get("confidence", 0.8)))
        total_w += w
        if w > best_w:
            best_w = w
            primary = etype
    novelty = total_w + 0.75 * max(0, len(distinct_types) - 1)
    return round(novelty, 4), primary


def merge_novelty_windows(
    events: Sequence[dict[str, Any]],
    *,
    duration_pts: int,
    pre_sec: float = 2.0,
    post_sec: float = 2.5,
    max_clip_sec: float = 25.0,
    min_gap_sec: float = 0.75,
) -> list[NoveltyWindow]:
    """Merge padded event intervals into high-novelty clips on half-open PTS bounds."""
    if duration_pts <= 0 or not events:
        return []

    pre_pts = max(0, seconds_to_pts(pre_sec))
    post_pts = max(0, seconds_to_pts(post_sec))
    gap_pts = max(0, seconds_to_pts(min_gap_sec))
    max_pts = max(1, seconds_to_pts(max_clip_sec))

    sorted_evs = sorted(events, key=lambda e: float(e.get("video_time_sec", e.get("timestamp_sec", 0.0))))
    raw_groups: list[tuple[int, int, list[dict[str, Any]]]] = []
    for ev in sorted_evs:
        t_sec = float(ev.get("video_time_sec", ev.get("timestamp_sec", 0.0)))
        ev_pts = seconds_to_pts(t_sec)
        w_start = max(0, ev_pts - pre_pts)
        w_end = min(duration_pts, ev_pts + post_pts)
        if w_end <= w_start:
            continue
        if raw_groups and w_start <= (raw_groups[-1][1] + gap_pts):
            prev_s, prev_e, prev_evs = raw_groups[-1]
            prev_evs.append(dict(ev))
            raw_groups[-1] = (prev_s, max(prev_e, w_end), prev_evs)
        else:
            raw_groups.append((w_start, w_end, [dict(ev)]))

    windows: list[NoveltyWindow] = []
    clip_idx = 0
    for g_start, g_end, g_evs in raw_groups:
        cur_start = g_start
        while cur_start < g_end:
            cur_end = min(g_end, cur_start + max_pts)
            sub_evs = [
                ev
                for ev in g_evs
                if cur_start <= seconds_to_pts(float(ev.get("video_time_sec", ev.get("timestamp_sec", 0.0)))) < cur_end
            ]
            if not sub_evs:
                sub_evs = list(g_evs)
            novelty, primary = _score_window(sub_evs)
            s_sec = pts_to_seconds(cur_start)
            e_sec = pts_to_seconds(cur_end)
            windows.append(
                NoveltyWindow(
                    clip_index=clip_idx,
                    start_pts=cur_start,
                    end_pts=cur_end,
                    start_sec=round(s_sec, 4),
                    end_sec=round(e_sec, 4),
                    duration_sec=round(e_sec - s_sec, 4),
                    primary_event=primary,
                    novelty_score=novelty,
                    events=sub_evs,
                )
            )
            clip_idx += 1
            cur_start = cur_end
    return windows


def build_haptic_cue_sheet(source_id: str, window: NoveltyWindow) -> dict[str, Any]:
    """Build a normalized downstream haptic/Funscript cue sheet for a chopped clip."""
    cues: list[dict[str, Any]] = []
    for ev in window.events:
        t_sec = float(ev.get("video_time_sec", ev.get("timestamp_sec", 0.0)))
        ev_pts = seconds_to_pts(t_sec)
        rel_pts = max(0, min(window.end_pts - window.start_pts, ev_pts - window.start_pts))
        etype = str(ev.get("event_type", "elimination"))
        rec_int, rec_dur = EVENT_CUE_INTENSITY.get(etype, (8, 2))
        cues.append(
            {
                "offset_sec": round(pts_to_seconds(rel_pts), 4),
                "offset_pts": rel_pts,
                "event_type": etype,
                "source": str(ev.get("source", "dl")),
                "confidence": round(float(ev.get("confidence", 0.85)), 4),
                "recommended_intensity_0_20": int(ev.get("intensity", rec_int)),
                "recommended_duration_sec": int(ev.get("duration_sec", rec_dur)),
            }
        )
    return {
        "schema": "lmgc.haptic_cue_sheet.v1",
        "source_id": source_id,
        "clip_index": window.clip_index,
        "clip_window_pts": [window.start_pts, window.end_pts],
        "clip_duration_sec": window.duration_sec,
        "primary_event": window.primary_event,
        "novelty_score": window.novelty_score,
        "cues": cues,
    }


@dataclass(frozen=True)
class StorageSnapshot:
    s_sources: int
    s_segments: int
    s_frames: int
    s_caches: int
    s_temporary: int
    s_outputs: int
    s_other: int
    s_working: int
    s_peak: int
    amplification_factor: float
    growth_bytes_per_video_min: float
    estimated_capacity_50gb_minutes: float | None


def _dir_bytes(path: Path) -> tuple[int, int]:
    """Return (non_temp_bytes, temp_part_bytes) recursively under `path`."""
    if not path.exists():
        return 0, 0
    normal = 0
    temp = 0
    for p in path.rglob("*"):
        if p.is_file():
            sz = p.stat().st_size
            if ".part" in p.name:
                temp += sz
            else:
                normal += sz
    return normal, temp


class StorageAccountant:
    """Enforces the Run 7 50 GB working-storage cap and tracks As / Gs / C50."""

    def __init__(self, root: Path, max_working_bytes: int = DEFAULT_MAX_WORKING_BYTES) -> None:
        self.root = Path(root)
        self.max_working_bytes = int(max_working_bytes)
        self.peak_bytes = 0
        self._baseline_bytes: int | None = None

    def measure(self, processed_video_seconds: float = 0.0) -> StorageSnapshot:
        src_n, src_t = _dir_bytes(self.root / "videos")
        fn_src_n, fn_src_t = _dir_bytes(self.root / "fortnite" / "videos")
        inb_n, inb_t = _dir_bytes(self.root / "inbox")
        seg_n, seg_t = _dir_bytes(self.root / "clips")
        bseg_n, bseg_t = _dir_bytes(self.root / "benchmark_segments")
        frm_n, frm_t = _dir_bytes(self.root / "harvested_crops")
        det_n, det_t = _dir_bytes(self.root / "detections")
        ds_n, ds_t = _dir_bytes(self.root / "dataset")
        mod_n, mod_t = _dir_bytes(self.root / "models")
        man_n, man_t = _dir_bytes(self.root / "chunk_manifests")
        out_n, out_t = _dir_bytes(self.root / "processed_videos")

        s_sources = src_n + fn_src_n + inb_n
        s_segments = seg_n + bseg_n
        s_frames = frm_n + det_n
        s_caches = ds_n + mod_n + man_n
        s_outputs = out_n
        s_temporary = src_t + fn_src_t + inb_t + seg_t + bseg_t + frm_t + det_t + ds_t + mod_t + man_t + out_t

        s_other = 0
        if self.root.exists():
            for p in self.root.iterdir():
                if p.is_file():
                    sz = p.stat().st_size
                    if ".part" in p.name:
                        s_temporary += sz
                    else:
                        s_other += sz

        s_working = s_sources + s_segments + s_frames + s_caches + s_temporary + s_outputs + s_other
        self.peak_bytes = max(self.peak_bytes, s_working)
        if self._baseline_bytes is None:
            self._baseline_bytes = s_sources + ds_n + mod_n

        amp = float(s_working) / max(1, s_sources)
        growth = 0.0
        c50: float | None = None
        if processed_video_seconds > 0.0:
            delta = max(0, s_working - self._baseline_bytes)
            growth = delta / (processed_video_seconds / 60.0)
            if growth > 0.0:
                c50 = self.max_working_bytes / growth

        return StorageSnapshot(
            s_sources=s_sources,
            s_segments=s_segments,
            s_frames=s_frames,
            s_caches=s_caches,
            s_temporary=s_temporary,
            s_outputs=s_outputs,
            s_other=s_other,
            s_working=s_working,
            s_peak=self.peak_bytes,
            amplification_factor=round(amp, 4),
            growth_bytes_per_video_min=round(growth, 2),
            estimated_capacity_50gb_minutes=round(c50, 2) if c50 is not None else None,
        )

    def assert_within_budget(self, estimated_extra_bytes: int = 0) -> StorageSnapshot:
        snap = self.measure()
        projected = snap.s_working + max(0, int(estimated_extra_bytes))
        if projected > self.max_working_bytes:
            raise StorageBudgetExceededError(
                f"Projected working storage {projected:,} B exceeds 50 GB cap ({self.max_working_bytes:,} B)"
            )
        return snap


def compute_configuration_hash(config: dict[str, Any]) -> str:
    payload = json.dumps(config, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:16]


def build_section11_chunk_manifest(
    *,
    source_id: str,
    duration_pts: int,
    source_bytes: int,
    source_revision: str,
    chunk: ChunkSpec,
    decoder: str,
    worker_count: int,
    configuration_hash: str,
    software_revision: str,
    attempt: int = 1,
    queue_wait_ms: float = 0.0,
    processing_ms: float = 0.0,
    frames_processed: int = 0,
    video_seconds_processed: float = 0.0,
    peak_ram_bytes: int = 0,
    bytes_read: int = 0,
    output_bytes: int = 0,
    retry_count: int = 0,
    missing_frames: int = 0,
    duplicate_frames: int = 0,
    timestamp_error: float = 0.0,
    status: str = "COMPLETED",
) -> dict[str, Any]:
    return {
        "source": {
            "source_id": source_id,
            "duration_pts": int(duration_pts),
            "timebase_num": TIMEBASE_NUM,
            "timebase_den": TIMEBASE_DEN,
            "source_bytes": int(source_bytes),
            "source_revision": source_revision,
        },
        "chunk": {
            "chunk_id": chunk.chunk_id,
            "method": chunk.method,
            "start_pts": chunk.ownership_start_pts,
            "end_pts": chunk.ownership_end_pts,
            "context_start_pts": chunk.context_start_pts,
            "context_end_pts": chunk.context_end_pts,
            "start_time_seconds": round(pts_to_seconds(chunk.ownership_start_pts), 6),
            "end_time_seconds": round(pts_to_seconds(chunk.ownership_end_pts), 6),
            "overlap_before_seconds": chunk.overlap_before_sec,
            "overlap_after_seconds": chunk.overlap_after_sec,
            "ownership_interval": chunk.ownership_interval_str,
            "expected_frame_count": chunk.expected_ownership_frames,
        },
        "processing": {
            "decoder": decoder,
            "worker_count": int(worker_count),
            "configuration_hash": configuration_hash,
            "software_revision": software_revision,
            "attempt": int(attempt),
        },
        "measurements": {
            "queue_wait_ms": round(float(queue_wait_ms), 3),
            "processing_ms": round(float(processing_ms), 3),
            "frames_processed": int(frames_processed),
            "video_seconds_processed": round(float(video_seconds_processed), 4),
            "peak_ram_bytes": int(peak_ram_bytes),
            "peak_gpu_memory_bytes": 0,
            "bytes_read": int(bytes_read),
            "output_bytes": int(output_bytes),
            "retry_count": int(retry_count),
        },
        "validation": {
            "missing_frames": int(missing_frames),
            "duplicate_frames": int(duplicate_frames),
            "timestamp_error": round(float(timestamp_error), 6),
            "status": status,
        },
    }


def save_chunk_manifest_atomic(manifest_dir: Path, chunk_id: str, manifest: dict[str, Any]) -> Path:
    manifest_dir.mkdir(parents=True, exist_ok=True)
    target = manifest_dir / f"{chunk_id}.json"
    if target.is_file():
        existing = json.loads(target.read_text(encoding="utf-8"))
        if (
            existing.get("validation", {}).get("status") == "COMPLETED"
            and existing.get("processing", {}).get("configuration_hash")
            != manifest.get("processing", {}).get("configuration_hash")
        ):
            raise ValueError(f"Immutable chunk manifest conflict for {chunk_id}: configuration_hash changed")
    part = manifest_dir / f"{chunk_id}.part.json"
    part.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    part.replace(target)
    return target


def load_completed_chunk_manifest(
    manifest_dir: Path,
    chunk_id: str,
    expected_config_hash: str,
) -> dict[str, Any] | None:
    target = manifest_dir / f"{chunk_id}.json"
    if not target.is_file():
        return None
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except Exception:
        return None
    proc = data.get("processing", {})
    val = data.get("validation", {})
    if (
        proc.get("configuration_hash") == expected_config_hash
        and val.get("status") == "COMPLETED"
        and val.get("missing_frames") == 0
        and val.get("duplicate_frames") == 0
    ):
        return data
    return None


def select_optimal_chunk_config(
    candidates: Sequence[dict[str, Any]],
    *,
    max_working_bytes: int = DEFAULT_MAX_WORKING_BYTES,
    epsilon_sec: float = 0.020,
) -> dict[str, Any]:
    """Two-stage constrained decision formula: Stage 1 correctness/resource gates -> Stage 2 min wall_sec."""
    q1_lookup: dict[tuple[str, float, float], float] = {}
    for c in candidates:
        if int(c.get("W", 1)) == 1 and float(c.get("video_seconds_per_sec", 0.0)) > 0.0:
            key = (str(c.get("method")), float(c.get("L", 0.0)), float(c.get("overlap_sec", 0.0)))
            q1_lookup[key] = float(c["video_seconds_per_sec"])

    passing: list[dict[str, Any]] = []
    evaluated: list[dict[str, Any]] = []

    for c in candidates:
        failures: list[str] = []
        if int(c.get("s_peak_bytes", 0)) > max_working_bytes:
            failures.append("s_peak_exceeds_50gb")
        if int(c.get("peak_ram_bytes", 0)) > int(c.get("available_ram_bytes", 1 << 60)):
            failures.append("peak_ram_exceeds_available")
        if int(c.get("missing_frames", 1)) != 0:
            failures.append("missing_frames_nonzero")
        if int(c.get("duplicate_frames", 1)) != 0:
            failures.append("duplicate_frames_nonzero")
        if float(c.get("max_timestamp_error_sec", 1.0)) > epsilon_sec:
            failures.append("timestamp_error_exceeds_epsilon")
        if not bool(c.get("all_chunks_resumable", False)):
            failures.append("not_resumable")
        if not bool(c.get("reproducible", False)):
            failures.append("not_reproducible")

        w = max(1, int(c.get("W", 1)))
        key = (str(c.get("method")), float(c.get("L", 0.0)), float(c.get("overlap_sec", 0.0)))
        q1 = q1_lookup.get(key)
        qw = float(c.get("video_seconds_per_sec", 0.0))
        ep = round(qw / (w * q1), 4) if (q1 and q1 > 0.0) else (1.0 if w == 1 else None)

        rec = dict(c)
        rec["parallel_efficiency"] = ep
        rec["gate_passed"] = len(failures) == 0
        rec["gate_failures"] = failures
        evaluated.append(rec)
        if not failures:
            passing.append(rec)

    passing.sort(
        key=lambda x: (
            float(x.get("wall_sec", math.inf)),
            int(x.get("s_peak_bytes", 1 << 60)),
            float(x.get("p95_chunk_ms", math.inf)),
        )
    )
    winner = passing[0] if passing else None
    return {
        "winner": winner,
        "candidates_ranked": passing,
        "all_evaluated": evaluated,
        "decision_dashboard": [
            {
                "method": r.get("method"),
                "L_sec": r.get("L"),
                "W": r.get("W"),
                "wall_sec": r.get("wall_sec"),
                "Q_vsec_per_sec": r.get("video_seconds_per_sec"),
                "Ep": r.get("parallel_efficiency"),
                "s_peak_mb": round(int(r.get("s_peak_bytes", 0)) / 1_000_000, 3),
                "As": r.get("amplification_factor"),
                "gate_passed": r.get("gate_passed"),
                "gate_failures": r.get("gate_failures"),
            }
            for r in evaluated
        ],
    }
