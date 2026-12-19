# OW2 Synthetic and Mathematical Tests Ledger

- **Ledger ID:** OW2-TEST-LEDGER-001
- **Scope:** offline YOLO/COCO dataset audit utility only.
- **Run:** 1 / Global Cycle 76 / Overwatch Module Cycle 60 / Turn 1.
- **Evidence rule:** synthetic tests validate implementation behavior on constructed fixtures; they do not establish real-dataset accuracy, annotation semantics, duplicate-detection precision/recall, or split independence.
- **Promotion rule:** promote a claim only to the narrowest gate supported by its evidence. Synthetic correctness may qualify a POC component for controlled local evaluation; it cannot qualify a dataset for training.

## Test records

| ID | Test / invariant | Method | Result | Promotion |
|---|---|---|---|---|
| SYNTH-OW2-001 | SHA-256 known vector | Hash byte string `abc` and compare with published SHA-256 test vector | PASS | Conditional: exact-byte hashing implementation baseline |
| SYNTH-OW2-002 | Hamming distance bounds | Check 0, one-bit, complementary 64-bit words and disjoint nibble | PASS | Conditional: 64-bit distance implementation baseline |
| SYNTH-OW2-003 | Split path normalization | Synthetic `valid` directory resolves to `val` | PASS | Conditional: path convention only |
| SYNTH-OW2-004 | YOLO CLI integration | Synthetic one-image export, labels, class names, JSON/CSV output | PASS | Conditional: parser POC |
| SYNTH-OW2-005 | Manifest shape | Valid image-to-metadata mapping loads | PASS | Conditional: schema acceptance only |
| SYNTH-OW2-006 | COCO pixel-box normalization | 100×200 image; bbox [10,20,30,40] yields center (0.25,0.20), size (0.30,0.20) | PASS | Conditional: normalization calculation |
| SYNTH-OW2-007 | Missing COCO dimensions | Pillow disabled and dimensions absent; pixel bbox is not misclassified as normalized out-of-bounds | PASS | Conditional: safe unknown handling |
| SYNTH-OW2-008 | COCO path traversal | `../outside.bin` rejected as outside input root | PASS | Conditional: path-boundary guard |
| SYNTH-OW2-009 | Output/input separation | Output nested inside input tree raises ValueError | PASS | Conditional: read-only safety guard |
| SYNTH-OW2-010 | dHash monotonic fixture | 9×8 increasing grayscale row yields all-zero hash; decreasing row yields all-one hash | PASS | Conditional: bit-order/gradient implementation |
| SYNTH-OW2-011 | Exact duplicate across splits | Identical bytes in train and test form one SHA-256 duplicate group | PASS | Conditional: byte-identity detection |
| SYNTH-OW2-012 | Invalid YOLO annotations | Negative class, out-of-bounds box, and zero-width box are reported | PASS | Conditional: annotation preflight |
| SYNTH-OW2-013 | dHash candidate retrieval | Same pixels with different PNG metadata yield distinct SHA-256 but distance-0 dHash candidate | PASS | Conditional: candidate retrieval only; not duplicate proof |
| SYNTH-OW2-014 | Hamming metric properties | 2,000 seeded random 64-bit triplets check identity, symmetry, bounds, and triangle inequality | PASS | Conditional: implementation conformance |
| SYNTH-OW2-015 | Read-only and count reconciliation | Hash all source files before/after; verify unchanged; split totals and class object totals reconcile | PASS | Conditional: synthetic non-mutation and count invariants |

## Mathematical basis

### 64-bit Hamming distance

For bit strings (a,b\in\{0,1\}^{64}):

`d_H(a,b)=\sum_{i=1}^{64}\mathbf{1}[a_i\ne b_i]=\operatorname{popcount}(a\oplus b)`

Consequences:
- (0\le d_H(a,b)\le64).
- (d_H(a,b)=0\iff a=b).
- (d_H(a,b)=d_H(b,a)).
- (d_H(a,c)\le d_H(a,b)+d_H(b,c)), since the per-coordinate mismatch indicator obeys the triangle inequality and summation preserves it.

The metric properties follow from the definition; the 2,000-triple seeded test checks that the implementation conforms on sampled inputs. This does **not** prove dHash similarity is equivalent to semantic image duplication.

### COCO box normalization

For image width (W>0), height (H>0), and COCO pixel box ((x,y,w,h)):

`x_n=x/W, y_n=y/H, w_n=w/W, h_n=h/H`

The normalized center is `(x_n+w_n/2, y_n+h_n/2)`. The fixture uses (W=100,H=200,(x,y,w,h)=(10,20,30,40)), producing center ((0.25,0.20)) and normalized size ((0.30,0.20)). If dimensions are unavailable, normalized geometry is marked invalid/unknown rather than guessed.

### Duplicate semantics

- Equal SHA-256 digests are treated as exact-byte duplicate candidates (subject to the cryptographic collision assumption).
- dHash distance below the configured threshold creates a **review candidate only**.
- No perceptual threshold has been calibrated on Overwatch images. No semantic duplicate or source-recording identity is claimed.

## Conditional promotion decisions

1. **PROMOTED_TO_SYNTHETIC_POC_GATE:** SHA-256 grouping, 64-bit Hamming calculation, COCO normalization, path-boundary guards, source immutability, and count reconciliation may be used as synthetic acceptance gates for the audit POC.
2. **CONDITIONAL / NOT_PROMOTED_AS_REAL_WORLD_DETECTOR:** dHash remains candidate retrieval only. It requires a manually labelled Overwatch positive/negative pair set and measured precision, recall, and false-match examples before any domain-level promotion.
3. **NOT_PROMOTED_TO_TRAINING_GATE:** no real Roboflow annotation export, cross-version lineage, recording/session grouping, or split-independence evidence has been audited.
4. **REPOSITORY CI:** source, tests, and workflow are committed, but the GitHub Actions run lookup returned no workflow runs. Repository CI execution is therefore NOT_VERIFIED.
5. **WINDOWS:** PowerShell wrapper has not been executed on Windows. Runtime behavior remains NOT_VERIFIED.

## Reproducibility snapshot

- Local extracted package: `OW2_ReadOnly_Dataset_Audit_POC_v0.2.zip`
- Package SHA-256: `cc9b05e5c85790f275560e69e62530f584d009de7b183542a310ba517b3bfb69`
- Local source file SHA-256: `faceedcd6e8951e3097fa86a22f0d2eced47d9c60143b292574ef5386dfd261d`
- Local verification: **15/15 unittest cases PASS; py_compile PASS**.
- Important: the local extracted snapshot and manually committed repository source are separate verification targets. The local 15-test result is not presented as a run of the GitHub Actions workflow.
- Real datasets: NOT_RUN; no user dataset files read, hashed, uploaded, or modified.

## Blockers

- GitHub Actions workflow run not observed.
- Windows PowerShell runtime not available in this execution environment.
- Real 47-class and 48-class v4 exports and split manifests are not staged here.
- dHash threshold and cross-version/source-group matching are uncalibrated/not implemented.
- Dataset training readiness remains BLOCKED.

## Next bounded step

Perform static/source consistency checks on the repository copy and add further synthetic regression tests only where a concrete defect or uncovered invariant is identified. Do not invent real-data results to clear the blockers.

## Cycle 77 regression additions

| ID | Test / invariant | Method | Result | Promotion |
|---|---|---|---|---|
| SYNTH-OW2-016 | Missing YOLO labels directory is explicit | Synthetic images/train tree with no labels/ directory must emit LABEL_DIRECTORY_MISSING | PASS | Conditional: annotation-completeness warning |
| SYNTH-OW2-017 | COCO orphan and malformed annotations are explicit | Annotation referencing absent image ID and annotation missing image_id must produce distinct issue types, without aborting the audit | PASS | Conditional: COCO structural validation |

- Local extracted POC v0.3: 17/17 unittest cases PASS; py_compile PASS.
- Package SHA-256: 2d5b43a34db3ea8c9e8b3a8fd8d7c6ab04859c390503bb14231b24ccf29a9f9b.
- GitHub repository test file now contains 15 test methods; GitHub Actions run lookup still returned no runs. Repository execution remains NOT_VERIFIED.
- **Promotion boundary unchanged:** missing-label/orphan detection is promoted only as synthetic parser behavior. No real export or annotation integrity has been verified.

## Cycle 78 regression addition

| ID | Test / invariant | Method | Result | Promotion |
|---|---|---|---|---|
| SYNTH-OW2-018 | Orphan YOLO label files are explicit | Image/label fixture includes one matched pair and one label without a corresponding image; require exactly one ORPHAN_LABEL_FILE | PASS after one RED test exposed an expected-label set population defect | Conditional: annotation-file completeness diagnostic |

- Local extracted POC v0.4: 18/18 unittest cases PASS; py_compile PASS.
- Package SHA-256: 531c7c9085c279abdf84e5997cae13b2d44b945c8fd4b13a069ec4572f85d835.
- The initial new test failed because the expected-label set was not populated; after correcting the path-registration step, the regression test passed. This RED→GREEN sequence is retained as evidence.
- GitHub source/test updated; repository test file now has 16 test methods. CI execution remains NOT_VERIFIED.
- Promotion boundary: synthetic annotation-file completeness only; no real export or training readiness claim.

## GitHub CI verification receipt — Run 1 / Global Cycle 78

- **Workflow run:** 48919110872; run number 7; event push; commit 59e0bc657059117cae835dc8eb33e543ec2fbe4e.
- **Job:** synthetic-audit-tests; completed SUCCESS.
- **Environment:** GitHub-hosted Ubuntu runner; Python 3.12.16; Pillow 13.0.0.
- **Tests:** 16 repository test methods executed; 16 PASS; 0 FAIL.
- **Compilation:** audit_dataset.py and tests/test_audit_dataset.py py_compile step SUCCESS.
- **Scope:** repository copy at the run commit only. This does not execute the Windows PowerShell wrapper or audit any real Overwatch export.
- **Promotion:** repository synthetic/CI gate VERIFIED. Real-data detector accuracy, dHash threshold, source grouping, split independence and training readiness remain NOT_PROMOTED.

## Cycle 79 regression addition

| ID | Test / invariant | Method | Result | Promotion |
|---|---|---|---|---|
| SYNTH-OW2-019 | Unsupported single-file input is rejected | Pass a non-JSON file as input and require a clear ValueError instead of a misleading empty YOLO report | PASS | Conditional: input-contract guard |

- Local extracted POC v0.5: 19/19 unittest cases PASS; py_compile PASS.
- Package SHA-256: bd6f65c18676a150321a8aee61a6bf0c6b4c7c3ddc60c5a67d9b7fd71d61afab.
- GitHub source and test updated; workflow run 48919292509 / run 9 was IN_PROGRESS at initial check; final status pending.
- Promotion boundary: invalid-input contract only; no dataset validation or training readiness.

## GitHub CI verification receipt — Cycle 79

- Workflow run 48919292509; run number 9; commit 6f9f36dc7ca8339c233d9fd2a791bd9670379e41.
- Job synthetic-audit-tests: SUCCESS.
- Repository tests: 17/17 PASS; Python 3.12.16; Pillow 13.0.0.
- py_compile: PASS for audit_dataset.py and tests/test_audit_dataset.py.
- This CI run includes SYNTH-OW2-019 (unsupported single-file input rejection) and the earlier orphan-label regression.
- Local POC v0.5 has 19 tests; repository suite has 17 tests. Both pass in their respective environments.
- Promotion remains limited to repository synthetic/CI gates. No Windows PowerShell or real dataset validation.

## Cycle 80 — privacy-minimized telemetry tests

| ID | Test / invariant | Method | Result | Promotion |
|---|---|---|---|---|
| SYNTH-OW2-020 | Fresh per-run HMAC key prevents direct cross-run asset-ID linkage | Generate telemetry twice for the same relative path with independent generated keys; require different IDs and run IDs | CI PENDING | Conditional |
| SYNTH-OW2-021 | Fixed-key HMAC determinism and 96-bit output shape | Use a fixed test-only key; require stable 24-hex-character ID | CI PENDING | Conditional |
| SYNTH-OW2-022 | Telemetry excludes raw paths, content hashes, and issue details | Serialize telemetry and assert forbidden source strings are absent | CI PENDING | Conditional |
| SYNTH-OW2-023 | Aggregate counts reconcile and split/status values are normalized | Compare synthetic image/object/issue totals and reject arbitrary split/status strings | CI PENDING | Conditional |
| SYNTH-OW2-024 | Weak salts are rejected | Require a minimum 16-byte supplied test key | CI PENDING | Conditional |
| SYNTH-OW2-025 | Telemetry is opt-in and local-only | Default run creates no telemetry file; opt-in run writes telemetry with no input root path | CI PENDING | Conditional |

- Implementation: modules/overwatch-2/tools/dataset-audit/audit_dataset.py; CLI --telemetry; PowerShell -Telemetry.
- Privacy design: per-run random 256-bit HMAC-SHA256 key; only 96-bit pseudonymous asset IDs emitted; key is not persisted; no raw path, content hash, class name, or annotation detail in telemetry.json; no network transfer.
- Evidence boundary: source committed; tests added; CI execution not yet confirmed at ledger append time. This does not anonymize the full local audit outputs (audit.json and CSVs), which intentionally retain exact audit identifiers. Keep those local.
- Promotion boundary: proposal only until exact GitHub CI run succeeds; even then, promote only the synthetic telemetry contract, not privacy certification or real-world anonymity.
