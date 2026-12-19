# Overwatch 2 Local Event Surface — Offline POC Specification

**Module:** MOD-OW2  
**Status:** DESIGN_ONLY / NOT_IMPLEMENTED  
**Task:** TASK-OW2-POC-001  
**Scope:** Offline analysis of explicitly user-selected local media and synthetic fixtures.  
**Boundary:** No live game, account, process, provider, network-traffic, bridge, or device operation. Raw media/model weights remain outside public Git.

## 1. Objective and claim boundary

Build an independent local event provider that derives a useful subset of game-state and combat-event observations from approved visual/audio evidence without calling the Overwolf Game Events Provider (GEP).

This is **not a clone of Overwolf's API** and does not claim full semantic parity. It may emit the project's internal versioned event envelope, but its source semantics, completeness, timing, health model, and confidence differ from GEP.

A detector stack can recover only information observable in its inputs. It cannot reliably recreate hidden provider state, events that leave no visible/audio trace, data omitted by a recording, or exact timestamps not preserved by the source. Missing evidence remains UNKNOWN/UNSUPPORTED rather than guessed.

## 2. Seven-feature coverage matrix

The inspected Overwolf Electron documentation lists seven feature groups. This mapping is a feasibility proposal, not a claim that GEP currently works for the installed retail client.

| GEP feature group | Local candidate source(s) | Initial coverage | Limitation / disposition |
|---|---|---|---|
| `game_info` | HUD OCR for visible mode/map/round labels; optional scene classifier | PARTIAL | Only explicitly visible fields; OCR ambiguity, language/layout/patch changes. Never infer invisible configuration. |
| `match_info` | HUD OCR for clock/score/objective; visual round-state classifier; user-supplied metadata | PARTIAL | Fields may be obscured or absent; exact match IDs and authoritative outcomes are generally not recoverable. |
| `kill` | Existing killfeed-row detector, then icon/row parsing; optional privacy-reviewed OCR | PARTIAL | Current model detects one `kill_row` class only; it does not identify killer, victim, hero, ability, final blow, or assist. Player-name OCR disabled by default. |
| `assist` | Explicit assist icon/text classifier on a visible row; corroborating HUD cue | PARTIAL / NOT_YET_SUPPORTED | Never infer assist from a kill row or temporal proximity. Requires its own labels and evaluation. |
| `death` | Visible death/respawn UI detector; user annotation; optional audio cue | PARTIAL | Recording may omit the player's HUD/death moment; distinguish self-death from other-player events. |
| `roster` | None in initial POC | UNSUPPORTED | Roster/identity extraction excluded. Do not OCR BattleTags or reconstruct identifiers. |
| `gep_internal` | Local pipeline health: file/decoder/model status, frame drops, queue state, clock validity | LOCAL_HEALTH_ONLY | Describes this local provider, not Overwolf internal state or feature availability. |

**Coverage conclusion:** no row has FULL_PARITY. Initial useful coverage is killfeed-row presence plus selected visible HUD/event cues. Remaining rows stay partial, unsupported, or local-health-only until independently validated.

## 3. Proposed detector stack

Keep specialists independently testable and preserve their source evidence.

1. **Input adapter:** explicit local file or synthetic fixture only. Record source hash, media type, dimensions, frame rate/timebase when known, duration, provenance, and rights/retention class. No automatic/background capture or process access.
2. **Region/HUD locator:** versioned regions for killfeed, clock/score, objective, and death/respawn cues. Emit UNKNOWN when layout or scale is unsupported.
3. **Specialist visual detectors:** (a) existing killfeed-row detector; (b) ability/effect detector only after the 47/48-class dataset audit; (c) separate HUD-state classifiers/templates. A visual object label is not automatically a semantic gameplay event.
4. **Optional OCR:** disabled by default. If later justified, use narrowly selected crops and allowlisted fields; redact player handles and unrelated text before persistence. OCR is candidate evidence, not ground truth.
5. **Optional audio detector:** separate offline branch for media whose audio use is authorized. Classify a limited validated sound vocabulary; ambiguous/overlapping cues remain UNKNOWN. Audio corroborates; it does not automatically override visual evidence.
6. **Temporal event assembler:** align on media presentation timestamps where available; otherwise frame index plus explicit timebase status. Use bounded start/end rules, duplicate suppression, hysteresis, and short-gap merging only after evaluation. Missing frames are not negative evidence.
7. **Fusion and abstention:** begin with late fusion. Record per-modality scores, calibration version, agreement/disagreement, and missing-modality state. Do not multiply confidences or assume conditional independence without evidence; detectors often share frames, crops, and training data. Emit UNKNOWN/ABSTAIN on conflict, uncalibrated confidence, unreliable timestamps, or missing required evidence.
8. **Normalized event adapter:** emit the project's versioned internal envelope to a mock consumer only. Keep local-source identity distinct from GEP. No device transport or bridge call.

## 4. Minimal internal event envelope proposal

Design proposal only; reconcile with the shared core event contract before implementation. Do not create a second authoritative contract.

- `schema_version`, `event_id`, `game_profile`, `event_type`, `event_state`.
- `source_adapter` (local_video, local_audio, manual_annotation, synthetic_fixture), `source_hash`, private `evidence_ref`.
- `frame_start/end`, `pts_start/end` (null when unavailable), `timebase_status` (SOURCE_PTS, FRAME_INDEX_ONLY, ESTIMATED, UNKNOWN).
- `observations[]`: detector/version, class, raw score, region, frame reference, modality.
- `fusion_status` (SINGLE_SOURCE, CORROBORATED, CONFLICTED, INSUFFICIENT).
- `confidence_status` (UNCALIBRATED, CALIBRATED, UNKNOWN); raw scores are not probabilities.
- `abstain_reason`, `privacy_disposition`, `rights_disposition`, `retention_class`, `policy_disposition`.
- `created_at_utc`, `pipeline_version`, `run_manifest_ref`.

## 5. Killfeed baseline — user-supplied evidence

**Evidence class:** USER_REPORTED; not independently recalculated in this repository turn.

The user supplied a successful Windows runner summary:
- Dataset revision `c00fbe7`; model revision `192d5a7`; 45 images.
- IoU 0.50: TP 60, FP 6, FN 1; precision 0.9091, recall 0.9836, F1 0.9449.
- IoU 0.75: same aggregate counts and metrics.
- Reported p50 76.584 ms and p95 80.439 ms.
- Environment reported: Python 3.12.10, Windows 11.

Derived count checks: 60 + 1 = 61 ground-truth boxes; 60 + 6 = 66 predictions. Equal aggregate counts at IoU 0.50 and 0.75 are possible, but per-box IoUs and matching details should be inspected.

Not independently verified from the summary alone: raw per-image predictions, exact matching, hash recomputation, metric implementation, warm-up behavior, and latency distribution. The uploaded SHA-256 manifest lists file hashes but does not prove independent recomputation. `raw_predictions.json` and `per_image_results.csv` have not been supplied for independent audit.

Interpretation: useful evidence that a narrow killfeed-row detector can run locally on the pinned test split. It does not establish semantic event parsing, independent-match generalization, assist/death detection, API parity, or real-time operation.

## 6. Evaluation gates

**A — data integrity:** pin revisions and hashes; inspect exact class map, annotations, negatives, privacy exposure, version lineage; compute exact/perceptual duplicate groups before splitting; test overlap between the 47/48-class dataset versions; group by source recording/match where possible.

**B — specialist detectors:** per-class raw TP/FP/FN, precision/recall/AP where meaningful, confusion matrix, confidence intervals, false-positive examples, abstention counts, and breakdowns by class, resolution/HUD scale, patch/month, and source group where sample size permits. Tune only on train/validation.

**C — temporal events:** compare frame thresholding, simple temporal grouping, and tracked-event grouping on matched fixtures. Report event precision/recall/F1, tIoU at multiple thresholds, onset/offset error, fragmentation, duplicate rate, false events/minute, and detection delay. Check timestamp semantics before alignment.

**D — multimodal fusion:** compare each modality alone, pairwise combinations, and late fusion under matched cases. Include missing/corrupt modalities, timestamp errors, dropped frames, HUD occlusion, patch/layout shift, and contradictory cues. Evaluate calibration and selective risk/coverage.

**E — internal compatibility:** test schema versioning, provenance, ordering, duplicates, unknown/unavailable states, and mock-consumer behavior. Similar field names do not establish GEP compatibility. No bridge integration.

## 7. Explicit exclusions

- Full replication of Overwolf API or hidden provider state.
- Roster/BattleTag, chat/voice identity extraction, or player profiling.
- Enemy location/health, ability cooldown/readiness, ultimate readiness, hidden state, or tactical recommendations.
- Process memory, injection/hooking, game-file modification, traffic interception/manipulation, anti-cheat interaction, private endpoints.
- Autonomous live capture, game/account operation, device actuation, or bridge calls.
- Public storage of raw media, model weights, player identifiers, or private captures.

## 8. Current status and next experiment

- Killfeed runner: repository artifacts present; execution USER_REPORTED_SUCCESS; raw-output audit pending.
- Ability/effect dataset family: source-discovered only; no local asset inspection.
- Local multi-detector architecture: DESIGN_ONLY; no implementation or benchmark.
- Full end-to-end feasibility and GEP parity: NOT_PROVEN.

**Next bounded action:** OW2-EXP-001.f3 — audit the 47/48-class ability/effect dataset family: exact class list, sample annotation semantics, per-class counts, duplicate/near-duplicate overlap between versions, source grouping, and split quality. Preserve the killfeed metrics as USER_REPORTED until raw predictions and per-image results are available.
