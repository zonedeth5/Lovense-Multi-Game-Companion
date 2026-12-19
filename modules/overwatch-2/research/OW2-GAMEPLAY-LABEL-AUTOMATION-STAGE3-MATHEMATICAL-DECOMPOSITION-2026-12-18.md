# OW2 Gameplay Label Automation — Stage 3 Mathematical Decomposition
Date: 2026-12-18
Task: TASK-OW2-GAMEPLAY-TELEMETRY-001
Counters: Run 7 / Global Cycle 188 / Overwatch Module Cycle 187 / Turn 1
Stage: 3 of 9 — Mathematical decomposition
Status: DERIVED / STATIC RESEARCH / NOT IMPLEMENTED / NOT TESTED

## 1. Bounded objective

Formalize candidate-event representation, confidence and boundary uncertainty, human-review prioritization, annotation-budget allocation, and a cold-start gate for the downstream gameplay-telemetry layer. This work consumes immutable references from TASK-OW2-VIDEO-INGEST-001. It does not change source discovery, downloading, decoding, chunk ownership, timestamp maps, storage, retries, or resource telemetry.

Scope remains 2026-upload candidates, healer-overrepresented, Moira and Kiriko prioritized. Candidate catalog records remain references only. Rights and annotation truth are not inferred from a URL or metadata.

## 2. External full-text source intake

**OW2-SRC-099 — Xia et al., “Realigning Confidence with Temporal Saliency Information for Point-Level Weakly-Supervised Temporal Action Localization,” CVPR 2024.**
- Official CVF open-access full text: https://openaccess.thecvf.com/content/CVPR2024/papers/Xia_Realigning_Confidence_with_Temporal_Saliency_Information_for_Point-Level_Weakly-Supervised_Temporal_CVPR_2024_paper.pdf
- Authors: Ziying Xia, Jian Cheng, Siyu Liu, Yongxiang Hu, Shiguang Wang, Yijie Zhang, Liwan Dang.
- Venue: CVPR 2024; CVF states the open-access PDF is identical to the accepted version. Peer-reviewed conference publication.
- Retrieval/full-text inspection: 2026-12-18.
- Method: point-level weakly supervised temporal action localization (P-TAL). The paper observes human point annotations tend toward salient central portions of action instances. It learns center scores, fuses actionness, class probability and center score, then refines nearby proposal boundaries using confidence and temporal IoU.
- Datasets: THUMOS’14, GTEA, BEOID; not Overwatch/esports.
- Reported results: Table 1 THUMOS’14 average mAP 0.1:0.7 = 57.4; Tables 2 and 3 report GTEA/BEOID and integration results. The paper reports gains on its benchmarks; none are transferred to our corpus.
- Limitations for this project: point annotations do not equal event onset/offset; saliency points can be biased/off-center; model proposal confidence can be misaligned; datasets and event semantics differ from OW2; no healer-response or threat-response labels; no evidence of transfer to creator VODs.
- Full text sections inspected: abstract/introduction, formulation, center-score learning, boundary adaptation, training/inference, benchmark tables and ablations.

## 3. Two source-backed claims

### OW2-KNOW-045 — A salient point can supervise proposal-center alignment, but it is not a temporal event boundary

**Claim class:** EXTERNAL (paper-reported).
**Provenance:** OW2-SRC-099; CVPR 2024 full text, especially Sections 3.1–3.3 and the center-label formulation.
**Method:** The paper models a point annotation within a candidate interval and derives a center-alignment score from the normalized point location relative to proposal center. Soft center labels are introduced to avoid treating every proposal without a point as wholly negative.
**Scope:** P-TAL on THUMOS’14, GTEA and BEOID.
**Assumptions/uncertainty:** A point label is assumed to fall near a salient/central part of an action instance often enough to train a useful proposal score. Human annotation preference and event duration can violate that assumption.
**Alternative/counterevidence:** A point can be biased, off-center, or correspond to a different semantic instant. A support-response timestamp may be the first visible action, not its center.
**Falsifier/review trigger:** On an eligible OW2 pilot, point-derived proposal-center scores fail to rank complete intervals better than simple class-only scores, or reviewer agreement shows salient-point location is not stable.
**Project implication:** If point annotation is later used as a low-cost seed, encode its semantics explicitly (e.g. SALIENT_POINT or EVENT_OCCURRENCE_POINT). Never reinterpret it as onset, offset, or ground-truth interval. Keep the full interval and uncertainty for adjudicated events.
**Verification:** Full-text inspected; not replicated; transfer untested; UNPROMOTED.

### OW2-KNOW-046 — Proposal confidence and boundary refinement should use distinct evidence signals

**Claim class:** EXTERNAL (paper-reported).
**Provenance:** OW2-SRC-099; CVPR 2024 full text, Sections 3.2–3.5 and Tables 1–8.
**Method:** TSP-Net combines actionness, class probability and center score into aligned proposal confidence; its boundary adaptation uses confidence and IoU-weighted nearby proposals to refine interval endpoints. Ablations report different contributions from proposal learning, center-label generation, point updating and boundary adaptation.
**Scope:** P-TAL benchmarks THUMOS’14, GTEA and BEOID; no OW2 footage.
**Assumptions/uncertainty:** Proposal neighborhoods and IoU relationships are informative for a shared event instance; this can fail for overlapping/co-occurring events, especially in team fights.
**Alternative/counterevidence:** A high-confidence nearby proposal may represent a distinct but overlapping event. Averaging endpoints can collapse two distinct events or blur rapid ability sequences.
**Falsifier/review trigger:** On a future eligible OW2 holdout, confidence-plus-overlap refinement fails to improve interval quality or merges distinct overlapping events more often than it corrects boundaries.
**Project implication:** Keep event-class confidence, event-presence/actionness, point/center evidence, and boundary uncertainty as separate fields. Any boundary-refinement candidate must be class- and event-identity constrained; never merge proposals solely because their temporal IoU is high.
**Verification:** Full-text inspected; not replicated; transfer untested; UNPROMOTED.

## 4. Mathematical representation

### 4.1 Candidate proposal

For proposal j, define:
`P_j = (v_j, c_j, [s_j,e_j], p_j, a_j, z_j, R_j)`
where:
- `v_j`: source/video revision identity;
- `c_j`: candidate event class (e.g. dive initiation, ally threat, support response, defensive action, elimination);
- `[s_j,e_j]`: proposed interval in source presentation time;
- `p_j`: class probability or calibrated class score;
- `a_j`: event-presence/actionness score;
- `z_j`: optional salient-point/center score, with annotation semantics recorded;
- `R_j`: immutable source/frame/timestamp-map evidence references.

These scores are not ground truth and are not assumed calibrated. If a score is unavailable, it is represented as unavailable, not zero.

### 4.2 Boundary uncertainty

Represent onset and offset independently:
[
S_j=[s_j^-,s_j^+],qquad E_j=[e_j^-,e_j^+]
]
with widths:
[
w_{s,j}=s_j^+-s_j^-,qquad w_{e,j}=e_j^+-e_j^-.
]
A scalar boundary-uncertainty summary may be:
[
U_{b,j}=alpha_s w_{s,j}+alpha_e w_{e,j},
quad alpha_s,alpha_egeq0,quad alpha_s+alpha_e=1.
]
Weights are task configuration, not learned truth. Preserve both widths even if a summary is emitted. These intervals must be derived in one compatible source clock/timebase. Do not subtract or compare incompatible clocks.

### 4.3 Candidate uncertainty and disagreement

For K-class probability vector p_j:
[
H_j=-sum_{k=1}^{K}p_{jk}log(max(p_{jk},epsilon)).
]
Class-margin ambiguity:
[
M_j=1-(p_{j,(1)}-p_{j,(2)}).
]
If multiple temporal resolutions/models are available, define a disagreement statistic D_j from their class and boundary predictions. If not available, D_j is NOT_AVAILABLE, not imputed.

A proposal-review priority score may be defined as:
[
Q_j=eta_Hwidetilde H_j+eta_Mwidetilde M_j+
eta_Bwidetilde U_{b,j}+eta_Dwidetilde D_j+
eta_R R_j^{(role/hero)}.
]
Tildes indicate normalization on a declared candidate pool. The healer/hero term is a sampling-stratification weight, not a substitute for uncertainty or quality. Moira/Kiriko overrepresentation should be enforced transparently at the sampling/coverage layer, not hidden in an uncalibrated confidence score.

### 4.4 Annotation utility under a finite budget

Let x_j∈{0,1} indicate whether proposal j is sent for human review. Let c_j^review be expected reviewer minutes, and let Δ_j be expected quality gain from reviewing j, estimated only from a validated pilot or explicitly treated as a proxy.

The idealized allocation is:
[
max_xsum_j x_jDelta_j
quad	ext{subject to}quad
sum_jx_jc_j^{review}leq B.
]
This is a budgeted selection problem. If no validated Δ_j exists, use a transparent proxy such as Q_j/c_j^review and label it a heuristic; do not call it expected quality gain. Add per-video/creator/match caps and hero/role strata to prevent a single long VOD or popular creator from consuming the budget.

For each review, preserve:
- proposal/model revision;
- selection policy and score components;
- reviewer time;
- decision (accept/reject/correct/ambiguous/abstain);
- corrected interval and class;
- source/frame/timebase lineage;
- adjudication status and disagreement.

### 4.5 Warm-start gate

Do not activate uncertainty-prioritized selection solely because a model emits scores. First collect a random/equidistant seed sample stratified by source group, hero/role and event family. Reserve separate video/creator/match holdouts before fitting or tuning.

Define baseline policy `π0` (random/equidistant) and candidate policy `π1` (uncertainty/boundary prioritization). At equal annotation-minute budget B, evaluate:
[
Delta F1=F1_{event}(pi_1,B)-F1_{event}(pi_0,B)
]
and paired boundary-quality differences (temporal IoU, onset/offset error). Warm-start is eligible only when the predeclared confidence interval for the candidate's quality difference clears the acceptance margin, class coverage is sufficient for the target strata, calibration/abstention is usable, and no critical class/hero stratum regresses beyond its guardrail. Numeric margins and minimum counts are NOT_SET; they must be fixed before any eligible pilot, not tuned after seeing the holdout.

If these conditions fail or cannot be measured, remain in random/equidistant review. No self-training or pseudo-label promotion from unreviewed proposals.

## 5. Evaluation contract (future eligible offline pilot only)

At matched annotation-minute budgets compare:
1. random selection;
2. equidistant temporal selection;
3. entropy-only selection;
4. boundary-uncertainty selection;
5. combined uncertainty/boundary selection, only if each component is independently recorded.

Report raw counts and confidence intervals for:
- event-level precision, recall, F1;
- temporal IoU at declared thresholds;
- onset/offset absolute error and interval coverage;
- false events per video-minute;
- per-class and per-hero/role performance;
- calibration (Brier score/ECE) and abstention rate;
- reviewer minutes/video-minute and accepted labels/reviewer-minute;
- group-held-out performance by creator/video/match;
- overlapping-event merge/split errors.

No benchmark is run in this turn.

## 6. Architecture and pipeline boundary

The event-proposal/review path is downstream of immutable ingestion references. It must not decode the source again or own chunk creation. A proposal can cite multiple frame references and cross chunk boundaries without creating duplicate event identities. Keep the event annotation sidecar immutable and revisioned. Do not introduce a new service, worker, database, queue, model, or runtime dependency at this stage.

## 7. Processed limitations and next gates

- The CVPR paper's point-level supervision is not an event-onset label and its P-TAL results do not establish OW2 transfer.
- Overlapping team-fight events violate naive single-interval merge assumptions.
- Confidence is not calibrated merely because it is a probability-like output.
- Annotation-minute cost must include reviewer context-loading and adjudication, not only clicked frames.
- Model-selected review creates selection bias; keep an independent randomized audit sample.
- No numeric warm-start threshold can be responsibly chosen without pilot variance and class support.

**Evidence status:** EXTERNAL full-text + DERIVATION + STATIC_REPOSITORY_REVIEW. No project data, simulation, tests, training, Colab or media.
