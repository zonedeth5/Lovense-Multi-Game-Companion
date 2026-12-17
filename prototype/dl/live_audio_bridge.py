"""Live & offline audio-visual conformal fusion bridge for LocalEventServer.

CI-safe: only stdlib + NumPy are imported at top level. Live audio capture
backends (`sounddevice` or `pyaudiowpatch`) are lazy-imported only when
`--live` is requested. Offline `--wav-file` mode runs with zero extra deps.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import numpy as np

try:
    from prototype.dl.audio_precursors import (
        extract_audio_transient_features,
        load_wav_mono_float,
    )
except ImportError:
    from audio_precursors import (  # type: ignore[no-redef]
        extract_audio_transient_features,
        load_wav_mono_float,
    )

DEFAULT_API = "http://127.0.0.1:47821"


@dataclass(frozen=True)
class FusedEvent:
    """An acoustic or audio-visual fused game event ready for LocalEventServer."""

    timestamp_sec: float
    event_type: str
    confidence: float
    source: str
    visual_aligned: bool
    features: dict[str, float]

    def to_dict(self) -> dict[str, object]:
        return {
            "timestamp_sec": round(self.timestamp_sec, 4),
            "type": self.event_type,
            "confidence": round(self.confidence, 4),
            "source": self.source,
            "visual_aligned": self.visual_aligned,
            "features": self.features,
        }


class AudioVisualConformalFuser:
    """Fuses acoustic transient bursts with optional visual event timestamps.

    Detects metallic headshot/elimination chimes (`dink_band_ratio`, 2.2-6.5 kHz)
    and shield-crack transients (`shatter_band_ratio`, 0.8-2.2 kHz), applies
    sliding-window refractory cooldown gating, and boosts confidence (promoting
    `crit_hit` to `elimination`) when temporally aligned with a visual event.
    """

    def __init__(
        self,
        dink_threshold: float = 0.45,
        shatter_threshold: float = 0.45,
        min_rms: float = 0.02,
        min_crest: float = 1.2,
        refractory_sec: float = 0.35,
        visual_window_sec: float = 0.5,
        visual_boost: float = 0.18,
        base_confidence: float = 0.65,
    ) -> None:
        if refractory_sec < 0.0:
            raise ValueError("refractory_sec must be >= 0")
        if visual_window_sec < 0.0:
            raise ValueError("visual_window_sec must be >= 0")
        self.dink_threshold = float(dink_threshold)
        self.shatter_threshold = float(shatter_threshold)
        self.min_rms = float(min_rms)
        self.min_crest = float(min_crest)
        self.refractory_sec = float(refractory_sec)
        self.visual_window_sec = float(visual_window_sec)
        self.visual_boost = float(visual_boost)
        self.base_confidence = float(base_confidence)

        self._last_fire_by_type: dict[str, float] = {}
        self._visual_events: list[tuple[float, float]] = []

    def register_visual_event(
        self,
        timestamp_sec: float,
        confidence: float = 0.8,
    ) -> None:
        """Record a visual detector timestamp for multimodal conformal fusion."""
        ts = float(timestamp_sec)
        conf = max(0.0, min(1.0, float(confidence)))
        self._visual_events.append((ts, conf))
        cutoff = ts - max(5.0, self.visual_window_sec * 4.0)
        self._visual_events = [
            item for item in self._visual_events if item[0] >= cutoff
        ]

    def _has_visual_alignment(
        self,
        timestamp_sec: float,
        visual_timestamps: Sequence[float] | None = None,
    ) -> bool:
        for v_ts, _ in self._visual_events:
            if abs(timestamp_sec - v_ts) <= self.visual_window_sec:
                return True
        if visual_timestamps:
            for v_ts in visual_timestamps:
                if abs(timestamp_sec - float(v_ts)) <= self.visual_window_sec:
                    return True
        return False

    def process_chunk(
        self,
        pcm_mono: np.ndarray,
        sample_rate: int,
        timestamp_sec: float,
        visual_timestamps: Sequence[float] | None = None,
    ) -> FusedEvent | None:
        """Evaluate a mono PCM chunk and return a FusedEvent if triggered."""
        feats = extract_audio_transient_features(pcm_mono, sample_rate)
        if (
            feats["rms_energy"] < self.min_rms
            or feats["transient_crest_factor"] < self.min_crest
        ):
            return None

        dink = feats["dink_band_ratio"]
        shatter = feats["shatter_band_ratio"]

        if dink >= self.dink_threshold and dink >= shatter:
            event_type = "crit_hit"
            band_score = dink
        elif shatter >= self.shatter_threshold:
            event_type = "shield_crack"
            band_score = shatter
        else:
            return None

        visual_aligned = self._has_visual_alignment(timestamp_sec, visual_timestamps)
        confidence = self.base_confidence + 0.20 * min(1.0, band_score)
        source = "audio-transient"

        if visual_aligned:
            confidence = min(0.99, confidence + self.visual_boost)
            source = "audio-visual-fused"
            if event_type == "crit_hit":
                event_type = "elimination"

        confidence = round(max(0.0, min(0.99, confidence)), 4)

        last_ts = self._last_fire_by_type.get(event_type, float("-inf"))
        if (timestamp_sec - last_ts) < self.refractory_sec:
            return None

        self._last_fire_by_type[event_type] = timestamp_sec
        return FusedEvent(
            timestamp_sec=float(timestamp_sec),
            event_type=event_type,
            confidence=confidence,
            source=source,
            visual_aligned=visual_aligned,
            features=feats,
        )


def post_event(
    api_url: str,
    token: str,
    confidence: float,
    event_type: str = "elimination",
    source: str = "audio-visual-fused",
) -> str:
    """POST a fused event to LocalEventServer (`POST /event`)."""
    payload = json.dumps(
        {
            "type": event_type,
            "confidence": round(float(confidence), 4),
            "source": source,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{api_url.rstrip('/')}/event",
        data=payload,
        method="POST",
        headers={"X-LMGC-Token": token, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=1.0) as resp:
        body = json.loads(resp.read().decode("utf-8") or "{}")
        return str(body.get("decision", "?"))


def process_wav_file(
    wav_path: Path,
    fuser: AudioVisualConformalFuser,
    window_ms: float = 200.0,
    hop_ms: float = 100.0,
    visual_timestamps: Sequence[float] | None = None,
) -> list[FusedEvent]:
    """Run sliding-window transient detection over an offline WAV file."""
    pcm, sr = load_wav_mono_float(wav_path)
    win_samples = max(64, int(round(sr * (window_ms / 1000.0))))
    hop_samples = max(1, int(round(sr * (hop_ms / 1000.0))))

    events: list[FusedEvent] = []
    if pcm.size == 0:
        return events

    if pcm.size < win_samples:
        ev = fuser.process_chunk(pcm, sr, 0.0, visual_timestamps=visual_timestamps)
        if ev is not None:
            events.append(ev)
        return events

    for start in range(0, pcm.size - win_samples + 1, hop_samples):
        chunk = pcm[start : start + win_samples]
        ts = start / float(sr)
        ev = fuser.process_chunk(chunk, sr, ts, visual_timestamps=visual_timestamps)
        if ev is not None:
            events.append(ev)
    return events


def run_live_capture(
    fuser: AudioVisualConformalFuser,
    api_url: str,
    token: str,
    dry_run: bool = False,
    sample_rate: int = 44_100,
    window_ms: float = 200.0,
    duration_sec: float | None = None,
) -> int:
    """Capture live audio chunks using lazy-imported sounddevice or pyaudiowpatch."""
    sd = None
    pyaudio = None
    try:
        import sounddevice as _sd  # type: ignore[import-not-found]

        sd = _sd
    except ImportError:
        try:
            import pyaudiowpatch as _pyaudio  # type: ignore[import-not-found]

            pyaudio = _pyaudio
        except ImportError as exc:
            raise RuntimeError(
                "Live audio capture requires 'sounddevice' or 'pyaudiowpatch'. "
                "Install one of them or use --wav-file for offline mode."
            ) from exc

    block_samples = max(64, int(round(sample_rate * (window_ms / 1000.0))))
    start_time = time.monotonic()
    emitted = 0

    def _handle_chunk(mono: np.ndarray) -> None:
        nonlocal emitted
        now = time.monotonic() - start_time
        ev = fuser.process_chunk(mono, sample_rate, now)
        if ev is None:
            return
        emitted += 1
        if dry_run:
            print(json.dumps(ev.to_dict()), flush=True)
        else:
            post_event(api_url, token, ev.confidence, ev.event_type, ev.source)

    if sd is not None:
        with sd.InputStream(
            samplerate=sample_rate, channels=1, dtype="float32", blocksize=block_samples
        ) as stream:
            while duration_sec is None or (time.monotonic() - start_time) < duration_sec:
                frames, _ = stream.read(block_samples)
                _handle_chunk(np.asarray(frames, dtype=np.float32).ravel())
    else:
        assert pyaudio is not None
        pa = pyaudio.PyAudio()
        try:
            stream = pa.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=sample_rate,
                input=True,
                frames_per_buffer=block_samples,
            )
            try:
                while (
                    duration_sec is None
                    or (time.monotonic() - start_time) < duration_sec
                ):
                    raw = stream.read(block_samples, exception_on_overflow=False)
                    mono = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
                    _handle_chunk(mono)
            finally:
                stream.stop_stream()
                stream.close()
        finally:
            pa.terminate()

    return emitted


def _parse_visual_timestamps(raw: str | None) -> list[float]:
    if not raw:
        return []
    return [float(tok.strip()) for tok in raw.split(",") if tok.strip()]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Audio-visual conformal fusion bridge for LocalEventServer."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--wav-file", type=Path, help="Offline WAV file to analyze.")
    mode.add_argument("--live", action="store_true", help="Capture live desktop audio.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Emit events as JSONL to stdout instead of POSTing to LocalEventServer.",
    )
    parser.add_argument("--api-url", default=DEFAULT_API, help="LocalEventServer base URL.")
    parser.add_argument(
        "--token",
        default=os.environ.get("LMGC_TOKEN", ""),
        help="X-LMGC-Token header value (defaults to LMGC_TOKEN env var).",
    )
    parser.add_argument("--window-ms", type=float, default=200.0, help="Analysis window in ms.")
    parser.add_argument("--hop-ms", type=float, default=100.0, help="Sliding hop in ms.")
    parser.add_argument(
        "--refractory-sec",
        type=float,
        default=0.35,
        help="Per-event-type refractory cooldown in seconds.",
    )
    parser.add_argument(
        "--visual-timestamps",
        default=None,
        help="Optional comma-separated visual event timestamps (seconds) for offline fusion.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    fuser = AudioVisualConformalFuser(refractory_sec=args.refractory_sec)

    if args.wav_file is not None:
        vis_ts = _parse_visual_timestamps(args.visual_timestamps)
        events = process_wav_file(
            args.wav_file,
            fuser=fuser,
            window_ms=args.window_ms,
            hop_ms=args.hop_ms,
            visual_timestamps=vis_ts,
        )
        for ev in events:
            if args.dry_run:
                print(json.dumps(ev.to_dict()), flush=True)
            else:
                decision = post_event(
                    args.api_url,
                    args.token,
                    ev.confidence,
                    event_type=ev.event_type,
                    source=ev.source,
                )
                print(
                    json.dumps({**ev.to_dict(), "decision": decision}),
                    flush=True,
                )
        return 0

    run_live_capture(
        fuser=fuser,
        api_url=args.api_url,
        token=args.token,
        dry_run=args.dry_run,
        window_ms=args.window_ms,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
