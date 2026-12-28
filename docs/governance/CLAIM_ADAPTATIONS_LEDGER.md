# Claim Adaptations Ledger

Status: initialized 2026-12-11; append-only by default.
Purpose: record project-specific interpretations of external source claims without altering source records or implying promotion.

## Required record fields

- Adaptation ID; source claim ID(s); source ledger path(s).
- Target module/game and architecture layer.
- Exact source claim being adapted and its stated domain.
- Project-specific hypothesis/derivation; what is and is not transferred.
- Proposed feature, requirement, test, harness, or decision.
- Assumptions, dependencies, counterevidence, alternative explanations, and falsifiers.
- Acceptance criteria and evaluation design, including baseline and metrics.
- Evidence class/status; current implementation/test status.
- Risk, policy disposition, capability/safety non-regression conditions.
- Promotion eligibility and reason; reviewer/approval state; linked promoted-claim ID if applicable.

## Rules

1. Never overwrite source/intake claims. Correct by appending a dated correction with lineage.
2. An arXiv record must identify version/date and publication/peer-review status. ArXiv hosting alone is not peer review.
3. Distinguish paper-domain support from transfer to Overwatch 2, Fortnite Zero Build, or the Lovense bridge.
4. Simulated results support only the exact simulated model and assumptions.
5. No automatic promotion. A completed full-text intake is necessary but not sufficient.
6. Preserve rejected and deferred adaptations with rationale.
7. Each module builder appends relevant adaptations; research steward may cross-reference but does not replace module intake.

## Initial state

No adaptation records created by this file initialization. Existing research claims and implementation notes remain in their original ledgers.

## ADAPT-OW2-001 — Optionality and cue-load evaluation for user-configured feedback

- **Source claim ID:** OW2-SRC-014; source note: `modules/overwatch-2/sources/OW2-LIT-001_LEVEL_UP_ACCESSIBILITY.md`.
- **Target:** MOD-OW2; future user-experience and offline evaluation layers.
- **Source-domain claim:** In one custom 3D third-person shooter study, haptic/visual accessibility cues helped participants without audio, while combined extra cues did not improve performance for participants with audio and could impair performance in the tested condition. Subjective efficacy ratings did not reliably predict objective performance.
- **Project adaptation (hypothesis, not fact):** Keep every cue optional and user-configurable; support disable/simplify controls; avoid assuming that adding more simultaneous cues improves usefulness; serialize or rate-limit coincident noncritical cues only after a matched offline comparison.
- **Not transferred:** The paper does not establish Overwatch 2 performance effects, Overwolf support, Blizzard permission, Lovense-device ergonomics, competitive-integrity safety, or any universal cue rate/intensity.
- **Proposed evaluation:** On synthetic event sequences and a non-live mock UI, compare (A) no cue, (B) one cue at a time, and (C) simultaneous cue presentation. Record missed/ambiguous cue classification, queue delay, user configuration effort, and adverse overload reports in a later authorized usability study. Do not involve live game data or device actuation in this stage.
- **Assumptions/dependencies:** Shared bridge contract and user controls must exist before any physical output; exact game/provider identity and publisher policy remain unresolved; any user study requires separate consent and appropriate protocol.
- **Counterevidence/alternatives:** Some users may prefer multiple simultaneous cues; the source study's findings may not generalize; serialization may add delay or obscure event order.
- **Falsifiers:** A matched evaluation finds no meaningful reduction in confusion/overload from optionality or serialization, or finds material event-loss/delay regressions; user testing shows the proposed controls are not usable.
- **Acceptance criteria:** No hidden/tactical information; no live game/provider/account access; no device actuation; deterministic offline fixtures; report adverse cases and per-user preference separately from objective performance.
- **Evidence:** EXTERNAL source-domain support + DEFINITION / INFERRED project hypothesis. Implementation and project validation NOT_RUN.
- **Policy disposition:** OFFLINE_DESIGN_ONLY; live game-derived haptics remain LIVE_DISABLED. This adaptation cannot bypass publisher or bridge gates.
- **Promotion eligibility:** NOT_ELIGIBLE_FOR_PROJECT_PROMOTION; no Overwatch-specific evaluation and no project acceptance evidence. Preserve as candidate, not promoted claim.
- **Review:** Awaiting user/module review; no automatic acceptance.


## ADAPT-OW2-002 — Temporal tracklet evaluation for monthly visual-effect recognition

- **Source claim ID:** OW2-SRC-016; source note: `modules/overwatch-2/sources/OW2-LIT-002_VIDEO_OBJECT_DETECTION.md`.
- **Target:** MOD-OW2; offline visual-effect catalog and chronological backtest only.
- **Source-domain claim:** The paper models object instances across video windows as temporal tracklets, represents absent/occluded frames explicitly, and evaluates overlapping windows and temporal feature fusion. Its results are dataset- and resource-dependent and do not establish a consistent universal advantage.
- **Project adaptation (hypothesis):** Compare static per-frame detection against temporal association/tracklet methods on identical, chronologically separated Overwatch effect fixtures; retain explicit UNKNOWN/OCCLUDED states and abstention. Preserve patch/month provenance and effect identity across snapshots.
- **Not transferred:** No Overwatch-specific detector performance, hero/effect taxonomy, window length, frame rate, patch robustness, screenshot rights, publisher authorization, or device behavior is established by the paper.
- **Evaluation:** EXP-OW2-001; deterministic/template baseline, static detector, and temporal tracklet candidate; expanding-window monthly walk-forward; no frame/session leakage; frozen thresholds; final chronological holdout; per-hero/per-effect/per-month raw counts and adverse tails.
- **Falsifiers:** temporal method does not improve later-month event recall/identity continuity, or increases false positives/minute, delay, calibration error, or resource cost beyond predeclared limits; unseen-hero/patch performance collapses.
- **Evidence:** EXTERNAL source-domain support + DEFINITION/INFERRED project hypothesis. No Overwatch media, project implementation, or test result yet.
- **Status:** PROPOSED; NOT_PROMOTED; no project-specific result.
- **Policy:** OFFLINE_ONLY; no live capture, hidden tactical inference, GEP integration, bridge call, or device actuation.


## ADAPT-OW2-003 — Optional OCR evidence and ordered temporal association for authorized visual-effect media

- **Source claim ID:** OW2-SRC-041; source note: `modules/overwatch-2/sources/OW2-LIT-003_EVISTA_MULTIMODAL_TEMPORAL_RETRIEVAL.md`.
- **Target:** MOD-OW2 / EXP-OW2-001; offline authorized screenshots/clips only.
- **Source-domain claim:** EVISTA/TEMPO-P combines visual retrieval with OCR/ASR evidence and uses a monotonic dynamic program to select temporally ordered keyframes. Its candidate-video union reduces the risk that one weak event eliminates a relevant video. Reported results are task-specific; the paper itself notes small/curated evaluation limitations and modality-dependent effects of the compactness penalty.
- **Project adaptation (hypothesis):** Keep the deterministic/template and static per-frame visual baselines. For rights-cleared clips only, test optional OCR evidence for visible HUD/UI text and temporal association for repeated effect observations. Preserve separate modality evidence, source timestamps, frame IDs, UNKNOWN/ABSTAIN states, and per-effect provenance. A still screenshot can support static annotation but cannot validate temporal association.
- **Not transferred:** No Overwatch effect detection accuracy, OCR reliability, game HUD coverage, hero/ability taxonomy, frame interval, temporal penalty, model/embedding choice, runtime latency, media rights, publisher authorization, or live-game permission is established.
- **Evaluation:** matched chronological authorized-media fixtures; deterministic baseline vs static visual detector vs optional visual+OCR/temporal candidate; session-level splits; no adjacent-frame leakage; OCR deletion/substitution/noise and missing/occluded evidence scenarios; per-month/per-hero/per-effect raw counts; precision/recall/F1, false positives/minute, event delay, calibration/abstention, worst-class and resource costs. Freeze parameters before each walk-forward test month.
- **Counterevidence/alternatives:** OCR can be wrong or absent; compactness penalties can harm some event classes; temporal processing may add latency/storage/annotation cost. A static visual baseline may be sufficient for single-frame effects. Keep OCR/temporal modules optional and do not add them to the runtime path without matched evidence.
- **Falsifiers:** no improvement on later-month holdouts; increased false positives/minute, delay, calibration error, or resource cost; poor robustness to OCR corruption/occlusion; or loss of rare-effect recall.
- **Evidence:** EXTERNAL source-domain method + DEFINITION/INFERRED project hypothesis. Project implementation, local replication, and evaluation NOT_RUN.
- **Policy disposition:** OFFLINE_ONLY; requires documented rights basis before media storage or annotation. No live capture, hidden tactical inference, GEP integration, bridge call, or device actuation.
- **Promotion eligibility:** NOT_ELIGIBLE; no project-specific evaluation gate has passed. Preserve as proposed adaptation only.


## ADAPT-OW2-004 — Optional compositional/hierarchical event-structure sidecar

- **Source claim ID:** OW2-SRC-042; source note: modules/overwatch-2/sources/OW2-LIT-004_GROUNDED_VIDEO_EVENT_DATASETS.md.
- **Target:** MOD-OW2 / EXP-OW2-001; offline rights-cleared stills/clips only.
- **Source-domain claim:** The survey distinguishes semantic event organization from temporal organization. It describes propositional, Davidsonian/template-slot, and string representations, and time-agnostic, interval, compositional, and hierarchical temporal structures. It argues that structured representations can reduce underspecification, that natural-language descriptions can complement formal structures, and that uncertainty matters for ambiguous video events.
- **Project adaptation (hypothesis):** Keep the existing flat effect record as the canonical base. Consider an optional sidecar for genuine multi-frame composites: structure_type (atomic/compositional/hierarchical), parent_effect_id, child_order, and typed temporal relation. Existing start_frame/end_frame/effect_track_id and UNKNOWN/ABSTAIN fields remain unchanged. Do not infer hierarchy from proximity or impose structure on simple still-image labels.
- **Not transferred:** No Overwatch-specific effect taxonomy, detector accuracy, event timing, annotation reliability, source rights, publisher permission, or live-use authorization is established by the survey.
- **Evaluation proposal:** On rights-cleared clips only, compare flat records against optional sidecar annotations for annotation agreement, ambiguity resolution, temporal-boundary consistency, coverage, and annotation effort. Keep clip/session groups intact across splits; preserve unknowns and adverse examples.
- **Counterevidence/alternatives:** Most effects may be atomic; a hierarchy can add cost and annotator disagreement; a flat track ID plus start/end frames may already be sufficient. Natural-language descriptions may communicate ambiguity better than forced formal slots.
- **Falsifiers:** No meaningful compositional/hierarchical examples in the target media; poor inter-annotator agreement; no improvement in reproducible identity or temporal boundaries; or material annotation-cost increase without corresponding utility.
- **Evidence:** EXTERNAL source-domain survey + DEFINITION/INFERRED project hypothesis. Project implementation, rights-cleared data, local replication, and evaluation NOT_RUN.
- **Policy disposition:** OFFLINE_ONLY; media rights gate remains mandatory. No live capture, GEP integration, hidden tactical inference, bridge call, or device actuation.
- **Promotion eligibility:** NOT_ELIGIBLE; no project-specific evaluation gate has passed. No schema/runtime change authorized by this entry.

## ADAPT-OW2-005 — Purpose-specific rights provenance for manual media import

- **Source claim IDs:** OW2-SRC-043, OW2-SRC-044, OW2-SRC-045, OW2-SRC-046, OW2-SRC-047; existing OW2-SRC-004 (Blizzard EULA).
- **Source notes:** modules/overwatch-2/sources/OW2-SRC-004_MANUAL_CAPTURE_AND_OFFLINE_RECORDING.md; modules/overwatch-2/sources/OW2-LIT-005_MULTIMODAL_DATA_PROVENANCE.md.
- **Target:** MOD-OW2 / EXP-OW2-001; offline media-import and annotation workflow only.
- **Source-domain claims:** Microsoft documents a user-operated capture mechanism; Blizzard's video policy permits certain community video productions subject to conditions; historical Blizzard Replay/Highlight documentation describes in-game review/export features; the ICLR 2025 provenance audit finds dataset-level licenses may not reflect restrictions inherited from original sources.
- **Project adaptation (hypothesis):** Keep capture strictly user-directed and separate from the companion. Before any media enters the experiment, use existing provenance fields to document both (a) underlying content rights/permission and (b) source/capture-platform terms, plus the specific intended purpose. Private local inspection, annotation, model training, public publication, and redistribution are separate permissions. Keep media private and outside public Git by default. Do not add an automated recorder, background capture, live detector, or haptic path.
- **Not transferred:** Microsoft capture instructions do not grant Blizzard content rights. Blizzard's community-video policy does not expressly authorize automated game-state analysis or model training. Historical Replay/Highlight notes do not prove current feature behavior. The paper does not decide Overwatch rights or publisher policy.
- **Existing schema:** DATA_DICTIONARY_AND_PROTOCOL.md already records source_url, source_owner, rights_basis, capture_method, captured_at_utc, policy_class, live_disposition, and retention_class. No schema change is proposed in this adaptation.
- **Acceptance proposal:** Each asset has a traceable source/owner, content-rights basis, source/capture terms, purpose-specific permission, capture method/date/hash, local access boundary, and retention class. Missing/ambiguous rights or retention rule => BLOCKED; no use of user possession or local capture as a substitute for permission.
- **Counterevidence/alternatives:** A personally created recording may be usable for some private purposes under terms or law not resolved by the inspected documents; requiring explicit permission for every local analysis use may be more conservative than necessary. Conversely, permissive video-sharing terms do not automatically authorize software processing. Seek authoritative clarification rather than infer either outcome.
- **Falsifiers:** A current, authoritative written permission covering the exact local/offline analysis and intended downstream use, or a clear prohibition, would update the per-use disposition. Neither outcome would automatically clear live integration or haptics.
- **Evidence:** EXTERNAL source evidence + DEFINITION/INFERRED project process hypothesis. No media ingested; no local replication, runtime implementation, or test.
- **Policy disposition:** OFFLINE_IMPORT_DESIGN_ONLY; automated/live use REVIEW_REQUIRED / UNKNOWN; haptics LIVE_DISABLED.
- **Promotion eligibility:** NOT_ELIGIBLE; no Overwatch asset rights record, project evaluation, or publisher response. Preserve as proposal only.

## ADAPT-OW2-006 — Research-only public-source POC and event-centric evaluation

- **Source claims:** OW2-SRC-048..057; full source synthesis in modules/overwatch-2/sources/OW2-POC-RESEARCH-ASSET-INVENTORY.md.
- **User decision:** On 2026-12-11, user directed that the current phase may use public internet datasets/models for technical proof-of-concept and that licensing review will be handled later. This is research-only authority; it does not authorize production distribution, live-game operation, device actuation, or bypassing anti-cheat/protected processes.
- **Hypothesis:** A staged pipeline can turn visual observations into bounded, time-stamped game events: (1) fixed-region/HUD detection, (2) object/ability class detection, (3) OCR or metadata parsing only when needed and privacy-filtered, (4) temporal grouping/deduplication/tracklets, (5) confidence and unknown/abstention, (6) normalized versioned module event envelope.
- **Best initial baselines:** pretrained OW2 killfeed detector on the supplied 45-image test split; simple crop/template or color/shape baseline; generic object detector baseline; then a separate temporal event grouper. Do not use the reported model-card mAP/latency as local results.
- **Broader class candidate:** Roboflow OW2Duplicate-merged / OW2Duplicate listings report ~14.4k images and 47/48 classes. The classes include named ultimates/abilities but also event-like labels. Dataset provenance, duplicate groups, class balance, annotation semantics, and splits are unknown; inspect before training.
- **Temporal adaptation:** From OW2-SRC-057, adopt event-level evaluation as a measurement principle: tIoU-based interval matching, multi-threshold event precision/recall/F1, onset/offset error, false events/minute, and temporal fragmentation. Its pose-based human anomaly model and physical duration assumptions are not transferred to game VFX.
- **Data split:** Group by source recording/match where possible; deduplicate exact and perceptual near-duplicates before split. The 453-image killfeed set reports two source recordings but does not document group-isolated splits. The 14.4k Roboflow variants may overlap and must not be treated as independent samples.
- **Research-only asset disposition:** public assets may be staged in a private local research cache while rights/terms are UNREVIEWED_RESEARCH_ONLY. Keep binaries, model weights, raw videos, player handles, and private captures out of public Git. Commit only source manifests, hashes, code, and non-identifying aggregate metrics. Do not infer permission from public accessibility.
- **Acceptance gates:** parse exact files/counts/classes; hash assets; inspect label quality and privacy; record hardware/runtime; evaluate per-class detection metrics and raw TP/FP/FN; evaluate event tIoU/F1 and false events/minute; record p50/p95 latency; preserve unknown/abstention cases. Local execution required before claiming replication.
- **Counterevidence/limits:** 453 images are very small and likely narrow-domain; random split may leak correlated frames. The 14k ability dataset lacks public methodological detail. ORA is legacy and limited to older Overwatch observer video. Parsertime event data may not align to video timestamps. A good detector score does not establish event timing or full pipeline reliability.
- **Falsifiers:** no stable label semantics, no independent source-group holdout, unacceptably high false events/minute, large patch/HUD domain shift, or inability to align event ground truth would falsify the proposed path for that dataset/use.
- **Status:** PROPOSED / NOT_PROMOTED / LOCAL_REPLICATION_NOT_RUN. Research source discovery is complete for this cycle; asset download and inference are next.


## ADAPT-OW2-007 — Local multi-detector event surface with explicit GEP parity limits

- **Source claims:** OW2-SRC-049 (narrow killfeed detector); OW2-SRC-056 (generic gameplay-event pipeline pattern); OW2-SRC-057 (event-centric temporal evaluation). Full source inventory: `modules/overwatch-2/sources/OW2-POC-RESEARCH-ASSET-INVENTORY.md`.
- **User direction:** 2026-12-11; stack multiple local detectors to approximate useful event coverage without calling the Overwolf API.
- **Project hypothesis:** Independent specialist detectors for killfeed rows, visible HUD state, ability/effect classes, and optionally authorized audio can feed a temporal event assembler and late-fusion layer. The output can use the project's internal normalized event envelope, while retaining source-specific evidence, timestamps, uncertainty, and abstention.
- **Critical scope limit:** this is not full Overwolf API replication. Local media cannot recreate hidden provider state or events absent from the recording. Initial mapping is partial for game_info, match_info, kill, assist, and death; roster is unsupported; gep_internal is replaced only by local-pipeline health. No feature is FULL_PARITY.
- **Not transferred:** the killfeed model does not parse event semantics; the generic PUBG prototype is not an Overwatch benchmark; the event-centric paper concerns human-centric video anomaly detection, not game VFX. None establishes Overwatch accuracy, audio cues, exact timing, GEP equivalence, publisher permission, or haptic safety.
- **Evaluation:** matched offline fixtures; each detector alone, pairwise combinations, and late fusion; per-class raw TP/FP/FN; calibration and selective risk/coverage; event F1/tIoU at multiple thresholds; onset/offset error; false events/minute; duplicate/fragmentation rate; missing-modality and timestamp-corruption tests. Keep match/video groups isolated and preserve a sealed chronological holdout.
- **Assumptions/counterevidence:** multiple detectors may share correlated visual errors; modality agreement is not independent confirmation. HUD visibility and audio vary by recording. Some GEP fields may be fundamentally unobservable from the selected media.
- **Falsifiers:** no reproducible improvement over specialist baselines; false-event rate or latency becomes unacceptable; source timestamps cannot be aligned; class semantics/duplicates invalidate the dataset; the required signal is not observable in the input.
- **Evidence:** EXTERNAL source-domain architecture/evaluation support + DEFINITION/INFERRED project hypothesis. User-reported killfeed baseline remains USER_REPORTED and does not validate fusion. No local multimodal implementation or test.
- **Status:** PROPOSED / NOT_PROMOTED / DESIGN_ONLY.
- **Policy:** OFFLINE_ONLY; no live capture, provider call, process access, bridge call, or device actuation. Player identity extraction and roster reconstruction excluded.


## ADAPT-OW2-008 — Evaluate audio-visual event localization as a staged Overwatch candidate

- **Source claim:** OW2-SRC-058; full-text note `modules/overwatch-2/sources/OW2-LIT-006_DEL_DENSE_AUDIO_VISUAL_EVENT_LOCALIZATION.md`.
- **Target:** MOD-OW2 / TASK-OW2-POC-001; offline temporal event assembly and optional audio/visual fusion.
- **Source-domain claim:** DEL uses masked audio-visual attention, score-based inter/intra-sample contrastive learning, and multi-scale temporal path aggregation to localize overlapping events. The paper reports benchmark-specific improvements and an UnAV-100 modality ablation where audio+video outperforms audio-only and video-only.
- **Project adaptation (hypothesis):** After specialist visual baselines and data integrity checks, compare visual-only, audio-only (if authorized media and labels exist), simple late fusion, and a temporal cross-modal fusion candidate. Evaluate on matched clips and event labels with synchronized timestamps; retain per-modality evidence and missing-modality states.
- **Not transferred:** No Overwatch HUD/ability/killfeed performance, game-specific event taxonomy, audio cue reliability, GEP/API parity, real-time latency, publisher permission, or device behavior is established. The paper's general video benchmarks and features are not directly transferable.
- **Acceptance:** source-grouped train/validation/holdout; exact/perceptual duplicate controls; modality ablations; event mAP/F1 at multiple tIoU thresholds; onset/offset error; false events/minute; calibration/abstention; missing/corrupt modality and timestamp-shift tests; resource/latency measurements. Compare against a simple late-fusion baseline before considering DEL-like coupling.
- **Counterevidence/alternatives:** audio and visual streams may be asynchronous or only weakly related; game audio can be masked by music/voice; visual detectors may share correlated errors; a small labelled dataset may not support multimodal training.
- **Falsifiers:** no stable audio/visual temporal alignment; no held-out improvement over unimodal or simple late-fusion baselines; adverse false-event/latency/resource tradeoff; or inadequate source-grouped labels.
- **Evidence:** EXTERNAL paper-domain evidence + DEFINITION/INFERRED project hypothesis. Full text inspected; no local replication or Overwatch-specific evaluation.
- **Status:** PROPOSED / NOT_PROMOTED / NOT_IMPLEMENTED.
- **Policy:** OFFLINE_ONLY; audio branch remains conditional on purpose-specific media rights and retention review; no live capture, provider call, bridge call, or device actuation.


## ADAPT-OW2-009 — Non-destructive duplicate and split-leakage audit before ability-detector training

- **Source claims:** OW2-SRC-050 and OW2-SRC-051 public Roboflow version metadata; OW2-SRC-059 / OW2-LIT-007 full-text leakage taxonomy and retrieval method.
- **Project observation:** the 47-class merged project exposes 14,376 current images and four versions; its v3 augmentation-expanded training count is exactly twice v4 while validation/test counts are unchanged. The related 48-class project exposes 14,479 images and four versions, with an added `Assists` class. Neither public page exposes per-class counts, annotation definitions, or source-group split methodology.
- **Adaptation:** keep all source versions as one related candidate family until cross-version exact/perceptual/embedding comparisons establish otherwise. Parse immutable manifests, hash files, group exact duplicates, generate candidate near-duplicate pairs, inspect them, then create source-recording/match/session-grouped splits before training. Report class counts and label quality from the actual annotations, not page-level image totals.
- **Split interpretation:** the merged v3 count is augmentation-expanded and not an independent 24,730-image source corpus. Do not compare v3 against v4 as independent data or holdout.
- **Assumptions/counterevidence:** same owner/workspace prefix and related names imply likely source-family relationship but do not prove file overlap. Equal image totals across separate projects do not prove identical contents. pHash/dHash and embeddings produce candidates, not semantic proof; thresholds must be calibrated on known pairs.
- **Acceptance:** actual source archives/manifests inspected; per-class image and instance counts computed; annotation class IDs and box validity checked; exact SHA-256 duplicates and reviewed near-duplicate groups recorded across versions; source IDs recovered where possible; no duplicate/source group crosses splits; a sealed source-grouped holdout created; raw audit manifest retained.
- **Falsifiers:** source lineage is independent and verified by hashes/provenance; no duplicate leakage found after a sufficiently sensitive and validated audit; or class definitions cannot be recovered well enough to create reliable labels.
- **Evidence:** EXTERNAL public metadata + DERIVATION of augmentation/split arithmetic + INFERRED source-family grouping. Binary/annotation audit NOT_RUN; class balance and leakage status UNKNOWN.
- **Status:** PROPOSED / NOT_PROMOTED / TRAINING_BLOCKED.
- **Policy:** private offline research only; source binaries remain outside public Git; no production rights or publisher permission inferred.

## ADAPT-OW2-010 — Conservative exact-hash and perceptual-candidate dataset audit

- Source: OW2-SRC-060 / OW2-LIT-008, arXiv:2304.02296.
- External claim: the paper uses 64-bit DCT pHash plus rotation/flip variants to detect exact and transformed duplicates and reports substantial cross-split leakage in its own geospatial dataset.
- Project adaptation: implement immutable SHA-256 as exact-byte baseline and a cheap dHash candidate screen; preserve candidate pairs for human review; later calibrate thresholds against manually labelled Overwatch pairs and add DCT pHash/rotation-flip variants only if measured useful.
- Important distinction: current POC dHash is not the paper's pHash method; no paper threshold or reported leakage rate is transferred.
- Acceptance: known positive/negative pair set; precision/recall and adverse false-match examples; source-group-aware cross-split comparison; immutable raw manifest; no automatic deletion or promotion.
- Falsifiers: candidate retrieval has unacceptable false positives/false negatives or adds no value over exact hashes for this domain.
- Evidence: EXTERNAL method claim + DEFINITION/INFERRED project proposal. No Overwatch dataset evaluation or local replication.
- Status: PROPOSED / NOT_PROMOTED / PARTIALLY_IMPLEMENTED_AS_DHASH_SCREEN.
- Policy: offline private dataset audit only; no media upload or live game/bridge/device operation.

## ADAPT-OW2-011 — Conditional synthetic correctness gate for offline dataset audit

- **Source:** OW2-TEST-LEDGER-001 / SYNTH-OW2-001..015.
- **Claim:** the local audit POC passes 15 synthetic unit/integration tests, including a known SHA-256 vector, 64-bit Hamming metric properties, COCO bbox normalization, exact duplicate grouping, dHash candidate retrieval, path-boundary checks, read-only source invariance, and count reconciliation.
- **Evidence class:** DERIVATION + SYNTHETIC + UNIT_VERIFICATION.
- **Mathematical basis:** 64-bit Hamming distance is a metric by its coordinate-wise mismatch definition; 2,000 seeded triplets test implementation conformance. COCO normalization is tested on a known-dimension fixture.
- **Conditional promotion:** PROMOTED_TO_SYNTHETIC_POC_GATE only. This does not promote dHash as a validated duplicate detector, does not certify real dataset integrity, and does not authorize training.
- **Non-promotion conditions:** real Overwatch precision/recall unknown; dHash threshold uncalibrated; source groups/cross-version lineage unknown; Windows PowerShell unexecuted; GitHub Actions run not observed.
- **Falsifiers:** failures on known fixtures, source mutation, count reconciliation errors, false classification of COCO pixel boxes, or unsafe path resolution.
- **Status:** CONDITIONAL_PROMOTION / SYNTHETIC_ONLY / REAL_DATA_BLOCKED.
- **Implementation:** repository source under modules/overwatch-2/tools/dataset-audit/; test ledger modules/overwatch-2/experiments/OW2_SYNTHETIC_TESTS_LEDGER.md.

## ADAPT-OW2-012 — Explicit missing-label and orphan-annotation diagnostics

- **Claim:** the audit should not silently treat a YOLO export without a labels/ directory as a complete zero-object dataset, and should not silently discard COCO annotations whose image references are absent or malformed.
- **Implementation:** emit LABEL_DIRECTORY_MISSING for a YOLO root without labels/; emit ORPHAN_COCO_ANNOTATION or MALFORMED_COCO_ANNOTATION for COCO records that cannot be associated with a valid image reference.
- **Evidence:** SYNTH-OW2-016 and SYNTH-OW2-017; local POC v0.3 tests PASS; repository source and regression tests committed.
- **Conditional promotion:** PROMOTED_TO_SYNTHETIC_PARSER_GATE only. Real export behavior and complete COCO/YOLO interoperability remain unverified.
- **Falsifiers:** valid supported export fixtures spuriously trigger these diagnostics, or malformed records still abort the audit.
- **Status:** CONDITIONAL_PROMOTION / SYNTHETIC_ONLY / CI_NOT_VERIFIED / REAL_DATA_BLOCKED.

## ADAPT-OW2-013 — Orphan YOLO label-file detection

- **Claim:** a YOLO audit should detect label files with no matching image, complementing missing-label and orphan-image checks.
- **Implementation:** build an expected label-path set from discovered images and report any labels/*.txt file outside that set as ORPHAN_LABEL_FILE.
- **Evidence:** SYNTH-OW2-018; local v0.4 suite 18/18 PASS; py_compile PASS; initial RED test exposed and guided correction of the expected-label set population.
- **Conditional promotion:** PROMOTED_TO_SYNTHETIC_ANNOTATION_COMPLETENESS_GATE only.
- **Unknowns:** real Roboflow export layouts, nested directory conventions, case-sensitive filesystem differences, and Windows path behavior not verified.
- **Status:** CONDITIONAL_PROMOTION / SYNTHETIC_ONLY / CI_NOT_VERIFIED / WINDOWS_NOT_RUN / REAL_DATA_BLOCKED.

## ADAPT-OW2-014 — Repository CI verification for synthetic dataset-audit gates

- **Evidence:** GitHub Actions workflow run 48919110872, run 7, commit 59e0bc657059117cae835dc8eb33e543ec2fbe4e.
- **Observed result:** synthetic-audit-tests job SUCCESS; 16 repository tests PASS; Python 3.12.16 / Pillow 13.0.0; py_compile SUCCESS.
- **Conditional promotion:** PROMOTED_TO_REPOSITORY_CI_SYNTHETIC_GATE. This confirms the committed parser/tests pass the configured Linux CI environment at that commit.
- **Not established:** Windows PowerShell behavior, real Roboflow export correctness, dHash precision/recall, source-group independence, cross-version lineage, or training readiness.
- **Status:** CI_VERIFIED / SYNTHETIC_ONLY / WINDOWS_NOT_RUN / REAL_DATA_BLOCKED.

## ADAPT-OW2-015 — Reject unsupported single-file inputs

- **Claim:** the utility must not interpret arbitrary non-JSON files as YOLO directories and emit a misleading zero-image report.
- **Implementation:** accept a directory for YOLO or a .json file for COCO; reject other single-file inputs with an explicit ValueError.
- **Evidence:** SYNTH-OW2-019; local v0.5 19/19 tests PASS; py_compile PASS; repository source/test updated.
- **Conditional promotion:** PROMOTED_TO_SYNTHETIC_INPUT_CONTRACT_GATE only.
- **Unknowns:** Windows path behavior and nonstandard COCO extensions remain unverified.
- **Status:** CONDITIONAL_PROMOTION / SYNTHETIC_ONLY / GITHUB_CI_PENDING / WINDOWS_NOT_RUN / REAL_DATA_BLOCKED.

## ADAPT-OW2-016 — CI verification of explicit dataset input contract

- **Evidence:** GitHub Actions run 48919292509 / run 9 / commit 6f9f36dc7ca8339c233d9fd2a791bd9670379e41.
- **Result:** synthetic-audit-tests SUCCESS; 17/17 repository tests PASS; Python 3.12.16 / Pillow 13.0.0; py_compile PASS.
- **Conditional promotion:** PROMOTED_TO_REPOSITORY_CI_SYNTHETIC_GATE for the committed input-type guard and existing parser checks.
- **Not established:** Windows PowerShell execution, real Roboflow export behavior, duplicate-detection precision/recall, source grouping, split independence, or training readiness.
- **Status:** CI_VERIFIED / SYNTHETIC_ONLY / WINDOWS_NOT_RUN / REAL_DATA_BLOCKED.

## ADAPT-OW2-017 — Per-run pseudonymous telemetry for local dataset audit

- **Source claim ID:** None; this is an implementation-derived engineering hypothesis, not an external-paper adaptation.
- **Target:** MOD-OW2; offline dataset audit tooling and experiment telemetry.
- **Claim/hypothesis:** Aggregate operational measurements can be exported with reduced direct-identification exposure by replacing relative asset paths with per-run HMAC identifiers under an ephemeral random key, while excluding raw content hashes and annotation details.
- **Derivation:** HMAC-SHA256 provides keyed pseudorandom identifiers for the same path under a fixed key. A fresh random 256-bit key per run prevents deterministic cross-run linkage when the key is not persisted. Truncation to 96 bits yields 24 hexadecimal characters; collision probability is negligible at the intended small-to-medium dataset sizes but is not zero. No claim of formal anonymity is made.
- **Proposed feature:** Opt-in --telemetry / PowerShell -Telemetry; output only aggregate counts, allow-listed split/decode states, issue-kind counts, and per-run asset IDs. No automatic upload.
- **Assumptions:** The key is generated from a cryptographically secure random source; the telemetry file is not combined with other identifying artifacts; output handling remains local unless the user chooses otherwise.
- **Counterevidence / limits:** Full audit outputs still contain paths, exact hashes, and detailed rows. HMAC path identifiers remain linkable within a single telemetry file. A compromised runtime could expose the ephemeral key. 96-bit truncation is not collision-free. This is data minimization/pseudonymization, not anonymization or a privacy guarantee.
- **Falsifiers:** Any test showing raw paths, file hashes, class names, annotation details, or persisted key in telemetry.json; identical asset IDs across independently keyed runs; inconsistent aggregate reconciliation; telemetry generated without explicit opt-in.
- **Acceptance:** Synthetic tests cover key rotation, fixed-key determinism, no raw identifiers, count reconciliation, invalid key rejection, and opt-in behavior; exact GitHub CI pass required.
- **Evidence class/status:** DERIVATION + SYNTHETIC TEST DESIGN; implementation committed; CI PENDING at record creation; real-data and privacy review NOT_RUN.
- **Promotion eligibility:** Conditional promotion only to a synthetic telemetry contract after CI verification. No real-data, anonymity, or security certification claim.
- **Approval:** User approval gate remains required for any broader module adoption.


### Run 1 / Global Cycle 85 / Turn 1 — claim/adaptation intake disposition

- **Scope:** Fortnite Zero Build provider lifecycle and health-state definition.
- **External source lineage:** official Overwolf GEP lifecycle and provider/per-feature health semantics already inventoried in `modules/fortnite-zero-build/sources/OFFICIAL_SOURCE_INVENTORY_CYCLE5.md` and `sources/SOURCE_REGISTER.md`; no new external source claim was added in this turn.
- **Project adaptation:** the user approved keeping provider availability, feature subscription, transport connection, and observation freshness orthogonal. The module-specific definition is recorded in `modules/fortnite-zero-build/architecture/contracts/PROVIDER_LIFECYCLE_CONTRACT.md` v1.0.0.
- **Evidence class:** DEFINITION + EXTERNAL source semantics; no local runtime observation or empirical result.
- **Limits/falsifiers:** actual provider behavior, health freshness, reconnect semantics, and local client mapping remain unverified; any future implementation must test the documented transitions against pinned provider contracts and synthetic edge cases.
- **Promotion:** none. No new claim is submitted to the promoted-claims ledger.


### FTNZB-ADAPT-2026-12-13-001 — Provider data minimization and version/retention boundaries

- **Source claim IDs:** Existing Fortnite official-source inventory Cycle 5 entries SRC-FTNZB-001 through SRC-FTNZB-003; current official Overwolf GEP lifecycle, Electron reference, and health-status documentation inspected 2026-12-13.
- **Target:** MOD-FTN-ZB; source adapter, event normalization, local diagnostics, and retention boundary.
- **External claims:** discrete GEP events are not stored and require an active listener; game-info values are held in a provider-side dictionary and may become stale; Overwolf warns against logging GEP data; per-game DEV/PROD and feature availability vary; health status may lag actual status by about ten minutes.
- **Adaptation:** propose minimal required-feature subscription, no raw GEP payload logging/persistence, allow-listed derived fields, session-only default retention, and explicit schema/adapter/provider-version plus source/health timestamps on derived records.
- **Derivation status:** DERIVATION / PROPOSED; recommendations are not current implementation facts. Provider dictionary lifetime is unspecified. Installed runtime version, local client mapping, app storage behavior, and deletion semantics remain UNKNOWN / NOT_RUN.
- **Falsifiers:** raw payload or direct identifiers appear in persistent output; session data survives declared expiry; schema meaning changes without version mismatch rejection; stale/aggregate health is treated as current feature-level health.
- **Artifact:** modules/fortnite-zero-build/sources/FTNZB-SRC-003-TECHNICAL-PRIVACY-VERSIONING-RETENTION-2026-12-13.md.
- **Evidence:** EXTERNAL + DERIVATION; no empirical or synthetic test performed; no promotion submitted.
- **Rights:** UNKNOWN / DEFERRED per user instruction; no rights clearance inferred.


### FTNZB-ADAPT-2026-12-14-001 — Explicit normalized event contract versioning and immutable source lineage

- **Source claim ID:** FTNZB-LIT-001; full-text intake: `modules/fortnite-zero-build/sources/FTNZB-LIT-001-EVENT-SCHEMA-EVOLUTION-2026-12-14.md`.
- **External source:** Overeem, Spoor, Jansen, and Brinkkemper (2021), *An Empirical Characterization of Event Sourced Systems and Their Schema Evolution — Lessons from Industry*, arXiv:2104.01146v1; Journal of Systems and Software 178, article 110970; DOI 10.1016/j.jss.2021.110970.
- **Target:** MOD-FTN-ZB; normalized event interchange contract.
- **Source-domain findings:** the qualitative study of 19 event-sourced systems and 25 engineers identifies explicit schema evolution approaches, including versioned events, and reports tradeoffs such as application-logic pollution, transformation cost, and immutability risks. The study does not define game-provider envelopes and does not establish a best technique for this module.
- **Project adaptation (DERIVATION / PROPOSED):** require each normalized event to carry an explicit schema version and stable event type; keep immutable observation provenance and lifecycle references separate; use a new major version/new event type for incompatible semantic changes; preserve unsupported versions/types opaquely and abstain; represent corrections as new linked records rather than mutating prior observations/events.
- **Not transferred:** event sourcing, durable event stores, replay, CQRS, upcasting, data migration, or any performance claim. The module's envelope is an interchange/normalization contract, not an event-sourcing implementation.
- **Acceptance/falsifiers:** future offline fixtures must prove unsupported versions/types abstain, old records remain unchanged, corrections use new IDs/links, and breaking semantic changes require explicit major-version handling. Any silent reinterpretation or historical mutation falsifies the adaptation.
- **Counterevidence/limits:** versioned events may increase application-logic complexity; the study's volunteer qualitative sample does not statistically rank techniques and does not generalize directly to real-time game-provider systems.
- **Evidence:** EXTERNAL source-domain evidence + DERIVATION. Contract design artifact readback VERIFIED; validator execution and project-specific behavior NOT_RUN.
- **Policy/safety:** offline design only; rights UNKNOWN/DEFERRED; no live-use or bridge/device permission inferred.
- **Promotion eligibility:** NOT_ELIGIBLE_FOR_PROJECT_PROMOTION; no project-specific synthetic or empirical acceptance test executed. No promoted-claims ledger entry created.
- **Review:** proposed adaptation retained for future offline validation.


### FTNZB-ADAPT-2026-12-14-002 — Partial-order semantics and bounded transient buffering

- **Source claim ID:** FTNZB-LIT-002; full-text intake: `modules/fortnite-zero-build/sources/FTNZB-LIT-002-STREAM-ORDERING-2026-12-14.md`.
- **External source:** Fragkoulis, Carbone, Kalavri, et al. (2024), “A survey on the evolution of stream processing systems,” *The VLDB Journal* 33, 507–541; DOI 10.1007/s00778-023-00819-8. Peer-reviewed journal survey; version of record 2023-11-22; full text inspected.
- **Source-domain findings:** streaming systems distinguish event, ingestion, and processing time; network and multi-source interleaving create out-of-order arrivals; watermarks/heartbeats require a progress assertion; reordering/buffering trades completeness against latency and memory; replay/revision adds state and processing cost.
- **Project source constraint:** retrieved Overwolf Fortnite GEP event documentation describes transient listener-delivered events but does not document a source sequence number, event timestamp, unique source event ID, watermark, or delivery guarantee in the examples inspected.
- **Project adaptation (DERIVATION / PROPOSED):** preserve collector admission order only as local ingestion order; retain event-time UNKNOWN absent source timestamp and uncertainty; compare monotonic receive time only within the same clock domain/generation; preserve partial order when source-time uncertainty intervals overlap; make observation-ID processing idempotent; do not suppress content-identical events; keep taxonomy aliases non-routable absent proven correlation; use only bounded in-memory FIFO buffering with configured count/byte/age limits; overflow/stale/clock failure latches a gap and abstention; no watermark, event-time reorder, disk queue, replay, or exactly-once claim in v1.0.0.
- **Expected benefit:** avoid false causal ordering and false deduplication; bound memory and stale-event exposure; make event loss/degraded states explicit.
- **Risks/counterexamples:** conservative abstention may lose valid actions; local callback order may differ from source occurrence order; no numeric queue thresholds are set; the survey's distributed systems are not a direct performance model for this local provider adapter.
- **Acceptance/falsifiers:** future synthetic fixtures must prove time-domain separation, cross-clock incomparability, overlap abstention, idempotency only on stable observation identity, repeated legitimate events retained, alias non-double-routing, bounded queue overflow latch, and recovery gating. Any content-only suppression, false event-time claim, unbounded queue, or route after overflow falsifies the adaptation.
- **Artifact:** `modules/fortnite-zero-build/architecture/contracts/EVENT_ORDERING_DEDUP_BUFFER_CONTRACT_v1.0.0.md`.
- **Evidence:** EXTERNAL source-domain evidence + DERIVATION; contract/readback VERIFIED. Offline validator execution, project-specific behavior, and runtime/performance NOT_RUN.
- **Promotion eligibility:** NOT_ELIGIBLE_FOR_PROJECT_PROMOTION; no project-specific synthetic or empirical acceptance tests executed. No promoted-claims ledger entry created.
- **Policy/safety:** offline documentation only; rights UNKNOWN/DEFERRED; no live-use or bridge/device permission inferred.


### FTNZB-ADAPT-2026-12-14-003 — Separate provider generation from match epoch
- **Origin:** FTNZB-FEAT-001-LIFECYCLE-001; Run 2 / Global Cycle 89 / Turn 2.
- **Source claims:** Overwolf GEP documents transient listener-delivered game events, persistent/queryable Game Info, required-feature registration, and increased missing/unreliable event risk when registration occurs late; Fortnite catalog documents matchStart/matchEnd and Zero Build mode evidence. Sources retrieved 2026-12-14: https://dev.overwolf.com/ow-native/live-game-data-gep/live-game-data-gep-intro/ and https://dev.overwolf.com/ow-native/live-game-data-gep/supported-games/fortnite/.
- **Observed design problem:** a single generic session identifier can conflate application lifetime, provider transport reconnect, feature registration, mode evidence, and actual match lifecycle; late registration means a current state snapshot cannot recreate lost discrete events.
- **Adaptation (DERIVATION / PROPOSED):** maintain independent app-instance, provider-connection-generation, feature-subscription-generation, mode-evidence-generation, and local match-epoch identities. Require current-generation subscription and fresh positive Zero Build evidence before accepting matchStart; close the epoch at matchEnd; invalidate it on reconnect, stale/conflicting mode evidence, or event-gap detection; never infer a missed matchStart or backfill transient events from persistent Game Info.
- **Expected benefit:** prevent stale callbacks and late-start uncertainty from being mistaken for current match evidence; avoid cross-match event leakage.
- **Risks/counterexamples:** conservative epoch invalidation can discard valid late events; provider may later document stable match identity/replay features that permit stronger correlation, but none are adopted here.
- **Falsifiers:** stale-generation callback changes current match state; event is routed without fresh mode/subscription/provenance; match epoch survives reconnect; missing matchStart is inferred from a current snapshot; or a lifecycle transition creates command/authorization/target state.
- **Artifact:** modules/fortnite-zero-build/architecture/contracts/SESSION_MATCH_LIFECYCLE_CONTRACT_v0.1.0.md.
- **Evidence:** EXTERNAL official documentation + DERIVATION; repository readback VERIFIED; implementation and offline transition tests NOT_RUN.
- **Promotion:** NOT_ELIGIBLE_FOR_PROJECT_PROMOTION; no project-specific synthetic/empirical acceptance tests executed. No promoted-claims ledger entry.


### FTNZB-ADAPT-2026-12-14-004 — Prioritized lifecycle transition coverage

- **Origin:** Run 2 / Global Cycle 90 / Turn 1; FTNZB-FEAT-001-LIFECYCLE-TEST-001.
- **Source claim:** FTNZB-LIT-003; full-text intake `modules/fortnite-zero-build/sources/FTNZB-LIT-003-FSM-TEST-PATHS-2026-12-14.md`.
- **External source:** Rechtberger et al., “Prioritized Variable-length Test Cases Generation for Finite State Machines,” arXiv:2203.09596v1 (2022); accepted at the 6th ITEQS workshop associated with IEEE ICST 2022 per paper text; peer-review status not independently confirmed.
- **Source-domain finding:** FSM test suites can be generated under explicit start/end-state, prioritized-state/transition, and bounded-path-length constraints. Across the authors' 180 study instances, no method was universally best; classical FSM path coverage detected two-transition consistency defects less effectively than single-transition defects in the reported configurations.
- **Project adaptation (DERIVATION / PROPOSED):** maintain an explicit transition-coverage matrix for the Zero Build lifecycle model. Prioritize qualifying matchStart, matchEnd, reconnect invalidation, mode ambiguity, gap latch/recovery, and stale-generation rejection. Bound synthetic path length and require declared initial/terminal states. Retain separate multi-event consistency cases for epoch leakage, duplicate identity, and stale callbacks rather than assuming edge coverage is sufficient.
- **Expected benefit:** expose missing lifecycle transitions and test-path omissions without relying on an informal list of examples.
- **Risks/counterevidence:** test-path minimization can omit interaction defects; the paper's results depend on its models, priorities, path lengths, and fictional defect distribution. A compact suite must not be described as exhaustive without a formal coverage proof.
- **Acceptance/falsifiers:** a future coverage report must enumerate all modeled states/transitions and generated paths; any safety-priority transition absent from the suite, or any multi-event consistency defect missed by a claimed complete criterion, falsifies the coverage claim.
- **Current implementation:** 23 deterministic tests pass for the current pure reference model. No PSMT generator, transition coverage matrix, mutation campaign, or project-specific defect experiment was implemented in this turn.
- **Evidence:** EXTERNAL + DERIVATION/PROPOSED; no empirical transfer or promotion.
- **Promotion eligibility:** NOT_ELIGIBLE_FOR_PROJECT_PROMOTION.

### FTNZB-ADAPT-2026-12-14-005 — Concise lifecycle status projection

- **Origin:** Run 2 / Global Cycle 90 / Turn 2; FTNZB-FEAT-001-STATUS-PROJECTION-001.
- **Source claim:** FTNZB-LIT-004; full-text intake `modules/fortnite-zero-build/sources/FTNZB-LIT-004-HUMAN-TRUST-TRANSPARENCY-2026-12-14.md`.
- **External source:** Akash et al., “Human Trust-based Feedback Control,” arXiv:2006.16353v1 (2020). Preprint says accepted for IEEE Control Systems Magazine; final bibliographic details not independently confirmed.
- **Source-domain finding:** transparency can help users make informed decisions but can also increase workload; best level depends on context and modeled trust/workload. Study was a simulated reconnaissance decision-aid with 221 participants, 25 removed as response-time outliers, and fixed transparency conditions used for model parameterization.
- **Project adaptation (DERIVATION / PROPOSED, partially implemented offline):** provide one explicit lifecycle/source state, short reason, and recovery hint. Fail closed: source faults, missing subscription, event gaps, stale/conflicting mode, or ambiguous epoch mask active status. Only the existing lifecycle admission predicate can project MATCH_ACTIVE. No adaptive disclosure, inferred user trust/workload, or extra telemetry.
- **Expected benefit:** users are less likely to interpret silence, stale events, or partial connectivity as a confirmed active match; status remains low-volume and actionable only as information.
- **Risks/counterevidence:** warnings may be overlooked or over-notify; excessive detail may increase workload; a status projection cannot ensure that users understand it. No UI usability/accessibility study was run.
- **Acceptance/falsifiers:** deterministic state matrix; active display must imply `observation_eligible=True`; every degraded/unknown state must show a reason and non-executable recovery hint; no command/target/authorization/bridge/device fields. User study and actual UI integration remain future work.
- **Implementation evidence:** `poc/session-match-lifecycle/status_projection.py` and `test_status_projection.py`; 15/15 offline tests pass. Exact committed file blobs read back. This validates only the projection function, not a graphical UI or user comprehension.
- **Promotion eligibility:** NOT_ELIGIBLE_FOR_PROJECT_PROMOTION; product transfer remains unvalidated.

### FTNZB-ADAPT-2026-12-14-006 — Versioned context/event projection with explicit upcasting

- **Origin:** Run 2 / Global Cycle 93 / Turn 1; FTNZB-KNOW-001 in modules/fortnite-zero-build/ledgers/KNOWLEDGE_APPLICATION_LEDGER.md.
- **Source claim:** In the studied event-sourced systems, event-schema evolution used multiple tactics with distinct benefits/liabilities; the paper does not identify a universally best tactic.
- **External source:** Overeem et al., arXiv:2104.01146v1 (2021), published Journal of Systems and Software 178 (2021), DOI 10.1016/j.jss.2021.110970.
- **Project adaptation (DERIVATION / PROPOSED):** Keep normalized event/context envelopes explicitly versioned and keep raw source observations separate. Where backward compatibility is required, use a small explicit pure upcaster registry; never silently mutate raw observations or infer unsupported versions. Preserve match/session epoch, source provenance, freshness disposition, and unknown/abstention semantics through every upcast. Do not introduce full event sourcing or a durable event store solely from this paper.
- **Relationship to active focus pair:** Session/match lifecycle supplies the epoch/provenance admission facts; mode/context projection consumes only a versioned, admitted observation bound to that epoch. The adapter/upcaster boundary must preserve this relationship and prevent old-context replay into a new match.
- **Acceptance/falsifiers:** Golden v1/v2 fixtures; deterministic and idempotent upcasts; no input mutation; unknown-version abstention; epoch/provenance preservation; no raw identifier/payload leakage; compare runtime and complexity against strict-version rejection baseline. Reject the adaptation if it adds material overhead without compatibility benefit or weakens abstention/privacy.
- **Evidence:** EXTERNAL source claim; project adaptation is DERIVATION / PROPOSED. No implementation, benchmark, or project-specific validation claimed.
- **Promotion eligibility:** NOT_ELIGIBLE_FOR_PROJECT_PROMOTION; external-domain result does not establish Fortnite transfer.

## ADAPT-OW2-018 — Oracle-local immutable matching graph input boundary

- **Origin:** Run 2 / Global Cycle 96 / Turn 19; OW2-PAIR-001.f; Stage 8 architecture adaptation.
- **Source claim ID:** None. This is a user-approved architecture adaptation, not an external-literature claim or a new scientific claim.
- **Approved design authority:** User-approved MatchingGraphInputBoundary design recorded in modules/overwatch-2/TASK_HANDOFF.md, Run 2 / Global Cycle 96 / Turn 18, and YAML_PERSISTENCE_STATE_FOOTER.yaml, run_2_global_cycle_96_turn_18.approved_design.
- **Adaptation:** Add an oracle-local validation/canonicalization boundary that preserves the immutable raw input snapshot and produces one immutable normalized matching graph. Pass the same graph object to MC, MT, and LC. Keep each objective function and tie-policy implementation solver-specific; report objective optimum separately from the canonical representative; preserve unmatched prediction/truth identities.
- **Required invariants:** Never silently deduplicate conflicting edges; reject duplicate edge identities absent an approved aggregation policy; distinguish omitted partition metadata from explicitly empty metadata; deterministic machine-readable validation errors; canonicalization must not alter edge weights or matching eligibility; production evaluator remains untouched.
- **Plan:** docs/superpowers/plans/2026-12-15-matching-graph-input-boundary.md; commit 32f1d410a18f5da485c4f79ff15d3e766f7ffc70; exact readback blob b08e9df810adddb0102205391df91a8615fa799d.
- **Status:** USER_APPROVED_DESIGN / PLAN_WRITTEN / IMPLEMENTATION_NOT_STARTED / TESTS_NOT_RUN / NOT_EMPIRICALLY_VALIDATED.
- **Open review item:** Proposed 6x6 exhaustive-search cap is a plan-level bound only; user review required before implementation. No runtime/performance claim.
- **Risks/falsifiers:** Any solver receiving a different graph instance; canonicalization changing an edge, weight, or eligibility; non-deterministic errors/output under input permutation; raw snapshot mutation; production evaluator path modified; or exhaustive search exceeding the declared cap without fail-closed rejection.
- **Acceptance:** Reviewed/approved plan; exact boundary and solver tests pass on synthetic fixtures; raw outputs retained; exact GitHub fetchback and any applicable exact-commit CI verified. No objective winner or production transfer.
- **Promotion:** NOT_APPLICABLE; no new claim submitted or promoted.


## ADAPT-OW2-019 — Provisional pre-enumeration budget for the exhaustive matching oracle

- **Origin:** Run 2 / Global Cycle 96 / Turn 21; OW2-PAIR-001.f Stage 8 adjacent mathematical review.
- **Source claim ID:** OW2-KNOW-014.
- **Adaptation:** Keep exhaustive enumeration confined to the isolated synthetic oracle and reject oversized graphs before enumeration. The current 6-prediction × 6-truth proposal bounds the complete-graph candidate set at 13,327 partial matchings. Do not truncate results or treat this as a production/runtime limit.
- **Alternatives retained:** (A) fixed per-side vertex caps (simple and deterministic, but rejects some larger sparse graphs); (B) a deterministic search-node/candidate budget with fail-closed abort (more flexible, but needs carefully specified counting and partial-result disposal); (C) a separate polynomial-time assignment solver for larger graphs (different implementation/verification burden and must preserve objective semantics). No alternative is selected by this entry.
- **Risks:** No measured runtime or peak memory supports the value six. Vertex count alone is conservative for sparse graphs and may still be expensive on a dense graph. A cap change can alter which synthetic fixtures are admissible, so it must be versioned and tested.
- **Acceptance if adopted:** Preflight check occurs before any enumeration; stable GRAPH_SIZE_LIMIT_EXCEEDED error; no partial or truncated objective result; boundary tests cover each side independently and just-over-cap inputs; raw rejected input and error are retained; runtime/memory remain explicitly unmeasured unless benchmarked.
- **Status:** PROPOSED / USER_REVIEW_PENDING / NOT_IMPLEMENTED / NOT_BENCHMARKED. This proposal does not authorize implementation or change the immutable module goal.
- **Promotion:** NOT_APPLICABLE; no source claim promoted.


## ADAPT-TLS-001 — Separate strict TLS observations from control expectations

- **Origin:** Run 2 / Global Cycle 98 / Turn 32; TASK-POC-TLS-001 Stage 3 mathematical decomposition.
- **Source claim:** TLS-ORTHO-001; source/research note: `poc/tls-diagnostic/research/ORTHOGONAL-FAIL-SAFE-DEFAULTS-2026-12-15.md`.
- **Target:** Standalone Lovense PC TLS diagnostic POC; result classification and test-reporting layer only.
- **Source-domain claim:** Saltzer and Schroeder's fail-safe-defaults principle concerns access-control design. Its structural mapping is to the already approved strict TLS rule: accept only when `SslPolicyErrors == None`. This is not direct TLS evidence.
- **Project derivation:** Preserve raw handshake stage/outcome, callback invocation, certificate presence, and exact policy flags independently from whether the positive or negative control met its expected outcome. For the negative hostname control, PASS requires an observed strict rejection with the name-mismatch flag; pre-validation transport failure or rejection for another reason is not proof of hostname validation.
- **Formal predicate:** `AcceptCertificate(E) := (E == 0)`. Every defined non-zero flag, combination, and unknown non-zero value is rejected. Absence of callback evidence is not treated as zero.
- **Proposed adaptation:** Use distinct observation and expectation fields/statuses. Positive PASS requires established handshake, callback evidence, certificate present, and zero policy errors. Negative-control PASS requires callback evidence, rejection, and captured name mismatch. Pre-validation failures are INCONCLUSIVE/BLOCKED; a negative rejection without name mismatch is not a PASS.
- **Assumptions and limits:** The model relies on the documented flags-enum contract. Target Windows/.NET callback behavior and certificate identity across attempts remain untested. No new interface fields are approved by this ledger entry.
- **Falsifiers:** Non-zero policy flags accepted; negative-control PASS without observed name mismatch; pre-callback failure classified as hostname rejection; positive and negative outcomes conflated; proposed fields add ambiguity without useful discrimination.
- **Acceptance design:** Offline tests cover None, each defined non-zero flag, all defined combinations, unknown non-zero bit, absent certificate, callback-not-invoked/pre-validation failure, and positive/negative expected-outcome distinctions. Preserve raw per-case observations.
- **Evidence:** DERIVATION + STATIC_REVIEW; no tests, code, Windows execution, or endpoint request in this turn.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- **Safety/policy:** No account, game, provider, bridge, network endpoint, or device operation; no TLS bypass or trust-all behavior.
- **Promotion:** NOT_ELIGIBLE; project-specific acceptance gate not run.


## ADAPT-OW2-022 — Candidate-relation noninterference verification

- **Origin:** Run 2 / Global Cycle 101 / Turn 1; OW2-PAIR-001.e Stage 4 verification planning.
- **Source claim:** OW2-KNOW-017.
- **Target:** Synthetic f3/f4 integration-test layer for the proposed `PerceptualNeighborCandidate` diagnostic relation.
- **Adaptation:** Preserve the existing .e combined-pipeline contract and historical checkpoint. Before/after candidate metadata attachment/removal, assert exact invariance of f3 admission, source-group and split assignments, semantic/label status, temporal coordinates, TEMP-A membership, and event identity. Test candidate provenance, canonical pair identity, method/revision/threshold isolation, abstention, review provenance, and metadata preservation as separate diagnostic assertions.
- **Alternatives retained:** (A) attach read-only candidate metadata to the f3→f4 diagnostic envelope; (B) keep candidates in a sidecar audit report and join by immutable asset IDs only at reporting time. Do not select either until exact current API/test artifacts are reconciled. A candidate relation must not become a runtime grouping input.
- **Acceptance:** Exact current .e test artifact and source commit identified; existing tests preserved; candidate-specific focused tests pass; exact before/after authoritative output snapshots match; full suite/compile checks pass on the exact commit; raw outputs retained; no real-data or production claim.
- **Risks / falsifiers:** Redundant tests increase maintenance without new coverage; hidden coupling changes authoritative outputs; candidate metadata is dropped or mutates provenance; existing tests already cover equivalent assertions; sidecar is required by the actual API boundary.
- **Evidence:** DERIVATION + STATIC_REVIEW. Historical .e checkpoint is recorded in checklist/handoff but exact current test source was not fetched this turn. No implementation or tests executed.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.


## ADAPT-OW2-023 — Canonical Feature I/O and algorithm translation adapter

- **Source claim:** OW2-KNOW-018.
- **Target:** Shared cross-module feature data boundary, beginning with one Overwatch 2 representative feature.
- **Design:** Source-specific payload → feature normalizer → canonical feature record → algorithm adapter → canonical result record. Separate source evidence, normalized inputs, supervised targets, and algorithm outputs. Preserve stable IDs, schema/feature/adapter/algorithm versions, units, provenance, transform history, group/split lineage, uncertainty, abstention, and exact artifact/runtime metadata.
- **First implementation slice:** machine-validatable v0.1 schema plus one representative feature adapter only. Do not migrate all features or add an unnecessary runtime hop.
- **Acceptance:** schema validation; exact round-trip/field mapping; unknown/missing/malformed abstention; no target leakage into inference inputs; stable group/split lineage; adapter version pinning; deterministic fixtures; raw test results. Training is deferred until authorized Colab access and dataset provenance are verified.
- **Alternative retained:** direct feature-specific typed interfaces with offline conversion to the canonical record, rather than a runtime generic middleware layer.
- **Risks/falsifiers:** generic abstraction loses domain semantics, introduces unnecessary runtime cost, or forces fields with no valid meaning. If so, narrow the canonical core and retain domain-specific extension fields.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.

## ADAPT-OW2-024 — Croissant dataset manifest mapped to a separate canonical feature I/O contract

- **Origin:** Run 2 / Global Cycle 102 / Overwatch Module Cycle 101 / Turn 3; CANONICAL-FEATURE-IO-001 Stage 2.
- **Source claim:** OW2-KNOW-019.
- **Target:** The first project-owned canonical feature I/O schema and one representative Overwatch 2 translation adapter.
- **Proposal:** Evaluate Croissant 1.1 as an optional outer dataset manifest for dataset/resource/RecordSet/Field semantics, split declarations, provenance, and usage-policy references. Keep the project's canonical feature instance and canonical algorithm result as separately versioned project contracts. The adapter maps declared Croissant Field IDs and semantic types into canonical fields through an explicit mapping table; it must not guess from field names.
- **Separation invariants:** (1) source evidence and original values remain separate from normalized feature values; (2) targets/labels remain a distinct channel; (3) inference-input projection is an explicit allowlist and is invariant to target-only changes; (4) group identity and split assignment remain distinct and leakage constraints are checked separately; (5) unit/time/coordinate conversions are explicit, named, versioned transforms; (6) unknown/malformed mappings abstain or reject; (7) canonical result records link to input digest, adapter/algorithm/config identity, and uncertainty/status.
- **Implementation boundary:** One representative feature only. Prefer a direct/offline mapping adapter; do not introduce a runtime middleware hop unless measured need justifies it. No Colab, training, or data ingestion until a connected authorized controller and exact authorized dataset are verified.
- **Acceptance design:** Validate Croissant conformance version and Field references; map a synthetic sample; test target noninterference and separate training projection; enforce group-disjoint splits; verify unknown-field and unit-conversion behavior; check deterministic adapter outputs and result-to-input lineage; preserve raw fixtures and exact versions.
- **Alternatives retained:** (A) use Croissant 1.1 only as a dataset manifest with a separate project JSON Schema for per-record feature/result; (B) use a narrower module-specific manifest if Croissant mapping adds complexity without interoperability benefit. Do not select until the Stage 3 formal contract and representative feature are specified.
- **Risks/falsifiers:** Croissant mapping duplicates/contradicts the project schema; feature semantics are lost; target fields leak into inference input; group/split provenance is erased; generic abstraction forces meaningless nulls; or adapter overhead is unnecessary.
- **Evidence:** EXTERNAL + DERIVATION + STATIC_REVIEW. No code, tests, CI, Colab, model, dataset, training, or runtime validation.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.


## ADAPT-OW2-025 — Four-contract decomposition and noninterference/split-closure invariants

- **Origin:** Run 2 / Global Cycle 103 / Overwatch Module Cycle 102 / Turn 4; CANONICAL-FEATURE-IO-001 Stage 3.
- **Source claim:** OW2-KNOW-020.
- **Target:** One representative canonical feature record and translation adapter, not a module-wide migration.
- **Design:** Keep dataset manifest, canonical per-record feature instance, algorithm-specific input projection/training-target channel, and canonical result as four typed boundaries. Require target noninterference, dependency-graph connected-component split closure, train-only transform fitting, explicit type/unit/shape mappings, unknown-state preservation, and result-to-input/config lineage.
- **Alternative retained:** If the representative feature cannot fit the generic core without semantic loss, retain a narrow typed feature-specific extension and direct/offline adapter; do not add runtime middleware solely for uniformity.
- **Acceptance design:** Stage 4 adversarial counterexamples; later machine validation and metamorphic tests for target-only mutation, transitive dependency grouping, train-only fit, mapping failure, deterministic projection, and result digest linkage.
- **Risks/falsifiers:** Dependency graph is incomplete; serializer is noncanonical; targets leak through metadata; group labels are treated as proof without closure; model/runtime nondeterminism is hidden; typed generic schema causes loss.
- **Evidence:** EXTERNAL + DERIVATION + STATIC_REVIEW; no implementation or tests.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.


## ADAPT-OW2-026 — Stage 4 synthetic reference checks for canonical feature I/O invariants

- **Origin:** Run 2 / Global Cycle 103 / Overwatch Module Cycle 102 / Turn 5; CANONICAL-FEATURE-IO-001 Stage 4.
- **Source claim:** OW2-KNOW-021, with formal requirements from OW2-KNOW-020.
- **Target:** Future machine-validatable canonical feature record and one representative algorithm adapter; this adaptation is not production implementation.
- **Adaptation:** Preserve a test-only reference oracle and 14 deterministic synthetic checks as a design-level verification seed. Carry the behavioral cases—not the oracle implementation as production code—into the future schema/adapter acceptance suite. Include target noninterference, transitive dependency closure, train-only transform fitting, stable Field-ID mapping, explicit versioned unit conversion, epistemic label-state preservation, canonical digest stability, and result binding.
- **Acceptance for later implementation:** Run the same observable cases against the actual project schema/adapter; preserve a RED/GREEN record, raw outputs, exact commit, and mutation evidence. Add Stage 5 adversarial cases before implementation approval.
- **Alternative retained:** Replace or narrow the generic oracle cases if the selected feature's semantics require a feature-specific typed extension; do not introduce runtime middleware just to match the reference shape.
- **Risks/falsifiers:** Reference behavior diverges from actual schema semantics; tests are tautological or fail to detect realistic mutations; canonical serialization is underspecified; dependency graph inputs are incomplete; or the generic contract loses dtype/shape/unit meaning.
- **Evidence:** SIMULATION + DERIVATION; 14/14 test-only reference checks passed after RED; two targeted mutants detected. No project implementation, real data, training, or production integration.
- **Status:** PROPOSED / NOT_IMPLEMENTED_IN_PRODUCTION / NOT_PROMOTED.

## ADAPT-OW2-027 — Close canonical I/O false-certification gaps exposed by Stage 5

- Origin: Run 2 / Global Cycle 104 / Overwatch Module Cycle 103 / Turn 1; CANONICAL-FEATURE-IO-001 Stage 5.
- Source claim: OW2-KNOW-022.
- Target: One representative canonical feature schema and its algorithm adapter.
- Proposal: Add explicit dependency-coverage status (KNOWN_COMPLETE / UNKNOWN / INCOMPLETE) so an empty dependency list cannot imply independence unless coverage is attested; validate split enum and assignment provenance; enforce manifest Field-ID semantic-type/version/cardinality consistency; validate label status/value/source/training eligibility; and extend result lineage to immutable model/code/dataset/environment/output/decision identities. Define a complete canonical serialization profile before cross-language digest claims.
- Alternatives: (A) strict fail-closed rejection/quarantine for incomplete dependency or metadata; (B) permit partial records for non-training display/audit while marking leakage safety NOT_CERTIFIED and excluding them from fitting/evaluation. These alternatives may coexist across use cases.
- Acceptance: Add adversarial fixtures for each false-certification path; test strict training eligibility and permissive audit-only representation; mutation-test missing dependency completeness, undeclared splits, manifest type/version conflict, invalid label-state/value pair, and omitted result identity; preserve exact raw output and commit. No production change before Stage 6 synthesis and later implementation gate.
- Risks/falsifiers: Metadata becomes redundant or unverifiable; strict mode rejects useful records unnecessarily; audit-only partial records leak into algorithm projection; or existing production schemas already enforce these conditions.
- Evidence: OBSERVATION + DERIVATION; static review only. NOT_IMPLEMENTED, NOT_TESTED, NOT_PROMOTED.

## ADAPT-OW2-028 — Separate audit representability from model eligibility

- Origin: Run 2 / Global Cycle 105 / Overwatch Module Cycle 104 / Turn 1; CANONICAL-FEATURE-IO-001 Stage 6.
- Source claim: OW2-KNOW-023.
- Target: One representative canonical feature schema and its algorithm adapter.
- Proposal: Preserve safely parsed partial observations as AUDIT_RECORD variants; require explicit validated conversion to FEATURE_ELIGIBLE_RECORD before algorithm projection. Add separate TRAIN_ELIGIBLE_RECORD and EVAL_ELIGIBLE_RECORD gates with declared split provenance, complete dependency coverage, target eligibility, and artifact lineage. Eligibility advances only with evidence and reason codes; contradictory new evidence can downgrade it.
- Selected boundary: Permissive ingestion for audit preservation; fail-closed model-facing transitions. Never pass generic audit records to model adapters.
- Alternatives retained: Narrow strict-only schema when audit preservation is not needed; feature-specific typed extension when generic fields lose semantics; quarantine as storage disposition or distinct type provided it is not model-projectable.
- Acceptance: type/API-level negative tests; unknown/incomplete dependency coverage rejection; invalid label/split rejection; target noninterference; evidence-backed monotonic transitions; audit-only noninterference with training/evaluation; serializer profile and full result lineage checks.
- Risks/falsifiers: Partial records reach model adapters; eligibility booleans can be forged; audit and training state are conflated; added type system creates unjustified duplication or semantic loss.
- Evidence: DERIVATION + SYNTHESIS; Stage 3/5 repository artifacts. No implementation, tests, CI, Colab, training, or empirical validation.
- Status: PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.

## ADAPT-OW2-028 — Stage 7 certification correction

- **Certification source:** OW2-KNOW-023 Stage 7 artifact `research/CANONICAL-FEATURE-IO-STAGE7-CLAIM-CERTIFICATION-2026-12-15.md`.
- **Disposition:** PROPOSED; revise before any implementation review.
- **Corrected design:** Separate audit retention from model-facing admission. Enforce purpose-specific gates for feature/inference, training, and evaluation at each consumer boundary. These are branches/predicates, not a mandatory five-state linear record lifecycle.
- **Transition semantics:** Grants require evidence and reason codes; revocations/downgrades must be equally explicit and auditable. Append-only transition history is required; eligibility itself is revocable.
- **Enforcement options:** Distinct types/APIs, validated constructors, immutable wrappers, capability gates, or equivalent mechanisms. A mutable boolean alone is insufficient. Select the simplest enforceable design for the actual language/schema.
- **Acceptance additions:** Audit-to-model escape tests; invalidation/revocation tests; separate train/eval gates; audit-path noninterference; evidence-backed grants/revocations; verify no mandatory runtime middleware is introduced.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.

## ADAPT-OW2-028 — Stage 8 architecture adaptation refinement

- **Origin:** Run 2 / Global Cycle 107 / Overwatch Module Cycle 106 / Turn 1; CANONICAL-FEATURE-IO-001 Stage 8.
- **Source claim:** OW2-KNOW-023 (certified for bounded design use after Stage 7 narrowing; unpromoted).
- **Representative target:** one immutable canonical feature audit record and its existing algorithm-adapter boundary.
- **Preferred design candidate:** boundary-local admission operation returns a lightweight purpose-bound proof/view, bound to record digest, purpose, policy/schema version, evidence references, and eligibility revision. Adapter accepts the record reference plus proof for exactly one purpose: feature/inference, training, or evaluation.
- **Revocation:** append-only grant/revocation transition history; adapter compares proof revision against authoritative current revocation/evidence state on each use. Stale proofs reject and require fresh admission. Current-state source/ownership remains an implementation decision; stale caller snapshots are insufficient.
- **Architecture minimization:** one canonical record remains authoritative; no mandatory five-state linear chain, duplicated full record, middleware hop, or new runtime service. Audit/display is read-only. Distinct immutable variants remain an acceptable alternative if simpler and equally enforceable in the eventual language.
- **Acceptance:** audit-to-model rejection; purpose/record digest binding; incomplete dependency and invalid target/split rejection; target noninterference; audit-path noninterference; evidence-backed grants and revocations; stale-proof rejection; pinned serialization; no unjustified copy/hop.
- **Risks/falsifiers:** proof forgery/reuse, stale revocation view, weak constructor visibility, adapter bypass, target leakage, or current revocation lookup requiring a network hop/cache that erases the simplicity advantage.
- **Evidence:** DERIVATION + DESIGN_SYNTHESIS; repository static review only. No implementation, tests, CI, runtime measurements, or empirical validation.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. No production authorization created.

## ADAPT-OW2-029 — Component-level rights and access gate for public research assets

- **Origin:** Run 2 / Global Cycle 109 / Overwatch Module Cycle 108 / Turn 2; TASK-OW2-SRC-005 Stage 2.
- **Source claim:** OW2-KNOW-024.
- **Target:** Overwatch POC asset inventory and future asset-use decision record; metadata/documentation boundary only.
- **Proposal:** Maintain one versioned row per asset revision and distinct component rows for code/model, annotations, underlying game media, linked datasets, and outputs. Record license scope, licensor authority, attribution, platform access conditions, privacy/publicity exposure, retention/deletion, intended purpose, source URL, retrieval date, and evidence revision. Preserve UNKNOWN as a first-class value; do not turn a page badge into a permission boolean.
- **Platform control:** For Roboflow assets, require a documented authorized access path before any bulk operation; no scraping/crawling/automated bulk retrieval. For GitHub assets without a license, do not reuse code/data outside GitHub's permitted viewing/forking functionality. For HF assets, keep platform terms separate from the artifact license.
- **Disposition:** Metadata-only gate. Does not authorize acquisition, training, inference, redistribution, production, or live use. Any future asset-use action requires a fresh source-specific preflight and review of current terms.
- **Alternatives retained:** A smaller per-asset license/provenance record if it fully captures every applicable rights layer; a separate privacy/retention annex where the asset contains personal data.
- **Acceptance:** Exact immutable source revision; component-level license scope; owner/authority evidence; platform-access method; privacy/publicity review; retention/deletion disposition; explicit purpose; UNKNOWN fail-closed behavior; no unauthorized automated access; exact source and artifact fetchback.
- **Risks/falsifiers:** Over-fragmentation where one complete grant covers all components; missing rights layer; stale terms; hidden dataset license changes; public-page metadata mistaken for rights evidence.
- **Evidence:** EXTERNAL + DERIVATION; no implementation, tests, data acquisition, or legal opinion.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.

## ADAPT-OW2-030 — Purpose-bound component-aware eligibility envelope

- **Origin:** Run 2 / Global Cycle 110 / Overwatch Module Cycle 109 / Turn 1; OW2-SRC-005 Stage 3.
- **Source claim:** OW2-KNOW-025.
- **Target:** Synthetic research eligibility adapter for inventoried asset records; not a production authorization system.
- **Proposal:** Retain the pure strong-Kleene T/F/U primitive and add a separate immutable typed envelope bound to one asset revision, one explicit purpose, a complete component inventory, required predicate values, evidence references, and policy/schema versions. A NOT_APPLICABLE component predicate may map to T only with an explicit reason and evidence reference. UNKNOWN remains U.
- **Stage 7 implementation:** Primitive input hardening and non-authorization result semantics implemented and synthetically tested; exact primitive/test blobs independently verified in the Stage 7 certification turn.
- **Stage 8 implementation:** Canonical typed envelope added and its isolated suite reported 27/27 passing. Stage 9 review found the current implementation does not yet satisfy the full Stage 3 contract.
- **Stage 9 disposition:** PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED. Required remediation: add global identity/platform/privacy/retention/purpose predicates; preserve atomic predicate states and predicate-to-evidence mapping in results; bind policy identity and complete component inventory to authoritative versioned inputs; require timezone-aware timestamps; validate UNKNOWN evidence_ref types; replace vacuous substitution tests.
- **Boundary:** Structural validity cannot prove evidence truth, grantor authority, legal sufficiency, freshness, revocation, or operational authorization. Any authorization system remains separate and requires its own approved policy and evidence process.
- **Deferred:** evidence freshness/revocation policy, real rights determination, asset acquisition, annotation truth, training, redistribution, production, live game/provider, bridge, and device behavior.
- **Evidence:** DERIVATION + SYNTHETIC; no real-data validation or empirical transfer.
- **Status:** PROPOSED / PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED.

### ADAPT-OW2-030 — post-Stage-9 continuation deviation supplement

- **Canonical adaptation record:** Existing ADAPT-OW2-030 remains PROPOSED / PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED.
- **Supplemental repository state:** A later continuation modified the canonical research adapter/test files despite the completed Stage 9 pointer's no-code-modification boundary. These changes are preserved but are OUT_OF_SCOPE / NOT_ACCEPTED pending user review.
- **Adapter final blob:** `ad9c5583e9271ec6beb15ad5a02b279a2d253017`; commits `2621a682c1b7015ed4780e487ede12565876d8ca`, `7c64c8724114e2813846326a1ec94a08b4d4c00a`.
- **Test final blob:** `9615c34e30a5384f88ad08e41ac8657f1c302e61`; commits `e27f5a461740bb797351086c0369d04789f4bbf2`, `5f83eece936a42dbcffaa3bcd159244f7e175779`.
- **Local evidence:** 38/38 tests pass; py_compile exit 0; 5/5 targeted mutations detected. Full repo suite/CI NOT_RUN.
- **Partial coverage:** exact component inventory, timezone-aware and future timestamp checks, explicit evidence status, deterministic request/policy digest, and malformed UNKNOWN evidence-reference rejection. F1 global predicate schema and F2 predicate/evidence result mapping remain unresolved; policy authority, evidence truth, freshness age, and consumer-side digest enforcement remain unverified.
- **Disposition:** no promotion; no production integration; no rights or authorization claim. Fresh Run / Stage 1 remediation plan and preflight required before further code changes.


### ADAPT-OW2-030 — Stage 2 trust/inventory boundary research supplement

- Origin: Run 3 / Global Cycle 117 / Overwatch Module Cycle 116 / Turn 1; TASK-OW2-SRC-005-REMEDIATION-001 Stage 2.
- Research basis: OW2-SRC-070..075 (TUF, DSSE, in-toto, SLSA v1.2, Sigstore, CycloneDX).
- Design refinement: keep policy/inventory trust acquisition separate from the pure strong-Kleene evaluator. Distinguish subject integrity, statement authenticity, issuer authority for predicate/scope, freshness/rollback/revocation, inventory completeness, and underlying rights evidence.
- Candidate boundary: host-owned trust configuration and versioned policy/inventory resolver -> subject-bound attestation and complete component manifest -> atomic per-global/per-component predicate results with evidence map -> three-valued aggregate. The aggregate is not an authorization grant.
- No trust-root owner, key, signer, registry, cryptographic mechanism, expiry interval, or external update service selected. TUF is conditional on remote policy-update/delegation requirements; pinned host-local policy remains an alternative.
- Evidence: EXTERNAL + DESIGN_DERIVATION. No code, tests, assets or product integration.
- Status: PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. Parent ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED.


### ADAPT-OW2-030 — Stage 3 mathematical-contract supplement

- **Origin:** Run 3 / Global Cycle 118 / Overwatch Module Cycle 117 / Turn 1; TASK-OW2-SRC-005-REMEDIATION-001 Stage 3.
- **Design refinement:** five global predicate types (I/P/D/R/S) and two per-component types (L/A); required domain atom count is 5+2m for m components.
- **Result requirement:** immutable atomic evaluations retain scope, stable predicate ID, T/F/U state, applicability, N/A rationale, and exact evidence reference. The aggregate must be recomputable from returned records.
- **Trust refinement:** policy authenticity, inventory authenticity, inventory completeness, subject binding, evidence truth/freshness, and operational authorization are distinct. A digest binds content but does not authenticate authority; a recognized signer does not establish source-owner rights or truth.
- **Separate gates:** content predicate aggregate and trusted aggregate are separately represented. Authorization remains NOT_EVALUATED; even a trusted T result is not a product permission.
- **Unresolved:** no host trust-root owner or authoritative inventory producer is identified; F3 remains externally blocked. Evidence-status semantics and freshness policy remain unverified.
- **Acceptance:** exact global/component schema, atomic result/evidence traceability, recomputation, missing/duplicate rejection, permutation invariance, purpose/revision binding, N/A conservatism, and trust-gate separation must be tested in Stage 4.
- **Evidence:** DEFINITION + DERIVATION; no implementation, tests, real assets, or empirical validation.
- **Status:** PROPOSED / PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED. Parent ADAPT-OW2-030 unchanged.


### ADAPT-OW2-030 — Stage 4 synthetic contract-verification supplement

- **Origin:** Run 3 / Global Cycle 120 / Overwatch Module Cycle 119 / Turn 1; TASK-OW2-SRC-005-REMEDIATION-001 Stage 4.
- **Verification artifact:** test_stage4_contract.py, blob 8dcbaacf034508faf9d7cab3bce96a88fcb39d6e; normalized result transcript blob b83c8f1aa8e2c1878da18398e416dcb9cbf68c43.
- **Result:** 13 tests executed; 8 passed, 5 expected assertion failures, zero errors on final RED run. The failures show missing global/component predicate separation, global predicate records, atomic result/evidence mapping, and distinct trust/content result dimensions.
- **Passing controls:** existing timezone-aware/future-evidence/malformed-UNKNOWN-reference checks, empty inventory rejection, non-authorization semantics, digest mutation/permutation checks, and exhaustive seven-atom strong-Kleene primitive.
- **Disposition:** Stage 4 COMPLETE_WITH_ACCEPTANCE_GAPS; this is a test-first gap demonstration, not implementation acceptance. Full repository suite/CI NOT_RUN.
- **Boundary:** no adapter implementation, assets, permissions, product integration, or empirical transfer. F3 remains externally blocked.
- **Status:** PROPOSED / PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED. Parent ADAPT-OW2-030 unchanged.

### ADAPT-OW2-030 — Stage 5 adversarial review supplement

- **Origin:** Run 3 / Global Cycle 121 / Overwatch Module Cycle 120 / Turn 1; TASK-OW2-SRC-005-REMEDIATION-001 Stage 5.
- **Review artifact:** `modules/overwatch-2/research/OW2-SRC-005-REMEDIATION-STAGE5-ADVERSARIAL-REVIEW-2026-12-16.md`; blob `d526d6bf4a9988dacc38b628204e55186f487b69`.
- **Canonical source:** adapter blob `ad9c5583e9271ec6beb15ad5a02b279a2d253017`; Stage 4 tests blob `8dcbaacf034508faf9d7cab3bce96a88fcb39d6e`.
- **Findings:** F1 global predicates and F2 atomic result/evidence mapping remain missing. F3 policy/inventory authority and completeness remain unresolved; N/A T mapping is caller-controlled. F4 timezone-awareness and F5 UNKNOWN reference typing pass targeted structural tests. F6 non-vacuous mutation and permutation tests are present.
- **Supplemental reference model:** 18/18 CI pass is a specification-model result only. It does not import the adapter; its policy/trust inputs remain caller-controlled, so it cannot establish F3.
- **Design boundary:** user-selected GK-005 hybrid remains preferred: immutable package-owned baseline plus host-resolved concrete policy. Trust owner, registry/resolver, trusted root, and inventory attester remain unidentified. No keys or authority are invented.
- **Status:** PROPOSED / PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED. No production change or authorization implication.

### ADAPT-OW2-030 — Stage 6 dialectic synthesis

- **Source task:** TASK-OW2-SRC-005-REMEDIATION-001; Run 3 / Global Cycle 122 / Overwatch Module Cycle 121 / Turn 1.
- **Artifact:** `modules/overwatch-2/research/OW2-SRC-005-REMEDIATION-STAGE6-DIALECTIC-SYNTHESIS-2026-12-16.md`; blob `ba8b56443d26b985d74d4d35f83b1fce77854d76`.
- **Decision:** retain the user-selected GK-005 hybrid: immutable package-owned schema/mandatory baseline plus host-resolved concrete policy instances; retain pure T/F/U primitive + separate typed adapter.
- **Approach disposition:** caller-supplied arbitrary policy/inventory rejected as a trust-bearing interface; host-resolved instances required but external trust owner/bootstrap absent; embedded baseline accepted as structural floor but insufficient for asset-specific authority/completeness; hybrid selected as architecture direction.
- **Required boundary:** separate policy authenticity, inventory attester/provenance, exact subject binding, inventory completeness, content eligibility, and operational authorization. Return atomic predicate/evidence records and recompute aggregate. Caller-provided digests/CURRENT/COMPLETE/signer/N/A/trust values cannot establish T.
- **Unresolved:** host trust owner, registry authority/bootstrap, policy publisher/revocation, resolver deployment, inventory producer/attester, source-owner authority, cryptographic mechanism, freshness policy/trusted clock, and package update trust path.
- **Status:** DESIGN_DIRECTION_SELECTED; NOT_IMPLEMENTED; ACCEPTANCE_NOT_PASSED; ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / NOT_PROMOTED. No production authority or rights implied.

### ADAPT-OW2-030 — Stage 7 claim-certification supplement

- **Origin:** Run 3 / Global Cycle 124 / Overwatch Module Cycle 123 / Turn 1; TASK-OW2-SRC-005-REMEDIATION-001 Stage 7.
- **Certification artifact:** `modules/overwatch-2/research/OW2-SRC-005-REMEDIATION-STAGE7-CLAIM-CERTIFICATION-2026-12-16.md`; blob `d933e3980da689d6257c3a54471477e0c64da977`.
- **Scope correction:** seven predicate types correspond to n(m)=5+2m instances. The aggregate content result is not operational authorization; authorization remains NOT_EVALUATED. Caller-provided trust, CURRENT, COMPLETE, digest, signer or N/A values cannot establish T.
- **Design direction:** user-selected GK-005 hybrid remains selected; Stage 6 synthesis is design-only. Host trust owner, registry/bootstrap, resolver, inventory producer/attester, source-owner authority, key mechanism and freshness policy remain unidentified.
- **Acceptance:** F1/F2 remain unimplemented; F3 externally blocked; F4/F5 structural checks previously pass but do not establish freshness or evidence truth; F6 targeted tests present. No Stage 7 tests run.
- **Status:** PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED. No legal rights, production authority, or live permission inferred.


### ADAPT-OW2-031 — v2 atomic-result determinism and evidence-status contract

- **Origin:** Run 3 / Global Cycle 130 / Overwatch Module Cycle 129 / Turn 1; TASK-OW2-SRC-005-REMEDIATION-001 Stage 9.
- **Review artifact:** `modules/overwatch-2/research/OW2-SRC-005-REMEDIATION-STAGE9-V2-ADVERSARIAL-REVIEW-2026-12-16.md`; blob `b31efc6b56235d5d56d503cc0b4d353e3b213de2`.
- **Canonical inputs reviewed:** v2 adapter `e429d71712771530e859d94ac63480632eeadcea`; tests `0a91408455b81850e70069688ed517ac4dcef931`.
- **Candidate changes:** (F7) canonically sort returned atomic evaluation records and test full output-order invariance, not only digest invariance; (F8) define whether CURRENT/REVOKED/UNKNOWN evidence-reference status constrains a positive predicate state and test the chosen semantics; (F9) explicitly decide whether timestamp digest binding is exact-string or normalized-instant based.
- **Expected benefit:** stable API output across equivalent request permutations; eliminate ambiguity between a positive content aggregate and a revoked-only reference; make timestamp digest equivalence explicit.
- **Risks/limits:** Do not convert caller labels into trusted evidence, policy authenticity, rights, inventory completeness, or authorization. Trust gates remain U and authorization remains NOT_EVALUATED. Preserve v1 unchanged.
- **Verification plan:** tests-first adversarial cases for permuted returned records, T + sole REVOKED reference, and equivalent instants with distinct offsets. Run exact v1/v2 regression CI and py_compile after approved implementation.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. Stage 9 static review only; no code or tests changed this turn.
- **Falsifier/review trigger:** If downstream contract explicitly defines output ordering as caller-order-preserving and evidence status as non-authoritative metadata, F7/F8 may be narrowed or closed by documented contract and tests. F9 closes when exact-string or normalized-instant semantics are explicitly accepted and tested.


### ADAPT-OW2-032 — Close the remaining evidence-status comparator boundary

- **Origin:** Run 5 / Global Cycle 149 / Overwatch Module Cycle 148 / Turn 1; TASK-OW2-SRC-005-REMEDIATION-001 Stage 5.
- **Source claim:** OW2-KNOW-027.
- **Observed path:** EvidenceReference.status is accepted via isinstance(str) plus membership in _EVIDENCE_STATUSES, then participates directly as the final element of _evidence_sort_key. This leaves a custom string comparator outside the exact-type boundary introduced for other fields.
- **Smallest proposed adaptation:** Require exact built-in str for status before membership validation; add a constructor-level regression using a str subclass with allowed equality/hash and overridden __lt__. Audit all canonical sort key fields for equivalent boundary enforcement.
- **Acceptance:** focused test observed RED before source change; exact minimal validator change; focused test GREEN; v2 contract suite, v1 compatibility suite, and compilation pass on exact source/test blobs; fetchback verifies revisions. No performance claim.
- **Risk/limits:** Strict type narrowing may reject undocumented callers passing str subclasses. Do not silently normalize without an explicit compatibility contract. No changes to F8/F9, trust states, rights, or authorization.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. Stage 5 did not edit source or tests.


### ADAPT-OW2-033 — Close the residual canonical sort-key comparator boundary

- **Source claim ID:** OW2-KNOW-028; source ledger `modules/overwatch-2/ledgers/KNOWLEDGE_APPLICATION_LEDGER.md`.
- **Target:** MOD-OW2; synthetic v2 eligibility adapter; typed evidence-reference construction and canonical evidence ordering.
- **Project hypothesis:** Require `type(status) is str` in `EvidenceReference.__post_init__`, matching the exact built-in-string rule already used by the shared text validator. Do not silently coerce subclasses; if an actual compatibility contract requires them, define and test explicit normalization before implementation.
- **Not transferred:** This does not establish a general Python security boundary against malicious same-process code, cross-language collation, Unicode normalization, production integrity, or any live-game/bridge/device permission.
- **Alternatives:** Explicit conversion to a built-in string under a fully specified conversion contract; sort-key-only canonical projection (not preferred because invalid values remain stored and policy is duplicated).
- **Assumptions/dependencies:** No subclass-support requirement is documented in the inspected module contract. Stage 7 certification and the subsequent test-first implementation stage remain required.
- **Counterevidence/falsifiers:** A documented caller requirement to preserve subclasses; any accepted subclass reaching the sort key; permutation-dependent output; or a revalidation bypass.
- **Acceptance criteria:** built-in allowed status accepted unchanged; invalid built-in status rejected; comparison-overriding subclass rejected; ordinary evidence-list permutation invariance; existing component-ID regression remains green; mutation/revalidation path covered; v1 compatibility and v2 suites plus compile pass on exact revisions.
- **Evidence:** DERIVATION + STATIC_REVIEW. Stage 6 synthesis only; NOT_IMPLEMENTED / NOT_TESTED.
- **Risk/policy:** offline synthetic only; no change to bridge, consent, target, intensity, duration, cooldown, queue, emergency-stop, privacy, or live-use gates.
- **Promotion:** NOT_APPLICABLE to an adaptation record; source claim OW2-KNOW-028 remains unpromoted.


### ADAPT-OW2-032 — Addendum: close nested-record subclass re-read bypass

- Source claim: OW2-KNOW-027 / GK-009.
- Additional static/synthetic finding: Checking EvidenceReference.status with exact built-in-string validation does not by itself close the object boundary if caller-supplied nested dataclass subclasses remain accepted through isinstance. A stateful __getattribute__ subclass can return a built-in string during validation and a comparison-overriding subclass on a later sort-key read; an isolated analogous Python model reproduced this pattern.
- Proposed adaptation: In the offline v2 adapter, either (A) require exact concrete nested types (EvidenceReference, PredicateInput, ComponentInput) and exact built-in strings for every sort-key field, or (B) construct an immutable exact-type internal snapshot from validated scalar values and never re-read caller-owned objects during evaluation/sorting. Compare the minimal exact-type boundary with snapshotting in Stage 6; do not silently coerce caller values.
- Acceptance: Direct custom-status subclass rejected; nested stateful subclass rejected or rendered inert by snapshot; constructor and evaluator-boundary revalidation tests; permutation invariance across evidence and returned-record collections; v1 compatibility unchanged; exact-revision RED then GREEN v2/v1 suites and compilation.
- Status: PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. Synthetic analogue only; no runtime/performance or live-use conclusion.


#### ADAPT-OW2-033 — Stage 6 scope correction addendum

- **Correction:** Include the nested stateful dataclass-subclass attribute-read counterexample recorded by the preceding ADAPT-OW2-032 addendum; the initial ADAPT-OW2-033 scope was too narrow.
- **Revised candidate A:** require exact concrete types for EvidenceReference, PredicateInput, and ComponentInput at every nested boundary, plus exact built-in strings for all caller-controlled sort-key fields. This is the minimal defense against subclass polymorphism under the ordinary frozen-record contract.
- **Revised candidate B:** construct a private immutable snapshot from one-time validated scalar reads, then evaluate/sort only snapshot values. Prefer if hostile same-process mutation or concurrent mutation is in scope; assess copy/memory/latency cost without assuming it is negligible.
- **Rejected as insufficient:** sort-key-only projection, because caller-controlled nested objects remain in the typed graph and can return different attributes across reads.
- **Acceptance additions:** test stateful `__getattribute__` subclasses for all nested record classes; test no retained caller-owned references if snapshotting; test post-validation mutation boundary; retain direct status/component-ID subclass tests and permutation invariance.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. No Stage 6 code/test execution.


### Run 5 / Global Cycle 150 / Stage 6 synthesis supplement — ADAPT-OW2-032 and ADAPT-OW2-033

- **Stage 5 evidence scope:** The current Stage 5 report blob is 872615046de0a5ff39c10010bdb583cf86323e84. It records both the EvidenceReference.status comparator gap and a stateful nested-record subclass analogue. The earlier Stage 6 report baseline is superseded by the nested-record addendum in the final Stage 6 report.
- **Unified design direction:** Prefer exact built-in scalar types for every caller-controlled canonical sort-key field, exact concrete types for nested EvidenceReference / PredicateInput / ComponentInput objects at construction/composition and evaluator revalidation, and reuse the exact validated instances thereafter. Do not silently coerce subclass values.
- **Alternative if compatibility is required:** Build one immutable internal snapshot from each caller-owned scalar/sequence exactly once, validate the captured built-in values, reconstruct package-owned exact-type records, and use only the snapshot for evaluation, sorting, digest and output. This has a broader change surface and adds allocation/copy cost; no performance measurement exists.
- **Rejected incomplete fixes:** status-only validation without closing nested-record subclasses; sort-key-only projection while retaining caller-owned subclass values in records/results; repeated reads from caller-owned objects after validation.
- **Implementation gate:** no source/test change in Stage 6. The later test-first stage must cover status-subclass construction rejection, status mutation/revalidation, nested-record subclass rejection at all composition boundaries, evaluator revalidation, ordinary status values and permutation invariance, then exact-revision v2/v1 suites, compile and fetchback.
- **Status:** ADAPT-OW2-032 and ADAPT-OW2-033 remain PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. They jointly describe one F7 boundary repair; do not treat them as independent permissions or acceptance claims. F8/F9 remain excluded.

### ADAPT-OW2-033 — Stage 7 certification addendum

- **Certification:** Source claim OW2-KNOW-028 is certified as a bounded DERIVATION + STATIC_REVIEW design claim only. Certification report blob `5bd635f4db925e9178d06f38dc3ea0c5568af85e`.
- **Scope correction:** Adaptation covers both exact built-in comparator scalar validation (including `EvidenceReference.status`) and exact concrete nested record types at composition/evaluator revalidation boundaries. Status-only validation is insufficient.
- **Alternative:** A one-time immutable validated internal snapshot is stronger where subclass-compatible callers or hostile same-process/concurrent mutation are in scope; conversion and allocation semantics require separate design review.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. Certification of the source claim is not implementation approval or acceptance. F8/F9 remain excluded.


### ADAPT-OW2-033 — Stage 7 final certification report identity

- Initial certification report revision: `5bd635f4db925e9178d06f38dc3ea0c5568af85e` (commit `23f3bd8d324fbbb21ddc78de6774b19ba0eecff9`).
- Current authoritative report revision: `9df5c1c5041803cfe534a8de99efddf58f0997b0`, after report-lineage correction commit `40cbf40eba27b3fe9c8727bfeb6769564cea3247`.
- Final Stage 6 input: `2d780383a2dbb4cc468cfa9e1f8bedde93957838`; source/test blobs unchanged: `c71dc36ed431f707ed11b880d68f2739fe856cc7` / `57ebf72a5976c37596e9888ceb4dcac2519be377`.
- Status unchanged: PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. Certification is not implementation approval; F8/F9 excluded.


#### ADAPT-OW2-033 — Stage 8 authorization preflight addendum

- **Stage:** Run 5 / Global Cycle 152 / Overwatch Module Cycle 151 / Turn 1.
- **Preflight result:** BLOCKED_FOR_SOURCE_TEST_MODIFICATION — USER_SCOPE_APPROVAL_REQUIRED.
- **Scope reconciliation:** Existing child pointer `OW2-PTR-TASK-OW2-SRC-005-REMEDIATION-001` and Stage 1 plan define F1–F6. F7 comparator-boundary changes to the synthetic v2 adapter/test file are a later extension. User-authorized transfer covered child-task ownership only; explicit approval of the exact F7 source/test changes is not established.
- **Proposed bounded change if approved:** exact built-in `EvidenceReference.status`; exact concrete nested EvidenceReference / PredicateInput / ComponentInput types at composition and evaluator revalidation; tests-first coverage for status subclass, post-construction mutation, nested subclass/stateful attribute reads, ordinary values, existing component-ID regression, and permutation invariance. No F8/F9.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. OW2-KNOW-028 remains certified as a bounded design derivation; certification is not implementation approval.
- **Next:** obtain explicit user approval of the exact paths and change set in the Stage 8 report; after approval, run the focused RED test before any source edit.


### ADAPT-OW2-034 — Minimal offline observation-event delivery adapter inspired by modkit-events

- **Source lineage:** OW2-SRC-076 (modkit-events, MIT, v0.2.0, pinned commit 34b0843a43aca73f5b770421de3c1bc8cd5c2dab); alternatives OW2-SRC-077 (bubus); domain references OW2-SRC-078/079 and existing OW2-SRC-054 (ORA).
- **Project implication:** A small local observation-event adapter may benefit from immutable/versioned envelopes, recursive payload snapshots, bounded JSON encoding, deterministic FIFO dispatch, duplicate-aware processing states, and explicit retry/ownership-loss diagnostics.
- **Minimal adaptation:** evaluate only the dependency-free event model/codec/dispatch/claim concepts in an isolated non-production branch; keep the adapter observation-only. Do not add Redis, SQL, network transport, background workers, device commands, bridge actions, or safety decisions.
- **Adversarial correction:** inspected modkit-events code uses `isinstance` for event identity/name and some scalar validation. Do not copy wholesale. Enforce exact built-in types for canonical IDs/names/sequence fields; reject caller-controlled subclasses where ordering/identity is relied upon; snapshot nested values before repeated reads. Its lease is not an execution lock and its consumer does not guarantee exactly-once side effects.
- **Preconditions:** companion Python runtime must be pinned; shared core contract TASK-CORE-002 must be completed/reconciled; license notices retained; separate dependency/license review; fork stays isolated.
- **Acceptance:** strict type and schema tests; payload immutability/deep snapshot; byte/depth bounds; duplicate JSON key and NaN/Infinity rejection; FIFO; exact duplicate suppression; conflicting ID rejection; retry/cancellation/lease-expiry/overlap tests; deterministic output; zero command/bridge/device interface; matched comparison against current standard-library replay.
- **Evidence:** EXTERNAL + STATIC_REVIEW; DERIVATION for the proposed project adaptation. Public code/docs inspected at pinned revisions; no code executed, cloned, forked, copied, or installed.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. No dependency selected and no fork created.
- **Falsifiers/review triggers:** pinned application runtime incompatible with Python >=3.12; core event contract incompatible; no demonstrated need beyond current standard-library replay; dependency/latency/maintenance cost exceeds value; exact-type and retry semantics cannot be made safe; any proposal to route device commands through this adapter.

### ADAPT-OW2-035 — Metamorphic contract tests for offline replay comparison

- **Source lineage:** OW2-SRC-080 / OW2-KNOW-030; Chen et al. (2019), PLOS ONE 14(2):e0212476.
- **Task:** TASK-OW2-TEST-002-REPLAY-DIFF-001 / OW2-TEST-003.a.
- **Proposal:** Supplement direct category assertions with a small, preconditioned set of metamorphic relations for the event-ID keyed comparator: identity diff; direction reversal (added↔removed, before↔after for changed, unchanged preserved); shared-disjoint extension; and single-field mutation sensitivity. Preserve the existing JSON-array permutation invariant but distinguish it from changing semantic event sequence values.
- **Mechanism:** Use algebraic relations between comparator outputs to check consistency across paired inputs without relying exclusively on one hand-authored expected diff. Direct expected-output tests remain the primary oracle for basic category behavior.
- **Expected benefit:** Detect inconsistent diff behavior across symmetric or transformed inputs; potential improvement in regression coverage. Benefit is unmeasured.
- **Risks/assumptions:** Relations depend on unique disjoint IDs, identical shared records, exact snapshot semantics and the comparator's current schema. A wrong relation could encode a false invariant. Metamorphic tests can preserve systematic bugs and have fault-class-specific sensitivity.
- **Acceptance proposal:** Formalize preconditions and expected transformations; tests-first exact RED/GREEN; include a small mutation set (e.g., swap set differences, omit changed fields, reverse before/after snapshots, unstable ordering) and retain raw results; reject if no incremental detection over existing tests. No broad mutation score is presumed.
- **Falsifiers:** Counterexample under documented semantics; no additional mutant detection; redundant coverage; or test maintenance cost exceeding demonstrated value.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. Stage 2 research only; no code/test changes or implementation permission.
- **Report:** `research/OW2-TEST-002-REPLAY-DIFF-STAGE2-FULLTEXT-RESEARCH-2026-12-16.md`, commit `4ac93234888fe06cd851c9b9e078d48e8aad14cf`.


### ADAPT-OW2-035 — Stage 3 formalization addendum

- **Task/run:** TASK-OW2-TEST-002-REPLAY-DIFF-001; Run 6 / Global Cycle 167 / Overwatch Module Cycle 166 / Turn 1.
- **Formal specification:** MR-1 identity; MR-2 direction reversal; MR-3 shared-disjoint extension; MR-4 single-field mutation sensitivity. Exact preconditions, output equations, falsifiers, invalid-input boundaries, and current-test redundancy are recorded in the Stage 3 report.
- **Implementation-specific correction:** the comparator compares all envelope fields by sorted-key compact JSON serialization; it does not sort by `sequence` or enforce monotonic sequence values. A valid change to the `sequence` field therefore changes the shared record classification. Array-order permutation remains a separate input-order invariance property.
- **Test-selection refinement:** keep all four relations as candidates; MR-4 is a targeted strengthening of existing payload-mutation coverage, with exact before/after snapshot assertions and a valid sequence-field mutation. Keep the existing array-order test. Direct expected-output tests remain primary.
- **Fault probes:** added/removed swap; changed snapshot omission/corruption; shared-extension omission; sequence ignored; output ordering based on input order. Evaluate only in a later authorized tests-first stage.
- **Status:** PROPOSED / FORMALIZED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. No incremental detection benefit or mutation score has been demonstrated.
- **Evidence:** DEFINITION + DERIVATION + STATIC_REVIEW; exact comparator/test blobs `5ceee9033973ed8f0cb54c231999e13dea294d27` / `6658e19af610c31c38ab006488430dacaff17606`; report blob `a760c37e47e639df870fe11cd5dbe69e529a669b`.
- **Falsifiers:** valid-input counterexample; redundant tests with no new fault detection; incorrect relation under current serializer/validator semantics; or measured maintenance cost exceeding demonstrated benefit.
- **Next:** Stage 4 test-only execution plan and runner/CI feasibility review. No source/test edits in Stage 3.


### ADAPT-OW2-035 — Stage 5 adversarial refinement

- **Run/task:** Run 6 / Global Cycle 169 / Overwatch Module Cycle 168 / Turn 1; TASK-OW2-TEST-002-REPLAY-DIFF-001.
- **Refinement:** Retain MR-1..MR-4 only over an explicitly restricted JSON-safe domain. Exact reversal equations and MR-3 disjoint-ID requirements are now stated; MR-4 means a mutation that changes compact sorted-key serialization, not merely Python object/insertion-order differences.
- **Accepted-domain issue:** current `isinstance` checks admit subclasses and payload validation is shallow. Mixed nested key types, custom objects, cycles and NaN/Infinity can defeat deterministic/total serializer assumptions. Proposed exact built-in/recursive JSON-safe validation and strict parser constant rejection are contract proposals, not current behavior.
- **Test priority:** MR-2 direct reversal first; strengthen payload mutation snapshots and add valid sequence mutation; add non-empty MR-1; MR-3 only if incremental detection warrants maintenance. Keep existing outer-list permutation test.
- **Implementation boundary:** no source/test edits, no runner, no test execution; strict-domain hardening may require a separate scoped decision. No test benefit or cost measured.
- **Falsifiers:** strict-domain counterexample; redundancy/no incremental fault detection; measured maintenance/validation cost outweighing reliability value; or task acceptance explicitly excludes this domain.
- **Status:** PROPOSED / FORMALIZED / ADVERSARIALLY_REFINED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- **Report:** modules/overwatch-2/research/OW2-TEST-002-REPLAY-DIFF-STAGE5-ADVERSARIAL-REVIEW-2026-12-16.md; commit 8dcc427b58c12a1c498e2fea03b85dae765bf5ea.



### ADAPT-OW2-035 — Stage 6 contract-scope refinement

- **Run/task:** Run 6 / Global Cycle 170 / Overwatch Module Cycle 169 / Turn 1; TASK-OW2-TEST-002-REPLAY-DIFF-001.
- **Decision:** Keep comparator semantic relations (MR-1, MR-2, MR-4) in the P0 regression scope; defer MR-3 pending demonstrated incremental fault detection. Treat recursive strict JSON-domain validation and CLI non-finite constant rejection as a separate bounded hardening child task and a prerequisite for public API acceptance. Do not mix validator changes into the metamorphic-test patch.
- **Minimal test priorities:** MR-2 reversal; strengthen MR-4 exact snapshots; add valid sequence mutation; add non-empty MR-1. Preserve existing outer-array permutation. P1 hardening tests cover container/string subclasses, recursively invalid values, mixed/non-string keys, cycles, custom objects, non-finite direct values, and CLI NaN/Infinity rejection.
- **Evidence:** DEFINITION + DERIVATION + STATIC_REVIEW; Stage 6 report 3b02c4e73e4762dde33a1f14e76bdc76bd1f1374; no execution or incremental fault-detection measurement.
- **Architecture:** no runtime component/dependency added. Recursive validation has O(total nested values) traversal cost by static complexity only; measured overhead NOT_MEASURED.
- **Status:** PROPOSED / FORMALIZED / ADVERSARIALLY_REFINED / SCOPE_SYNTHESIZED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- **Falsifiers:** valid JSON-domain counterexample; hardening bypass; no incremental fault detection for a proposed test; or measured validation/test maintenance cost exceeding reliability benefit.

### ADAPT-OW2-035 — Stage 7 claim certification addendum

- Run/task: Run 6 / Global Cycle 171 / Overwatch Module Cycle 170 / Turn 1; TASK-OW2-TEST-002-REPLAY-DIFF-001.
- Certification: defensible but unvalidated proposal. MR-1 identity, MR-2 direction reversal, and MR-4 valid serialization-distinct mutation remain minimal P0 candidates; MR-3 is deferred absent evidence of incremental fault detection. Direct expected-output tests remain primary.
- Source boundary: OW2-SRC-080 / OW2-KNOW-030 is EXTERNAL evidence about the paper's studied business-process/cloud systems only. Its findings motivate a method, not comparator correctness or transferred effectiveness.
- Contract boundary: recursive strict JSON-domain validation and CLI NaN/Infinity rejection are a separate hardening child and prerequisite for public API acceptance; do not mix them into the metamorphic-test patch.
- Evidence: DEFINITION + DERIVATION + STATIC_REVIEW; Stage 7 report blob 9e8c4164a6e1770ce43df6646576ac1d32c2f655. No exact-revision tests, mutation probes, compile, CLI, CI, or benchmark executed; incremental fault detection and cost NOT_MEASURED.
- Promotion: DEFERRED_WITH_GAPS; NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. No entry in promoted ledger.
- Falsifiers: valid-domain counterexample to a relation; no additional fault detection beyond existing tests; redundancy; or measured maintenance/validation cost exceeding demonstrated benefit.


### Stage 7 citation correction — OW2-KNOW-032 / ADAPT-OW2-035

- The Stage 7 certification report's initial Stage 5 report blob transcription is superseded. Correct Stage 5 report blob: 2a0cfd0a824aeb0435ccc61254f5434808199b14.
- Current corrected Stage 7 report: modules/overwatch-2/research/OW2-TEST-002-REPLAY-DIFF-STAGE7-CLAIM-CERTIFICATION-2026-12-16.md; blob 5cc579291693be965d7cd1e04d82fd024a793e9e.
- This is a citation-only correction; certification status and conclusions are unchanged.


### ADAPT-OW2-035 — Stage 8 minimal test-architecture adaptation proposal

- **Run/task:** Run 6 / Global Cycle 172 / Overwatch Module Cycle 171 / Turn 1; TASK-OW2-TEST-002-REPLAY-DIFF-001 / OW2-TEST-003.a.
- **Proposal:** Keep the current pure event-ID comparator and runtime pipeline unchanged. Organize the existing adaptation as a test-only contract layer at the comparator call boundary: direct expected-output assertions remain primary; add minimal P0 MR-1 non-empty identity, MR-2 exact direction reversal, and MR-4 valid serialization-distinct field mutation; reuse a small deterministic strict-JSON fixture builder; defer MR-3 until incremental fault-detection value is demonstrated.
- **Separation:** recursive strict JSON-domain validation and CLI NaN/Infinity rejection remain a separate P1 hardening child and public-API acceptance prerequisite. Do not mix them into the metamorphic test patch.
- **Rationale:** the existing pure comparator boundary requires no runtime wrapper, cache, snapshot, service, dependency, or additional pipeline hop. A small test fixture helper centralizes valid preconditions without changing comparator semantics. Direct assertions remain necessary because metamorphic relations can preserve systematic defects.
- **Acceptance:** non-empty identity; exact reversal of added/removed and changed snapshots; valid serialization-distinct mutation with exact before/after snapshots; preserve existing outer-array permutation test; all test inputs inside the strict JSON-safe domain; exact-revision RED/GREEN and raw outputs only after runner authorization.
- **Evidence:** DEFINITION + DERIVATION + STATIC_REVIEW; Stage 8 report modules/overwatch-2/research/OW2-TEST-002-REPLAY-DIFF-STAGE8-ARCHITECTURE-ADAPTATION-2026-12-16.md, blob 836c240229cd7c5195f683656cb9f6127c4adb52. External source OW2-SRC-080 remains bounded to its own studied systems; no effectiveness result transferred.
- **Counterevidence/risks:** overlap with direct assertions; common-mode defect preservation; fixture helper could hide precondition defects; test maintenance cost and incremental fault detection remain unmeasured.
- **Falsifiers:** a relation counterexample under the strict domain; direct tests already covering the same fault classes; helper coupling/invalid-input masking; no incremental detection in later authorized evaluation; or measured maintenance cost disproportionate to benefit.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. No source/test/schema/dependency/workflow/acceptance changes.


### ADAPT-OW2-036 — Event-time, immutable chunk and idempotent multi-loop job model

- **Run/task:** Run 7 / Global Cycle 174 / Overwatch Module Cycle 173 / Turn 1; TASK-OW2-VIDEO-INGEST-001.
- **Source claim:** OW2-KNOW-033; lineage OW2-SRC-081..087.
- **Proposed adaptation:** Separate reference intake from media-byte eligibility; after a source-specific rights/policy gate, retain one immutable local source object and define virtual chunks by source SHA-256, stream index, rational time base and half-open PTS interval. Give each worker job a deterministic identity over chunk, task type, worker-contract version and model/config digest. Treat execution as at-least-once; use attempt IDs, lease epochs/fencing, retry limits and dead-letter states. Preserve worker outputs and aggregate revisions append-only; sort by source PTS, not processing time; keep partial coverage provisional and derive finite-source completeness from the expected chunk/job manifest.
- **Platform boundary:** YouTube MVP remains user-submitted reference-only. No scrape, downloader, audiovisual cache or API-data-derived ranking. API-backed multi-owner discovery is HOLD pending specific policy review. YouTube audiovisual copies require prior written YouTube approval under current Developer Policies; a public URL or creator permission alone is not assumed sufficient.
- **Coordination boundary:** SQLite WAL is only a same-host local-worker candidate; it is not a shared remote-loop database. Separate ChatGPT loops exchange versioned GitHub artifacts. Loop roles are proposed only; roster/quorum remains unpinned and no vote is authorized.
- **Architecture impact:** no canonical runtime component or dependency selected. Virtual chunks are preferred as a measurement candidate, not a proven storage optimum. Candidate adaptive chunk sizes/revisit policies remain unselected.
- **Evidence:** EXTERNAL + DERIVATION + STATIC_REVIEW; Stage 2 report commit 20544a7ec210e7b72d58a20c8ed2997a7b41e219; no tests, media, implementation, benchmark or runtime.
- **Acceptance required before promotion:** synthetic tests for VFR/non-zero PTS/time bases/keyframe-boundary drift; out-of-order and duplicate worker completion; stale lease fencing; incomplete/late coverage; overlap dedup; immutable revisions; no-clobber outputs; authorized-media PTS verification; 50 GB storage/throughput/latency measurements. Exact acceptance definitions are deferred to Stage 3 and later stages.
- **Falsifiers:** exact tests reveal event-time/coverage model errors; stale attempt can replace a newer result; source timestamp mapping cannot be preserved; or measured virtual-chunk/queue costs exceed a compared physical-chunk/alternative-queue baseline.
- **Status:** PROPOSED / FORMALIZED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. No vote or canonical adoption.


### ADAPT-OW2-037 — Game-conditioned one-second event classifier as baseline for offline Overwatch label proposals

- **Source claim:** OW2-KNOW-043; source OW2-SRC-097.
- **Target:** TASK-OW2-GAMEPLAY-TELEMETRY-001; offline YouTube-footage label proposal layer, subject to source rights/eligibility.
- **Proposed adaptation:** Compare a one-second clip classifier with 32-frame input and game-conditioned event prompts against a simple deterministic baseline. Keep a background class and event-specific labels. Treat model outputs as proposals only; preserve event probabilities, source/frame/timestamp-map lineage, and abstention. Do not transfer the paper's aggregate metrics or model choice directly.
- **Dataset constraint:** The paper's OW2 subset is only 137 positive events plus 99 background intervals and has no healer support-response taxonomy. The user's healer-first Moira/Kiriko task is a different label space and a 2026-upload filtered corpus.
- **Evaluation:** Per-class precision/recall/F1; onset/offset error; temporal IoU; false events/minute; calibration/abstention; creator/video/match holdouts; hero/role/map/patch strata; review time per video-minute. Compare FP32/INT8 only on matched held-out OW2 examples if eligible.
- **Risks/counterevidence:** One-second windows may merge rapid co-occurring events; sparse frames can miss short abilities; class imbalance can inflate accuracy; quantization in the cited study substantially degrades OW2 results.
- **Falsifier:** Baseline fails to outperform simple deterministic sampling/heuristics on a leakage-safe eligible holdout or yields unacceptable boundary error/abstention.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.

### ADAPT-OW2-038 — Boundary-focused human review scheduler after a measured warm start

- **Source claim:** OW2-KNOW-044; source OW2-SRC-098.
- **Target:** TASK-OW2-GAMEPLAY-TELEMETRY-001; annotation queue/review prioritization only.
- **Proposed adaptation:** Start with random/equidistant seed labels. After a predeclared warm-start gate, score candidate boundaries using local uncertainty, class-margin ambiguity, and temporal prediction change; prioritize context clips around high-value boundaries for human review. Store interval labels and uncertainty, not merely the queried point label.
- **Evaluation:** At fixed human-label budget, compare random, equidistant, entropy-only, and boundary-composite selection. Report event F1, onset/offset error, temporal IoU, reviewer time/video-minute, label yield/review minute, false boundaries, classwise coverage, and calibration. Keep creator/video/match groups isolated.
- **Risks/counterevidence:** Cold-start model outputs can create spurious boundaries; Overwatch events may overlap or lack a single-frame semantic identity; the paper's human-activity results may not transfer.
- **Falsifier:** Boundary selection does not reduce annotation time at matched quality, or random/equidistant performs better under the same warm-start and label budget.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.



### ADAPT-OW2-039 — Typed point annotations for low-cost event proposal supervision

- **Source claim:** OW2-KNOW-045; source OW2-SRC-099.
- **Target:** TASK-OW2-GAMEPLAY-TELEMETRY-001; future offline label proposal/annotation sidecar only.
- **Proposed adaptation:** Support explicitly typed point annotations (SALIENT_POINT, EVENT_OCCURRENCE_POINT, ONSET_HINT, OFFSET_HINT) with source/frame/timebase lineage and uncertainty. A point may seed candidate retrieval or proposal ranking; it cannot satisfy interval ground truth or adjudication acceptance.
- **Evaluation:** Compare point-supervised proposal ranking with class-only baseline on eligible group-held-out OW2 data; measure interval recall at IoU thresholds, onset/offset error, reviewer correction rate, and point-label agreement. Include Moira/Kiriko and support-response strata.
- **Risks:** Point semantics vary by annotator/event family; point selection can bias toward visually salient moments and miss the actual start/end.
- **Falsifier:** Point labels do not improve candidate recall or reduce review time at matched interval quality; point semantics have poor inter-reviewer agreement.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.

### ADAPT-OW2-040 — Separate proposal scoring from event-identity-constrained boundary refinement

- **Source claim:** OW2-KNOW-046; source OW2-SRC-099.
- **Target:** TASK-OW2-GAMEPLAY-TELEMETRY-001; future downstream interval proposal layer.
- **Proposed adaptation:** Keep actionness/event presence, class probability, optional center-point evidence, and onset/offset uncertainty as distinct score channels. Any future refinement may consider nearby proposals only after candidate grouping by event class and actor/target identity; IoU is a relevance signal, not proof of shared event identity. Preserve unrefined proposal and all contributing references.
- **Evaluation:** Compare unrefined, confidence-only, IoU-only and identity-constrained confidence+IoU variants at matched proposal counts. Report event F1, temporal IoU, boundary error, false merges/splits and per-class/hero outcomes on creator/video/match holdouts.
- **Risks:** Event identity may itself be uncertain; strict grouping can prevent useful refinement; loose grouping can merge overlapping events. No project baseline or overhead data exists.
- **Falsifier:** Identity-constrained refinement fails to improve boundary metrics or increases false merges/splits against the unrefined baseline.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.


### ADAPT-OW2-041 — Separate full timestamp-map correctness from codec-aware downstream evidence sampling

- **Source claim:** OW2-KNOW-047; source OW2-SRC-100.
- **Target:** TASK-OW2-VIDEO-INGEST-001; optional downstream frame-evidence sampler only. Does not change primary frame ownership, timestamp-map completeness, or source identity.
- **Exact source principle/domain:** LoHi jointly allocates temporal frame count and spatial resolution under a VLM token budget and models codec GOP-dependent front-end decode latency. Its evaluation is long-video VLM QA, not complete video ingestion or Overwatch event ground truth.
- **Project derivation:** Keep a complete, immutable timestamp map and primary ownership partition as the authoritative corpus layer. If a later model stage has a constrained frame budget, compare dense low-resolution temporal coverage plus sparse high-resolution detail frames as a separate derived evidence view. High-resolution picks must reference existing source frame ordinals; they do not acquire ownership.
- **Proposed telemetry:** candidate_pool_frames; selected_frame_count; resolution per selected frame; GOP count touched; I/P/B frame decode counts; decode wall time; selection wall time; resize wall time; model inference wall time; peak RAM/GPU memory; queue wait; required-event interval coverage; frames per required interval; OCR/HUD recall; event recall and annotation yield per processed minute.
- **Evaluation design:** On a future authorized, independently adjudicated corpus, compare uniform native-resolution, dense low-resolution, and dense-low-resolution-plus-sparse-high-resolution policies at matched model token/frame budgets. Keep decoder, source revision, model, prompts, and hardware fixed; stratify by event class, Moira/Kiriko, map, patch, rank and format. Report raw per-video values and confidence intervals.
- **Acceptance criteria:** No missing or multiply owned primary frame; no timestamp-map mutation; no reduction below predeclared required-event coverage; lower end-to-end resource cost or better event quality at matched cost. Thresholds remain NOT_SET until a pilot.
- **Risks/counterevidence:** A complete frame map may dominate decode cost; low-resolution samples may erase HUD text, cooldown cues or small effects; selected high-resolution frames may miss short actions; codec GOP structures vary.
- **Falsifier:** The policy reduces required-event coverage or OCR/HUD recall, fails to improve event quality at matched cost, or adds more decode/selection overhead than it saves.
- **Evidence/status:** EXTERNAL + DERIVATION; PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.

### ADAPT-OW2-042 — Evaluate event-anchored keyframe selection as a review aid, not as event truth

- **Source claim:** OW2-KNOW-048; source OW2-SRC-101.
- **Target:** TASK-OW2-VIDEO-INGEST-001 downstream evidence review; later handoff to TASK-OW2-GAMEPLAY-TELEMETRY-001 only through immutable frame references.
- **Exact source principle/domain:** EFS uses visual-similarity segments, query-to-frame relevance, and adaptive MMR to select diverse frames for long-video QA. Its benchmarks are not esports gameplay and its visual segments are only proxies for semantic events.
- **Project derivation:** A future offline review interface may offer event-anchored candidate frames around independently annotated Moira/Kiriko support intervals. The original interval labels, uncertainty, full timestamp map and random audit frames remain authoritative. The EFS partition itself cannot become a gameplay event label.
- **Proposed telemetry:** candidate_frame_count; unique_selected_frames; selected_frames_per_reference_interval; required_interval_recall; event-class recall; boundary support width; redundant-frame rate; query relevance score; preprocessing wall time; feature extraction wall time; selection wall time; peak memory; reviewer seconds per accepted interval; annotation yield per review minute.
- **Evaluation design:** Compare uniform, random, and EFS-style selection at matched candidate pool and final frame budget. Use creator/video/match-grouped holdouts and human-adjudicated interval truth. Include brief ability/cooldown/healing events, overlapping team fights, HUD/OCR and no-scene-change behavior.
- **Acceptance criteria:** Preserve recall for every required event stratum at the predeclared minimum; reduce reviewer time or improve event F1/interval localization at matched compute. Keep a random audit sample to estimate selection bias.
- **Risks/counterevidence:** EFS's 51.3-second reported preprocessing average exceeded its 2.97-second inference average in its 16-frame VideoMME setup; DINOv2/BLIP2 preprocessing may be expensive. Visual change may miss non-visual or small HUD/ability events.
- **Falsifier:** The selected set misses required events more often than uniform/random sampling, or preprocessing cost outweighs any verified review/model benefit.
- **Evidence/status:** EXTERNAL + DERIVATION; PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.


## ADAPT-OW2-043 — Game-conditioned one-second classification as a baseline, not event-boundary truth

- **Source claim:** OW2-KNOW-043; source OW2-SRC paper intake in `modules/overwatch-2/research/OW2-GAMEPLAY-LABEL-AUTOMATION-STAGE2-ORTHOGONAL-RESEARCH-2026-12-18.md` (Edithal et al., arXiv:2505.07721v1; full text inspected 2026-12-18; preprint, peer-reviewed venue/DOI not verified).
- **Target:** TASK-OW2-GAMEPLAY-TELEMETRY-001; downstream event-label proposal and model-baseline layer only.
- **Exact source-domain claim:** The paper describes game-conditioned X-CLIP classification of one-second FPS clips using 32 RGB frames and an explicit background class. Its OW2 subset is reported as 137 positive events plus 99 background intervals (66 kills, 38 deaths, 33 power-use examples). Reported OW2 results: non-quantized accuracy 89.7%, mean F-score 0.90, OVO AUC 0.99; INT8 accuracy 76.9%, mean F-score 0.76. These are the paper's dataset results, not project results.
- **Project hypothesis:** Use one-second/32-frame classification only as a reproducible baseline for candidate event presence/classification. Preserve native source PTS and label intervals separately; a one-second classification window is not a chunking optimum or a ground-truth event boundary. Include simpler visual/OCR/template and random/equidistant baselines before model complexity.
- **Not transferred:** No performance estimate, calibration, class coverage, patch robustness, creator-video generalization, support-response taxonomy, or annotation efficiency transfers to the user's catalog.
- **Evaluation:** On authorized, independently adjudicated media only, compare deterministic baseline and model at matched source groups; report per-class precision/recall/F1, false events/minute, event tIoU, onset/offset error, calibration/abstention, and reviewer minutes. Group splits by creator/video/match; preserve raw TP/FP/FN.
- **Assumptions/uncertainty:** Paper split grouping and leakage controls are incompletely established in the inspected text; OW2 sample is small and event taxonomy is narrow.
- **Counterevidence/alternative:** Event performance may be driven by dataset/capture conditions or class mix; frame-window classification can miss short/overlapping events and may not improve boundary localization.
- **Falsifier:** On a qualified OW2 holdout, the model fails to outperform a simple baseline at matched review/compute budget, or harms rare-class recall/calibration.
- **Evidence/status:** EXTERNAL source-domain evidence + INFERRED project hypothesis; NOT_REPLICATED; NOT_IMPLEMENTED; NOT_TESTED; NOT_PROMOTED. Media bytes/training remain blocked by OW2-BLK-006 and rights gates.

### ADAPT-OW2-044 — Boundary-focused active review only after a random/equidistant warm start

- **Source claim:** OW2-KNOW-044; Helvaci and Cheung, B-ACT, arXiv:2604.15173v1 (submitted 2026-04-16; full arXiv text inspected 2026-12-18; peer-reviewed venue/DOI not verified).
- **Target:** TASK-OW2-GAMEPLAY-TELEMETRY-001; annotation scheduler, not ingestion ownership.
- **Exact source-domain claim:** B-ACT ranks videos using mean predictive entropy and selects candidate transition frames using local uncertainty, class ambiguity/margin and temporal prediction change. It reports results on GTEA, 50Salads and Breakfast at low labeled-frame budgets, but documents cold-start conditions where uncertainty selection may be no better than random.
- **Project hypothesis:** Begin OW2 annotation with randomized/equidistant samples stratified by creator/video/match, role/hero and event family. Activate boundary/entropy-prioritized human review only after the baseline demonstrates usable calibration, class coverage and proposal quality. Human reviewers see contextual clips; labels remain event intervals with explicit onset/offset uncertainty.
- **Not transferred:** No OW2 annotation-efficiency gain, threshold, model architecture, budget, or metric result is established by the human-activity datasets.
- **Evaluation:** Compare random, equidistant, entropy-only and boundary-uncertainty policies at equal reviewer-minute budgets. Report event F1, tIoU, onset/offset error, rare-class/hero coverage, false proposals, abstention, and accepted labels per reviewer-minute; retain an independent random audit sample.
- **Assumptions/uncertainty:** Requires a minimally informative model and a label vocabulary that reviewers can identify from the displayed context; OW2 overlapping team fights may violate simple transition assumptions.
- **Counterevidence/alternative:** Cold-start predictions may direct reviewers to false boundaries; random/equidistant review may be more efficient and less biased.
- **Falsifier:** Boundary-prioritized review does not improve quality per reviewer minute over random/equidistant sampling, or it degrades rare-event coverage.
- **Evidence/status:** EXTERNAL + INFERRED; adaptation PROPOSED; NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.

### ADAPT-OW2-045 — Point annotations require typed semantics and cannot be treated as event endpoints

- **Source claim:** OW2-KNOW-045; Xia et al., CVPR 2024, "Realigning Confidence with Temporal Saliency Information for Point-Level Weakly-Supervised Temporal Action Localization"; official CVF full text inspected 2026-12-18.
- **Target:** TASK-OW2-GAMEPLAY-TELEMETRY-001; low-cost annotation seed and temporal proposal review.
- **Exact source-domain claim:** P-TAL uses a point annotation within a candidate interval to learn a proposal-center alignment score. The paper's benchmark scope is THUMOS'14, GTEA and BEOID, not Overwatch.
- **Project hypothesis:** Any point annotation must carry an explicit semantic type such as SALIENT_POINT or EVENT_OCCURRENCE_POINT. It may supervise candidate ranking or identify a known instant, but it must never be silently converted to event onset, offset, or a complete interval. Adjudicated intervals retain separate start/end uncertainty bounds.
- **Not transferred:** No OW2 event duration, point-placement bias, interval accuracy, or label agreement is established.
- **Evaluation:** Compare point-assisted proposal ranking against class-only and random proposals on a future authorized, independently adjudicated OW2 set; measure interval recall, tIoU, onset/offset error and reviewer correction rate.
- **Assumptions/uncertainty:** Human points may be central/salient, off-center, or attached to a semantically different instant; event classes can have variable duration.
- **Counterevidence/alternative:** A point may be sufficient for coarse event-occurrence detection but insufficient for temporal segmentation; manual interval annotation may outperform point-only supervision for short events.
- **Falsifier:** Point-derived scores fail to rank complete event intervals better than class-only baselines, or annotator point semantics show poor agreement.
- **Evidence/status:** EXTERNAL + DERIVATION; transfer untested; NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.

### ADAPT-OW2-046 — Keep event confidence, actionness, point/center evidence and boundary uncertainty as separate signals

- **Source claim:** OW2-KNOW-046; Xia et al., CVPR 2024, same full-text source as ADAPT-OW2-045.
- **Target:** TASK-OW2-GAMEPLAY-TELEMETRY-001; candidate-event proposal and boundary-refinement layer.
- **Exact source-domain claim:** TSP-Net combines actionness, class probability and center score for proposal confidence, then uses confidence and IoU-weighted neighboring proposals for boundary adaptation on THUMOS'14/GTEA/BEOID.
- **Project hypothesis:** Preserve separate fields for class score, event-presence/actionness, point/center score, onset interval, offset interval, and any temporal-overlap score. A future boundary-refinement method must also constrain by event class and actor/target identity where those are explicitly evidenced. IoU alone is not proof that two proposals describe the same event; overlapping events remain distinct unless identity evidence supports association.
- **Not transferred:** No Overwatch detector accuracy, score calibration, event identity, merge threshold, or boundary-refinement gain is established.
- **Evaluation:** Compare unrefined proposals, confidence-only refinement, overlap-only refinement and identity-constrained confidence+overlap refinement. Report event F1, tIoU, onset/offset error, false merges/splits and per-class/hero outcomes on creator/video/match holdouts.
- **Assumptions/uncertainty:** Actor/target identity can itself be unknown; overlapping team-fight actions may share time but not identity; probability-like scores may be uncalibrated.
- **Counterevidence/alternative:** Strict identity constraints may prevent useful refinement; loose constraints may merge distinct events. Unrefined intervals may be safer than smoothing.
- **Falsifier:** Refinement does not improve interval quality or increases false merges/splits against the unrefined baseline.
- **Evidence/status:** EXTERNAL + DERIVATION; PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.

### ADAPT-OW2-047 — Chunk ownership and semantic event identity are separate temporal layers

- **Source basis:** GK-015 and the immutable video-ingestion P0-01/P0-02/P0-03 design references; `modules/overwatch-2/research/OW2-VIDEO-INGEST-FIRST-BATCH-CAPTURE-AND-CHUNK-PLANNING-ALGORITHM-v0.1.md`; `modules/overwatch-2/research/OW2-GAMEPLAY-LABEL-AUTOMATION-STAGE3-MATHEMATICAL-DECOMPOSITION-2026-12-18.md`.
- **Target:** TASK-OW2-VIDEO-INGEST-001 and its downstream consumer TASK-OW2-GAMEPLAY-TELEMETRY-001; interface only.
- **Exact design claim:** Primary media ownership is assigned by immutable, timestamp-map-revision-scoped half-open intervals; semantic event annotations are separate immutable records referencing source/frame/timebase/chunk evidence. An event may cross chunk boundaries while retaining one event identity and multiple evidence spans. Context overlap does not create a second primary owner or a second ground-truth event.
- **Project derivation:** Keep PTS and rational timebase as source-clock truth; do not derive boundaries from nominal FPS alone. For timebase a/b, time = PTS*a/b; chunk ownership is [start_pts,end_pts), with equal boundary PTS owned once. A planned duration sweep {5,10,20,40,80}s is an experiment grid only, not a production optimum. Event start/end intervals are independently annotated and may be uncertain.
- **Evaluation:** Synthetic conformance must cover exact boundary PTS, equal PTS groups, VFR, B-frame presentation order, event spans crossing chunks, context overlap, duplicate event proposals, and missing/ambiguous labels. Later eligible media evaluation compares event recall, boundary error, tIoU, duplicate ownership, and false split/merge rates.
- **Assumptions/uncertainty:** A valid timestamp map and source-frame index are prerequisites; VFR/index completeness and actual decoder ownership remain unverified until independent fixtures pass.
- **Counterevidence/alternative:** Physical clip extraction may simplify model batching but can reset timestamps, keyframe-shift boundaries, and duplicate context. It is not selected without a reversible source-to-segment map and parity evidence.
- **Falsifier:** Any frame has zero or multiple primary owners; an event identity is duplicated solely by chunk boundaries; context overlap changes ownership; or event intervals are fabricated from chunk edges.
- **Evidence/status:** DEFINITION + DERIVATION + STATIC_REPOSITORY_REVIEW; design only; implementation/tests/media/training NOT_RUN; NOT_PROMOTED.


## Claim-throughput accounting protocol — user-directed, 2026-12-18

**Purpose:** Increase useful, auditable knowledge per unit of review effort without reducing evidence completeness. The maximum is five new claims per turn; this is a ceiling, not a quota.

### Shared-source packet and atomic claim payload

- Create one immutable source packet per source/revision containing full citation, authors, exact version/date, venue/peer-review status, stable URL, retrieval date, full-text sections inspected, methods, datasets, metrics, and source-level limitations.
- Each atomic claim references the source packet ID and contains only claim-specific: exact bounded statement; domain; evidence class/status; assumptions; uncertainty/confounders; counterevidence/alternative; falsifier; project implication; acceptance/evaluation design; and verification/promotion state.
- Do not repeat the full bibliography or methods across claims from the same paper. Do not omit source lineage, caveats, or claim-specific evidence. Preserve the full source note as the authoritative record.
- Deduplicate by normalized claim meaning + source revision + scope, not merely title or wording. A rephrasing is not a new claim. Corrections append a superseding record.

### Throughput variables (record actual values only)

Let n = unique accepted claims in a batch; T_s = shared source-review minutes; T_i = claim-specific verification minutes; T_w = writing/ledger minutes; B_i = UTF-8 bytes for claim-specific payload; W_i = words in that payload; D = duplicate/rejected claim count.

- useful_claims_per_hour = 60*n/(T_s + sum(T_i) + T_w), when all time inputs are measured.
- accepted_bytes_per_review_minute = sum(B_i)/(T_s + sum(T_i) + T_w).
- shared_source_overhead_per_claim = T_s/n for n>0.
- verification_minutes_per_claim = sum(T_i)/n for n>0.
- duplicate_or_rejected_rate = D/(n+D), when the full candidate count is known.
- claim_size_words and claim_size_bytes are descriptive size measures, not quality scores.
- knowledge_completeness = required_fields_present / required_fields_total, reported per claim; missing required fields block acceptance rather than being compensated by more words.

All denominators must be measured with a declared timing method. If not measured, emit NOT_MEASURED. Do not estimate elapsed work from token count or tool-call count. Compare throughput only across batches with comparable source difficulty and verification depth; retain quality guardrails (source traceability, required-field completeness, novelty, falsifiability, and no project-transfer overclaim).

### Current batch accounting

- New adaptation records appended this turn: 5 (ADAPT-OW2-043 through ADAPT-OW2-047).
- Shared source packets reused: OW2-KNOW-043/044 (Stage 2 full-text report), OW2-KNOW-045/046 (Stage 3 CVPR full-text decomposition), GK-015 and immutable chunking design artifacts.
- Unique new external source papers ingested in this turn: 0; existing full-text source records were adapted, not duplicated.
- Claim-specific word/byte counts: NOT_MEASURED.
- Source-review, verification, writing minutes: NOT_MEASURED.
- Useful claims/hour and accepted bytes/review minute: NOT_MEASURED.
- Duplicate candidates: no deliberate duplicate record added; corpus-wide deduplication audit NOT_RUN.
- Promotion: none; all five adaptations remain proposed/unpromoted.


### ADAPT-OW2-048 — Make date-time assertion policy explicit in P0-01

- **Origin:** OW2-KNOW-049; TASK-OW2-VIDEO-INGEST-001, Stage 9 Step 7 second adversarial review.
- **Source:** OW2-SRC-102, official JSON Schema Draft 2020-12 release notes/Core/Validation specification.
- **Adaptation (PROPOSED):** Preserve Draft 2020-12 schema structure but explicitly pin either a custom format-assertion dialect/validator configuration or a semantic RFC 3339 parser. Enforce the project's UTC policy for fields suffixed `_utc`; do not infer assertion from `format: date-time` under the default dialect.
- **Expected benefit:** malformed timestamps and non-UTC offsets cannot silently pass because a validator treats format as annotation.
- **Risks/limits:** validator implementation and configuration are not selected; format libraries differ on leap seconds and edge cases. The source establishes standard semantics, not project runtime behavior.
- **Acceptance/falsifier:** pinned exact validator/dialect/config plus valid/invalid timestamp vectors; if malformed strings are rejected and UTC semantics enforced, the proposed gap is closed.
- **Status:** PROPOSED / UNPROMOTED / NOT_IMPLEMENTED.


### ADAPT-OW2-049 — Close the metric dependency-input namespace

- **Origin:** OW2-KNOW-050; TASK-OW2-VIDEO-INGEST-001, Stage 9 Step 7 second adversarial review.
- **Source:** Exact schema/registry blobs listed in OW2-KNOW-050.
- **Adaptation (PROPOSED):** Add a versioned typed dependency-input registry for `shard_wall_time_samples`, `required_event_intervals`, `eligible_frame_evidence`, and `accepted_annotation_count`, or add them as metric entries if they are genuinely metrics. Bind each input to producer, type, unit, provenance, completeness and unavailable reason; validate graph closure and unit-compatible derivations.
- **Expected benefit:** semantic validators can distinguish missing producer evidence from missing metric values and can compute dependency-unavailable outcomes reproducibly.
- **Risks/limits:** current records do not establish whether these are intended as metrics or raw inputs. No measurements or derived values were computed.
- **Acceptance/falsifier:** every dependency symbol resolves exactly once to a typed metric/input contract; unit and missingness tests pass. A pre-existing referenced contract would falsify the claim that the input definitions are absent from the complete project.
- **Status:** PROPOSED / UNPROMOTED / NOT_IMPLEMENTED.


### ADAPT-OW2-051 — Source-specific authority envelope before media acquisition

- **Origin:** OW2-KNOW-051; TASK-OW2-VIDEO-INGEST-001; user-directed single-file PS1 candidate.
- **Source:** OW2-SRC-103 and OW2-SRC-106.
- **Adaptation (PROPOSED / PARTIALLY PROTOTYPED):** Separate reference metadata from media acquisition. Require authority status, source owner, basis, named reviewer/time, evidence file path + SHA-256, permitted purpose, retention reference, and a permitted acquisition method before any byte acquisition. Deny platform-stream URLs and accept only owner-exported local media or owner-supplied direct files. Record the gate as user-attested, not independently verified.
- **Expected benefit:** Prevent public discoverability or metadata verification from being mistaken for media rights; make blocked sources and missing authority evidence measurable.
- **Risks/limits:** A hash proves artifact identity, not the truth or legal sufficiency of permission. Manual review and source-specific legal/contractual gates remain necessary.
- **Acceptance/falsifier:** Every source is either BLOCKED with explicit reasons or carries a reviewable source-specific evidence artifact; unauthorized/unknown sources cause zero media requests. A policy-compliant acquisition route that does not fit the two current methods requires a new reviewed adapter.
- **Status:** PROTOTYPED_ON_CANDIDATE_BRANCH; 15 synthetic assertions and catalog-only CI pass; no media download; NOT_PROMOTED.

### ADAPT-OW2-052 — Separate virtual PTS ownership from physical keyframe chunks

- **Origin:** OW2-KNOW-052; TASK-OW2-VIDEO-INGEST-001; first-batch chunking mathematics.
- **Source:** OW2-SRC-104 and OW2-SRC-105.
- **Adaptation (PROPOSED / PARTIALLY PROTOTYPED):** Emit exact rational-timebase virtual half-open ownership plans for 5/10/20/40/80-second candidates, while treating FFmpeg stream-copy physical chunks as keyframe-aligned approximate outputs. Preserve source hash, stream index, time_base, PTS, FFmpeg segment-list times and explicit mapping status; keep frame-index and end-boundary validation open.
- **Expected benefit:** Avoid treating nominal duration as a precise event boundary; preserve an auditable distinction between mathematical ownership intervals and physical container segmentation.
- **Risks/limits:** Current candidate does not build a full frame index, independently verify chunk end PTS, or execute PyAV/Decord cross-reader checks. No physical media segmentation has been run.
- **Acceptance/falsifier:** Synthetic VFR/CFR fixtures and authorized-media samples prove monotonic PTS, frame ownership, event cross-chunk identity, boundary completeness, and independent FFmpeg/PyAV timestamp agreement for supported containers.
- **Status:** PROTOTYPED_ON_CANDIDATE_BRANCH; synthetic PTS arithmetic tests pass; physical segment behavior NOT_RUN; NOT_PROMOTED.

### ADAPT-OW2-053 — Add a reference-normalized synthetic clock-scale sentinel as an auxiliary oracle check

- **Origin:** OW2-KNOW-053 and OW2-KNOW-054; TASK-OW2-VIDEO-INGEST-001; Run 10 Atomic Read Map Stage 2 research.
- **Source:** OW2-SRC-108, Jin et al., arXiv:2612.34834v1, full text §§4 and Appendix C.
- **Adaptation (PROPOSED):** In the future independent synthetic frame-boundary oracle, add a separately reported clock-scale sentinel using a generated video with a known visual marker at a known rational presentation time. Run the same fixture through a pinned reference reader and the candidate reader, compute a robust predicted/true midpoint or marker-time ratio, normalize candidate against reference, and classify compatible/incompatible/inconclusive using a tolerance band predeclared from repeated reference runs. Include multiple durations so constant-factor and duration-dependent drift can be distinguished. This sentinel is auxiliary only; it does not replace exact source-frame ordinal enumeration, rational PTS/time_base checks, half-open ownership, or first/last/exclusive-end validation.
- **Expected benefit:** Detect gross clock-scale or time-index errors that can coexist with syntactically valid manifests; expose inconclusive reference/fixture behavior instead of forcing a pass/fail.
- **Risks/limits:** The paper's model-specific 0.93–1.08 band and model-output ratio cannot be copied into this pipeline. A reader/reference implementation may share defects; the reference must be independently specified and pinned. Visual-marker timing does not prove every frame is owned once.
- **Dependencies:** M-OW2-VI-001 and M-OW2-VI-002; HUP-OW2-001; generated synthetic fixtures only.
- **Acceptance/falsifier:** Predeclare fixture marker times and duration strata; inject known scale and offset faults; show correct reference runs fall within a calibrated band, known scale faults fall outside, and ambiguous cases are reported INCONCLUSIVE. Separately pass exact frame ordinal/PTS ownership tests. A failure to detect a known injected scale fault falsifies the adaptation.
- **Status:** PROPOSED / UNPROMOTED / NOT_IMPLEMENTED / NOT_TESTED.
