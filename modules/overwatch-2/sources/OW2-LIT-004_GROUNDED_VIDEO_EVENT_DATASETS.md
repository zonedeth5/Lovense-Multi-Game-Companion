# OW2-LIT-004 — A Survey of Video Datasets for Grounded Event Understanding

**Source ID:** OW2-SRC-042  
**Authors:** Kate Sanders and Benjamin Van Durme  
**Title:** A Survey of Video Datasets for Grounded Event Understanding  
**arXiv:** 2406.09646v1  
**Version/date:** v1 submitted 2024-06-14  
**Full text:** https://arxiv.org/pdf/2406.09646  
**Abstract/version record:** https://arxiv.org/abs/2406.09646  
**DOI:** 10.48550/arXiv.2406.09646  
**Venue:** 2024 IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW), corroborated by the authors' institutional publication/CV listing.  
**Publication status:** CVPRW 2024 workshop proceedings paper; peer-reviewed workshop publication is indicated by the venue record. arXiv v1 is the inspected preprint version; no later arXiv version was inspected.  
**Retrieved:** 2026-12-11.  
**Evidence class:** EXTERNAL.

## Research question and method

The paper surveys 105 video datasets used for event understanding and organizes them along three dataset-curation dimensions:

1. **Content:** event domain, number and variety of event instances, multiple videos per event, and natural versus staged instantiation.
2. **Presentation:** video purpose/genre, modalities, single-stream versus compilation format, and added text/graphics.
3. **Structure:** which event details are annotated, how details are organized, temporal representation, and whether hierarchical events are represented.

The authors compare dataset/task families rather than training a new detector. Their structure taxonomy separates semantic organization (propositional, Davidsonian, Neo-Davidsonian/template-slot, and string-based) from temporal organization (time-agnostic, temporal interval, compositional sub-events, and hierarchical sub-events). They review multimodal event extraction, video semantic-role labeling, and event-hierarchy extraction tasks, explaining what each captures and omits.

## Findings relevant to module design

- The surveyed datasets differ substantially in event domain, semantic complexity, annotation structure, and presentation conditions; a single label-only format does not capture all task requirements.
- Structured event representations can reduce ambiguity and underspecification relative to a single proposition, while free-text descriptions can better align with human interpretation. The paper argues these representations are complementary rather than interchangeable.
- Temporal relationships are central to video event understanding. Some datasets represent only a clip-level event; others annotate intervals, ordered sub-events, or hierarchies.
- Fixed-duration windows can misalign with the actual duration of depicted events; the paper identifies this as a limitation of one reviewed VidSRL formulation.
- The authors identify uncertainty as an important component of robust event understanding, especially where multiple interpretations are plausible.
- Dataset diversity matters: the survey notes that many datasets cover narrow event types or presentation formats, and recommends attention to content and presentation diversity during curation.

## Datasets, metrics, and reported results

The paper catalogs 105 datasets across nine broad application/presentation groupings, including action recognition/localization, hierarchical recognition, scene graphs, retrieval/captioning, question answering, film/TV, news, multilingual, and miscellaneous datasets. It analyzes dataset construction and annotation structure. It is a survey/taxonomy paper, not a controlled detector benchmark: it does not provide a single pooled precision/recall/F1 result or an Overwatch-specific model comparison. No such performance number is transferred into this module.

## Limitations and counterevidence

- Surveyed datasets are heterogeneous and task-specific; the taxonomy does not prove that one representation is universally optimal.
- The survey's dataset selection and categorization depend on its inclusion criteria and literature coverage; the paper is not an exhaustive census of all possible video datasets.
- Some event extraction tasks require paired text or fixed temporal windows and therefore have limited applicability to screen-only game footage.
- Formal/hierarchical annotation increases annotation cost and may be unnecessary for isolated, single-frame effects.
- The paper provides no Overwatch 2 data, game-specific effect taxonomy, rights assessment, publisher authorization, or evidence of transfer to this product.

## Project adaptation candidate

For EXP-OW2-001, retain the existing effect record as the primary annotation unit, but consider an optional event-structure sidecar for cases where one visible effect comprises ordered or nested sub-events. Candidate fields for a future reviewed schema proposal: structure_type (atomic/compositional/hierarchical), parent_effect_id, child_order, and an explicitly typed temporal relation. Keep these optional; do not infer parent-child structure from visual proximity alone. Existing start_frame, end_frame, effect_track_id, annotation_confidence, and unknown_reason remain authoritative until a schema change is approved.

This sidecar is not required for simple still-image labels. It should be evaluated only on rights-cleared multi-frame clips and compared against the existing flat effect-record representation for annotation consistency, ambiguity, inter-annotator agreement, and added annotation effort.

## Falsifiers and acceptance conditions

- The sidecar is not justified if the target effect catalog contains no meaningful compositional/hierarchical cases or if annotators cannot apply the structure labels consistently.
- Reject or defer it if it increases annotation burden without improving reproducible event identity, temporal boundaries, or downstream evaluation.
- Any evaluation must use rights-cleared offline media, preserve unknown/ambiguous labels, keep full clips/sessions in one split, and report per-class and adverse-tail results.
- No schema/runtime change, model claim, promotion, live capture, or device output is authorized by this note.

## Provenance and exact scope

Full text was inspected through the arXiv record and the CVPRW proceedings PDF. The institutional publication listing independently identifies the work as a CVPRW 2024 paper. This note records the paper's source-domain claims and one project-specific hypothesis; it does not claim a local replication or validated Overwatch adaptation.
