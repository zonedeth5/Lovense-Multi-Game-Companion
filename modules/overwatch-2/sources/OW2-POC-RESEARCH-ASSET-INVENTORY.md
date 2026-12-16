# Overwatch 2 proof-of-concept research asset inventory

**Run:** 1 / Global Cycle 67 / Overwatch Module Cycle 55 / Turn 1  
**Research phase:** OPEN — proof-of-concept only  
**Retrieval date:** 2026-12-11  
**Purpose:** Determine whether public datasets, pretrained models, and existing analyzers can support an offline visual-to-event pipeline. This is not production clearance or a legal determination.

## User-directed research-phase disposition

The user has explicitly directed that technical feasibility research may use publicly accessible internet sources and assets before licensing is resolved. For this phase:
- Do not block internal, offline proof-of-concept evaluation solely because licensing review is unfinished.
- Preserve the source URL, title/owner, revision/version, retrieval date, stated licence/terms, source provenance, intended research use, and known privacy risks.
- Mark unresolved rights and terms `UNREVIEWED_RESEARCH_ONLY`; do not represent this as permission, fair use, or production clearance.
- Keep source binaries, model weights, and raw clips outside the public repository. Commit only code, non-sensitive manifests, hashes, metadata, aggregate results, and citations.
- Use local/offline evaluation only. Do not connect this research prototype to a live game, account, game process, anti-cheat surface, network traffic, Lovense bridge, or physical device.
- Redact or avoid extracting player handles, chat, voice, and unrelated personal data. The killfeed dataset explicitly says player handles are visible and unredacted.
- Revisit licensing, privacy, retention, and publisher policy before distribution, training reuse beyond the research scope, production integration, or live use.

This is a scoped user-approved project decision recorded in this cycle, not an amendment to the protected constitution.

## Source inventory and technical relevance

### OW2-SRC-048 — Overwatch 2 Killfeed Rows (Hugging Face dataset)

- URL: https://huggingface.co/datasets/tnguyen2002/overwatch2-killfeed-rows
- Revision observed: dataset README commit `79efedb`; test split commit `c00fbe7`.
- Dataset card: one object class `kill_row`; 453 images, 626 boxes, 103 deliberately empty/negative images. Train 385 images / 535 boxes / 78 empty; validation 23 / 30 / 8; test 45 / 61 / 17.
- Images are cropped to the top-right killfeed band; original source recordings were sampled at 0.5 fps. The author reports two source recordings and two resolutions (730×453 and 487×302).
- Labels are COCO-style `[x,y,width,height]`; one box per killfeed row. This is a narrow, high-value detection task, not general ability-effect recognition.
- Privacy warning: visible player display names are not redacted. The detection label does not require reading those names; OCR should be disabled or redacted for the POC.
- Dataset card says annotations are CC BY 4.0 but underlying game imagery contains Blizzard material; record rights status as UNREVIEWED for this internal experiment and do not republish assets.
- Important split risk: the public card does not document whether train/validation/test are grouped by source recording or match. Because images are sampled from only two recordings, adjacent/related frames may cross splits. A random held-out image score may overstate generalization. Rebuild a recording-grouped split if source identity can be recovered.

### OW2-SRC-049 — Overwatch 2 Killfeed Row Detector (Hugging Face model)

- URL: https://huggingface.co/tnguyen2002/overwatch2-killfeed-detector
- Observed model revision: `192d5a7`; ONNX and PyTorch weights listed. ONNX file listed at approximately 45.4 MB; PyTorch file approximately 22.5 MB.
- Model card reports YOLOv8s, trained for 50 epochs at 640px on the 453-image dataset.
- Author-reported held-out test results: mAP@50 0.9936, mAP@50–95 0.8302, precision 0.9784, recall 0.9836, 45 test images / 61 boxes; inference approximately 25 ms/image at 640px on Apple MPS.
- These are EXTERNAL_REPORTED results, not reproduced here. The test set is small; split independence by source recording is not established; the task is a fixed high-contrast UI element. The author also notes loose box boundaries and patch/HUD-scale limitations.
- Model card says input should be the killfeed band crop, not a full-frame screenshot. It predicts one class only and does not identify attacker, victim, hero, ability, final blow, or assist.
- Use as a pretrained baseline candidate, not as evidence that broad VFX recognition works. Model card states AGPL-3.0; this is recorded but not treated as a research-phase blocker. Do not redistribute weights or deploy a network service in this phase.

### OW2-SRC-050 — Overwatch2Duplicate-merged (Roboflow Universe)

- URL: https://universe.roboflow.com/overwatch2-s3xrq/overwatch2duplicate-merged
- Search-index metadata: 14,376 images, four dataset versions, 47 object classes; page labels the dataset CC BY 4.0 and reports an update about seven months before retrieval.
- Labels include named hero abilities/ultimates and event-like classes such as Kills, Deaths, Headshots, as well as ability names (e.g. Dragonblade, GraviticFlux, KitsuneRush, Transcendence, etc.).
- No dataset description, source-video provenance, class balance, annotation protocol, split-group methodology, or model benchmark was visible in the inspected result. Do not assume all classes are visual effects or that the data are temporally annotated.
- Highest-priority exploratory source for checking whether an existing annotated class inventory can bootstrap ability/effect recognition. Must inspect actual examples and class distribution before treating it as a viable benchmark.
- Status: discovered; binary data NOT_DOWNLOADED; rights/terms UNREVIEWED_RESEARCH_ONLY.

### OW2-SRC-051 — Overwatch2Duplicate (Roboflow Universe)

- URL: https://universe.roboflow.com/overwatch2-s3xrq/overwatch2duplicate-2euec
- Search-index metadata: 14,479 images, four versions, 48 classes, including an additional `Assists` class relative to the merged 47-class listing; page labels CC BY 4.0.
- Likely related to OW2-SRC-050 by name, owner, and class inventory. Treat as a related version/candidate fork, not an independent dataset, until hashes/provenance establish otherwise.
- Status: discovered; binary data NOT_DOWNLOADED; rights/terms UNREVIEWED_RESEARCH_ONLY.

### OW2-SRC-052 — Overwatch 2 Hero/Mega/Pack dataset and model (Roboflow)

- Dataset URL: https://universe.roboflow.com/diyworld-wmwku/overwatch-2-ec4af
- Model URL: https://universe.roboflow.com/euthanasia/overwatch-2-ec4af-ojqmb
- Dataset listing: 31,351 images, three classes (Hero, Mega, Pack), licence displayed as CC BY-NC-SA 4.0.
- A listed YOLOv11n model reports mAP@50 64.8%, precision 65.4%, recall 66.0%. A separate YOLO26n listing on the same 31,351-image source reports mAP@50 21.7%, precision 90.7%, recall 19.5%.
- These scores are third-party page claims, not reproduced. They show model/threshold tradeoffs and that aggregate mAP alone is insufficient; report per-class AP, precision-recall curves, and missed-object cases.
- These classes are not the same as the named ability/VFX labels in OW2-SRC-050. Use only as a scene-object baseline/contrast.

### OW2-SRC-053 — Overwatch 2 enemy detection dataset (Roboflow)

- URL: https://universe.roboflow.com/ninjatall12/overwatch-2-gm0nb
- Listing: 1,454 images, one class `enemy`, one version; page displays CC BY 4.0. No dataset description or model benchmark visible.
- Useful only as a candidate baseline for enemy/player-object localization. It does not label abilities, effects, or temporal events.
- Status: discovered; binary data NOT_DOWNLOADED; rights/terms UNREVIEWED_RESEARCH_ONLY.

### OW2-SRC-054 — Overwatch Replay Analyzer (ORA), legacy open-source project

- Repository: https://github.com/appcell/OverwatchDataAnalysis
- Inspected README, `main.py`, `main_cli.py`, and `requirements.txt`. Repository README describes offline video-to-timeline extraction for eliminations (killer/victim/ability/assists/critical), resurrection, ultimate charge/use, ultimate charge percentage, and hero switching. Requirements list scikit-image, OpenCV, and openpyxl; CLI entry delegates to `ora.command_line` and multiprocessing pool.
- Scope is explicitly limited to non-Asian custom-game observer videos and OWL videos; it is a legacy Overwatch (not proven Overwatch 2 retail) analyzer. Video requirements include full-screen 720p+ without watermark; one match per input.
- GPL-3.0. This is a useful architectural/feature taxonomy reference and a possible offline comparison target, not a drop-in OW2 implementation. Current compatibility, accuracy, runtime, and model internals were NOT_TESTED.

### OW2-SRC-055 — Anonymized Parsertime Overwatch 2 match event dataset

- Repository: https://github.com/luxdotdev/dataset
- Inspected README at repository blob `5de64fcdd27b1fb1bd0542e8aafa2f3e26ff65bb`.
- README describes 23 event tables and approximately 92,000+ events across 1,900+ matches; event families include kills, assists, hero spawn/swap, ultimate charged/start/end, objective/payload/point progression, match/round lifecycle, D.Va remech, Mercy rez, and Echo Duplicate.
- Player/team identifiers are described as hashed/anonymized. A Google Drive folder is linked for SQL/CSV data; no database dump or CSV was downloaded or inspected in this cycle.
- The README states original timestamps and sensitive metadata were removed, while its examples still refer to `match_time`; timestamp semantics require direct schema inspection. This is event ground-truth/context, not visual media, and cannot train a pixel detector by itself.
- Repository includes an MIT license for its software/documentation; dataset terms and underlying data rights are not independently established by the repository README. UNREVIEWED_RESEARCH_ONLY.

### OW2-SRC-056 — Gameplay Event Detection from Video (generic game prototype)

- Repository: https://github.com/Yufy1114/Gameplay_Event_Detection
- README inspected via GitHub. It describes YOLO11n object detection, IoU tracking, HUD OCR, HSV/contour minimap analysis, temporal confirmation/disappearance/deduplication, JSON/CSV event output, and 31 deterministic unit tests.
- Reported results and reference configuration are specific to one PUBG Mobile clip. This is an architecture/test-pattern reference only; it provides no evidence of Overwatch accuracy or cross-game generalization.
- Repository code/tests were not executed in this cycle.

### OW2-SRC-057 — Event-centric evaluation paper

- Narges Rashvand, Shanle Yao, Armin Danesh Pazho, Babak Rahimi Ardabili, and Hamed Tabkhi, “From Frames to Events: Rethinking Evaluation in Human-Centric Video Anomaly Detection.”
- arXiv:2604.09327v1, submitted 2026-04-10; DOI https://doi.org/10.48550/arXiv.2604.09327; full text https://arxiv.org/pdf/2604.09327; abstract/full HTML https://arxiv.org/abs/2604.09327. Retrieved 2026-12-11. No peer-reviewed venue/publication confirmation was found in this intake; classify as an arXiv preprint, not a peer-reviewed publication.
- Full 10-page PDF inspected. Methods: audit event structure in SHT, CHAD, NWPUC, HuVAD; convert frame-level scores into events with hierarchical Gaussian smoothing, adaptive/multi-threshold binarization, temporal majority refinement and short-event filtering; also propose a dual-branch short/long temporal-window model with aligned score fusion. Evaluate events using temporal IoU (tIoU) and precision/recall/F1 at multiple overlap thresholds.
- The paper argues frame-wise metrics can conceal fragmented or badly localized events. Its reported results are benchmark-specific, not game data and not a transfer guarantee. Its event-level results vary substantially by dataset; the NWPUC results remain difficult.
- Limitations for transfer: pose-based human-centric anomaly detection is not Overwatch ability/VFX detection; benchmark semantics, sample rates, event definitions, and physical constraints differ. Do not import its human-motion minimum-duration assumptions into game effects.
- Project adaptation: evaluate event-level onset/end localization and tIoU at multiple thresholds in addition to per-frame detector AP/F1. Compare raw frame thresholding against simple temporal grouping/smoothing and a tracked-event baseline. Tune only on training/validation groups; preserve a sealed match/video holdout.

## Synthesis: what appears technically feasible

1. **Fixed HUD signal detection:** high feasibility for a narrow, fixed region such as the killfeed. There is an existing dataset, pretrained model, explicit input crop, and a reported held-out image benchmark. Reproduction and group-independent generalization remain unverified.
2. **Hero/object detection:** plausible but variable. Existing public datasets and models exist, but available listings show weak-to-moderate performance and sparse provenance.
3. **Ability/ultimate class detection:** plausible as an offline POC because a 14k-image/47-class dataset and a related 14.5k/48-class version exist. Viability is UNKNOWN until sample images, class balance, annotations, splits, and near-duplicates are inspected.
4. **Video-to-event timeline:** strong architectural precedent from ORA and the PUBG event-detection prototype. ORA is legacy/limited-scope; the PUBG pipeline is not an Overwatch benchmark.
5. **Ground-truth/event semantics:** the anonymized Parsertime dataset may supply a useful event taxonomy and event records, but timestamps and alignment must be inspected before joining to visual clips.
6. **Full end-to-end module:** NOT_PROVEN. No source was downloaded, no model was run, no dataset was joined to event labels, and no local accuracy/latency results were produced in this cycle.

## POC experiment plan

### POC-1: fixed killfeed baseline
- Retrieve the public dataset and pretrained ONNX checkpoint into a private, disposable local research cache. Pin revisions and compute SHA-256. Do not commit image or weight binaries.
- Run the checkpoint against the supplied test split using the documented killfeed-band crop. Record per-image predictions and raw TP/FP/FN at IoU thresholds 0.50 and 0.75, AP/mAP where reproducible, p50/p95 inference latency, hardware/runtime, and memory.
- Reconstruct a source-recording-grouped evaluation if source IDs can be recovered; otherwise explicitly mark group independence UNKNOWN and avoid presenting the public random split as an independent-match test.
- Compare pretrained weights with a simple color/shape/template baseline and a detector-only no-temporal baseline.

### POC-2: ability/effect dataset triage
- Retrieve a small representative sample first; inspect all 47/48 class names, annotation geometry, positive/negative balance, image duplicates, and class confusion.
- Build image-hash and perceptual-hash duplicate groups before splitting. Keep related Roboflow versions 050/051 from leaking duplicate images across train/test.
- Separate true effect labels from HUD/event labels such as Kills, Deaths, Headshots, Assists. Do not conflate visual presence with a semantic event.
- Train/run a small detector only after the class map and group split are frozen. Report per-class precision/recall/AP and unknown/abstention cases.

### POC-3: temporal event construction
- Convert per-frame observations into bounded event intervals using explicit start/end rules, confidence hysteresis, short-gap merging, deduplication, and unknown states.
- Compare no smoothing, fixed-window/majority grouping, and Gaussian/temporal smoothing. Avoid assuming the paper's human-motion durations transfer to VFX.
- Evaluate event precision/recall/F1 and tIoU at 0.2, 0.3, 0.4, 0.5; onset/offset error; false events per minute; duplicate event rate; and latency.
- If reliable match-time ground truth is found in OW2-SRC-055, align only after checking clock definitions, offset, missing events, and video/match identity.

### POC-4: contract-only integration
- Serialize candidate observations into the existing versioned module event envelope with source, timestamp, confidence, and unknown reason.
- Use synthetic/mock consumers only. Do not connect to Lovense bridge or devices; do not perform live game capture or account interaction.

## Acceptance gates for research feasibility

- Source files/revisions and SHA-256 recorded; exact dataset counts/classes/splits independently parsed.
- Duplicate groups do not cross train/validation/test. If source-video grouping is unavailable, report the limitation.
- Detection metrics include raw counts and per-class results, not just mAP.
- Temporal metrics include event-level F1/tIoU and false events per minute.
- Latency includes p50/p95 on a named hardware/runtime environment; no model-card numbers are copied as local measurements.
- Unknown/low-confidence cases abstain rather than being mapped to an event.
- No binary media, model weights, player handles, or private clips committed to public Git.

## Current disposition

- **Queue task:** TASK-OW2-POC-001 (P2, READY); next checklist item OW2-EXP-001.f2.

- **Research-phase permission:** PUBLIC_SOURCE_RESEARCH_ALLOWED_BY_USER; no licensing gate for internal offline POC.
- **Rights/terms:** UNREVIEWED_RESEARCH_ONLY; production/distribution clearance deferred.
- **Assets actually downloaded:** 0.
- **Model inference actually run:** 0.
- **Local replication:** NOT_RUN.
- **End-to-end feasibility:** NOT_PROVEN.
- **Next task:** OW2-EXP-001.f2 — acquire a small private subset of the killfeed dataset and ONNX model, inspect files/labels, pin hashes, and run the first offline inference baseline. Then triage the 47/48-class ability datasets.


## Metadata audit supplement — OW2-EXP-001.f3 (2026-12-11)

The earlier discovery entries OW2-SRC-050 and OW2-SRC-051 are now cross-checked against their public project/version pages. This supplement does not replace the historical entries above.

### Current inspected version metadata

- **OW2-SRC-050 / Overwatch2Duplicate-merged:** project page displays 14,376 images and 47 classes. v1 `K&A-merged` (2026-03-07) lists 14,479 images and split 10,425/2,751/1,303. v3 `final_dataset` (2026-03-31) lists 24,730 images and split 20,708/2,730/1,292; page says two outputs per training example with brightness augmentation +/-13%. v4 `NO AUG_640` (2026-03-31) lists 14,376 images and split 10,354/2,730/1,292; auto-orient, stretch resize to 640x640, no augmentation. v4 notes say to try this unaugmented version before `final_dataset`.
- **OW2-SRC-051 / Overwatch2Duplicate:** project page displays 14,479 images and 48 classes. v1 (2025-10-14) lists 615 images; v3 (2025-11-13) lists 7,854 images and split 5,594/1,512/748; v4 `Abilities_UPDATED` (2025-11-18) lists 14,479 images and split 10,140/2,200/2,139. v4 notes say it contains updated images regarding all classes.
- The visible class-list difference is `Assists`: the 48-class page lists it; the 47-class merged page does not. Both list `Deaths`, `Headshots`, and `Kills` alongside ability-like names.
- Both pages display CC BY 4.0 and have no published dataset description. These page labels do not resolve underlying game-image rights or production reuse.

### Split interpretation and unresolved questions

- The merged v3 training count is exactly twice the merged v4 training count (20,708 vs 10,354), while validation and test counts remain identical (2,730 and 1,292). This matches the v3 page's two-outputs-per-training-example augmentation note. Treat v3 as an augmentation variant, not an independent 24,730-image source corpus.
- The merged v1 and 48-class v4 both list 14,479 total images, but their split counts differ; equal totals do not prove shared image content.
- The 103-image difference between merged v1 (14,479) and merged v4 (14,376) is unexplained by the public version metadata.
- Per-class image/object counts, annotation protocol, image exemplars, source video/match/session IDs, and split-group methodology remain unavailable from the inspected public pages.
- No image/annotation binaries were downloaded; no exact/perceptual hashes, embeddings, or cross-version duplicate comparisons were computed.

Detailed status and acceptance matrix: `experiments/OW2-EXP-001-f3_DATASET_AUDIT.md`. Dataset leakage research: OW2-SRC-059 / OW2-LIT-007. Overall disposition remains NOT_READY_FOR_TRAINING / NOT_A_VALIDATED_BENCHMARK.

## Read-only dataset audit utility POC — 2026-12-11

- Package: OW2_ReadOnly_Dataset_Audit_POC_v0.1.zip; SHA-256 11933abaf946574f6a443af999fd33f0a8cdec7ab3dea2e49af989ffee93ec9f.
- Contents: Python CLI for one YOLO export directory or one COCO instances JSON; Windows PowerShell wrapper; optional source-group/split manifest; JSON, Markdown, and CSV outputs; synthetic unit/smoke tests; OW2-LIT-008 note.
- Implemented checks: per-split image totals; per-class image/object counts (including split-stratified counts in JSON); missing labels/images; malformed lines; unknown class IDs; non-finite/degenerate/out-of-bounds boxes; SHA-256 exact duplicate groups; optional Pillow image decoding/dimensions and 64-bit dHash candidate pairs; source-group coverage from explicit manifest only.
- Limits: each export/version is audited separately in v0.1; cross-version comparison and automatic source-group inference are NOT_IMPLEMENTED. dHash is not DCT pHash; candidate threshold is configurable but uncalibrated. Quadratic dHash pair scan is skipped above 5,000 decodable images. No auto-delete.
- Synthetic verification: 5 Python unittest cases PASS; py_compile PASS; one synthetic YOLO CLI smoke run PASS. PowerShell execution NOT_RUN; Windows behavior NOT_VERIFIED. Real Roboflow exports NOT_RUN; no images/annotations downloaded or inspected.
- Privacy: inputs remain local; output directory must be outside the input tree; package contains no dataset media, weights, account identifiers, or player data.
- Disposition: TOOL_POC_BUILT / SYNTHETICALLY_CHECKED / NOT_YET_REPOSITORY_SOURCE_BACKED / REAL_DATA_AUDIT_BLOCKED.

## Research intake supplement — OW2-LIT-008

The full arXiv text for “Efficient Deduplication and Leakage Detection in Large Scale Image Datasets” (arXiv:2304.02296) was inspected. It uses DCT-based perceptual hashing plus rotation/flip variants and reports leakage in the CrowdAI geospatial dataset. The Overwatch adaptation is limited to exact SHA-256 plus an uncalibrated dHash candidate screen. No paper result or threshold is transferred. Source OW2-SRC-060; adaptation ADAPT-OW2-010; detailed note: sources/OW2-LIT-008_EFFICIENT_DATASET_DEDUPLICATION.md.

## Dataset audit POC v0.2 — local verification and direct source publication

- Local package: OW2_ReadOnly_Dataset_Audit_POC_v0.2.zip; SHA-256 cc9b05e5c85790f275560e69e62530f584d009de7b183542a310ba517b3bfb69.
- Local verification: 15/15 synthetic unit/integration tests PASS; py_compile PASS.
- Added cases: Hamming metric properties over 2,000 seeded 64-bit triplets; dHash monotonic pattern and candidate retrieval; COCO pixel-bbox normalization with/without dimensions; COCO path traversal; exact cross-split SHA-256 duplicates; invalid YOLO class/geometry; input immutability and count reconciliation.
- Direct GitHub files: modules/overwatch-2/tools/dataset-audit/audit_dataset.py; run_windows.ps1; README.md; tests/test_audit_dataset.py. CI workflow at .github/workflows/ow2-dataset-audit-tests.yml.
- GitHub Actions lookup: no workflow runs returned; CI NOT_VERIFIED. PowerShell Windows runtime NOT_RUN.
- Distinction: local extracted snapshot tests do not establish GitHub source execution; repository source is committed but separately unverified.
- Disposition: SYNTHETIC_POC_GATE_ONLY; real dataset audit and training remain BLOCKED.

## Dataset audit POC v0.3 — parser completeness regression

- Local package: OW2_ReadOnly_Dataset_Audit_POC_v0.3.zip.
- SHA-256: 2d5b43a34db3ea8c9e8b3a8fd8d7c6ab04859c390503bb14231b24ccf29a9f9b.
- Local verification: 17/17 tests PASS; py_compile PASS.
- New checks: missing YOLO labels directory explicitly reported; orphan COCO annotations and malformed COCO annotation records explicitly reported.
- GitHub source/test updates: audit_dataset.py blob 66c4fac09b41dfd45e86635f9f58c0cb7653bb10; tests blob 735d4b0148a10368f1a72f07bd6acb358c686449. Repository test file contains 15 test methods.
- GitHub Actions run lookup: no workflow runs returned; CI NOT_VERIFIED. PowerShell/Windows NOT_RUN. Real exports NOT_RUN.
- Promotion: SYNTHETIC_PARSER_GATE only; no real-data integrity certification and no training.

## Dataset audit POC v0.4 — orphan label completeness

- Local package: OW2_ReadOnly_Dataset_Audit_POC_v0.4.zip.
- SHA-256: 531c7c9085c279abdf84e5997cae13b2d44b945c8fd4b13a069ec4572f85d835.
- Local verification: 18/18 synthetic tests PASS; py_compile PASS.
- Added ORPHAN_LABEL_FILE by comparing all discovered YOLO label files against expected label paths generated from image paths.
- Regression sequence: first test RED because expected label paths were not populated; implementation corrected; test GREEN.
- GitHub audit source and tests updated; repository test file has 16 test methods; CI run still NOT_OBSERVED.
- Promotion: SYNTHETIC_ANNOTATION_COMPLETENESS_GATE only. Windows, real exports, source groups, cross-version comparisons and training remain blocked.

## GitHub CI receipt — dataset audit POC

- Workflow run 48919110872 / run 7, commit 59e0bc657059117cae835dc8eb33e543ec2fbe4e.
- Result SUCCESS; 16/16 repository tests PASS; Python 3.12.16 / Pillow 13.0.0; py_compile PASS.
- Repository synthetic gate is CI-VERIFIED at the tested commit. Windows wrapper and real-data audit remain NOT_RUN; dHash remains uncalibrated.

## Dataset audit POC v0.5 — explicit input contract

- Local package: OW2_ReadOnly_Dataset_Audit_POC_v0.5.zip; SHA-256 bd6f65c18676a150321a8aee61a6bf0c6b4c7c3ddc60c5a67d9b7fd71d61afab.
- Local verification: 19/19 synthetic tests PASS; py_compile PASS.
- New behavior: arbitrary non-JSON file inputs rejected; YOLO directory and COCO JSON input types are explicit.
- GitHub source/test updated; workflow run 48919292509 / run 9 IN_PROGRESS at last check.
- Promotion: synthetic input-contract gate only; Windows and real dataset remain NOT_RUN.

## v0.5 GitHub CI receipt

- Run 48919292509 / run 9; commit 6f9f36dc7ca8339c233d9fd2a791bd9670379e41.
- Result SUCCESS; 17/17 repository tests PASS; Python 3.12.16 / Pillow 13.0.0; py_compile PASS.
- Local v0.5 package separately passes 19/19 tests.
- Windows and real dataset execution remain NOT_RUN; dHash threshold remains uncalibrated.

## Rights, privacy, and retention supplement — OW2-SRC-005 Stage 2 (2026-12-16)

The complete source-by-source evidence matrix, platform policy comparison, orthogonal authorization analogy, falsifiers, and open questions are recorded in `research/OW2-SRC-005-STAGE2-RIGHTS-PROVENANCE-RESEARCH-2026-12-16.md`. This supplement preserves the historical inventory and does not authorize acquisition.

Key corrections and dispositions:
- OW2-SRC-048: Hugging Face card explicitly says CC BY 4.0 covers annotations only; Overwatch UI/hero imagery is © Blizzard and excluded. The same card confirms unredacted player gamertags. Do not OCR or retain those handles.
- OW2-SRC-049: model card declares AGPL-3.0; that declaration does not license underlying Blizzard imagery or resolve the training-data rights/privacy layer.
- OW2-SRC-050/051/053: Roboflow project pages display CC BY 4.0; source uploader authority, third-party media rights, sample privacy exposure, and source-owner retention remain UNKNOWN.
- OW2-SRC-052: Roboflow dataset/model pages display CC BY-NC-SA 4.0; NonCommercial and ShareAlike conditions are recorded; uploader authority over underlying game media remains UNKNOWN.
- OW2-SRC-054: GPL-3.0 applies to ORA code/binaries as declared; it is not a license for user-supplied replay videos or derived player data.
- OW2-SRC-055: repository MIT license covers the stated software/documentation; separately linked SQL/CSV dataset rights remain UNKNOWN. Hashed player/team identifiers are treated as pseudonymous, not proven anonymous.
- OW2-SRC-056: no root LICENSE or README license grant was found; default copyright applies per GitHub guidance. The separately referenced PUBG Mobile video has its own CC BY 3.0 attribution and is not an Overwatch asset.
- Platform rules: current Roboflow terms prohibit unauthorized scraping/automated bulk collection and require authorized access methods; no automated download or dataset acquisition occurred.
- No asset-owner-specific retention/deletion schedule was located for OW2-SRC-048..056. Platform privacy policies do not substitute for one.
- OW2-SRC-057..060 remain literature references, not data/model/media assets in this POC inventory.

**Stage 2 evidence:** EXTERNAL + DERIVATION; public primary source pages, terms, README/LICENSE files, and existing source register. No binaries, images, model weights, private data, or annotations were downloaded or inspected. All unresolved rights remain UNKNOWN / UNREVIEWED_RESEARCH_ONLY.


## External implementation scan supplement — OW2-EXP-001.f1b (2026-12-16)

A bounded public-source scan compared event-delivery and Overwatch replay-analysis implementations for an isolated future module experiment. This does not authorize acquisition of game media or live integration.

- **Preferred isolated review candidate:** `maxxab/modkit-events`, MIT, v0.2.0, Python >=3.12, pinned commit `34b0843a43aca73f5b770421de3c1bc8cd5c2dab` (OW2-SRC-076). Its immutable event model, bounded JSON codec, ordered async dispatch, and duplicate-aware claim semantics are relevant to the existing synthetic replay envelope. It is not safe to import wholesale: inspected event scalar checks use `isinstance`, and its lease/consumer semantics do not guarantee exactly-once side effects.
- **Alternative:** `browser-use/bubus`, MIT, v1.5.6, Python >=3.11, pinned commit `dc2b3b53a129cbe1037f561a68c84ba68be4a653` (OW2-SRC-077). FIFO dispatch, causal event trees, loop prevention, and WAL persistence are useful patterns, but its runtime dependency set is substantially larger.
- **Not forkable:** `DelicateTulip61/Overwatch-2-Kill-Feed-Analyzer` (OW2-SRC-078) has no detected license and describes a real-time tactical recommendation overlay; excluded from the current module's live/tactical feature scope.
- **Reference only:** `RomeroPablo/obsWatch` (OW2-SRC-079) has no detected license and proposes automated replay playback; no code copied or executed.
- Existing ORA reference OW2-SRC-054 remains a legacy GPL-3.0 custom-game/OWL analyzer, not a verified current OW2 retail implementation.

No repositories were forked or cloned; no source copied; no dataset, model, clip, or weight binary downloaded. The module runtime is not yet defined and shared core contract TASK-CORE-002 remains incomplete. Therefore no dependency or event-bus integration is justified yet.

**Recommendation:** after runtime and core contract are pinned, evaluate a minimal MIT-based or clean-room observation-event adapter in a separate non-production branch. Restrict it to observation records; do not place bridge commands/device control on the bus. Keep optional Redis/SQL/background services out. Compare against the existing standard-library replay path on identical synthetic fixtures. See `research/OW2-IMPLEMENTATION-SCAN-2026-12-16.md`.
