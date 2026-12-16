"""Unit and adversarial tests for the OW2 audio cue detector."""
from __future__ import annotations

import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

from prototype.experiments.audio_cues import ow2_audio_cue_detector as acd


class AudioCueTests(unittest.TestCase):
    SR = 48000

    def _tone(self, freq: float, dur: float, amp: float = 0.4) -> np.ndarray:
        t = np.arange(int(self.SR * dur), dtype=np.float32) / self.SR
        return (amp * np.sin(2.0 * np.pi * freq * t)).astype(np.float32)

    def test_synthetic_elimination_chime_fires_once(self) -> None:
        silence = np.zeros(int(self.SR * 0.5), dtype=np.float32)
        chime = 0.35 * self._tone(3150.0, 0.09, 1.0) + 0.15 * self._tone(4200.0, 0.09, 1.0)
        signal = np.concatenate([silence, chime, silence])

        det = acd.AudioCueDetector(sample_rate=self.SR)
        events = det.process_chunk(signal)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].event_type, "elimination")
        self.assertGreaterEqual(events[0].confidence, 0.70)
        self.assertAlmostEqual(events[0].timestamp_sec, 0.5, delta=0.05)

    def test_adversarial_noise_rumble_speech_and_steady_tone_do_not_trigger(self) -> None:
        rng = np.random.default_rng(42)
        white_noise = (0.15 * rng.standard_normal(self.SR)).astype(np.float32)
        explosion_rumble = self._tone(80.0, 1.0, 0.5)
        speech_band = self._tone(550.0, 1.0, 0.4) + self._tone(900.0, 1.0, 0.3)

        for name, sig in [("noise", white_noise), ("rumble", explosion_rumble), ("speech", speech_band)]:
            det = acd.AudioCueDetector(sample_rate=self.SR)
            self.assertEqual(det.process_chunk(sig), [], f"{name} false triggered")

        # Continuous chime-band tone may trigger once on initial onset from silence, then must stay quiet.
        steady = self._tone(3200.0, 3.0, 0.3)
        det = acd.AudioCueDetector(sample_rate=self.SR)
        evs = det.process_chunk(steady)
        self.assertLessEqual(len(evs), 1, "steady continuous tone must not repeatedly fire")

    def test_wav_round_trip(self) -> None:
        silence = np.zeros(int(self.SR * 0.3), dtype=np.float32)
        chime = self._tone(3300.0, 0.08, 0.4)
        pcm = np.clip(np.concatenate([silence, chime, silence]), -1.0, 1.0)
        int16 = (pcm * 32767.0).astype(np.int16)

        with tempfile.TemporaryDirectory() as tmp:
            wav_path = Path(tmp) / "cue.wav"
            with wave.open(str(wav_path), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(self.SR)
                wf.writeframes(int16.tobytes())
            evs = acd.analyze_wav(wav_path)
            self.assertEqual(len(evs), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
