# Clean-Room Unreal Engine `.replay` & Peripheral Cueing Specifications

> **License & Clean-Room Boundary Notice**
> The specifications below were derived from read-only inspection of `EpicGames/UnrealEngine`, `EpicGames/LogiLed`, `EpicGames/PhilipsHue`, and `EpicGames/MotionCueingInterface` under the user's authorized `EpicGames` GitHub organization membership. **No Epic Games C++ source code is copied or distributed in this repository.** All Python and Java implementations (`fortnite_replay_parser.py`, `game_profiles.py`, `App.java`) are 100% clean-room implementations written from these wire-format specifications.

---

## 1. UE `LocalFileNetworkReplayStreaming` Binary Container Specification

- **File Magic (`uint32` LE)**: `0x1CA2E27F`
- **File Version (`uint32` LE)**: `FLocalFileReplayCustomVersion` (`CustomVersions = 7`, `LOCAL_FILE_REPLAY_GUID = (0x95A4F03E, 0x7E0B49E4, 0xBA43D356, 0x94FF87D9)`).
- **Custom Version Container (when `FileVersion >= 7`)**:
  - `count (int32 LE)`, followed by `count` entries of `(16-byte GUID, int32 Version)`.
- **Summary Header**:
  - `LengthInMS (int32 LE)`
  - `NetworkVersion (uint32 LE)`
  - `Changelist (uint32 LE)`
  - `FriendlyName (FString)` — `int32 len`: if `len >= 0`, `len` UTF-8/ASCII bytes (including NUL); if `len < 0`, `(-len) * 2` UTF-16LE bytes (including NUL).
  - `IsLive (uint32 LE)` (`!= 0`)
  - `Timestamp (int64 LE)` (when `version >= 3`, `RecordingTimestamp`)
  - `Compressed (uint32 LE)` (when `version >= 2`, `CompressionSupport`)
  - `Encrypted (uint32 LE)` + `EncryptionKey (int32 len + bytes, 0..4096)` (when `version >= 6`, `EncryptionSupport`)
- **Chunk Stream** (repeats until EOF):
  - `ChunkType (uint32 LE)`: `0 = Header`, `1 = ReplayData`, `2 = Checkpoint`, `3 = Event`, `0xFFFFFFFF = Unknown`
  - `SizeInBytes (int32 LE)`
  - **Key Architectural Finding for Offline Auto-Labeling**:
    For `ChunkType == 3 (Event)`, the outer container serializes `Id (FString)`, `Group (FString)`, `Metadata (FString)`, `Time1 (uint32 ms)`, `Time2 (uint32 ms)`, and `EventDataSizeInBytes (int32)` **in plaintext** before the opaque `EventData` payload bytes. This allows offline millisecond-accurate extraction of eliminations, knocks, shield breaks, and Victory Royales without touching encrypted payload bytes or game memory.

---

## 2. Epic Peripheral & Motion Cueing Patterns (`LogiLed`, `PhilipsHue`, `MotionCueingInterface`)

- **Event-Driven Envelope Primitives**: Epic's `LogiLedBlueprintLibrary` separates continuous curve-driven lighting (`SetLightingCurve`), transient flashes (`FlashLighting` with `Duration` + `Interval`), and state-preserving pulse transitions (`PulseLighting`).
- **LMGC Mapping**: Mirrors our separation between **discrete transient cues** (`elimination`, `shield_crack`, `crit_hit`) and **continuous causal trajectory envelopes** (`predictive_envelope_5hz` in `_cue_sheet.json`), while keeping all hardware actuation bounded inside `Governor` (`1..5` level, `2..3s` duration, `2s` global cooldown, E-stop).
