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
| `prototype/build.ps1 -Package` (`AllTests` linking `src/main/java/domain/` + `prototype/src/`) | Windows 11, Temurin JDK 25 (`--release 21`) | `19 passed, 0 failed`; `lmgc.jar` & `LMGC.exe` built | Unit + loopback wire tests + `CoreDomainBridge` + `SessionRecoveryCoordinator` + YouTube URL allowlist |
| Packaged `LMGC.exe` loopback smoke test | Windows 11 | `alive: True`; `/status`, `/event -> DISARMED`, `/estop -> ok:true` | Local process launch + loopback HTTP verification |
| Python integration tests (`test_ow2_onnx_screen_watcher.py`, `test_ow2_youtube_vod_runner.py`) | Python 3.12.10 (`onnxruntime 1.32.0`, CPU) | `9 passed, 0 failed` | Includes real `killfeed.onnx` smoke check + YouTube URL/bbox/JSONL validation |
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
stage: PROTOTYPE_V0.1_READY_WITH_PARALLEL_EXPERIMENTS
parallel_branches:
  - exp/ow2-workshop-log-tailer
  - exp/ow2-wasapi-audio-cues
  - exp/multimodal-conformal-fusion
  - exp/windows-graphics-capture-roi
```
