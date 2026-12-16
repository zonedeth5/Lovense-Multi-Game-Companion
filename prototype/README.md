# Prototype v0.1 — Desktop Bridge

A working, dependency-free (JDK 21+ only) Windows desktop app that turns game events into **safe, capped** Lovense pulses through Lovense Remote's local Game Mode API.

```
event sources ──► Governor (all safety rules) ──► Lovense LAN transport ──► Lovense Remote ──► toy
  • manual / hotkeys           ARM gate, caps, cooldown,        HTTPS /command
  • Screen Watch (template)    dedupe, queue 32, E-stop,        (or Dry run)
  • Local API  ◄── your DL screen model, AutoHotkey, Workshop-log tailer, audio detector…
```

## Quick start
```powershell
cd prototype
.\build.ps1 -Package        # compile + 16 tests + jar + build\app\LMGC\LMGC.exe
.\build\app\LMGC\LMGC.exe   # or: .\build.ps1 -Run
```
1. **Device tab** – starts in *Dry run*. Turn on Game Mode in Lovense Remote, untick Dry run, set host (PC Remote: `127-0-0-1.lovense.club:30010`; phone: the IP/port it shows), click **Apply + Check** (read-only `GetToys`).
2. Click **ARM**, then **Events → Fire test event**.
3. **YouTube / VOD & Deep Learning (Zero Overwatch Ban Risk)** – keep Overwatch 2 & Battle.net closed!
   - **Local Pulled Videos**: `dl/pull_public_gameplay.py` downloaded 5 public Overwatch 2 MP4 clips into `%USERPROFILE%\Downloads\ow2-public-gameplay\videos\`. Pick one in the **YouTube / VOD & DL** tab and click **Replay Selected MP4 -> Bridge (realtime)** to drive the 2-stage neural pipeline against real match footage.
   - **YouTube Browser Mode**: Pick a preset (e.g. `Leave 1st-Person POV`), click **1. Open YouTube Video in Browser**, press `F` for fullscreen (or pick a windowed box), and click **2. Start 2-Stage DL Watcher (YouTube)**.
   - **Engines**: `cascade` (project-authored `ow2_fast_detector.onnx` `282 KB / 6.3ms` pre-screen + YOLOv8s refinement + `ow2_row_semantics.onnx` 5-class classifier), `fast`, or `yolov8s`. `enemy_kill` routes to `death` (disabled by default) so enemy kills never falsely reward-vibrate.
4. **Screen Watch** – take an in-game screenshot while the elimination icon is on screen, *New rule from screenshot file…*, drag a box around it, start watching. Tune threshold from the live/peak scores. Play in borderless windowed.
5. **Integrations** – copy the token; point your deep-learning model at `POST http://127.0.0.1:47821/event` (see `integrations/lmgc_client.py`). `integrations/lmgc-hotkeys.ahk` gives a **global F12 E-stop** (avoid running AHK during live multiplayer matches).

## Safety (enforced in `Governor`, covered by tests)
| Rule | Value |
|---|---|
| Startup | DISARMED, no device traffic until the user clicks Check |
| Arm | requires a GetToys response < 30 s old with ≥ 1 toy |
| Level | clamped 1–5 (Lovense scale 0–20) |
| Duration | clamped 2–3 s, always finite (`timeSec`) |
| Cooldown / dedupe | 2 s global, 3 s per event type |
| Queue | 32 max |
| Fail-closed | health failure, stale health, command error, config change → DISARM |
| E-stop | Esc/F12 in-app, red button, `POST /estop`; bypasses queue, sends Stop twice |
| Exit | final Stop sent on close |
| Local API | 127.0.0.1 only, token header (blocks browser CSRF), 2 KB body cap; events still need ARM |

## Evidence status (honest)
| Claim | Status |
|---|---|
| Compiles with `-Xlint:all,-serial -Werror`, 19/19 tests pass (Windows, JDK 25 `--release 21`) | UNIT_TEST_VERIFIED |
| Wire format (`GetToys`, `Function Vibrate:N timeSec`, `Stop`, `X-platform`) against a fake Remote | UNIT_TEST_VERIFIED |
| Packaged `LMGC.exe` launches; `/status`, `/event` (→ DISARMED), `/estop`, 401 without token | INTEGRATION_VERIFIED (local smoke) |
| End-to-end 45-frame OW2 ONNX replay → ARMED `Governor` (`DryRunTransport`: 64 boxes, 13 events → `3 ACCEPTED / 9 DUPLICATE / 1 LOW_CONFIDENCE`, 3 `Vibrate` calls) | INTEGRATION_VERIFIED (local replay) |
| Project-authored `Ow2FastKillfeedDetector` (`282 KB` ONNX) on held-out 45-image `test` split: `F1=0.928` (`P=0.9062`, `R=0.9508`), `p50=6.27 ms` CPU (25.8× faster than 44.3 MB `killfeed.onnx` `161.90 ms`) | BENCHMARKED |
| Project-authored `Ow2RowSemanticsNet` (`571 KB` CoordConv CNN) on visually verified 168-crop `test` split: `95.24%` accuracy (`macro_f1=0.8638`), `0.25 ms` CPU | BENCHMARKED |
| Batch 2-stage DL scan across 5 pulled OW2 MP4s (`1,727` sampled frames, `0` false positives on 449 trailer frames) + E2E replay (`ow2_match_clip_01_full.mp4` → `Vibrate:3/2s`, `Vibrate:4/2s`, `Vibrate:3/2s`; `ow2_match_clip_03_hdrnr.mp4` `enemy_kill -> death -> MAPPING_DISABLED`) | INTEGRATION_VERIFIED |
| Live YouTube oEmbed metadata check (`xN0W05hOtao`) | VERIFIED |
| Real Lovense Remote + real toy | **NOT_ESTABLISHED** – needs your hardware |
| Screen-watch accuracy in a real Overwatch 2 match | **NOT_ESTABLISHED** – needs your screenshots/tuning |

## Layout
- `src/lmgc/` – `App` (Swing UI), `CoreDomainBridge`, `Governor`, `LovenseLanTransport`, `DryRunTransport`, `ScreenWatcher`, `TemplateDetector`, `LocalEventServer`, `Config`, `EventMapping`, `GameEvent`
- `src/domain/command/` – `TrustedUiGrantIssuer` (bridges to `../src/main/java/domain/command/` safety core)
- `test/lmgc/AllTests.java` – dependency-free Java test runner
- `dl/` – `models.py` (`Ow2FastKillfeedDetector`, `Ow2RowSemanticsNet`), `train_pipeline.py`, `label_semantics.py`, `pull_public_gameplay.py`, `ow2_dl_pipeline.py`, `verified_test_row_labels.json`, `BENCHMARK_RESULTS.json`
- `integrations/` – `ow2_youtube_vod_runner.py` (YouTube browser & local MP4 VOD runner), `ow2_onnx_screen_watcher.py` (YOLOv8 ONNX killfeed worker), `lmgc_client.py`, `lmgc-hotkeys.ahk`
- `LEDGERS.md` – OMNI-SYNTH Ω Claim, Decision, and Verification Ledgers + State Serialization
- Config / rules / templates: `%APPDATA%\LMGC\`

See `../docs/PROTOTYPE_PLAN.md` for telemetry hypotheses and parallel `exp/*` experiment branches.
