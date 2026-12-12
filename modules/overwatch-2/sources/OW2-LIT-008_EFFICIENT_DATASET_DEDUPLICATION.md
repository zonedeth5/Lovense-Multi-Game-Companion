# OW2-LIT-008 — Efficient Deduplication and Leakage Detection in Large Scale Image Datasets

- **Authors:** Yeshwanth Kumar Adimoolam, Bodhiswatta Chatterjee, Charalambos Poullis, Melinos Averkiou.
- **Identifier/version:** arXiv:2304.02296; arXiv record dated 2023-04-05. The inspected arXiv record does not establish a peer-reviewed venue or DOI; publication status: arXiv-hosted preprint / venue UNKNOWN.
- **Full text:** https://arxiv.org/abs/2304.02296 (full-text HTML view inspected; 150 lines exposed).
- **Retrieval date:** 2026-12-11.
- **Domain:** geospatial building-footprint imagery, CrowdAI Mapping Challenge dataset; not game footage.

## Source claims and method

The paper proposes a dataset-quality pipeline using perceptual-hash collision detection to identify exact and transformed duplicates and cross-split leakage. Its pHash procedure downsamples and converts an image to grayscale, computes a 32×32 DCT, retains the low-frequency 8×8 block, thresholds coefficients against their mean, and forms a 64-bit hash. It additionally compares 90°, 180°, and 270° rotations and horizontal/vertical flips. The paper reports severe duplication/leakage in its own CrowdAI dataset, including 56,368 of 60,317 validation images also appearing in training (93.45%) in its reported experiment.

## Limits and counterevidence

- These figures concern the paper's geospatial dataset and must not be transferred to Overwatch or Roboflow exports.
- The paper's pHash/DCT procedure is not the same as this POC's initial dHash screen. The utility's dHash is a low-cost candidate generator only; it does not implement the paper's rotations/flips or validate a threshold.
- Perceptual-hash collisions are candidates for human review, not semantic proof of duplicate source recordings.
- File hashes cannot identify visually similar recompressions/crops; perceptual hashes may miss geometric transformations or produce false positives.
- The paper's numerical rates and method performance are EXTERNAL evidence only. No local replication was performed.

## Project implication

Keep immutable SHA-256 as the exact-byte baseline; treat dHash matches as review candidates; do not auto-delete or auto-merge. Calibrate candidate thresholds on manually labelled positive/negative pairs from the actual Overwatch image domain. A later stage may add DCT pHash and rotation/flip variants, plus cross-version and source-group comparisons, only after matched fixtures and false-positive/false-negative measurements exist.

- **Evidence class:** EXTERNAL.
- **Project adaptation:** ADAPT-OW2-010.
- **Status:** SOURCE_INGESTED; ADAPTATION_PROPOSED / NOT_PROMOTED / NOT_VALIDATED.
