"""Clean-room offline Unreal Engine / Fortnite `.replay` container parser.

Parses the outer LocalFileNetworkReplayStreaming container (`0x1CA2E27F`) using
pure Python stdlib (`struct`, `dataclasses`) to extract plaintext `Event` chunk
envelopes (`Id`, `Group`, `Metadata`, `Time1`, `Time2`) for offline ground-truth
auto-labeling without decrypting payload bytes or touching any game process.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


FILE_MAGIC = 0x1CA2E27F
CHUNK_HEADER = 0
CHUNK_REPLAY_DATA = 1
CHUNK_CHECKPOINT = 2
CHUNK_EVENT = 3
CHUNK_UNKNOWN = 0xFFFFFFFF

VER_COMPRESSION = 2
VER_RECORDING_TIMESTAMP = 3
VER_STREAM_CHUNK_TIMES = 4
VER_ENCRYPTION = 6
VER_CUSTOM_VERSIONS = 7


class ReplayParseError(ValueError):
    """Raised when a `.replay` buffer is truncated, malformed, or has bad magic."""


@dataclass(frozen=True)
class ReplayEventEnvelope:
    chunk_index: int
    event_id: str
    group: str
    metadata: str
    time1_ms: int
    time2_ms: int
    data_size_bytes: int


@dataclass
class ReplayHeaderSummary:
    file_version: int
    length_in_ms: int
    network_version: int
    changelist: int
    friendly_name: str
    is_live: bool
    timestamp_ticks: int = 0
    compressed: bool = False
    encrypted: bool = False
    events: list[ReplayEventEnvelope] = field(default_factory=list)
    chunk_counts: dict[int, int] = field(default_factory=dict)


class _BinaryReader:
    def __init__(self, data: bytes) -> None:
        self._buf = memoryview(data)
        self.pos = 0
        self.size = len(data)

    def remaining(self) -> int:
        return self.size - self.pos

    def read_bytes(self, n: int) -> bytes:
        if n < 0 or self.pos + n > self.size:
            raise ReplayParseError(f"Truncated replay: need {n} bytes at offset {self.pos}/{self.size}")
        out = bytes(self._buf[self.pos : self.pos + n])
        self.pos += n
        return out

    def skip(self, n: int) -> None:
        if n < 0 or self.pos + n > self.size:
            raise ReplayParseError(f"Invalid skip {n} bytes at offset {self.pos}/{self.size}")
        self.pos += n

    def u32(self) -> int:
        return struct.unpack("<I", self.read_bytes(4))[0]

    def i32(self) -> int:
        return struct.unpack("<i", self.read_bytes(4))[0]

    def i64(self) -> int:
        return struct.unpack("<q", self.read_bytes(8))[0]

    def fstring(self, max_bytes: int = 65_536) -> str:
        length = self.i32()
        if length == 0:
            return ""
        if length > 0:
            if length > max_bytes:
                raise ReplayParseError(f"FString exceeds max_bytes: {length}")
            raw = self.read_bytes(length)
            return raw.rstrip(b"\x00").decode("utf-8", errors="replace")
        char_count = -length
        byte_len = char_count * 2
        if byte_len > max_bytes:
            raise ReplayParseError(f"UTF-16 FString exceeds max_bytes: {byte_len}")
        raw = self.read_bytes(byte_len)
        return raw.decode("utf-16-le", errors="replace").rstrip("\x00")


def _pack_fstring(text: str, *, utf16: bool = False) -> bytes:
    if not text:
        return struct.pack("<i", 0)
    if utf16:
        raw = (text + "\x00").encode("utf-16-le")
        return struct.pack("<i", -(len(raw) // 2)) + raw
    raw = text.encode("utf-8") + b"\x00"
    return struct.pack("<i", len(raw)) + raw


def build_synthetic_replay_bytes(
    *,
    friendly_name: str = "Fortnite_Match_Test",
    length_in_ms: int = 120_000,
    encrypted: bool = True,
    events: list[tuple[str, str, str, int, int]] | None = None,
    utf16_strings: bool = False,
) -> bytes:
    """Build a valid v7 UE `.replay` binary buffer for unit tests and simulation."""
    parts: list[bytes] = []
    parts.append(struct.pack("<II", FILE_MAGIC, VER_CUSTOM_VERSIONS))
    # CustomVersionContainer: 1 entry (16B GUID + 4B int32 version)
    guid_bytes = struct.pack("<4I", 0x95A4F03E, 0x7E0B49E4, 0xBA43D356, 0x94FF87D9)
    parts.append(struct.pack("<i", 1) + guid_bytes + struct.pack("<i", VER_CUSTOM_VERSIONS))
    parts.append(struct.pack("<iII", length_in_ms, 21, 999999))
    parts.append(_pack_fstring(friendly_name, utf16=utf16_strings))
    parts.append(struct.pack("<I", 0))  # IsLive = false
    parts.append(struct.pack("<q", 638000000000000000))  # Timestamp
    parts.append(struct.pack("<I", 1))  # Compressed
    enc_key = b"\xAA" * 16 if encrypted else b""
    parts.append(struct.pack("<Ii", 1 if encrypted else 0, len(enc_key)) + enc_key)

    for ev_id, grp, meta, t1, t2 in (events or []):
        payload = b"\x01\x02\x03\x04"
        inner = (
            _pack_fstring(ev_id, utf16=utf16_strings)
            + _pack_fstring(grp, utf16=utf16_strings)
            + _pack_fstring(meta, utf16=utf16_strings)
            + struct.pack("<IIi", t1, t2, len(payload))
            + payload
        )
        parts.append(struct.pack("<Ii", CHUNK_EVENT, len(inner)) + inner)
    return b"".join(parts)


def parse_replay_bytes(data: bytes) -> ReplayHeaderSummary:
    """Parse outer UE `.replay` header and plaintext `Event` envelopes."""
    r = _BinaryReader(data)
    magic = r.u32()
    if magic != FILE_MAGIC:
        raise ReplayParseError(f"Bad replay magic: 0x{magic:08X} (expected 0x{FILE_MAGIC:08X})")
    file_ver = r.u32()

    replay_ver = file_ver
    if file_ver >= VER_CUSTOM_VERSIONS:
        cv_count = r.i32()
        if cv_count < 0 or cv_count > 1024:
            raise ReplayParseError(f"Invalid CustomVersion count: {cv_count}")
        for _ in range(cv_count):
            guid = r.read_bytes(16)
            ver = r.i32()
            g_words = struct.unpack("<4I", guid)
            if g_words == (0x95A4F03E, 0x7E0B49E4, 0xBA43D356, 0x94FF87D9):
                replay_ver = ver

    length_ms = r.i32()
    net_ver = r.u32()
    changelist = r.u32()
    friendly_name = r.fstring().strip()
    is_live = r.u32() != 0
    ts_ticks = r.i64() if replay_ver >= VER_RECORDING_TIMESTAMP else 0
    compressed = (r.u32() != 0) if replay_ver >= VER_COMPRESSION else False
    encrypted = False
    if replay_ver >= VER_ENCRYPTION:
        encrypted = r.u32() != 0
        key_len = r.i32()
        if key_len < 0 or key_len > 4096:
            raise ReplayParseError(f"Invalid encryption key size: {key_len}")
        r.skip(key_len)

    summary = ReplayHeaderSummary(
        file_version=replay_ver,
        length_in_ms=length_ms,
        network_version=net_ver,
        changelist=changelist,
        friendly_name=friendly_name,
        is_live=is_live,
        timestamp_ticks=ts_ticks,
        compressed=compressed,
        encrypted=encrypted,
    )

    chunk_idx = 0
    while r.remaining() > 0:
        ctype = r.u32()
        csize = r.i32()
        if csize < 0 or csize > r.remaining():
            raise ReplayParseError(f"Invalid chunk size {csize} at chunk {chunk_idx}")
        summary.chunk_counts[ctype] = summary.chunk_counts.get(ctype, 0) + 1
        chunk_end = r.pos + csize

        if ctype == CHUNK_EVENT:
            ev_id = r.fstring()
            grp = r.fstring()
            meta = r.fstring()
            t1 = r.u32()
            t2 = r.u32()
            ev_data_sz = r.i32()
            if ev_data_sz < 0 or (r.pos + ev_data_sz) > chunk_end:
                raise ReplayParseError(f"Invalid event payload size {ev_data_sz} in chunk {chunk_idx}")
            summary.events.append(
                ReplayEventEnvelope(
                    chunk_index=chunk_idx,
                    event_id=ev_id,
                    group=grp,
                    metadata=meta,
                    time1_ms=t1,
                    time2_ms=t2,
                    data_size_bytes=ev_data_sz,
                )
            )
        r.pos = chunk_end
        chunk_idx += 1

    return summary


def parse_replay_file(path: Path) -> ReplayHeaderSummary:
    return parse_replay_bytes(Path(path).read_bytes())


def replay_events_to_lmgc_cues(summary: ReplayHeaderSummary) -> list[dict[str, Any]]:
    """Map parsed UE/Fortnite replay event envelopes to normalized LMGC cue dicts."""
    cues: list[dict[str, Any]] = []
    for ev in summary.events:
        blob = f"{ev.group} {ev.metadata}".lower()
        if "victory" in blob or "win" in blob:
            etype = "victory"
        elif "shield" in blob and ("break" in blob or "crack" in blob):
            etype = "shield_crack"
        elif "knock" in blob or "dbno" in blob:
            etype = "knocked"
        elif "elim" in blob or "kill" in blob:
            etype = "elimination"
        else:
            continue
        t_sec = round(ev.time1_ms / 1000.0, 4)
        cues.append(
            {
                "video_time_sec": t_sec,
                "pts": int(round(t_sec * 90_000)),
                "event_type": etype,
                "confidence": 1.0,
                "source": "ue_replay_offline",
                "replay_group": ev.group,
                "replay_metadata": ev.metadata,
            }
        )
    cues.sort(key=lambda c: c["video_time_sec"])
    return cues
