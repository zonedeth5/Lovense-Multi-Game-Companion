"""CI-safe unit tests for the UEFN / Fortnite Creative 4-cell RGB micro-marker hook."""

from __future__ import annotations

import time
import unittest

import numpy as np

try:
    from prototype.dl.hud_hooks import HudHookEngine, load_custom_hooks
    from prototype.dl.uefn_marker_hook import (
        EVENT_RGB_CODES,
        SYNC_MAGIC_RGB,
        UefnVerseMarkerHook,
        decode_uefn_marker_patch,
        encode_uefn_marker_patch,
        stamp_uefn_marker,
    )
except ImportError:
    from hud_hooks import HudHookEngine, load_custom_hooks
    from uefn_marker_hook import (
        EVENT_RGB_CODES,
        SYNC_MAGIC_RGB,
        UefnVerseMarkerHook,
        decode_uefn_marker_patch,
        encode_uefn_marker_patch,
        stamp_uefn_marker,
    )


class TestUefnMarkerHook(unittest.TestCase):
    def test_roundtrip_all_events_and_intensities_patch(self) -> None:
        expected_events = (
            "elimination",
            "shield_crack",
            "knocked",
            "victory",
            "crit_hit",
            "ult_ready",
        )
        for ev in expected_events:
            self.assertIn(ev, EVENT_RGB_CODES)
            for q in range(16):
                patch = encode_uefn_marker_patch(ev, q, cell_width=8, cell_height=8)
                self.assertEqual(patch.shape, (8, 32, 3))
                decoded = decode_uefn_marker_patch(patch)
                self.assertIsNotNone(decoded, f"Failed decode for {ev} q={q}")
                assert decoded is not None
                self.assertEqual(decoded.event_type, ev)
                self.assertEqual(decoded.quantized_intensity, q)
                self.assertEqual(decoded.max_channel_error, 0)
                self.assertGreaterEqual(decoded.intensity, 1)
                self.assertLessEqual(decoded.intensity, 20)

    def test_roundtrip_full_frame_hook_and_emit(self) -> None:
        hook = UefnVerseMarkerHook()
        base_frame = np.full((720, 1280, 3), 40, dtype=np.uint8)
        ts = 1.0
        for ev in EVENT_RGB_CODES:
            stamped = stamp_uefn_marker(base_frame, ev, quantized_intensity=12)
            det = hook.inspect(stamped, timestamp_sec=ts)
            self.assertTrue(det.active, f"Expected active detection for {ev}")
            self.assertEqual(det.event_type, ev)
            self.assertEqual(det.metadata["quantized_intensity"], 12)
            self.assertEqual(det.score, 1.0)

            emissions = hook.maybe_emit(det, timestamp_sec=ts)
            self.assertEqual(len(emissions), 1)
            self.assertEqual(emissions[0].event_type, ev)
            self.assertEqual(emissions[0].source, "hud_hook:uefn_verse_marker")
            ts += 1.0

    def test_minor_compression_jitter_tolerated(self) -> None:
        patch = encode_uefn_marker_patch("victory", 9, cell_width=12, cell_height=12)
        noisy = np.clip(patch.astype(np.int16) + 10, 0, 255).astype(np.uint8)
        decoded = decode_uefn_marker_patch(noisy)
        self.assertIsNotNone(decoded)
        assert decoded is not None
        self.assertEqual(decoded.event_type, "victory")
        self.assertEqual(decoded.quantized_intensity, 9)
        self.assertLessEqual(decoded.max_channel_error, 10)

    def test_checksum_corruption_rejected(self) -> None:
        patch = encode_uefn_marker_patch("elimination", 15, cell_width=8, cell_height=8)
        # Corrupt cell 3 (XOR checksum)
        corrupted = patch.copy()
        corrupted[:, 24:32, :] ^= 0xFF
        self.assertIsNone(decode_uefn_marker_patch(corrupted))

        # Corrupt cell 0 (sync magic)
        bad_sync = patch.copy()
        bad_sync[:, 0:8, :] = (255, 0, 0)
        self.assertIsNone(decode_uefn_marker_patch(bad_sync))

        # Corrupt cell 2 parity channel (B)
        bad_parity = patch.copy()
        bad_parity[:, 16:24, 2] ^= 0xFF
        self.assertIsNone(decode_uefn_marker_patch(bad_parity))

    def test_zero_false_positives_on_random_noise_and_solid_frames(self) -> None:
        rng = np.random.default_rng(20261217)
        hook = UefnVerseMarkerHook()
        # 500 random noise frames
        for i in range(500):
            noise = rng.integers(0, 256, size=(120, 200, 3), dtype=np.uint8)
            det = hook.inspect(noise, timestamp_sec=float(i))
            self.assertFalse(det.active, f"False positive on random frame {i}")

        # Solid color frames including pure cyan (sync magic)
        for color in ((0, 0, 0), (255, 255, 255), SYNC_MAGIC_RGB, (255, 0, 0), (0, 255, 0)):
            solid = np.full((120, 200, 3), color, dtype=np.uint8)
            det = hook.inspect(solid, timestamp_sec=1000.0)
            self.assertFalse(det.active, f"False positive on solid frame {color}")

    def test_custom_hook_auto_loaded_by_engine(self) -> None:
        custom_hooks = load_custom_hooks()
        names = [h.name for h in custom_hooks]
        self.assertIn("uefn_verse_marker", names)

        engine = HudHookEngine(enabled_names={"uefn_verse_marker"})
        frame = np.full((720, 1280, 3), 50, dtype=np.uint8)
        stamped = stamp_uefn_marker(frame, "shield_crack", quantized_intensity=7)
        dets, emissions = engine.process_frame(stamped, timestamp_sec=2.0)
        self.assertEqual(len(dets), 1)
        self.assertTrue(dets[0].active)
        self.assertEqual(len(emissions), 1)
        self.assertEqual(emissions[0].event_type, "shield_crack")

    def test_latency_budget(self) -> None:
        hook = UefnVerseMarkerHook()
        frame = np.full((1080, 1920, 3), 64, dtype=np.uint8)
        stamped = stamp_uefn_marker(frame, "crit_hit", quantized_intensity=14)
        # Warm up
        hook.inspect(stamped, timestamp_sec=0.0)
        iters = 200
        t0 = time.perf_counter()
        for i in range(iters):
            hook.inspect(stamped, timestamp_sec=float(i))
        avg_ms = ((time.perf_counter() - t0) * 1000.0) / iters
        self.assertLess(avg_ms, 0.5, f"Expected fast <0.5ms inspect, got {avg_ms:.4f}ms")


if __name__ == "__main__":
    unittest.main()
