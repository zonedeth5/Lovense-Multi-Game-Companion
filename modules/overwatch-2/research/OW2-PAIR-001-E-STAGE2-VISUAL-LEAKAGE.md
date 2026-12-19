# OW2-PAIR-001.e — Stage 2 Orthogonal Concept Research: Visual Dataset Leakage

**Run:** 2 / Global Cycle 99 / Turn 2  
**Stage:** 2 of 9 — Orthogonal concept research  
**Module:** Overwatch 2; f3 source-group/annotation integrity + f4 temporal grouping  
**Disposition:** RESEARCH_ONLY; PROPOSED_ADAPTATION; NOT_IMPLEMENTED; NOT_TESTED; NOT_PROMOTED

## Source

Patrick Ramos, Ryan Ramos, and Noa Garcia, “Data Leakage in Visual Datasets,” ICCV 2025 Workshop Findings, Computer Vision Foundation open-access version (identical to accepted version except watermark; final proceedings version on IEEE Xplore). Full text inspected: https://openaccess.thecvf.com/content/ICCV2025W/Findings/papers/Ramos_Data_Leakage_in_Visual_Datasets_ICCVW_2025_paper.pdf

The paper defines visual leakage along three independent dimensions: modality (image-only vs image+annotation), coverage (intra-dataset vs inter-dataset), and degree (hard-identical vs soft-near-identical). It formulates detection as image retrieval and evaluates representation similarity, including transformed images. Across 20 splits from seven visual datasets, it reports both hard and soft overlap and finds downstream evaluation effects; label disagreement can also decrease rather than inflate metrics. The paper's measured rates and thresholds are specific to its datasets, encoders, and experiments; they are not transferable OW2 thresholds.

## Orthogonal concept

A data-integrity audit should distinguish **identity/group leakage** from **semantic-label correctness**. Exact byte hashes can establish byte identity; visual similarity retrieval can nominate likely near-duplicates; neither alone proves common event identity, capture lineage, or annotation truth. A split-safe dataset therefore needs separate records for:
- exact asset identity (e.g. cryptographic digest);
- source/capture group and split membership;
- candidate perceptual-neighbor relation, score, method, and threshold revision;
- annotation/label state and evidence lineage;
- temporal coordinate/source-clock partition.

## Mapping to the f3/f4 boundary

f3 should remain the authority for source-group and annotation admission. A future optional near-duplicate audit may emit *candidate relations* with provenance and uncertainty, but must not silently rewrite source_group_id, merge labels, or convert a similarity score into event identity. f4 should consume only records admitted by f3 and preserve candidate-neighbor uncertainty as metadata; temporal adjacency must not erase cross-split leakage evidence. The present .e integration task can test this boundary with synthetic candidate-neighbor metadata, without downloading or inspecting any private dataset.

## Proposed adaptation (not implemented)

Add a typed, non-authoritative `perceptual_neighbor_candidate` relation to the f3 audit output only after a separate bounded design/approval item. Required fields: left/right asset IDs, representation method+revision, similarity score, threshold-set ID, transformation assumptions, source-group/split IDs, evidence pointer, and status `CANDIDATE` / `REVIEWED_LINK` / `REJECTED_LINK`. Never auto-merge groups or labels. Integration tests should prove the relation is preserved through f4 grouping but cannot alter group membership or positive semantic admission.

## Limitations, counterevidence, falsifiers

- The paper's image-embedding similarity method is not validated on OW2 ability/effect frames, HUD crops, repeated animation frames, or game-specific visual cues.
- Near-identical frames from one continuous event may be expected temporal redundancy, not leakage if grouped correctly; visually similar distinct events may be false-positive neighbors.
- Similarity thresholds are encoder- and domain-dependent; no threshold is selected here.
- The paper does not establish temporal event grouping accuracy, frame-clock calibration, source-group truth, or OW2 label semantics.
- Falsify the proposed boundary if a similarity candidate can change source-group identity, split assignment, semantic label admission, or f4 event identity without a separately reviewed lineage decision; also falsified if f4 drops the candidate provenance or silently upgrades candidate links to confirmed links.

## Evidence classification and safety

- Evidence: EXTERNAL (full-text paper) + DERIVATION (structural transfer proposal).
- Local validation: NOT_RUN. No code, tests, CI, benchmark, model, or data download.
- Dataset and rights: no private data accessed; rights remain UNKNOWN / DEFERRED.
- Live game/provider/account/network, Windows runtime, bridge, device, and actuation: NOT_USED.
- No numeric OW2 performance or error-rate claim is made.
