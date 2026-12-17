"""Zero-weight passive audio transient precursor extractor (NumPy + stdlib wave).

Extracts metallic headshot/elimination chime (`2200-6500 Hz`) and shield-crack
(`800-2200 Hz`) spectral ratios from desktop loopback PCM chunks or offline WAVs.
Zero game-process contact and < 0.15 ms per 200 ms audio window.
"""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np


def load_wav_mono_float(wav_path: Path) -> tuple[np.ndarray, int]:
    """Load a 16-bit PCM WAV file into float32 mono [-1, 1] array + sample rate."""
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        frames = wf.readframes(wf.getnframes())
    pcm = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        pcm = pcm.reshape(-1, ch).mean(axis=1)
    return pcm, sr


def extract_audio_transient_features(
    pcm_mono: np.ndarray,
    sample_rate: int = 44_100,
) -> dict[str, float]:
    """Compute dink_band_ratio, shatter_band_ratio, rms_energy, and crest_factor."""
    arr = np.asarray(pcm_mono, dtype=np.float32).ravel()
    if arr.size < 64:
        return {
            "dink_band_ratio": 0.0,
            "shatter_band_ratio": 0.0,
            "rms_energy": 0.0,
            "transient_crest_factor": 0.0,
        }

    rms = float(np.sqrt(np.mean(arr * arr)))
    peak = float(np.max(np.abs(arr)))
    crest = peak / max(1e-6, rms)

    win = np.hanning(arr.size).astype(np.float32)
    spec = np.abs(np.fft.rfft(arr * win)) ** 2
    freqs = np.fft.rfftfreq(arr.size, d=1.0 / max(1, sample_rate))
    total_pow = float(np.sum(spec)) + 1e-12

    dink_pow = float(np.sum(spec[(freqs >= 2200.0) & (freqs <= 6500.0)]))
    shatter_pow = float(np.sum(spec[(freqs >= 800.0) & (freqs < 2200.0)]))

    return {
        "dink_band_ratio": round(dink_pow / total_pow, 4),
        "shatter_band_ratio": round(shatter_pow / total_pow, 4),
        "rms_energy": round(rms, 6),
        "transient_crest_factor": round(crest, 4),
    }
