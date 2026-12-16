"""CI-safe unit tests for the Run 7 Chunking Decision Model (stdlib + numpy only)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from chunk_decision_model import (  # noqa: E402
    DEFAULT_MAX_WORKING_BYTES,
    StorageAccountant,
    StorageBudgetExceededError,
    build_haptic_cue_sheet,
    build_section11_chunk_manifest,
    build_temporal_chunks,
    compute_configuration_hash,
    frame_index_to_pts,
    load_completed_chunk_manifest,
    merge_novelty_windows,
    save_chunk_manifest_atomic,
    seconds_to_pts,
    select_optimal_chunk_config,
    validate_frame_coverage,
)


class ChunkDecisionModelTests(unittest.TestCase):
    def test_half_open_pts_partition_zero_missing_zero_duplicates_60_and_2997_fps(self) -> None:
        for fps in (60.0, 29.97):
            duration_sec = 26.68
            duration_pts = seconds_to_pts(duration_sec)
            chunks = build_temporal_chunks(
                duration_pts,
                chunk_duration_sec=10.0,
                overlap_before_sec=2.0,
                overlap_after_sec=2.0,
                nominal_fps=fps,
            )
            self.assertEqual(chunks[0].ownership_start_pts, 0)
            self.assertEqual(chunks[-1].ownership_end_pts, duration_pts)
            for i in range(len(chunks) - 1):
                self.assertEqual(chunks[i].ownership_end_pts, chunks[i + 1].ownership_start_pts)

            step = max(1, int(round(fps / 5.0)))
            total_frames = int(duration_sec * fps)
            expected_pts = [frame_index_to_pts(fi, fps) for fi in range(0, total_frames, step) if frame_index_to_pts(fi, fps) < duration_pts]

            observed_per_chunk = []
            for ch in chunks:
                # Worker inspects full context [context_start_pts, context_end_pts)
                # but owns ONLY [ownership_start_pts, ownership_end_pts).
                owned = [p for p in expected_pts if ch.context_contains(p) and ch.ownership_contains(p)]
                observed_per_chunk.append(owned)

            cov = validate_frame_coverage(expected_pts, observed_per_chunk)
            self.assertEqual(cov["missing_frames"], 0)
            self.assertEqual(cov["duplicate_frames"], 0)
            self.assertEqual(cov["max_timestamp_error_sec"], 0.0)

    def test_boundary_timestamp_owned_strictly_by_next_chunk(self) -> None:
        chunks = build_temporal_chunks(seconds_to_pts(20.0), chunk_duration_sec=10.0, overlap_before_sec=2.0, overlap_after_sec=2.0)
        boundary_pts = chunks[0].ownership_end_pts
        self.assertFalse(chunks[0].ownership_contains(boundary_pts))
        self.assertTrue(chunks[1].ownership_contains(boundary_pts))
        self.assertTrue(chunks[0].context_contains(boundary_pts))

    def test_merge_novelty_windows_and_cue_sheet(self) -> None:
        dur_pts = seconds_to_pts(60.0)
        events = [
            {"video_time_sec": 5.0, "event_type": "elimination", "confidence": 0.95, "source": "dl-cascade"},
            {"video_time_sec": 6.5, "event_type": "multikill", "confidence": 0.85, "source": "hud_hook:multikill_combo"},
            {"video_time_sec": 40.0, "event_type": "ultimate", "confidence": 0.92, "source": "hud_hook:ultimate_meter"},
        ]
        windows = merge_novelty_windows(events, duration_pts=dur_pts, pre_sec=2.0, post_sec=2.5, max_clip_sec=25.0)
        self.assertEqual(len(windows), 2)
        self.assertEqual(windows[0].primary_event, "multikill")
        self.assertGreater(windows[0].novelty_score, windows[1].novelty_score)

        cue = build_haptic_cue_sheet("sha256:abc", windows[0])
        self.assertEqual(cue["schema"], "lmgc.haptic_cue_sheet.v1")
        self.assertEqual(len(cue["cues"]), 2)
        for c in cue["cues"]:
            self.assertGreaterEqual(c["offset_sec"], 0.0)
            self.assertLessEqual(c["offset_sec"], windows[0].duration_sec)

    def test_storage_accountant_categories_and_50gb_cap(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "videos").mkdir()
            (root / "clips").mkdir()
            (root / "processed_videos").mkdir()
            (root / "videos" / "src.mp4").write_bytes(b"a" * 1000)
            (root / "clips" / "c1.mp4").write_bytes(b"b" * 400)
            (root / "clips" / "c2.part.mp4").write_bytes(b"c" * 200)
            (root / "processed_videos" / "p1.mp4").write_bytes(b"d" * 600)

            acc = StorageAccountant(root, max_working_bytes=DEFAULT_MAX_WORKING_BYTES)
            snap = acc.measure(processed_video_seconds=60.0)
            self.assertEqual(snap.s_sources, 1000)
            self.assertEqual(snap.s_segments, 400)
            self.assertEqual(snap.s_temporary, 200)
            self.assertEqual(snap.s_outputs, 600)
            self.assertEqual(snap.s_working, 2200)
            self.assertAlmostEqual(snap.amplification_factor, 2.2, places=3)

            tight_acc = StorageAccountant(root, max_working_bytes=2000)
            with self.assertRaises(StorageBudgetExceededError):
                tight_acc.assert_within_budget()

    def test_section11_manifest_immutability_and_resumability(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mdir = Path(tmp)
            chunks = build_temporal_chunks(seconds_to_pts(10.0), chunk_duration_sec=10.0)
            cfg_hash = compute_configuration_hash({"L": 10.0, "detector": "fast"})
            man = build_section11_chunk_manifest(
                source_id="sha256:deadbeef",
                duration_pts=seconds_to_pts(10.0),
                source_bytes=12345,
                source_revision="local",
                chunk=chunks[0],
                decoder="opencv_cv2",
                worker_count=1,
                configuration_hash=cfg_hash,
                software_revision="test",
                frames_processed=50,
                video_seconds_processed=10.0,
            )
            save_chunk_manifest_atomic(mdir, chunks[0].chunk_id, man)
            loaded = load_completed_chunk_manifest(mdir, chunks[0].chunk_id, cfg_hash)
            self.assertIsNotNone(loaded)
            self.assertIsNone(load_completed_chunk_manifest(mdir, chunks[0].chunk_id, "different_hash"))

            man_changed = build_section11_chunk_manifest(
                source_id="sha256:deadbeef",
                duration_pts=seconds_to_pts(10.0),
                source_bytes=12345,
                source_revision="local",
                chunk=chunks[0],
                decoder="opencv_cv2",
                worker_count=1,
                configuration_hash="different_hash",
                software_revision="test",
            )
            with self.assertRaises(ValueError):
                save_chunk_manifest_atomic(mdir, chunks[0].chunk_id, man_changed)

    def test_two_stage_decision_formula_rejects_gate_violations(self) -> None:
        candidates = [
            {
                "method": "physical",
                "L": 5.0,
                "W": 2,
                "overlap_sec": 2.0,
                "wall_sec": 1.5,
                "video_seconds_per_sec": 17.0,
                "p50_chunk_ms": 300.0,
                "p95_chunk_ms": 400.0,
                "s_peak_bytes": 100_000_000,
                "amplification_factor": 1.5,
                "peak_ram_bytes": 500_000_000,
                "available_ram_bytes": 8_000_000_000,
                "missing_frames": 1,  # violates Stage 1 gate
                "duplicate_frames": 0,
                "max_timestamp_error_sec": 0.0,
                "all_chunks_resumable": True,
                "reproducible": True,
            },
            {
                "method": "virtual",
                "L": 10.0,
                "W": 1,
                "overlap_sec": 2.0,
                "wall_sec": 4.0,
                "video_seconds_per_sec": 6.67,
                "p50_chunk_ms": 1200.0,
                "p95_chunk_ms": 1400.0,
                "s_peak_bytes": 80_000_000,
                "amplification_factor": 1.01,
                "peak_ram_bytes": 400_000_000,
                "available_ram_bytes": 8_000_000_000,
                "missing_frames": 0,
                "duplicate_frames": 0,
                "max_timestamp_error_sec": 0.0,
                "all_chunks_resumable": True,
                "reproducible": True,
            },
            {
                "method": "virtual",
                "L": 10.0,
                "W": 2,
                "overlap_sec": 2.0,
                "wall_sec": 2.4,
                "video_seconds_per_sec": 11.11,
                "p50_chunk_ms": 1300.0,
                "p95_chunk_ms": 1500.0,
                "s_peak_bytes": 82_000_000,
                "amplification_factor": 1.02,
                "peak_ram_bytes": 650_000_000,
                "available_ram_bytes": 8_000_000_000,
                "missing_frames": 0,
                "duplicate_frames": 0,
                "max_timestamp_error_sec": 0.0,
                "all_chunks_resumable": True,
                "reproducible": True,
            },
        ]
        res = select_optimal_chunk_config(candidates)
        self.assertIsNotNone(res["winner"])
        self.assertEqual(res["winner"]["method"], "virtual")
        self.assertEqual(res["winner"]["W"], 2)
        self.assertAlmostEqual(res["winner"]["parallel_efficiency"], 11.11 / (2 * 6.67), places=3)
        self.assertFalse(res["all_evaluated"][0]["gate_passed"])
        self.assertIn("missing_frames_nonzero", res["all_evaluated"][0]["gate_failures"])


if __name__ == "__main__":
    unittest.main()
