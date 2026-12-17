# LMGC 5-Minute Live Demo Runbook

**Target:** `LMGC.exe` (Lovense Multi-Game Companion) + ONNX 5Hz Predictive Experience Envelope (`ow2_predictive_envelope_policy.onnx` 222 KB @ 0.15ms, `fortnite_predictive_envelope_policy.onnx` 222 KB @ 0.16ms) + Interactive Envelope Dashboard (`demo_showcase.html`).

---

## Pre-Flight Checklist (30 sec before going live)

1. Confirm `LMGC.exe` is built and ready.
2. Confirm cue sheets exist in `C:\Users\zone\Downloads\ow2-public-gameplay\clips\` (12 `*_cue_sheet.json` files across OW2 & Fortnite).
3. Regenerate the interactive dashboard if needed:
   ```powershell
   & "C:\Users\zone\Downloads\ow2-killfeed-baseline\.venv\Scripts\python.exe" `
     prototype/dl/demo_visualizer.py `
     --input "C:\Users\zone\Downloads\ow2-public-gameplay\clips" `
     --output "C:\Users\zone\Downloads\ow2-public-gameplay\demo_showcase.html"
   ```
4. Open `C:\Users\zone\Downloads\ow2-public-gameplay\demo_showcase.html` in a browser tab alongside `LMGC.exe`.

---

## Minute 0:00 – 0:45 | 1. Dry-Run (Safe Mode, Zero Hardware Output)

- Launch `LMGC.exe` in **Dry-Run** mode (default safe state).
- Point out the **Governor Safety Cap (`1..5`)** and **Disarmed** status indicator.
- Explain: every game event (`elimination`, `multikill`, `shield_crack`, `low_health`) is logged and mapped through the Governor before any command can reach a device.

## Minute 0:45 – 1:15 | 2. Arm the Companion

- Click **Arm** in `LMGC.exe` (keep mock/loopback transport active for replay).
- Confirm the status transitions from `DISARMED` -> `ARMED (CAP 1..5)` and that the **E-Stop** button is prominently visible and ready.

## Minute 1:15 – 2:30 | 3. OW2 & Fortnite Replay

- **Overwatch 2:** Load an OW2 multikill clip (`ow2_match_clip_06_hdrnr_clip_000_multikill`). Show real-time detection of `elimination`, `final_blow`, `on_fire`, and `multikill` cues with sub-millisecond ONNX policy inference (`0.15ms`).
- **Fortnite:** Switch profile to Fortnite (`fn_ch4s4_gameplay_clip_001_elimination` or `fn_ch4s4_gameplay_clip_000_low_health`). Show `crit_hit`, `shield_crack`, `low_health`, and `elimination` cues (`0.16ms` inference) — same engine, zero code changes, game-specific profile.

## Minute 2:30 – 3:45 | 4. Interactive Envelope Dashboard (`demo_showcase.html`)

- Switch to the `demo_showcase.html` browser tab.
- Filter between **OW2** and **Fortnite** clips; select `ow2_match_clip_06_hdrnr_clip_000_multikill` or `fn_ch4s4_gameplay_clip_001_elimination`.
- Click **Play 5Hz** (or scrub the timeline slider) and highlight:
  - **Conformal Band `[q10_low, q50_mid, q90_high]`**: calibrated uncertainty envelope.
  - **`u_policy`**: smooth haptic control signal.
  - **`climax_prob_3s`**: 3-second anticipation curve rising *before* peak action.
  - **Governor-Capped `1..5` Pulse Timeline**: raw `0..20` cue intensities safely bounded to `1..5`.
  - **Cross-Clip Novelty Table**: click any row to jump straight to that clip.

## Minute 3:45 – 4:15 | 5. Instant E-Stop Verification

- Return to `LMGC.exe` mid-replay and hit **E-Stop**.
- Verify:
  1. Immediate zero-intensity stop command (`0`) emitted.
  2. Companion locks back to `DISARMED`.
  3. No further pulses fire until explicitly re-armed.

## Minute 4:15 – 5:00 | 6. Real Lovense Game Mode Handoff

- Open **Lovense Connect / Lovense Remote** -> enable **Game Mode** (local LAN/WebSocket bridge).
- In `LMGC.exe`, select the **Lovense Game Mode** transport, verify device discovery, keep the **Governor Cap (`1..5`)** enabled, and **Arm** for live gameplay.
- Recap: sub-millisecond ONNX predictive envelopes, multi-game profiles (OW2 + Fortnite), conformal safety bounds, and instant E-Stop.
