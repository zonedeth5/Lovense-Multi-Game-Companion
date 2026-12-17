"""CI-safe unit tests for prototype.dl.live_audio_bridge."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
import wave
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

# Ensure repository root is importable when invoked directly via unittest
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from prototype.dl.live_audio_bridge import (  # noqa: E402
    AudioVisualConformalFuser,
    main,
    process_wav_file,
)


def _write_mono_wav(path: Path, samples: np.ndarray, sample_rate: int = 44_100) -> None:
    clipped = np.clip(samples, -1.0, 1.0)
    pcm16 = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm16.tobytes())


def _make_tone_burst(
    freq_hz: float,
    duration_sec: float = 0.2,
    sample_rate: int = 44_100,
    amplitude: float = 0.6,
) -> np.ndarray:
    """Create a percussive sine burst with high crest factor."""
    n = int(round(duration_sec * sample_rate))
    t = np.arange(n, dtype=np.float32) / float(sample_rate)
    envelope = np.exp(-t * 18.0).astype(np.float32)
    return (amplitude * envelope * np.sin(2.0 * np.pi * freq_hz * t)).astype(np.float32)


class TestLiveAudioBridge(unittest.TestCase):
    def test_synthetic_wav_transient_detection(self) -> None:
        sr = 44_100
        silence = np.zeros(int(sr * 0.5), dtype=np.float32)
        low_hum = _make_tone_burst(180.0, duration_sec=0.25, sample_rate=sr, amplitude=0.5)
        dink = _make_tone_burst(4000.0, duration_sec=0.25, sample_rate=sr, amplitude=0.7)
        shatter = _make_tone_burst(1400.0, duration_sec=0.25, sample_rate=sr, amplitude=0.7)

        signal = np.concatenate([silence, low_hum, silence, dink, silence, shatter, silence])

        with tempfile.TemporaryDirectory() as tmpdir:
            wav_path = Path(tmpdir) / "synthetic.wav"
            _write_mono_wav(wav_path, signal, sample_rate=sr)

            fuser = AudioVisualConformalFuser(refractory_sec=0.4)
            events = process_wav_file(wav_path, fuser, window_ms=200.0, hop_ms=100.0)

        event_types = [e.event_type for e in events]
        self.assertIn("crit_hit", event_types)
        self.assertIn("shield_crack", event_types)
        self.assertTrue(all(e.source == "audio-transient" for e in events))
        self.assertTrue(all(not e.visual_aligned for e in events))

    def test_refractory_cooldown_gates_duplicate_bursts(self) -> None:
        sr = 44_100
        dink = _make_tone_burst(3800.0, duration_sec=0.2, sample_rate=sr, amplitude=0.7)
        fuser = AudioVisualConformalFuser(refractory_sec=0.5)

        ev1 = fuser.process_chunk(dink, sr, timestamp_sec=1.0)
        ev2 = fuser.process_chunk(dink, sr, timestamp_sec=1.2)  # inside refractory
        ev3 = fuser.process_chunk(dink, sr, timestamp_sec=1.6)  # outside refractory

        self.assertIsNotNone(ev1)
        self.assertIsNone(ev2)
        self.assertIsNotNone(ev3)
        assert ev1 is not None and ev3 is not None
        self.assertEqual(ev1.event_type, "crit_hit")
        self.assertEqual(ev3.event_type, "crit_hit")

    def test_multimodal_confidence_boost_and_elimination_promotion(self) -> None:
        sr = 44_100
        dink = _make_tone_burst(4200.0, duration_sec=0.2, sample_rate=sr, amplitude=0.7)
        shatter = _make_tone_burst(1300.0, duration_sec=0.2, sample_rate=sr, amplitude=0.7)

        audio_only_fuser = AudioVisualConformalFuser(refractory_sec=0.0)
        fused_fuser = AudioVisualConformalFuser(refractory_sec=0.0, visual_window_sec=0.5)
        fused_fuser.register_visual_event(timestamp_sec=2.15, confidence=0.88)

        ev_audio = audio_only_fuser.process_chunk(dink, sr, timestamp_sec=2.0)
        ev_fused = fused_fuser.process_chunk(dink, sr, timestamp_sec=2.0)

        self.assertIsNotNone(ev_audio)
        self.assertIsNotNone(ev_fused)
        assert ev_audio is not None and ev_fused is not None
        self.assertEqual(ev_audio.event_type, "crit_hit")
        self.assertEqual(ev_fused.event_type, "elimination")
        self.assertTrue(ev_fused.visual_aligned)
        self.assertEqual(ev_fused.source, "audio-visual-fused")
        self.assertGreater(ev_fused.confidence, ev_audio.confidence)

        # Shield crack with visual alignment keeps shield_crack type but gets confidence boost
        ev_shatter_audio = audio_only_fuser.process_chunk(shatter, sr, timestamp_sec=5.0)
        ev_shatter_fused = fused_fuser.process_chunk(
            shatter, sr, timestamp_sec=5.0, visual_timestamps=[5.1]
        )
        self.assertIsNotNone(ev_shatter_audio)
        self.assertIsNotNone(ev_shatter_fused)
        assert ev_shatter_audio is not None and ev_shatter_fused is not None
        self.assertEqual(ev_shatter_fused.event_type, "shield_crack")
        self.assertGreater(ev_shatter_fused.confidence, ev_shatter_audio.confidence)

    def test_dry_run_cli_emits_jsonl(self) -> None:
        sr = 44_100
        silence = np.zeros(int(sr * 0.4), dtype=np.float32)
        dink = _make_tone_burst(4500.0, duration_sec=0.25, sample_rate=sr, amplitude=0.75)
        signal = np.concatenate([silence, dink, silence])

        with tempfile.TemporaryDirectory() as tmpdir:
            wav_path = Path(tmpdir) / "cli_test.wav"
            _write_mono_wav(wav_path, signal, sample_rate=sr)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = main(
                    [
                        "--wav-file",
                        str(wav_path),
                        "--dry-run",
                        "--refractory-sec",
                        "0.5",
                        "--visual-timestamps",
                        "0.45",
                    ]
                )

        self.assertEqual(rc, 0)
        lines = [ln for ln in buf.getvalue().splitlines() if ln.strip()]
        self.assertGreaterEqual(len(lines), 1)
        records = [json.loads(ln) for ln in lines]
        self.assertEqual(records[0]["type"], "elimination")
        self.assertTrue(records[0]["visual_aligned"])
        self.assertEqual(records[0]["source"], "audio-visual-fused")


if __name__ == "__main__":
    unittest.main()
