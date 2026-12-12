# OW2-LIT-007 — Data Leakage in Visual Datasets

## Bibliographic record

- **Authors:** Patrick Ramos, Ryan Ramos, Noa Garcia.
- **Title:** “Data Leakage in Visual Datasets.”
- **Venue:** ICCV 2025 Workshop, Findings track (the Computer Vision Foundation open-access PDF identifies itself as the accepted workshop version; it says the final proceedings version is on IEEE Xplore).
- **Full text:** https://openaccess.thecvf.com/content/ICCV2025W/Findings/papers/Ramos_Data_Leakage_in_Visual_Datasets_ICCVW_2025_paper.pdf
- **arXiv identifier:** no arXiv version identified in this intake.
- **DOI:** not stated in the inspected open-access PDF/page.
- **Retrieval date:** 2026-12-11.
- **Inspection:** full 11-page proceedings PDF text, including method, results, final remarks and references.
- **Peer-review status:** accepted workshop proceedings version is stated by the source; the inspected source does not explicitly describe the review process. Do not add a stronger peer-review claim.
- **Evidence class:** EXTERNAL.

## Research question and taxonomy

The paper studies visual-data leakage where evaluation images or their information have already been seen during training. It classifies leakage along three axes:

1. **Modality:** image-only (image exposed, label not necessarily exposed) versus full (image and associated annotation/label exposed).
2. **Coverage:** intra-dataset (across splits within one dataset) versus inter-dataset (evaluation samples exposed through another dataset).
3. **Degree:** hard leakage (identical images) versus soft leakage (near-identical images).

The taxonomy is useful because a simple exact-file duplicate check only detects a subset of possible leakage.

## Method

The paper frames leakage detection as image retrieval:
- Encode images using a visual representation model.
- Compare evaluation images against a training/collection corpus.
- Use direct cosine similarity for smaller collections or approximate nearest-neighbor retrieval (Faiss) for larger ones.
- Threshold similarity into hard and soft leakage categories.

The paper's default encoder is CLIP ViT-B/32. It also compares ResNet-152 and DINOv2 ViT-B/14 for transformed-image retrieval. Tested transformations include flips, rotations, crops, blur/noise, resizing and color changes.

The authors validate the retrieval method on Flickr30k with 5,000 query images. They report R@1 retrieval and threshold ROC/AUC results. Their chosen paper-specific thresholds are 0.98 for hard leakage and 0.95 for soft leakage; these are calibrated to their experiments and must not be copied as Overwatch thresholds.

## Datasets and reported findings

The analysis covers 20 splits across seven visual datasets, including COCO, Flickr30k, GCC, ImageNet, OpenImages, TextCaps and LAION.

The paper reports:
- Hard leakage rates are generally below 3% in the evaluated comparisons; soft leakage reaches up to 7%, with combined leakage up to 10% in some comparisons.
- Intra-dataset leakage appears in the analyzed benchmark datasets.
- Inter-dataset leakage is found between training/pretraining corpora and evaluation datasets.
- In downstream tasks, leaked subsets can perform differently from non-leaked subsets. In ImageNet zero-shot classification, the paper reports +5.97 points for the hard-leaked subset and +13.47 for the soft-leaked subset relative to the original-set baseline in its presented table.
- In supervised classification, leaked samples with different labels can instead depress accuracy, illustrating that leakage does not always inflate every metric.

All figures are source-domain findings; none is a measurement on the Overwatch datasets.

## Limitations and transfer caveats

- The study focuses on broad public visual datasets and image retrieval; it does not evaluate video-sequence grouping or game HUD/effect datasets specifically.
- The authors use similarity thresholds validated on their own retrieval benchmark. These thresholds depend on encoder, data, transformations and operating point.
- Embedding similarity can identify candidates but does not prove common source provenance or semantic identity.
- Exact hashes and perceptual hashes are cheaper and interpretable for hard/near copies but can miss crops, frame shifts, overlays and other transformations.
- The paper does not establish that any particular Overwatch split is contaminated.
- The paper does not justify deleting or modifying source data without review.

## Project relevance

The Overwatch 47/48-class Roboflow family contains multiple project slugs and dataset versions, including an augmentation-expanded training version. A version-name comparison or file count cannot establish independent samples. The paper supports a staged, non-destructive leakage audit that combines exact hashes, perceptual similarity and (if needed) embedding retrieval, with a reviewable candidate-pair ledger.

Project-specific thresholds must be validated on known same-source and different-source pairs. Preserve original files and split metadata. Assign duplicate groups before making a new train/validation/test split, and group by source recording/match/session where that information can be recovered.

## Project status

- Local implementation: NOT_RUN.
- Roboflow image/annotation audit: NOT_RUN.
- Paper-specific thresholds transferred: NO.
- Overwatch leakage finding: UNKNOWN.
- Adaptation: ADAPT-OW2-009, PROPOSED / NOT_PROMOTED.
