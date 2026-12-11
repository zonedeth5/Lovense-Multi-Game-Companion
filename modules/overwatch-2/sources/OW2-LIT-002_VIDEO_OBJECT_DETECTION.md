# OW2-LIT-002 — Video object detection with temporal tracklets

**Paper:** Abhineet Singh and Nilanjan Ray, “Improving Token-based Object Detection with Video.”  
**arXiv:** [2506.22562v2](https://arxiv.org/abs/2506.22562), submitted 2025-06-27; v2 revised 2025-08-20.  
**Full text:** https://arxiv.org/pdf/2506.22562  
**Venue/status:** arXiv page states “Published in IEEE Access.” Related DOI: [10.1109/ACCESS.2025.3596215](https://doi.org/10.1109/ACCESS.2025.3596215). The journal publication is recorded; the peer-review process was not independently audited in this intake. ArXiv hosting itself is not peer-review evidence.  
**Retrieved and full text inspected:** 2026-12-11.  
**Evidence class:** EXTERNAL.

## Taxonomy and method

The paper extends Pix2Seq-style object detection to video by representing an object's boxes across a temporal window as one variable-length tokenized tracklet rather than independently predicting and linking every frame. It describes:
- Static frame object tokens and video tracklets.
- A special absent/occluded token for objects that enter, leave, or disappear during a temporal window.
- Sliding temporal windows with window length N, stride T, and frame gap G.
- Early, middle, and late temporal feature-fusion architectures.
- RP-AUC as the principal classification-plus-localization metric and class-agnostic RP-AUC (cRP-AUC) for localization-focused comparison.
- Comparisons with static Pix2Seq and established video detectors.

## Datasets and experiments

The paper evaluates on ACAD configurations, IPSC early/late-stage datasets, and UA-DETRAC. These are animal-detection, cell-imaging, and road-traffic datasets—not Overwatch footage. The reported experiments vary video window length, stride, fusion architecture, tokenization, class-token weighting, backbone freezing, batch size, and GPU resources.

The authors report a UA-DETRAC result of 91.14 mAP for one late-fusion P2S-VID configuration (N=2, batch 256, two A100 GPUs with 160 GB aggregate GPU RAM) against 88.62 mAP for their static P2S baseline. The paper also explicitly states that it did **not** demonstrate a significant and consistent advantage across its experiments and attributes several limits to compute/batch-size bottlenecks. These values are paper-domain results only and are not Overwatch performance estimates.

## Useful claims and limitations

1. Temporal tracklets can represent persistence, entry, exit, and occlusion explicitly rather than treating each frame as independent.
2. Overlapping windows (for example, T < N) create redundant temporal observations that may help recover frame-level false negatives, at additional compute cost.
3. Larger temporal windows are not automatically better. The paper reports performance declines at larger N in several settings and emphasizes batch-size/resource constraints.
4. The authors' own conclusions are qualified: no consistent significant advantage was demonstrated across all tested settings.
5. No dataset, annotation taxonomy, class distribution, or result in this paper establishes performance on fast, stylized, particle-heavy Overwatch effects.

## Project adaptation boundary

**Proposed adaptation only:** the Overwatch visual-effects experiment should preserve short temporal sequences and effect-instance identity across adjacent frames, while explicitly representing occlusion/absence and allowing abstention. It should compare a static-frame baseline against a lightweight temporal association/tracklet method on identical chronological fixtures.

**Not transferred:** the paper does not establish an Overwatch effect detector, a suitable frame rate/window size, a hero/ability taxonomy, patch robustness, screenshot rights, game-policy permission, or live integration permission. No paper metric or GPU requirement is adopted as a project threshold.

## Project-specific falsifiers and evaluation

The adaptation is weakened or rejected if a temporal method fails to improve event-level recall or identity continuity over a static baseline on later-month holdouts, increases false alarms or latency beyond predeclared bounds, or requires resource use inconsistent with the intended client. Evaluate per effect family and hero, including occlusion, overlapping effects, skin/cosmetic variation, compression, UI scaling, patch drift, and unseen-hero/ability cases.

## Reproducibility and provenance

- Full-text PDF and arXiv HTML/metadata inspected; version fixed to v2.
- Source metadata: arXiv page records v1 on 2025-06-27 and v2 on 2025-08-20; it lists IEEE Access publication and related DOI.
- Dataset and method details are reported by the paper; no local replication was run.
- No Overwatch screenshot/video dataset was accessed or created in this turn.
- Local project validation, GPU benchmark, and model training: NOT_RUN.
