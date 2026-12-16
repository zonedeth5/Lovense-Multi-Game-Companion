"""Hypothesis H3: Windows WASAPI Loopback Audio Cue Detector (Pure-NumPy).

Solves the Overwatch 2 self-attribution problem without reading game memory:
the Overwatch elimination chime plays ONLY for your own eliminations/assists,
whereas the visual killfeed shows all 10 players.

Detection method (zero external ML deps beyond NumPy):
  - Hann-windowed STFT frames over 20 ms windows (hop 10 ms)
  - Targets narrowband tonal transients in 2.2-4.8 kHz (chime band)
  - Rejects broadband white noise (low peak-to-mean tonality in chime band),
    speech/comms (300-1200 Hz dominant), explosion rumble (20-250 Hz dominant),
    and continuous steady tones (requires sharp energy onset over moving baseline).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import numpy as np

DEFAULT_API = "http://127.0.0.1:47821"


@dataclass(frozen=True)
class AudioCueEvent:
    event_type: str
    confidence: float
    timestamp_sec: float


class AudioCueDetector:
    """Streaming frame-by-frame detector for crisp high-frequency tonal chimes."""

    def __init__(
        self,
        sample_rate: int = 48000,
        frame_sec: float = 0.02,
        hop_sec: float = 0.01,
        refractory_sec: float = 1.5,
    ):
        if sample_rate < 12000:
            raise ValueError("sample_rate must be >= 12000 Hz to cover chime band")
        self.sample_rate = sample_rate
        self.frame_len = max(256, int(round(sample_rate * frame_sec)))
        self.hop_len = max(128, int(round(sample_rate * hop_sec)))
        self.refractory_sec = refractory_sec

        self._window = np.hanning(self.frame_len).astype(np.float32)
        freqs = np.fft.rfftfreq(self.frame_len, d=1.0 / sample_rate)
        self._chime_mask = (freqs >= 2200.0) & (freqs <= 4800.0)
        self._speech_mask = (freqs >= 300.0) & (freqs <= 1200.0)
        self._rumble_mask = (freqs >= 20.0) & (freqs <= 250.0)

        self._baseline_chime = 1e-6
        self._last_fire_sec = float("-inf")
        self._consec_hits = 0
        self._samples_seen = 0

    def process_chunk(self, mono_float: np.ndarray) -> list[AudioCueEvent]:
        """Process a 1D float32 mono chunk in [-1, 1] and return detected cue events."""
        x = np.asarray(mono_float, dtype=np.float32).reshape(-1)
        events: list[AudioCueEvent] = []
        n = len(x)
        pos = 0
        while pos + self.frame_len <= n:
            frame = x[pos : pos + self.frame_len] * self._window
            t_sec = (self._samples_seen + pos) / self.sample_rate
            ev = self._eval_frame(frame, t_sec)
            if ev is not None:
                events.append(ev)
            pos += self.hop_len
        self._samples_seen += pos
        return events

    def _eval_frame(self, windowed_frame: np.ndarray, t_sec: float) -> AudioCueEvent | None:
        rms = float(np.sqrt(np.mean(windowed_frame * windowed_frame)))
        if rms < 0.015:
            self._consec_hits = 0
            self._baseline_chime = 0.95 * self._baseline_chime + 0.05 * 1e-6
            return None

        mag2 = np.abs(np.fft.rfft(windowed_frame)) ** 2
        chime_bins = mag2[self._chime_mask]
        chime_energy = float(np.sum(chime_bins))
        speech_energy = float(np.sum(mag2[self._speech_mask])) + 1e-9
        rumble_energy = float(np.sum(mag2[self._rumble_mask])) + 1e-9

        # Spectral tonality inside the chime band: narrow chime has sharp peak vs flat noise.
        mean_bin = float(np.mean(chime_bins)) + 1e-9
        peak_bin = float(np.max(chime_bins))
        tonality = peak_bin / mean_bin

        ratio_speech = chime_energy / speech_energy
        ratio_rumble = chime_energy / rumble_energy
        onset_ratio = chime_energy / max(self._baseline_chime, 1e-6)

        is_candidate = (
            tonality >= 8.0
            and ratio_speech >= 1.5
            and ratio_rumble >= 2.0
            and onset_ratio >= 3.5
        )
        # Slow exponential baseline tracks steady tones so continuous tones stop triggering.
        self._baseline_chime = 0.92 * self._baseline_chime + 0.08 * chime_energy

        if is_candidate:
            self._consec_hits += 1
            if self._consec_hits >= 2 and (t_sec - self._last_fire_sec) >= self.refractory_sec:
                self._last_fire_sec = t_sec
                conf = min(0.99, 0.55 + 0.03 * min(tonality, 15.0))
                return AudioCueEvent("elimination", round(conf, 4), round(t_sec, 3))
        else:
            self._consec_hits = 0
        return None


def analyze_wav(path: Path) -> list[AudioCueEvent]:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())
    if sw != 2:
        raise ValueError("only 16-bit PCM WAV supported")
    pcm = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        pcm = pcm.reshape(-1, ch).mean(axis=1)
    det = AudioCueDetector(sample_rate=sr)
    return det.process_chunk(pcm)


def post_event(api_url: str, token: str, ev: AudioCueEvent) -> str:
    payload = json.dumps(
        {"type": ev.event_type, "confidence": ev.confidence, "source": "wasapi-audio"}
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{api_url.rstrip('/')}/event",
        data=payload,
        method="POST",
        headers={"X-LMGC-Token": token, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=1.0) as resp:
        return str(json.loads(resp.read().decode("utf-8") or "{}").get("decision", "?"))


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="OW2 WASAPI / WAV elimination chime cue detector")
    p.add_argument("--wav", help="Analyze an offline 16-bit PCM WAV file")
    p.add_argument("--live-wasapi", action="store_true", help="Listen to Windows WASAPI loopback (requires pyaudiowpatch)")
    p.add_argument("--api", default=os.environ.get("LMGC_API", DEFAULT_API))
    p.add_argument("--token", default=os.environ.get("LMGC_TOKEN", ""))
    p.add_argument("--post", action="store_true", help="POST offline WAV events to Companion API")
    args = p.parse_args(argv)

    if args.wav:
        events = analyze_wav(Path(args.wav))
        for ev in events:
            suffix = ""
            if args.post and args.token:
                suffix = f" -> {post_event(args.api, args.token, ev)}"
            print(f"t={ev.timestamp_sec:.2f}s {ev.event_type} conf={ev.confidence:.2f}{suffix}")
        print(f"Total cues: {len(events)}")
        return 0

    if args.live_wasapi:
        try:
            import pyaudiowpatch as pyaudio  # type: ignore
        except ImportError:
            print("Install pyaudiowpatch for live Windows WASAPI loopback: pip install pyaudiowpatch", file=sys.stderr)
            return 2
        if not args.token:
            print("Error: set LMGC_TOKEN or pass --token", file=sys.stderr)
            return 2
        pa = pyaudio.PyAudio()
        wasapi_info = pa.get_host_api_info_by_type(pyaudio.paWASAPI)
        default_speakers = pa.get_device_info_by_index(wasapi_info["defaultOutputDevice"])
        if not default_speakers.get("isLoopbackDevice"):
            for loopback in pa.get_loopback_device_info_generator():
                if default_speakers["name"] in loopback["name"]:
                    default_speakers = loopback
                    break
        sr = int(default_speakers["defaultSampleRate"])
        ch = int(default_speakers["maxInputChannels"])
        det = AudioCueDetector(sample_rate=sr)
        stream = pa.open(
            format=pyaudio.paInt16,
            channels=ch,
            rate=sr,
            frames_per_buffer=det.hop_len * 4,
            input=True,
            input_device_index=default_speakers["index"],
        )
        print(f"Listening on WASAPI loopback '{default_speakers['name']}' @ {sr} Hz")
        try:
            while True:
                data = stream.read(det.hop_len * 4, exception_on_overflow=False)
                pcm = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
                if ch > 1:
                    pcm = pcm.reshape(-1, ch).mean(axis=1)
                for ev in det.process_chunk(pcm):
                    print(f"{ev.event_type} ({ev.confidence:.2f}) -> {post_event(args.api, args.token, ev)}")
        finally:
            stream.stop_stream()
            stream.close()
            pa.terminate()

    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
