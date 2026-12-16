# Lovense Multi-Game Companion — Prototype v0.1 Architecture & Telemetry Plan

## 1. Unified Architecture (Cross-Repo Synthesis)

This prototype unifies validated components across your repositories non-destructively on `prototype/v0.1-desktop-bridge` without altering `main` or `community-development`:

1. **Core Command Safety Domain (`src/main/java/domain/...`)**:
   - Directly linked and compiled into `LMGC.exe`: `CommandAdmissionService`, `CommandAdmissionQueue` (capacity 32, `FUNCTION_STOP` preemption), `StopTargetValidator` (toy-ID snapshot binding & staleness), `AuthorizationGrantValidator` (single-use SHA-256 bound grants), `CommandDispatchGate`, `SessionUncertaintyLatch`, and `SessionRecoveryCoordinator`.
2. **Hardened Lovense LAN Transport (`prototype/src/lmgc/LovenseLanTransport.java`)**:
   - Incorporates lessons from `zonedeth5/AI_workspace` (`endpoint_config.py` / Cycle 17): restricts socket destinations to loopback or RFC1918 private IPv4 (plus `<ip-dashed>.lovense.club` for TLS SAN validation), disables redirects and system proxies, preserves strict JVM TLS verification, and clarifies mobile **SSL Port** vs HTTP Port setup.
   - Incorporates `GetToys` read-only preflight and `X-platform` header conventions from `LovenseChromaBridge.py` v6, while **permanently abandoning Razer Chroma**.
3. **Desktop UI & Loopback Event API (`App.java`, `LocalEventServer.java`, `Governor.java`)**:
   - Starts `DISARMED` with `DryRunTransport` enabled by default.
   - Exposes `POST http://127.0.0.1:47821/event`, `POST /estop`, and `GET /status` behind `X-LMGC-Token` so external deep-learning models, hotkeys, audio detectors, or log tailers remain decoupled from device safety logic.
   - Emergency Stop (`Esc`, `F12`, red button, `POST /estop`, or global AutoHotkey `F12`) bypasses the event queue, disarms, preempts pending activations, and transmits `Stop` twice.
4. **Deep-Learning Screen Watcher (`prototype/integrations/ow2_onnx_screen_watcher.py`)**:
   - Runs `tnguyen2002/overwatch2-killfeed-detector` (`killfeed.onnx`, YOLOv8s 640×640) via `onnxruntime` on the top-right 16:9 killfeed band using pixels-only GDI capture (`PIL.ImageGrab`) at `BELOW_NORMAL_PRIORITY_CLASS`, with rising-edge hysteresis and zero game process inspection or BattleTag OCR.

---

## 2. Overwatch 2 Safe Telemetry Hypotheses (Parallel Experiment Branches)

| ID | Branch | Mechanism | Anti-Cheat / Process Safety | Key Advantage | Honest Limitation |
|---|---|---|---|---|---|
| **H1 (Primary)** | `prototype/v0.1-desktop-bridge` | External ONNX YOLOv8 killfeed detector + Java template watcher fallback | Pixels only (`ImageGrab` / `Robot`); zero game process/memory/hook access | Works in Quick Play, Competitive, Replay, and VODs; already benchmarked (`F1 = 0.9449`) | Visual-only killfeed row does not distinguish *your* kill from a teammate's kill without self-attribution cues |
| **H2** | `exp/ow2-workshop-log-tailer` | Overwatch 2 Workshop `Log To Inspector("LMGC:...")` tailing `Documents\Overwatch\Logs\Overwatch.log` | Reads a user-owned log file with Windows shared-read flags (`_SH_DENYNO`) | 100% deterministic zero-false-positive telemetry for Workshop / Custom Games / Aim Trainers | Standard Quick Play & Competitive do not run custom Workshop rules |
| **H3** | `exp/ow2-wasapi-audio-cues` | Windows WASAPI loopback spectral/transient matched detector for OW2 elimination chime & hitmarkers | Audio loopback capture only; zero game process interaction | Immune to visual occlusion/flashbangs; directly solves **self-attribution** (chime plays only on your own eliminations/assists) | Loud voice chat or overlapping ult audio can lower SNR without gating |
| **H4** | `exp/multimodal-conformal-fusion` | Late decision fusion of H1 (vision) + H3 (audio) using `timestamp_alignment.py` & `mask_conditional_conformal.py` + OMNI-SYNTH Ω $E_l - R_l > 0$ check | Pure signal-level math on normalized event streams | Calibrated abstention (`UNKNOWN` on conflict) + formal check that audio adds net mutual information over vision alone | Requires paired labeled match clips before live threshold calibration |
| **H5** | `exp/windows-graphics-capture-roi` | ROI pixel-delta & dHash change gate before running ONNX inference | Pixels only; skips redundant neural inference on static HUD frames | Cuts idle CPU/GPU usage dramatically when the killfeed region has not changed | Threshold must ignore subtle background translucency drift behind the HUD |

---

## 3. Explicitly Rejected Approaches

- **Razer Chroma RGB Bridge (`LovenseChromaBridge v6`)**: Abandoned by user in favor of dedicated screen-watching deep learning models. Preserved as `REJECTED_ABANDONED` in `prototype/LEDGERS.md` for provenance.
- **Process Memory Reading / DLL Injection / DirectX Hooks / Packet Sniffing**: Permanently prohibited by `docs/SAFETY.md` and anti-cheat boundaries.
- **BattleTag / Player-Name OCR**: Disabled by default to prevent collecting other players' identifiers.
- **Unapproved Live Overwolf GEP Integration**: Remains `BLOCKED` pending `OW2-POL-002` (Blizzard written response).
