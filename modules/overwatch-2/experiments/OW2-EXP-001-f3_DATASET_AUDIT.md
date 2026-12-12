# OW2-EXP-001.f3 — Ability/effect dataset family audit

**Run:** 1 / Global Cycle 74 / Overwatch Module Cycle 58 / Turn 1  
**Branch:** `community-development`  
**Audit date:** 2026-12-11  
**Status:** PARTIAL_METADATA_AUDIT / BINARY_INSPECTION_NOT_RUN  
**Evidence classes:** EXTERNAL (Roboflow listing metadata); DERIVATION (split arithmetic); INFERRED (likely semantic grouping and lineage).  
**Purpose:** determine whether the 47/48-class Roboflow family is suitable for a second local detector. This is a metadata audit, not a label-quality or image-content validation.

## 1. Sources inspected

### OW2-SRC-050 — Overwatch2Duplicate-merged

- Project: https://universe.roboflow.com/overwatch2-s3xrq/overwatch2duplicate-merged
- Current project page: 14,376 images, 47 classes, four versions; page displays CC BY 4.0. No project description is published.
- Version v1: `K&A-merged`, generated 2026-03-07, 14,479 images; split 10,425 train / 2,751 validation / 1,303 test.
- Version v3: `final_dataset`, generated 2026-03-31, 24,730 images; split 20,708 / 2,730 / 1,292. Page says two outputs per training example and brightness augmentation between -13% and +13%.
- Version v4: `NO AUG_640`, generated 2026-03-31, 14,376 images; split 10,354 / 2,730 / 1,292. Auto-orient and stretch-resize to 640x640; no augmentations.
- v4 notes say it is the non-augmented version to try before `final_dataset`.
- Version metadata and project class list inspected; images and annotations NOT_DOWNLOADED.

### OW2-SRC-051 — Overwatch2Duplicate

- Project: https://universe.roboflow.com/overwatch2-s3xrq/overwatch2duplicate-2euec
- Project page: 14,479 images, 48 classes, four versions; page displays CC BY 4.0. No project description is published.
- Version v1: 615 images, generated 2025-10-14.
- Version v3: 7,854 images, generated 2025-11-13; split 5,594 / 1,512 / 748.
- Version v4: `Abilities_UPDATED`, generated 2025-11-18, 14,479 images; split 10,140 / 2,200 / 2,139. Page note: updated version with new images regarding all classes. No preprocessing or augmentations are listed for v4.
- Version metadata and project class list inspected; images and annotations NOT_DOWNLOADED.

## 2. Class inventory and semantic triage

The 47-class merged project lists the following names:

`AmplificationMatrix`, `Annihilation`, `Artillery`, `B.O.B.`, `Barrage`, `Blizzard`, `BolaShot`, `CageFight`, `CallMech`, `CaptiveSun`, `Coalescence`, `Deadeye`, `DeathBlossom`, `Deaths`, `Downpour`, `Dragonblade`, `Dragonstrike`, `Duplicate`, `Earthshatter`, `EMP`, `GraviticFlux`, `GravitonSurge`, `Headshots`, `InfraSight`, `Kills`, `KitsuneRush`, `MeteorStrike`, `Minefield`, `MoltenCore`, `NanoBoost`, `OrbitalRay`, `Overclock`, `PhotonBarrier`, `PrimalRage`, `PulseBomb`, `Rally`, `Rampage`, `RIPTire`, `SoundBarrier`, `TacticalVisor`, `TectonicShock`, `TerraSurge`, `TidalBlast`, `Transcendence`, `TreeofLife`, `Valkyrie`, `WholeHog`.

The 48-class project lists the same visible set plus `Assists`.

**Name-based triage (INFERRED, not annotation-verified):**
- 44 labels appear to name a hero ability, ultimate, or ability-associated effect.
- Four labels are event/stat terms: `Assists`, `Deaths`, `Headshots`, `Kills`.
- The dataset pages describe the task as object detection, but provide no per-class definition, annotation instructions, visual exemplar catalogue, or mapping from a box to a gameplay event.
- Do not assume the 44 ability-like labels are all visually separable, have consistent box boundaries, or represent the same semantic unit. Some could be HUD text/icons, an effect, a character/object, or an event indicator.
- `Artillery`, `Downpour`, `OrbitalRay`, and other less self-describing names need source-owner confirmation or image-level inspection before mapping to a canonical game event.
- The additional `Assists` class is a label-inventory difference, not evidence that the 48-class project is a newer superset with otherwise identical examples.

**Class balance:** per-class image counts, per-class object-instance counts, and split-by-class distributions are not displayed in the inspected public pages. Therefore imbalance, rare-class coverage, and classes absent from validation/test are UNKNOWN. No numeric class counts are inferred.

## 3. Split and augmentation findings

| Project/version | Total | Train | Validation | Test | Listed transform |
|---|---:|---:|---:|---:|---|
| 48-class v4 Abilities_UPDATED | 14,479 | 10,140 | 2,200 | 2,139 | none listed |
| 48-class v3 | 7,854 | 5,594 | 1,512 | 748 | none listed |
| 48-class v1 | 615 | UNKNOWN | UNKNOWN | UNKNOWN | version page opened; split not exposed in inspected page |
| 47-class merged v4 NO AUG_640 | 14,376 | 10,354 | 2,730 | 1,292 | auto-orient; stretch 640x640; no augmentation |
| 47-class merged v3 final_dataset | 24,730 | 20,708 | 2,730 | 1,292 | two outputs per training example; brightness +/-13% |
| 47-class merged v1 K&A-merged | 14,479 | 10,425 | 2,751 | 1,303 | none listed |

**Derived observation:** merged v3 train count (20,708) is exactly twice merged v4 train count (10,354), while validation and test counts are unchanged (2,730 and 1,292). The v3 total is therefore explained by training-set augmentation metadata, not by an additional 10,354 independent source images. Treat v3 as an augmentation variant of the v4 split, not a separate dataset or independent evaluation set.

**Unresolved split integrity:**
- The pages expose split sizes, not grouping by match, recording, capture session, original video, or temporal segment.
- No source IDs or group assignments are visible.
- No evidence establishes that near-adjacent frames or crops are isolated across train/validation/test.
- No evidence establishes that 47-class and 48-class projects have independent source images.
- The 47-class v1 and 48-class v4 both list 14,479 images, but their split counts differ and the page metadata does not establish image identity. Equal totals are not proof of shared contents.
- The merged 47-class v1 has 14,479 images while current/v4 has 14,376; the 103-image difference is unexplained in the inspected metadata.

**Conclusion:** existing train/validation/test splits are not accepted as leakage-safe or match-independent. Group independence is UNKNOWN.

## 4. Duplicate and provenance disposition

No image files, annotations, manifests, or source metadata were downloaded. Exact SHA-256, perceptual hashes, embeddings, image-to-image matches, video/source groups, and annotation duplicates were therefore NOT_COMPUTED.

The two projects share the same visible owner/workspace prefix and closely related names. The 48-class `Overwatch2Duplicate` and 47-class `Overwatch2Duplicate-merged` should be treated as one related source family for experimental independence until proven otherwise. This is a conservative grouping rule, not a verified duplicate finding.

Required offline audit once an authorized private subset is staged:
1. Preserve source archive and version manifests read-only; compute SHA-256 per file.
2. Compare file hashes across all versions and both project slugs.
3. Decode images and compute perceptual hashes (at minimum pHash and dHash); retain candidate pairs and thresholds.
4. Inspect representative candidate clusters manually; perceptual hashes can miss crops, flips, and larger edits and can produce false positives.
5. If feasible, add image embeddings/nearest-neighbor search for transformed or cropped duplicates; treat embedding similarity as candidate evidence, not proof.
6. Record original filename, version, split, dimensions, annotation file, source/match/session ID if present, and any recoverable provenance.
7. Assign duplicate groups before creating a new source-grouped split. Never silently delete or rewrite originals.

## 5. Paper-derived method and project-specific safeguards

OW2-SRC-059 / OW2-LIT-007, “Data Leakage in Visual Datasets” (ICCV 2025 Workshop), defines leakage by modality, coverage, and degree; distinguishes image-only/full leakage, intra-/inter-dataset overlap, and hard/soft duplicates; and uses image-retrieval similarity with k-nearest-neighbor search to find overlaps.

Project adaptation:
- hard duplicate candidates: exact SHA-256 matches first;
- transformed near-duplicate candidates: pHash/dHash plus a separately evaluated embedding-retrieval pass;
- compare both within each version's train/validation/test splits and across all versions/projects;
- keep a human-reviewed candidate-pair ledger and source groups;
- report hard and soft leakage separately, with thresholds validated on known positive/negative pairs from this dataset;
- do not copy the paper's thresholds as calibrated thresholds for Overwatch images.

The paper reports leakage in its own studied datasets; none of its rates are transferred to this Overwatch family.

## 6. Acceptance decision

| Audit dimension | Current result | Gate |
|---|---|---|
| Project/version metadata | PARTIALLY VERIFIED from public pages | Pass for metadata inventory only |
| Exact class names | VERIFIED as displayed on project pages (47 and 48) | Pass for name inventory only |
| Semantic label definitions | UNKNOWN | Block training/mapping |
| Per-class image/object counts | NOT EXPOSED | Block balance claims and class-weight design |
| Annotation quality/geometry | NOT_INSPECTED | Block training |
| Exact duplicate overlap | NOT_COMPUTED | Block split acceptance |
| Near-duplicate overlap | NOT_COMPUTED | Block split acceptance |
| Source/match/session grouping | NOT_EXPOSED | Block generalization claims |
| Split leakage safety | UNKNOWN | Do not use public splits as independent holdout |
| Rights/terms | Page displays CC BY 4.0; underlying image rights and reuse scope UNREVIEWED_RESEARCH_ONLY | Private research cache only; no redistribution/production inference |

**Disposition:** KEEP AS EXPLORATORY CANDIDATE; NOT_READY_FOR_TRAINING; NOT_A_VALIDATED_BENCHMARK.

Do not train yet. First obtain a small private, user-authorized subset or export metadata-only manifests, then inspect annotations, image examples, per-class counts, and duplicate/source relationships. Do not commit images, model weights, player handles, or private clips to public Git.

## 7. Next bounded action

OW2-EXP-001.f3 remains PARTIALLY_COMPLETE until the binary/annotation audit is possible. The next useful action is to stage a small representative private subset of 47-class v4 and 48-class v4, with version/split manifests, and run a read-only metadata/hash/annotation parser. If the user does not provide or stage the assets, continue with a deterministic audit-tool specification and synthetic fixtures; do not claim real-data duplicate or class-balance results.
