# Prototype Epistemic Ledgers & State Serialization (OMNI-SYNTH Ω)

Adopted selectively from OMNI-SYNTH Ω (Sections III, V, VII, VIII, IX): strict evidence classification, linked Claim / Decision / Verification ledgers, and compact state serialization without unrelated project payloads.

---

## 1. Scientific & Engineering Claim Ledger

| Claim ID | Statement | Evidence Class | Dependencies / Falsification |
|---|---|---|---|
| **CLM-PROTO-001** | The desktop prototype routes all command admission, target snapshot binding, single-use grants, dispatch gating, and uncertainty latching through the repository's `domain.command` core. | `UNIT_TEST_VERIFIED` | `CoreDomainBridge`, `TrustedUiGrantIssuer`, `AllTests`; falsified if any command reaches `DeviceTransport` when `SessionUncertaintyLatch` is latched or grant is expired/reused. |
| **CLM-PROTO-002** | `Governor` enforces startup `DISARMED`, hard level cap `1..5`, finite duration `2..3s`, `2s` global cooldown, `3s` per-type dedupe, queue bound `32`, stale health auto-disarm (`30s`), and dual-`Stop` Emergency Stop preemption. | `UNIT_TEST_VERIFIED` | `Governor.java`, `AllTests.java`. |
| **CLM-PROTO-003** | `LovenseLanTransport` rejects non-loopback/non-RFC1918 destinations, rewrites private IPv4s to `<ip-dashed>.lovense.club` under HTTPS, disables proxies/redirects, and parses `GetToys` toy IDs in both JSON object and escaped string forms. | `UNIT_TEST_VERIFIED` | `LovenseLanTransport.java`, `AllTests.java` (local fake HTTP server; real TLS to physical Lovense Remote `NOT_ESTABLISHED` on this host). |
| **CLM-PROTO-004** | `LocalEventServer` binds strictly to `127.0.0.1`, enforces constant-time `X-LMGC-Token` auth (`401` otherwise), rejects bodies > 2 KB (`413`), and forwards valid events only to `Governor`. | `INTEGRATION_VERIFIED` | `AllTests.java` + packaged `LMGC.exe` local loopback smoke test (`status`, `event`, `estop`, unauthenticated `401`). |
| **CLM-PROTO-005** | `ow2_onnx_screen_watcher.py` executes YOLOv8 `killfeed.onnx` via pure-NumPy letterbox + NMS with rising-edge hysteresis without touching game memory or processes. | `UNIT_TEST_VERIFIED` | `test_ow2_onnx_screen_watcher.py` (5/5 pass including local `killfeed.onnx` smoke check) + real `ScreenShot_26-09-15_17-36-28-000.jpg` execution (`210.42 ms` cold). |
| **CLM-PROTO-007** | Project-authored `Ow2FastKillfeedDetector` (`282 KB` ONNX) detects held-out OW2 killfeed rows at `F1=0.928` (`P=0.9062`, `R=0.9508`) and `p50=6.27 ms` CPU (25.8× faster than 44.3 MB `killfeed.onnx` `161.90 ms`), with `3.10e-6` ONNX parity. | `BENCHMARKED` | `prototype/dl/BENCHMARK_RESULTS.json`; held-out `test` split (45 images, 61 boxes) of `tnguyen2002/overwatch2-killfeed-rows @ 79efedb`. |
| **CLM-PROTO-008** | Project-authored `Ow2RowSemanticsNet` (`571 KB` CoordConv CNN) classifies killfeed row semantics at `95.24%` accuracy (`macro_f1=0.8638`, `0.25 ms` CPU) on 168 visually verified held-out test crops, routing `ally_elimination -> elimination`, `ultimate_or_crit_elim -> final_blow`, `enemy_kill -> death` (disabled), and dropping `not_kill_row`. | `BENCHMARKED` | `verified_test_row_labels.json`, `BENCHMARK_RESULTS.json`, and batch + E2E replay across 5 pulled public OW2 MP4s (`1,727` sampled frames, `0` false triggers on 449 trailer frames). |
| **CLM-PROTO-009** | `hud_hooks.py` adds 6 pixels-only 16:9 OW2 HUD hooks (`SelfElimBannerHook`, `UltimateMeterHook`, `MultiKillComboHook`, `LowHealthWarningHook`, `OnFirePortraitHook`, `OvertimeObjectiveHook`) plus extensible `hooks_custom/*.py` plugin loading without touching game processes or requiring OpenCV. | `INTEGRATION_VERIFIED` | `test_hud_hooks.py` (6/6), 9 rendered `_processed.mp4` videos (`267` events across `ow2_match_clip_01_full` .. `ow2_venture_gameplay`), visual frame inspection (`7.25s`, `13.5s`), and E2E ARMED `Governor` replay (`ACCEPTED=5`, `Vibrate:3/2s × 5`). |
| **CLM-PROTO-010** | `chunk_decision_model.py` + `ingest_and_chop.py` enforce rational `1/90000` PTS half-open `[start_pts, end_pts)` ownership, immutable Section-11 manifests, `50 GB` working-storage gating, high-novelty highlight window merging, and normalized haptic cue sheets with `missing_frames=0` and `duplicate_frames=0`. | `BENCHMARKED` | `test_chunk_decision_model.py` (6/6), `CHUNKING_BENCHMARK_RESULTS.json` (Exp A/B/C), and live One-Click smoke run (`S_working=906.7 MB`, `novelty=20.01`, `28.92`). |
| **CLM-PROTO-011** | `Ow2CausalEnvelopePolicyNet` (`222 KB` ONNX, `0.1503 ms` CPU, `5.72e-06` parity) distills a privileged psychophysics oracle into a strictly causal student with DFL quantile pinball + quiet regret + split CQR, achieving `envelope_mae=0.1337` (vs `0.4003` reactive baseline) and `0.8889` conformal coverage on held-out test videos. | `BENCHMARKED` | `test_experience_envelope_policy.py` (4/4), `ENVELOPE_POLICY_BENCHMARK.json` (14-video corpus, leakage-free match split). |
| **CLM-PROTO-012** | Clean-room UE `LocalFileNetworkReplayStreaming` (`0x1CA2E27F`) parser (`fortnite_replay_parser.py`) extracts plaintext `Event` chunk envelopes (`Id`, `Group`, `Metadata`, `Time1`, `Time2`) from encrypted `.replay` files without touching game memory or Epic C++ code. | `UNIT_TEST_VERIFIED` | `docs/UE_REPLAY_AND_HAPTIC_SPECS.md`, `test_fortnite_replay_parser.py` (2/2). |
| **CLM-PROTO-013** | Multi-game lazy `GameProfileRegistry` (`game_profiles.py`) isolates `overwatch2`, `fortnite` (`fn_health_shield`, `fn_combat_popup`, `fn_victory_royale`, `222 KB` `fortnite_predictive_envelope_policy.onnx` at `0.1589 ms` CPU), and `universal_fps` (`crosshair_hitmarker`, `respawn_idle_suppressor`, `audio_precursors.py`). | `BENCHMARKED` | `test_game_profiles.py` (5/5), `FORTNITE_PROFILE_BENCHMARK.json`. |
| **CLM-PROTO-006** | Physical Lovense device actuation and live Overwatch 2 match F1/latency in active gameplay. | `NOT_ESTABLISHED` | Requires physical Lovense toy + user live match validation. |

---

## 2. Decision Ledger

| Decision ID | Candidate | Disposition | Rationale |
|---|---|---|---|
| **DEC-001** | Razer Chroma RGB Bridge (`LovenseChromaBridge-READY-v6`) | `REJECTED_ABANDONED` | User abandoned Chroma heuristics in favor of dedicated deep-learning screen models; transport/TLS lessons migrated to `LovenseLanTransport`. |
| **DEC-002** | Standalone Swing Prototype + `domain.command` Core (`prototype/v0.1-desktop-bridge`) | `ACCEPTED_WITHIN_DECLARED_SCOPE` | Zero third-party Java build dependencies (JDK 21+ only), packages cleanly to `LMGC.exe` via `jpackage`, decouples detectors via loopback API. |
| **DEC-003** | External Python ONNX YOLOv8 Killfeed Worker (`ow2_onnx_screen_watcher.py`) | `ACCEPTED_WITHIN_DECLARED_SCOPE` | Reuses already-benchmarked `tnguyen2002/overwatch2-killfeed-detector` (`F1 = 0.9449`) without bundling 45 MB AGPL weights into Java/Git. |
| **DEC-004** | Parallel Telemetry Hypotheses (`exp/ow2-workshop-log-tailer`, `exp/ow2-wasapi-audio-cues`, `exp/multimodal-conformal-fusion`, `exp/windows-graphics-capture-roi`) | `HYPOTHESIS_ACTIVE_BRANCHES` | Isolated parallel branches to test Workshop logs, WASAPI audio self-attribution, conformal late fusion ($E_l - R_l > 0$), and ROI delta gating without destabilizing `prototype/v0.1-desktop-bridge`. |
| **DEC-005** | Live Overwolf GEP / Process Memory Hooks / BattleTag OCR | `BLOCKED` / `REJECTED` | GEP blocked on `OW2-POL-002`; memory hooks violate safety boundary; BattleTag OCR poses unnecessary player-identity privacy risk. |

---

## 3. Verification Ledger

| Check | Environment | Result | Scope / Limitations |
|---|---|---|---|
| Upstream `src/test/java/domain/` (8 suites, untouched) | Windows 11, Temurin JDK 25 (`--release 21`) | `5 passed, 3 failed` (pre-existing upstream fixture session mismatch on `community-development`, matching CI runs `49073344907` / `49073339561`) | Left untouched per non-destructive policy |
| `prototype/build.ps1 -Package` (`AllTests` linking `src/main/java/domain/` + `prototype/src/`) | Windows 11, Temurin JDK 25 (`--release 21`) | `23 passed, 0 failed`; `lmgc.jar` & `LMGC.exe` built | Unit + loopback wire + `GET /stats` + `EventMapping` presets + `UiTheme` + `no-auto-rearm` + `CoreDomainBridge` |
| Packaged `LMGC.exe` loopback smoke test | Windows 11 | `alive: True`; `/status`, `/stats`, `/event -> DISARMED`, `/estop -> ok:true` | Local process launch + loopback HTTP verification |
| Python unit tests (`prototype/integrations` + `prototype/dl`) | Python 3.12.10 (`onnxruntime 1.32.0`, CPU) | `51 passed, 0 failed` (9 integration + 42 DL/HUD-hook/audio/visualizer/policy/parser) | Includes `killfeed.onnx`, YouTube allowlist, HUD hooks, `live_audio_bridge`, `demo_visualizer`, `game_profiles`, `uefn_marker_hook`, `experience_envelope_policy` |
| Annotated Batch Renderer (`process_videos_annotated.py --detector cascade`) | 9 pulled public OW2 MP4s (`ow2_match_clip_01..07`, `pvp`, `venture`) | `9/9` `_processed.mp4` `readable=True`, `267` logged events (`processed_summary.json`) + E2E `01_full` ARMED `Governor` (`ACCEPTED=5`, `COOLDOWN=5`, `DUPLICATE=2`, `LOW_CONFIDENCE=4`, `Vibrate:3/2s × 5`) | Simulated `DryRunTransport` end-to-end bridge dispatch + visual verification of rendered overlay frames (`7.25s`, `13.5s`) |
| End-to-end 45-frame OW2 ONNX replay → ARMED `Governor` + `CoreDomainBridge` + `DryRunTransport` | Windows 11 (`c00fbe7` test frames, `killfeed.onnx`) | `45` images, `29` active frames, `64` boxes, `13` emitted → `3 ACCEPTED` (`3 Vibrate`), `9 DUPLICATE`, `1 LOW_CONFIDENCE`; `p50=227.71 ms`, `p95=287.97 ms` | Real neural inference + full loopback + safety governor verification (simulated device) |
| Live Lovense Remote (`192.168.1.39:20010` / `127-0-0-1.lovense.club:30010`) | Physical hardware | `NOT_RUN` | User must verify with Lovense Remote in Game Mode |

---

## 4. State Serialization (OMNI-SYNTH Ω Format)

```yaml
[ANCHORS]
project: Lovense-Multi-Game-Companion
primary_branch: prototype/v0.1-desktop-bridge
core_safety_package: src/main/java/domain/{command,adapter}
prototype_package: prototype/src/lmgc
api_endpoint: http://127.0.0.1:47821
model_ref: tnguyen2002/overwatch2-killfeed-detector@192d5a7

[ACTIVE_STATE]
verified_locally:
  - java_core_domain_bridge: IMPLEMENTED_PENDING_FINAL_SUITE
  - onnx_killfeed_screen_watcher: UNIT_TEST_VERIFIED (5/5)
  - packaged_lmcg_exe: INTEGRATION_VERIFIED_LOOPBACK_SMOKE
not_established:
  - physical_toy_actuation: NOT_ESTABLISHED
  - live_ow2_match_precision_recall: NOT_ESTABLISHED
  - ow2_self_kill_vs_teammate_attribution: UNRESOLVED_IN_H1_ONLY (addressed by H3/H4)

[DECISION_SURFACES]
promote_to_main_only_when:
  - all_java_and_python_ci_green: true
  - physical_get_toys_and_single_test_pulse_verified_by_user: true
  - multimodal_fusion_accepted_only_if_E_l_minus_R_l_gt_0_on_paired_fixtures: true

[UNCERTAINTY]
- Does Lovense Remote on user's current Windows PC expose HTTPS :30010 or mobile SSL Port :30010/:30012?
- Conditional information emergence E_l = I(Y; vis, aud | vis) on real Overwatch 2 gameplay clips.

[POINTER_VECTOR]
branch: prototype/v0.1-desktop-bridge
stage: PROTOTYPE_V0.2_COMPLETE_CI_VERIFIED
invariants:
  - no_auto_rearm_fsm: ENFORCED
  - provenance_isolation: ENFORCED
  - atomic_pointer_hydration: ENFORCED
parallel_branches:
  - exp/ow2-workshop-log-tailer
  - exp/ow2-wasapi-audio-cues
  - exp/multimodal-conformal-fusion
  - exp/windows-graphics-capture-roi
```
