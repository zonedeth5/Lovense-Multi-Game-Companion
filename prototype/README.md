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
   - **Local Pulled Videos**: `dl/pull_public_gameplay.py` downloaded 9 public Overwatch 2 MP4 clips into `%USERPROFILE%\Downloads\ow2-public-gameplay\videos\`. Pick one in the **YouTube / VOD & DL** tab and click **Replay Selected MP4 -> Bridge (realtime)** to drive the 2-stage neural pipeline + HUD telemetry hooks against real match footage.
   - **One-Click Ingest, Chop & Process**: Click **One-Click Ingest, Chop & Process** (or **Add Video Files/Folder & Chop...**) in the **YouTube / VOD & DL** tab (or run `dl/ingest_and_chop.py`). It deduplicates sources by SHA-256 across all **14 pulled public OW2 MP4s**, runs half-open `[start_pts, end_pts)` virtual temporal chunks with immutable Section-11 manifests and a `50 GB` working-storage cap (`dl/chunk_decision_model.py`), cuts high-novelty highlight clips + normalized haptic cue sheets enriched with `predictive_envelope_5hz` trajectories into `clips/`, optionally harvests training crops into `harvested_crops/`, and renders annotated `_processed.mp4` videos into `processed_videos/`.
   - **Predictive Experience Envelope Policy (`train_policy`)**: `dl/train_envelope_policy.py` distills a privileged lookahead oracle teacher (Stevens' power-law linearization + Pacinian habituation contrast troughs) into a flattened causal dilated TCN (`ow2_predictive_envelope_policy.onnx`, `222 KB`, `0.15 ms` CPU) calibrated with split CQR (`dl/experience_envelope_policy.py`). See `../docs/PREDICTIVE_ENVELOPE_LITERATURE.md`.
   - **YouTube Browser Mode**: Pick a preset (e.g. `Leave 1st-Person POV`), click **1. Open YouTube Video in Browser**, press `F` for fullscreen (or pick a windowed box), and click **2. Start 2-Stage DL Watcher (YouTube)**.
   - **Engines & Hooks**: `cascade` (project-authored `ow2_fast_detector.onnx` `282 KB / 6.3ms` pre-screen + YOLOv8s refinement + `ow2_row_semantics.onnx` 5-class classifier), `fast`, or `yolov8s`, paired with 6 pixels-only HUD hooks in `dl/hud_hooks.py` (`self_elim_banner`, `ultimate_meter` -> `ult_ready` + `ultimate`, `multikill_combo`, `on_fire_portrait`, `low_health_warning`, `overtime_objective`) and a plugin drop-in folder `dl/hooks_custom/` (`example_user_hook.py`). `enemy_kill`, `death`, `low_health`, and `overtime` default to disabled in `EventMapping.defaults()` so only positive/user-chosen events pulse.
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
| Python unit tests (`integrations/` + `dl/`): 35/35 pass (`test_fortnite_replay_parser.py`, `test_game_profiles.py`, `test_experience_envelope_policy.py`, `test_chunk_decision_model.py`, `test_hud_hooks.py`, `test_ow2_dl_pipeline.py`, `test_ow2_onnx_screen_watcher.py`, `test_ow2_youtube_vod_runner.py`) | UNIT_TEST_VERIFIED |
| Clean-room UE `.replay` parser (`fortnite_replay_parser.py`) + Multi-game Fortnite HUD profile (`game_profiles.py`, `fortnite_predictive_envelope_policy.onnx` `222 KB`, `0.1589 ms` CPU, `3.81e-06` parity) | BENCHMARKED |
| Project-authored `Ow2CausalEnvelopePolicyNet` (`222 KB` ONNX, `0.1503 ms` CPU, `5.72e-06` parity) on held-out 3-video test split: `envelope_mae=0.1337` (vs `0.4003` reactive baseline), `anticipation_3s_ap=0.9008`, `anticipation_1s_auroc=0.7054`, `conformal_coverage=0.8889` (`delta_alpha=0.0848`) | BENCHMARKED |
| Run 7 Chunking Experiments A/B/C (`ingest_and_chop.py --benchmark` on `ow2_match_clip_01_full.mp4`): `missing_frames=0`, `duplicate_frames=0` across all runs; `L=30s` virtual `5.265s` (`5.07 vsec/s`) vs `L=5s` `13.953s`; One-Click smoke run (`01_full` + `04_hdrnr`) produced `2` high-novelty highlight clips + `_cue_sheet.json` + `_processed.mp4` (`S_working=906.7 MB <= 50 GB`) | BENCHMARKED |
| Batch annotated MP4 rendering across 9 pulled OW2 clips (`process_videos_annotated.py --detector cascade`): all 9 `_processed.mp4` verified `readable=True`, `267` logged events + E2E replay (`ow2_match_clip_01_full.mp4 --hud-hooks --post` -> ARMED `Governor` `ACCEPTED=5`, `Vibrate:3/2s × 5`, `COOLDOWN=5`, `DUPLICATE=2`, `LOW_CONFIDENCE=4`) | INTEGRATION_VERIFIED |
| Live YouTube oEmbed metadata check (`xN0W05hOtao`) | VERIFIED |
| Real Lovense Remote + real toy | **NOT_ESTABLISHED** – needs your hardware |
| Screen-watch accuracy in a real Overwatch 2 match | **NOT_ESTABLISHED** – needs your screenshots/tuning |

## Layout
- `src/lmgc/` – `App` (Swing UI), `CoreDomainBridge`, `Governor`, `LovenseLanTransport`, `DryRunTransport`, `ScreenWatcher`, `TemplateDetector`, `LocalEventServer`, `Config`, `EventMapping`, `GameEvent`
- `src/domain/command/` – `TrustedUiGrantIssuer` (bridges to `../src/main/java/domain/command/` safety core)
- `test/lmgc/AllTests.java` – dependency-free Java test runner
- `dl/` – `models.py`, `game_profiles.py`, `fortnite_replay_parser.py`, `audio_precursors.py`, `train_fortnite_profile.py`, `experience_envelope_policy.py`, `train_envelope_policy.py`, `chunk_decision_model.py`, `ingest_and_chop.py`, `hud_hooks.py`, `hooks_custom/`, `process_videos_annotated.py`, `pull_public_gameplay.py`, `ow2_dl_pipeline.py`, `test_*.py`, `FORTNITE_PROFILE_BENCHMARK.json`, `ENVELOPE_POLICY_BENCHMARK.json`, `CHUNKING_BENCHMARK_RESULTS.json`, `BENCHMARK_RESULTS.json`
- `integrations/` – `ow2_youtube_vod_runner.py` (YouTube browser & local MP4 VOD runner), `ow2_onnx_screen_watcher.py` (YOLOv8 ONNX killfeed worker), `lmgc_client.py`, `lmgc-hotkeys.ahk`
- `LEDGERS.md` – OMNI-SYNTH Ω Claim, Decision, and Verification Ledgers + State Serialization
- Config / rules / templates: `%APPDATA%\LMGC\`

See `../docs/PROTOTYPE_PLAN.md` for telemetry hypotheses and parallel `exp/*` experiment branches.
