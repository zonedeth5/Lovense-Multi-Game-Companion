# Overwatch 2 — Knowledge Application Ledger

**Purpose:** One bounded source/knowledge claim per worker turn, linked to this module's source and adaptation records.

## Rules
- Append exactly one source/knowledge claim per completed turn, or one explicit NO_NEW_CLAIM record with actual search scope.
- Keep source intake, project adaptation, and promoted claims separate.
- Record provenance, exact bounded claim, evidence class, methods, scope, assumptions, uncertainty, counterevidence, falsifiers, I/P/V/E, module implication, adaptation tests, and status.
- Do not promote from plausibility, citation count, agreement, or synthetic success. Apply the shared promotion gate.
- Keep real/private dataset inputs, Windows execution, training, live game/provider/account operation, and device operation at their existing NOT_RUN/BLOCKED gates.

## Claim register

No claim ingested in this initialization turn. First claim is due on the next completed Worker 03 turn.

### OW2-KNOW-001 — Structural validity is not temporal-event eligibility

- **Origin:** Run 2 / Global Cycle 96 / Overwatch Module Cycle 64 / Turn 1; OW2-PAIR-001.a.
- **Claim:** A canonical annotation record can be structurally valid while remaining ineligible for temporal grouping. A conservative eligibility predicate must independently require verified provenance, explicit source-group identity, confirmed semantic review, and a valid evidence-bearing temporal reference.
- **Evidence class:** DEFINITION + DERIVATION + SIMULATION.
- **Method:** Implemented the draft validator and tested synthetic confirmed, unknown, unreviewed, missing-time, malformed-time, duplicate-ID, duplicate-parent, invalid-hash, and out-of-bounds cases. GitHub Actions workflow run 49458457193 / job 152248849190 completed SUCCESS on commit 0f8082d3665af6f25d2be6543ea45b20eedca275; the workflow runs unittest discovery and Python compilation.
- **Internal provenance:** `tools/dataset-audit/validate_provenance_contract.py`; `tools/dataset-audit/tests/test_provenance_contract.py`; `tools/dataset-audit/tests/fixtures/provenance_contract_smoke.json`.
- **Assumptions:** Draft v0.1.0 enum and field names are provisional; source-group truth and semantic-review truth must be established by upstream evidence, not by this validator.
- **Counterevidence / limitations:** Synthetic tests cannot establish real dataset provenance, annotation correctness, timestamp accuracy, f4 event semantics, production integration, or device/bridge behavior. A malicious or mistaken source can provide internally consistent but false metadata.
- **Falsifiers:** Any malformed or unknown state accepted as eligible; any record eligible without source-group identity, confirmed semantics, or explicit valid temporal evidence; duplicate IDs not rejected at document scope.
- **I/P/V/E:** Not numerically scored; no empirical evidence or external literature used.
- **Module implication:** f3 should emit auditable canonical records; f4 should consume only explicit eligible records and produce separate derived groups without mutating annotations.
- **Adaptation tests:** Synthetic suite and CI pass; no process-level adaptation proposed.
- **Status:** UNPROMOTED; draft POC only.


### OW2-KNOW-002 — Source-group identity must be split-stable across exact duplicates and dataset versions

- **Origin:** Run 2 / Global Cycle 96 / Overwatch Module Cycle 64 / Turn 2; OW2-PAIR-001.b.
- **Claim:** An offline dataset audit should treat exact SHA-256 matches as byte-identical assets and require those assets to retain one source-group identity and one split assignment. Repeated dataset versions for the same dataset/asset identity should retain the source-group ID; changed bytes across versions require lineage review rather than automatic equivalence.
- **Evidence class:** DEFINITION + DERIVATION + SIMULATION.
- **Method:** Added a separate source-group audit and 12 synthetic adversarial tests. GitHub Actions run 49459207663 / job 152251790078 completed SUCCESS on commit ffd7906b3d5c2d32f294bd8421eb8f155fc5fa4b; full repository audit suite ran 50 tests successfully.
- **Internal provenance:** tools/dataset-audit/validate_source_groups.py; tools/dataset-audit/tests/test_source_groups.py.
- **Assumptions:** Dataset/asset identifiers are supplied by an upstream manifest and are not independently authenticated by this checker. SHA-256 equality identifies identical bytes, not semantic duplicates or independent capture provenance.
- **Counterevidence / limitations:** Two independent exports may legitimately contain byte-identical assets; they still must be treated as the same leakage group for split safety. Changed bytes may be a harmless re-encode or a materially changed asset; this checker cannot decide. No private or real dataset was examined.
- **Falsifiers:** Any exact duplicate permitted across distinct source groups or splits; any verified source group permitted across splits; or a cross-version asset identity permitted to change group identity without a diagnostic.
- **I/P/V/E:** No numeric score; no empirical evidence. Twelve tests are synthetic simulation, not real-world validation.
- **Module implication:** f3 should provide verified asset identity/group/split metadata; f4 should only consume validated records and retain group lineage in derived event groups.
- **Adaptation tests:** 12 focused tests and 50-test repository suite passed on GitHub Actions; no real-data or Windows tests.
- **Status:** UNPROMOTED; synthetic validator only.

### OW2-KNOW-003 — Semantic confirmation and lineage are independent admission gates

- **Origin:** Run 2 / Global Cycle 96 / Overwatch Module Cycle 64 / Turn 3; OW2-PAIR-001.c.
- **Claim:** A normalized annotation label must not become positive event ground truth merely because the field exists. Positive eligibility requires explicit REVIEWED_CONFIRMED status, a normalized label, a lineage evidence reference, valid .a provenance/temporal checks, and a passing .b source-group audit. Parent lineage must be document-resolvable, acyclic, and consistent with source-group/split identity.
- **Evidence class:** DEFINITION + DERIVATION + SIMULATION.
- **Method:** Composed the draft .a record validator and .b source-group audit with document-level semantic and lineage checks. Added 16 focused adversarial tests. GitHub Actions run 49460047674 / job 152254579331 passed test discovery and explicit Python compilation on commit `bc61f5ad7efc083886f684a6cd0edc2f35a4179b`.
- **Internal provenance:** `tools/dataset-audit/validate_semantic_status.py`; `tests/test_semantic_status.py`; reused synthetic fixture `tests/fixtures/provenance_contract_smoke.json`.
- **Assumptions:** Parent references are document-local for this prototype; evidence references are opaque identifiers and not resolved against an external evidence store.
- **Counterevidence / limitations:** Synthetic structure cannot prove annotation semantics, evidence authenticity, source provenance truth, or event correctness. Legitimate cross-document lineage would require a separately versioned resolver contract rather than weakening the fail-closed check.
- **Falsifiers:** Any UNKNOWN/AMBIGUOUS/UNREVIEWED/REJECTED label admitted as positive; dangling/self/cyclic parents accepted; parent/child source-group or split conflict accepted; source-group audit failure ignored.
- **I/P/V/E:** No numeric score; no empirical or external evidence.
- **Module implication:** f4 must consume only admitted positive records and retain abstentions/uncertainty as explicit coverage, not silently discard them.
- **Adaptation tests:** 16 focused tests and exact-commit CI pass; no Windows/real-data tests.
- **Status:** UNPROMOTED; synthetic validator only.

### OW2-KNOW-004 — Checklist validators need an executable interface, not only an importable function

- **Origin:** Run 2 / Global Cycle 96 / Overwatch Module Cycle 64 / Turn 4; OW2-PAIR-001.b CLI compatibility repair.
- **Claim:** A validator used as a one-click checklist item must satisfy the launcher's executable contract: accept the declared offline/synthetic flags, resolve its own bundled fixture independently of the caller's working directory, and write the requested machine-readable report. Function-level unit tests alone do not establish that the launcher can execute the validator.
- **Evidence class:** DEFINITION + DERIVATION + SIMULATION.
- **Method:** Added a subprocess regression test. The test failed on the original function-only .b implementation because no report was created. Added argparse CLI support and reran the repository's GitHub Actions suite: 67/67 tests PASS; explicit py_compile PASS on exact code commit e4349579eff6ab4198d50ea9dce661595f47014d.
- **Internal provenance:** `tools/dataset-audit/validate_source_groups.py`; `tests/test_source_groups.py`; shared runner `home-governance/powershell/Invoke-OfflineItem.ps1`; workflow run 49461823478 / job 152260494595.
- **Assumptions:** The committed smoke fixture remains the intended safe default for a no-input launcher. Future arbitrary dataset ingestion requires a separately reviewed input contract and must not be smuggled into this synthetic CLI.
- **Counterevidence / limitations:** CI ran on Ubuntu/Python 3.12; Windows PowerShell was not executed. The validator's structural results do not prove source truth or semantic duplicate detection.
- **Falsifiers:** The launcher cannot invoke the CLI from a different working directory; the report path is not created; the report mislabels the bundled fixture; or the CLI passes invalid records without nonzero status.
- **I/P/V/E:** I=repository code and launcher contract; P=not applicable; V=67 synthetic tests plus compile pass; E=no external source used.
- **Module implication:** Apply the same CLI/report contract to future .d–.g implementations and add one subprocess test per launcher before declaring the batch runner ready.
- **Adaptation tests:** One new subprocess CLI regression; exact-commit CI pass. Windows execution and batch run remain NOT_RUN.
- **Status:** UNPROMOTED; CLI POC only.


### OW2-KNOW-005 — Temporal grouping must preserve source-clock and source-group partitions

- **Origin:** Run 2 / Global Cycle 96 / Turn 5; OW2-FEAT-EXP-001 design-only register.
- **Claim:** Deterministic temporal grouping must partition observations by verified source-group identity and compatible timebase before applying any gap/window/state rule; it must retain onset/offset basis and uncertainty and never upgrade label or provenance truth.
- **Evidence class:** DEFINITION + DERIVATION + SIMULATION_DESIGN.
- **Provenance:** Repository fixture schema uses temporal_reference.timebase, source_clock, frame_index, validity_state and uncertainty_ms; module handoff already separates detector, temporal grouper, source adapters and event mapper.
- **Assumptions:** Stable source-group IDs and source-clock IDs exist and have meaningful provenance; real clock calibration and frame-rate mapping are not established.
- **Counterevidence / limitations:** Partitioning may fragment observations where source-group metadata is missing or incorrect; gap-based grouping may merge adjacent distinct events or split one event. The register does not demonstrate which method performs best.
- **Falsifiers:** Any implementation joins across source-group/timebase boundaries, is input-order-dependent, fabricates missing observations, loses uncertainty/lineage, or upgrades abstentions to positive events.
- **I/P/V/E:** No numeric score; no empirical evidence; design-level derivation only.
- **Module implication:** Implement a simple fixed-gap baseline only after explicit clock/time-unit contract and deterministic fixture tests; compare sliding-window and tracklet/state-machine alternatives without selecting a winner prematurely.
- **Adaptation tests:** Acceptance matrix specified in OW2-FEAT-EXP-001-v0.1; tests NOT_RUN this turn.
- **Status:** UNPROMOTED; design-only.


### OW2-KNOW-006 — Frame-index fixed-gap grouping is deterministic only within explicit identity and clock partitions

- **Origin:** Run 2 / Global Cycle 96 / Turn 6; OW2-PAIR-001.d TEMP-A.
- **Claim:** Given structurally valid, provenance-verified, REVIEWED_CONFIRMED observations with stable record IDs, deterministic grouping follows by sorting within (source_group_id, timebase, source_clock, normalized_label), joining adjacent observations when integer frame delta <= G, and emitting the observed-support interval [first_frame, last_frame+1). The interval is not a claim about true event onset/offset.
- **Evidence class:** DEFINITION + DERIVATION + SIMULATION.
- **Implementation:** `tools/dataset-audit/temporal_grouping.py`; 18 focused adversarial tests in `tests/test_temporal_grouping.py`; GitHub Actions run 49463393004 / job 152265797762 passed 85/85 repository tests and py_compile.
- **Assumptions:** source-group, timebase and source-clock IDs are accurate; frame_index is comparable only within the declared partition; normalized labels are already reviewed and valid.
- **Counterevidence / limitations:** fixed G can merge separate same-label events or fragment one event; timestamp_ms-only records abstain; no clock calibration, frame-rate conversion, missing-frame interpolation, semantic truth, event-boundary ground truth, real dataset or Windows execution is established.
- **Falsifiers:** input permutation changes output; records from different source groups/timebases/clocks/labels merge; gap > G joins or gap <= G splits; unknown/unreviewed records enter groups; uncertainty or evidence lineage is lost; output claims semantic truth or converts frames to milliseconds without calibration.
- **I/P/V/E:** I=repository schemas/validators and TEMP-A source; P=not applicable; V=18 focused tests plus 85/85 repository CI and explicit compile; E=no new external source.
- **Module implication:** TEMP-A is a synthetic-only baseline for f4; retain candidate boundaries as observed support and compare TEMP-B/C before selecting a production method.
- **Adaptation tests:** CI exact code commit green; real-data/Windows/performance/live checks NOT_RUN.
- **Status:** UNPROMOTED; synthetic POC only.


### OW2-KNOW-007 — Fixed-gap grouping exposes an unavoidable event-identity ambiguity

- **Origin:** Run 2 / Global Cycle 96 / Turn 7; OW2-PAIR-001.e f3/f4 integration tests.
- **Claim:** A temporal grouper that sees only source-partitioned frame indices and normalized labels cannot reliably distinguish adjacent independent same-label events from one continuous event, nor distinguish sparse observations of one event from separate events, without additional event-identity or continuity evidence. A fixed gap threshold therefore encodes a tradeoff rather than discovering event truth.
- **Evidence class:** DERIVATION + SIMULATION.
- **Method:** Added 10 synthetic integration tests across the composed provenance/source-group/semantic-lineage/TEMP-A path. The suite constructs an adjacent-independent-event false merge at G=1 and a sparse-single-event fragmentation at G=1; GitHub Actions run 49467123752 / job 152278192652 passed 95/95 tests and Python compilation.
- **Assumptions:** The constructed latent event identities in these two tests are scenario labels supplied by the test author; TEMP-A does not observe them. The examples establish a counterexample to universal correctness, not a real-world error rate.
- **Counterevidence / limitations:** More informative event identity, motion continuity, tracklets, or user-reviewed boundaries could reduce ambiguity, but those inputs are not established in the current contract. No empirical dataset, detector, clock calibration, or event-boundary reference set was used.
- **Falsifiers:** A method using only the same observable inputs and fixed G is shown to distinguish all pairs of these observationally identical cases without additional assumptions; or a production contract supplies independently validated event identity/continuity features that resolve them.
- **I/P/V/E:** I=TEMP-A and upstream validators; P=logical indistinguishability argument; V=10 new synthetic integration tests plus 95/95 repository CI and py_compile; E=no new external source.
- **Module implication:** Keep TEMP-A as a transparent baseline. Any alternative must state which extra observable evidence resolves event identity, how it is sourced, and how uncertainty/abstention behaves. Do not select TEMP-B/C from synthetic pass counts alone.
- **Adaptation tests:** CI exact test commit `b009a1186341a441ac6ad4ad798727005befc793`; run 49467123752 SUCCESS.
- **Status:** UNPROMOTED; synthetic counterexample only.


### OW2-KNOW-008 — Public sources provide complementary but not yet synchronized evidence

- **Origin:** Run 2 / Global Cycle 96 / Turn 8; CLAIM-OW2-PUBLIC-EVIDENCE-001-R2-C96-T8.
- **Claim:** Public OW2 resources can contribute distinct evidence layers—structured match events (Parsertime), visual killfeed-row observations (CC BY 4.0 annotation dataset), and public broadcast/player-POV footage—but these layers cannot be combined into event-level ground truth until a match crosswalk and common timebase are independently established.
- **Evidence class:** EXTERNAL + DERIVATION.
- **Sources inspected:** `luxdotdev/dataset` commit `dfe674df2f1f3a6a5ae993ce6c66452b78c094bb`; `appcell/OverwatchDataAnalysis` commit `abb68c75daa9933974a045848c8c161845dc79b8`; `AntonioCheca/killfeedOW` commit `3bdba694c5c1331246a5b7d5ac3f02e2821b3446`; Hugging Face `tnguyen2002/overwatch2-killfeed-rows` revision `79efedb`; official Overwatch Esports channel and public OWCS VOD locators.
- **Observed facts:** Parsertime documents 23 event tables and approximately 92,000 events across 1,900+ matches, with Kill, assists, hero swaps, ultimate, resurrection and other event types. Its README demonstrates `match_time` but also says original timestamps and sensitive metadata have been removed; this semantic conflict is unresolved. The killfeed dataset documents 453 images/626 boxes sampled at 0.5 fps, but only one class (`kill_row`) and no event identity or boundary labels. ORA documents event timelines from spectator/replay footage but is legacy Overwatch/OWL tooling.
- **Footage locators:** official Overwatch Esports YouTube channel; OWCS public VOD index; creator-uploaded Leave POV video `xN0W05hOtao` with source-reported map chapter starts. No frame extraction or visual annotation was performed.
- **Derivation:** event records can anchor semantic event identity only if their event key and time coordinate are preserved; visual frames can show cue persistence/continuity; neither is sufficient alone to synchronize the other. The annotation schema therefore separates observed cues, reference IDs, hypothesized identity links, coordinate systems, uncertainty and adjudication.
- **Counterevidence / limits:** A verified match ID and relative timebase in Parsertime plus an exact public VOD crosswalk could support synchronization. Current docs do not establish that crosswalk. Public visibility does not grant redistribution rights.
- **Falsifiers:** Verified source rows demonstrate stable match-relative event times and a public VOD crosswalk with independently confirmed synchronization; or the selected source data lacks the required event fields.
- **I/P/V/E:** I=public source documentation and repository snapshots; P=layer separation/synchronization requirement; V=source revisions and blob hashes recorded in `tools/dataset-audit/public-evidence/repository_evidence.json`; E=source URLs in public-evidence README. No payloads or frames downloaded; no empirical event labels.
- **Module implication:** Source discovery only. Keep public footage pointers and repository metadata in the evidence folder; do not merge sources or create ground-truth event IDs until match/timebase synchronization and asset-specific reuse terms are verified.
- **Status:** SOURCE_DISCOVERY_ONLY; UNPROMOTED.


### OW2-KNOW-009 — One-to-one event matching and separate boundary evaluation

- **Origin:** Run 2 / Global Cycle 96 / Turn 9; numbered Stage 2 of 9; OW2-PAIR-001.f.
- **Claim:** In continuous-video event segmentation, event-level evaluation can use one-to-one assignment between predicted and annotated events, with overlap-based matching, while event-boundary accuracy is evaluated separately using one-to-one boundary assignment and temporal distance. This prevents multiple duplicate detections from all receiving credit for the same reference event and keeps event existence distinct from boundary precision.
- **Evidence class:** EXTERNAL; project transfer is DERIVATION / PROPOSED, not validated.
- **Source:** Mounir, R., Shahabaz, A., Gula, R., Theuerkauf, J., & Sarkar, S. (2023). Towards Automated Ethogramming: Cognitively-Inspired Event Segmentation for Streaming Wildlife Video Monitoring. International Journal of Computer Vision, 131, 2267–2297. https://doi.org/10.1007/s11263-023-01781-2 Published 28 April 2023; accepted 12 March 2023; open-access version of record. Full text inspected at https://link.springer.com/article/10.1007/s11263-023-01781-2, especially Sections 4.3–4.4 and 5.1–5.1.1. Correction published 18 July 2023 changes an author affiliation; it does not change the evaluation method. Exact-title arXiv search performed; no matching arXiv-hosted full-text version surfaced. The selected source is therefore the complete publisher-hosted journal article, not an arXiv paper.
- **Method / dataset:** The paper evaluates continuous Kagu wildlife monitoring video with frame-level event annotations. It distinguishes frame-level classification, activity-level event detection, and boundary-distance evaluation. Activity-level detection uses Hungarian (Munkres) assignment to create a one-to-one mapping between detected and ground-truth events, with an IoU-maximization objective; recall is correctly detected events divided by ground-truth events, and false-positive activities are normalized per minute. Boundary evaluation separately applies one-to-one Hungarian matching to detected and annotated boundaries and evaluates matched distances in seconds. The dataset spans ten days of continuous monitoring at 25 FPS, with more than 23 million frames.
- **Structural mapping to OW2-PAIR-001.f:** Treat candidate intervals and synthetic truth intervals as two sets in a bipartite assignment problem. Preserve the existing source-group/timebase/source-clock/label partition before constructing eligible pairs. Enforce one-to-one matches so duplicate candidate intervals cannot inflate true positives. Keep event existence metrics (TP/FP/FN, precision/recall/F1) separate from matched onset/offset errors. This is methodological support for the already claimed evaluator contract, not evidence that the paper validates OW2's implementation or its chosen assignment objective.
- **Important difference:** The paper reports an IoU-maximizing Hungarian mapping; the existing OW2 claim specifies deterministic maximum-cardinality matching under a declared temporal-IoU threshold. These objectives are not interchangeable in all candidate graphs. Stage 3 must formalize the difference; this Stage 2 does not choose or alter the algorithm.
- **Limits / transfer boundary:** Wildlife event segmentation differs from game-event annotations, source-group leakage controls, label review, and frame-clock provenance. The paper's 25 FPS source-specific timing does not justify converting OW2 frame indices to seconds. Its false-positive-per-minute metric is not computable for OW2 without verified duration/frame-rate mapping. The article's reported model performance is external evidence only and is not an OW2 benchmark. The paper also notes that its detected events are currently unlabeled, limiting event-type counting; this cautions against assuming event localization alone establishes label correctness.
- **Assumptions:** The analogy is limited to evaluation structure, not event semantics, data quality, or model performance. Existing upstream provenance and semantic admission gates remain mandatory.
- **Counterevidence / alternative:** A different matching objective may be preferable when the evaluation contract prioritizes maximum number of valid detections rather than total overlap. A greedy or threshold-only matcher could behave differently in ambiguous multi-candidate cases; this must be resolved mathematically and adversarially, not by analogy.
- **Falsifiers:** (1) A candidate can be counted as TP against more than one truth interval, or multiple candidates can claim one truth interval; (2) matching crosses source-group/timebase/source-clock/label partitions; (3) boundary error is reported for unmatched events without an explicit missing-event convention; (4) a matched-pair objective fails declared deterministic tie/maximum-cardinality invariants; or (5) exact source review shows the article does not use one-to-one event and boundary assignment as summarized.
- **I/P/V/E:** I=full-text publisher article and correction record; P=structural mapping only; V=NOT_RUN for OW2; E=published IJCV article. No local replication, implementation, or tests in this stage.
- **Adaptation tests:** Stage 4 should test duplicate detections, competing overlaps, event fragmentation/merging, unmatched boundaries, and source-partition isolation using authored synthetic fixtures. Stage 3 should compare maximum-cardinality-then-IoU with pure IoU maximization on counterexample graphs.
- **Status:** SOURCE_REVIEWED; UNPROMOTED; PROJECT_TRANSFER_UNVERIFIED.

### OW2-KNOW-010 — Event metrics require explicit one-to-one matching and coordinate-aware denominators

- **Origin:** Run 2 / Global Cycle 96 / Turn 8; manual parallel implementation of OW2-PAIR-001.f.
- **Claim:** Event-level precision/recall/F1 require a declared one-to-one event matching rule and explicit interval-overlap threshold. Observation admission coverage is a separate quantity from event correctness. Frame-based false-event counts cannot be converted to false-events-per-minute without a verified frame-rate/timebase mapping.
- **Evidence class:** DEFINITION + DERIVATION + SIMULATION.
- **Method:** Implemented a deterministic maximum-cardinality bipartite matcher constrained by exact source-group, timebase, source-clock, and normalized-label partitions. Candidate edges must meet a temporal-IoU threshold; stable ID ordering resolves ties. Synthetic tests include a case where augmenting-path maximum-cardinality matching finds two valid matches where a greedy highest-IoU edge would strand one prediction.
- **Metric contract:** Report TP/FP/FN, precision/recall/F1, mean temporal IoU, absolute onset/offset frame error, unmatched IDs, observation coverage, abstention ratio, and raw predictions/truth. Empty denominators remain explicitly undefined. False-events-per-minute is NOT_COMPUTED without verified frame-rate mapping.
- **Assumptions:** Synthetic truth intervals are author-defined and exact only within the test fixture. The matching objective maximizes match count subject to the IoU threshold; it does not maximize the total IoU sum.
- **Counterevidence / limitations:** Other valid matching objectives may yield different pair-level boundary errors when several predictions overlap several truths. Real annotation agreement, event semantics, timebase calibration, frame rate, and real-data performance remain unknown.
- **Falsifiers:** Independent reference evaluation shows the chosen matching objective biases event scores materially relative to a preregistered alternative; or a verified common timebase enables a validated duration-normalized metric.
- **I/P/V/E:** I=TEMP-A groups plus explicit synthetic reference intervals; P=interval IoU and maximum-cardinality matching; V=GitHub Actions run 49467984039 / job 152281010929 SUCCESS, 107/107 tests PASS, py_compile PASS; E=no new external source.
- **Artifacts:** `tools/dataset-audit/evaluate_temporal_events.py`; `tools/dataset-audit/tests/test_temporal_event_evaluation.py`; evaluator source and tests committed on `community-development`.
- **Module implication:** Preserve event-level matching policy and metric definitions alongside raw outputs; do not compare TEMP-B/C using inconsistent matching or denominator rules. Keep this evaluator unpromoted pending the required orthogonal-concept review and matched-method comparison.
- **Status:** UNPROMOTED; synthetic evaluator only. This manual implementation ran in parallel with the nine-stage Turn 8 governance process and does not complete its Stage 2 requirement.



### OW2-KNOW-010 — Matching objective choice changes event counts under one-to-one constraints

- **Origin:** Run 2 / Global Cycle 96 / Turn 10; OW2-PAIR-001.f, Stage 3 mathematical decomposition.
- **Claim:** Maximum-cardinality matching over threshold-qualified interval pairs and maximum-total-temporal-IoU matching are distinct objectives. With unmatched vertices allowed and a low enough threshold, the former can prefer two weak admissible matches while the latter prefers one strong match; this changes TP/FP/FN and event-level metrics.
- **Evidence class:** DEFINITION + DERIVATION; counterexample is a constructed interval configuration, not empirical data.
- **Method:** Formalized the admissible bipartite graph with one-to-one and exact source-group/timebase/source-clock/normalized-label partition constraints. Constructed P1=[100,200), P2=[30,130), T1=[105,205), T2=[180,280), tau=0.10. Exact tIoUs: P1-T1=95/105; P1-T2=20/180; P2-T1=25/175; P2-T2=0. Maximum-cardinality selects P1-T2 and P2-T1 (2 matches); maximum-total-IoU selects P1-T1 (1 match).
- **Internal provenance:** modules/overwatch-2/experiments/OW2-PAIR-001-F-MATCHING-OBJECTIVES-2026-12-15.md; evaluator source a6dc92af0d369e81decdeb3a54c1f30e9e8bd86a; external comparison already recorded as OW2-KNOW-009.
- **Assumptions:** All intervals share one exact partition; half-open integer frame semantics; threshold is inclusive; unmatched vertices are permitted; maximum-total-IoU optimizes the sum over selected admissible edges.
- **Counterevidence / limitations:** A higher threshold or a different unmatched/dummy assignment policy can change whether the counterexample applies. This does not establish a preferred objective, real event identity, threshold calibration, or real-world metric impact.
- **Falsifiers:** Exact interval arithmetic yields different overlaps; either matching violates one-to-one or threshold constraints; or the two stated objective values are equal under the stated assumptions.
- **I/P/V/E:** I=committed evaluator and prior OW2-KNOW-009 research summary; P=hand-derived rational interval example; V=mathematical derivation only, no executable test; E=no new external source.
- **Module implication:** Preserve maximum-cardinality as the declared current baseline and keep maximum-total-IoU as a separate comparator. A lexicographic max-cardinality-then-total-IoU objective is a third candidate and must be specified independently. Do not equate Hungarian algorithm choice with objective semantics.
- **Adaptation tests:** No code or test changed in Stage 3. Exact-arithmetic and adversarial matching tests are a next-stage verification task.
- **Status:** DERIVED / UNPROMOTED / NO_EMPIRICAL_VALIDATION.


### OW2-KNOW-011 — Matching objectives require matched fixtures and exact arithmetic

- **Origin:** Run 2 / Global Cycle 96 / Turn 11; OW2-PAIR-001.f, Stage 4 objective-comparison test design.
- **Claim:** Comparing maximum-cardinality, maximum-total-IoU, and lexicographic maximum-cardinality-then-IoU objectives requires identical admissible-edge construction, one-to-one constraints, partition keys, threshold, and unmatched-event policy. Exact-rational exhaustive enumeration on small synthetic graphs can reveal objective differences without relying on floating-point tolerances.
- **Evidence class:** DEFINITION + DERIVATION + SIMULATION (synthetic fixture execution).
- **Method:** Added an isolated standard-library oracle using fractions.Fraction and exhaustive matching enumeration. Five tests cover (1) the 2x2 counterexample at tau=1/10, (2) a cardinality tie where lexicographic IoU selects the higher-sum maximum-cardinality solution, (3) inclusive threshold equality at exactly 1/10, (4) exact partition isolation, and (5) one-to-one constraints for all enumerated matchings.
- **Results:** Locally executed an independently transcribed equivalent oracle: 5/5 tests passed in 0.008 seconds. The committed Python artifact was fetched back and key fixture content confirmed; exact execution of the fetched repository file was NOT_RUN in this environment. No production evaluator test or CI run was performed.
- **Counterevidence / limitations:** Exhaustive enumeration is exponential and intended only for small fixtures. It does not prove production implementation equivalence, real annotation validity, threshold calibration, or performance at dataset scale. The maximum-cardinality objective itself does not select a unique pairing when multiple optima exist.
- **Falsifiers:** Exact rational outputs disagree with the stated fixture matrices; a selected matching violates one-to-one/partition/threshold constraints; or objective maxima differ from exhaustive enumeration.
- **Provenance note:** The ledger currently contains two historical entries with the identifier OW2-KNOW-010. Both were preserved; this new entry uses OW2-KNOW-011. The collision is recorded for later human review and is not silently repaired.
- **Artifacts:** modules/overwatch-2/experiments/verify_matching_objectives.py; commit 44f0234b9f454addd2a5d3217a920b4dc3910181; fetched-back blob 2ad16cb9260ecb20db1be24fc0673c407841046d.
- **Status:** DERIVED / SYNTHETIC_ORACLE_PARTIALLY_VERIFIED / UNPROMOTED.


### OW2-KNOW-011 — Matching objectives require paired fixtures and explicit tie semantics

- **Origin:** Run 2 / Global Cycle 96 / Turn 11; OW2-PAIR-001.f, Stage 4 of 9.
- **Claim:** A fair comparison of maximum-cardinality, maximum-total-IoU, and lexicographic cardinality-then-IoU matching requires identical thresholded interval graphs, an explicit unmatched-vertex policy, and a tie rule separate from the primary objective. A single exact 2x2 counterexample can distinguish match-count behavior, while additional paired fixtures must test partition isolation, threshold inclusivity, duplicates, empty sets, boundary reporting, and input-order determinism.
- **Evidence class:** DEFINITION + DERIVATION; test suite is designed but not executed.
- **Independent arithmetic:** For P1=[100,200), P2=[30,130), T1=[105,205), T2=[180,280), tau=1/10: IoUs are 19/21, 1/9, 1/7, and 0. MC/LC select P1-T2 and P2-T1 (2 matches, total 16/63); MT selects P1-T1 (1 match, total 19/21). Exact rational reduction was independently checked with fraction arithmetic.
- **Artifact:** `experiments/OW2-PAIR-001-F-OBJECTIVE-COMPARISON-TEST-DESIGN-2026-12-15.md`, commit af17e0ba4d7793659894a4702c2aff368cfc9ea7.
- **Assumptions:** Half-open integer frame intervals; exact equality of source-group/timebase/source-clock/normalized-label partition; inclusive IoU threshold; unmatched vertices permitted; final canonical tie rule is lexicographically smallest sorted pair list.
- **Counterevidence / limits:** This is a designed synthetic comparison, not executed matching evidence. Alternative thresholds, unmatched penalties, or annotation semantics may favor another objective. No empirical event truth or real-world metric impact is established.
- **Falsifiers:** Exact arithmetic differs; any selected pair violates threshold, partition, or one-to-one constraints; or identical input graphs yield inconsistent canonical results without a declared nondeterminism policy.
- **I/P/V/E:** I=committed evaluator, Stage 3 derivation, and Stage 2 literature summary; P=exact rational interval arithmetic and paired-fixture protocol; V=design review only, execution NOT_RUN; E=no new external source.
- **Module implication:** Preserve MC as current baseline; compare MT and LC only as isolated alternatives on the same fixtures. Do not select or replace the baseline based on the design alone.
- **Status:** DESIGN_COMPLETE / UNPROMOTED / NOT_EXECUTED / NO_EMPIRICAL_VALIDATION.

### OW2-KNOW-012 — Objective comparison requires validated identities, partition shapes, and threshold domain

- **Origin:** Run 2 / Global Cycle 96 / Turn 12; OW2-PAIR-001.f Stage 5 adversarial design review.
- **Claim:** A matched-graph comparison is not reproducible merely because three objective functions share the same nominal intervals and threshold. The graph contract must also reject invalid threshold domains, duplicate/missing stable identities, and partition arrays whose cardinality or field schema does not match the vertex sets. Otherwise malformed inputs can silently change partition assignment or canonical tie results.
- **Evidence class:** STATIC_REVIEW + DERIVATION.
- **Method:** Reviewed the Stage 4 test design and fetched-back exact-rational oracle. Identified that the oracle's `pred_partitions or defaults` / `truth_partitions or defaults` expressions treat explicit empty lists as omitted defaults; vertex identity is represented by positional indices, so canonical ID tie behavior is not tested; and the fixture suite's nine planned families exceed the five cases in the oracle.
- **Required invariants:** finite 0 < tau <= 1; unique nonempty IDs on each side; exact one-partition-per-vertex cardinality; four nonempty typed partition fields; canonical ID-based tie resolution after the primary objective; explicit unmatched IDs; a small-graph guard for exhaustive enumeration.
- **Counterevidence / limitations:** An upstream validated caller could enforce some invariants, but no such contract is visible in the isolated helper or Stage 4 artifact. The findings are static; the committed oracle was not executed in this stage. No claim is made that the current production evaluator has the same defaulting defect.
- **Falsifiers:** Exact fetched source differs from the reviewed expressions; a documented and tested upstream contract rejects malformed partition inputs before this helper; or an independent execution contradicts the stated Python truthiness behavior.
- **I/P/V/E:** I=Stage 4 design and fetched-back oracle blob 2ad16cb9260ecb20db1be24fc0673c407841046d; P=static inspection and contract analysis; V=NOT_RUN; E=no new external source.
- **Module implication:** Resolve input validation and canonical identity semantics in an isolated oracle before executing the full objective comparison. Keep production evaluator unchanged and MC baseline unpromoted.
- **Status:** QUALIFIED / STATIC_REVIEW_ONLY / UNPROMOTED.


### OW2-KNOW-012 — Exact-rational oracle adds an independent executable fixture layer

- **Origin:** Run 2 / Global Cycle 96 / Turn 11; supplemental implementation for OW2-PAIR-001.f Stage 4.
- **Claim:** A small, isolated exhaustive matcher oracle using exact rational arithmetic can independently verify objective-separation fixtures, inclusive thresholds, partition gating, and one-to-one constraints without importing or changing the production evaluator.
- **Evidence class:** DEFINITION + DERIVATION + SIMULATION.
- **Artifact:** modules/overwatch-2/experiments/verify_matching_objectives.py; commit 44f0234b9f454addd2a5d3217a920b4dc3910181; blob 2ad16cb9260ecb20db1be24fc0673c407841046d.
- **Fixture coverage:** objective separation (MC=2 matches / 16/63; MT=1 / 19/21; lexicographic=2 / 16/63), cardinality tie with alternative IoU sums 1 and 2, exact inclusive threshold 1/10, partition mismatch, and one-to-one constraints.
- **Verification:** An independently transcribed equivalent oracle executed locally: 5/5 tests passed in 0.008 seconds. The committed artifact was fetched back and inspected; exact execution of that fetched file was NOT_RUN. No CI or production evaluator tests ran.
- **Concurrency/provenance:** Concurrent Worker 03 writes produced duplicate historical identifiers OW2-KNOW-010 and OW2-KNOW-011, and PI-2026-12-15-OW2-006. Both Stage 4 contributions are preserved. This unique ID 012 records only the supplemental oracle artifact and does not replace the other worker's design claim.
- **Limitations:** Exhaustive enumeration is exponential and only suitable for tiny fixtures. No production equivalence, real annotation truth, threshold calibration, or performance is established.
- **Status:** DERIVED / SYNTHETIC_ORACLE_EQUIVALENT_RUN_PASS / EXACT_COMMITTED_FILE_NOT_RUN / UNPROMOTED.


### OW2-KNOW-013 — Matching objective selection is a metric-policy decision

- **Origin:** Run 2 / Global Cycle 96 / Turn 13; OW2-PAIR-001.f Stage 6 dialectic synthesis.
- **Claim:** Maximum-cardinality, maximum-total-IoU, and lexicographic cardinality-then-IoU matching encode different priorities. Maximum-cardinality prioritizes event count; maximum-total-IoU can sacrifice event count for aggregate overlap; lexicographic matching preserves maximum event count and then optimizes overlap. Selection therefore requires a declared evaluation policy and independently supported event-identity annotations, not merely a solver choice.
- **Evidence class:** DERIVATION + SYNTHESIS; UNPROMOTED.
- **Method:** Compared the exact-rational Stage 3 counterexample, Stage 4 matched-fixture design and partial equivalent-oracle result, Stage 5 static adversarial findings, and the Stage 2 external event-segmentation analogy. Kept objective optimum distinct from deterministic representative selection.
- **Result:** For the shared tau=1/10 fixture, MC and LC select 2 matches (total IoU 16/63), while MT selects 1 match (total IoU 19/21). This establishes objective divergence, not which metric best captures human event identity or product utility.
- **Decision:** Preserve MC as the current implementation baseline solely because it is the existing contract. Retain MT and LC as unselected alternatives. No winner, promotion, or production change.
- **Uncertainty / counterevidence:** The correct priority between event count and localization quality depends on annotation semantics and evaluation goals not established by synthetic intervals. A stable tie rule must not silently add an undeclared secondary objective. The exact committed oracle has not yet been executed; Stage 4 technical verification remains partial.
- **Falsifiers:** The shared graph or exact rational fixture arithmetic is incorrect; the three objective definitions are implemented inconsistently; or independent annotation policy establishes a different primary metric priority.
- **I/P/V/E:** I=Stage 2–5 artifacts and exact fetched oracle/design; P=objective comparison and synthesis; V=logic derived from the exact counterexample only, committed oracle execution NOT_RUN; E=Stage 2 Mounir et al. (2023), relevant only to one-to-one event/boundary evaluation.
- **Protocol note:** Governing ATOMIC_READ_MAP defines Stage 6 as Dialectic synthesis; the previous Turn 12 handoff's “Technical verification” next-stage label conflicts. The governing sequence was followed; the verification gap remains open.
- **Status:** SYNTHESIS_COMPLETE / UNPROMOTED / NO_EMPIRICAL_VALIDATION.

### OW2-KNOW-013 certification addendum — Run 2 / Global Cycle 96 / Turn 14

- **Certification artifact:** `modules/overwatch-2/experiments/OW2-KNOW-013-CERTIFICATION-2026-12-15.md` (commit 80f1e962936e486add7b2a5e83b5cc78df1b52d7).
- **Disposition:** QUALIFIED / DERIVATION + SYNTHESIS / UNPROMOTED / NO_EMPIRICAL_VALIDATION.
- **Scope:** Objective divergence on the shared synthetic thresholded graph only. No conclusion about human event identity, metric policy, product utility, or OW2 production behavior.
- **Lineage:** OW2-KNOW-009 external analogy; OW2-KNOW-010/011 duplicate historical identifiers retained with ambiguous attribution; OW2-KNOW-012 supplemental exact-rational oracle; OW2-KNOW-013 synthesis.
- **Evidence boundary:** Equivalent transcribed oracle 5/5 PASS; exact committed oracle execution NOT_RUN. Real OW2 annotation truth and independent metric policy NOT_AVAILABLE.
- **Falsifiers / uncertainty:** Recompute graph and exact arithmetic; validate threshold/IDs/partition arrays/tie semantics; independently establish annotation policy. Stage 4 gaps remain open.
- **Promotion:** NOT_ELIGIBLE; no project transfer or objective winner.


### Run 2 / Global Cycle 96 / Turn 15 — Stage 8 claim intake disposition

- **Disposition:** NO_NEW_CLAIM. This bounded architecture-adaptation turn reuses the already certified OW2-KNOW-013 and the existing Stage 4–7 artifacts; no new external source or independent evidence was ingested.
- **Scope checked:** OW2-PAIR-001.f matching-objective comparison boundary, adversarial findings A1–A8, dialectic synthesis, and claim certification.
- **Status:** Existing claims remain DERIVATION / SYNTHESIS / STATIC_REVIEW as previously recorded; UNPROMOTED. No new evidence, objective selection, production transfer, or empirical claim is asserted.
- **Next:** Await user selection of the Stage 8 architecture-adaptation approach before drafting its design specification.

### Run 2 / Global Cycle 96 / Turn 19 — Stage 8 claim-intake disposition

- **Disposition:** NO_NEW_CLAIM. The bounded task was to translate the already user-approved architecture design into an implementation plan; no new scientific, mathematical, external-literature, or empirical claim was introduced.
- **Existing claim:** OW2-KNOW-013 remains QUALIFIED for synthetic objective divergence only; DERIVATION + SYNTHESIS; UNPROMOTED / NO_EMPIRICAL_VALIDATION.
- **Adaptation:** ADAPT-OW2-018 records the user-approved oracle-local MatchingGraphInputBoundary; plan-only, implementation not started.
- **Artifact:** docs/superpowers/plans/2026-12-15-matching-graph-input-boundary.md; exact readback blob b08e9df810adddb0102205391df91a8615fa799d.


### Run 2 / Global Cycle 96 / Turn 20 — Stage 8 plan-review disposition

- **Disposition:** NO_NEW_CLAIM. This turn corrected implementation-plan inconsistencies against existing adversarial finding A1 and the already certified objective/tie contract; no new scientific, mathematical, external, or empirical claim was introduced.
- **Correction:** Exact threshold domain is 0 < tau <= 1 with Fraction-only input; canonical representative ties use stable IDs only and must not add hidden cardinality to MT. Objective optimum, optimal matching multiplicity, selected representative, and unmatched IDs remain distinct outputs.
- **Artifact:** `docs/superpowers/plans/2026-12-15-matching-graph-input-boundary.md`; exact fetchback blob ab0d597b620a5126808423bf6b9a7fb0ec8424c8.
- **Existing claim:** OW2-KNOW-013 remains QUALIFIED / UNPROMOTED / NO_EMPIRICAL_VALIDATION. No objective winner or production transfer.


### OW2-KNOW-014 — Exhaustive partial-matching enumeration has a rapidly growing worst-case search space

- **Origin:** Run 2 / Global Cycle 96 / Turn 21; OW2-PAIR-001.f Stage 8 adjacent mathematical review.
- **Claim:** For a complete bipartite graph with p prediction vertices and t truth vertices, the number of possible one-to-one partial matchings, including the empty matching, is M(p,t)=Σ[k=0..min(p,t)] C(p,k)C(t,k)k!. For balanced n×n graphs, this gives 13,327 matchings at 6×6, 130,922 at 7×7, and 1,441,729 at 8×8. Thus a 6×6 vertex cap bounds the exhaustive oracle's output set for dense worst-case fixtures, but the count is not a runtime or memory guarantee.
- **Evidence class:** DERIVATION + STATIC_REVIEW; not empirical.
- **Method:** Count a size-k matching by choosing k prediction vertices, choosing k truth vertices, and choosing one of k! bijections. Independently evaluated the finite sums using arbitrary-precision integer arithmetic. Inspected the fetched oracle implementation: its all_matchings routine enumerates every one-to-one partial matching, including the empty matching, and materializes the complete result list.
- **Exact results:** M(6,6)=13,327; M(7,7)=130,922; M(8,8)=1,441,729. The 6×6 count includes the empty matching. A sparse graph may have fewer feasible matchings; these values are complete-graph upper bounds for the stated vertex counts.
- **Assumptions:** Each prediction and truth may be unmatched or appear in at most one pair; no extra solver pruning, branch bound, or memoization changes the enumeration path. Counts describe completed matching candidates, not recursive-call count or measured memory.
- **Counterevidence / limitations:** The 6×6 cutoff is a design choice, not a mathematically unique threshold. A sparse graph larger than 6×6 may still be easy, while a dense 6×6 graph still incurs Python allocation and traversal overhead. No runtime, peak-memory, latency, or scaling benchmark was run. The formula does not establish that 13,327 candidates are safe on every target environment.
- **Falsifiers:** The oracle's matching semantics differ from the stated partial one-to-one definition; an implementation path prunes or duplicates candidate matchings; or independent exact enumeration contradicts the formula/counts.
- **I/P/V/E:** I=fetched modules/overwatch-2/experiments/verify_matching_objectives.py blob 2ad16cb9260ecb20db1be24fc0673c407841046d; P=closed-form combinatorial derivation; V=arbitrary-precision exact integer evaluation of the finite sums; E=no new external source.
- **Module implication:** A pre-enumeration size guard is justified for this exhaustive synthetic oracle. Treat 6×6 only as a provisional oracle-input cap; fail closed rather than truncate. Keep it separate from production matcher limits. If broader fixtures are later required, evaluate a separately bounded search budget or a polynomial-time assignment implementation rather than silently raising the cap.
- **Adaptation tests:** No code or tests changed or run. The exact-count derivation is reproducible from the displayed finite-sum formula; runtime suitability remains NOT_MEASURED.
- **Status:** DERIVED / STATICALLY_REVIEWED / UNPROMOTED / NO_EMPIRICAL_VALIDATION.


## Run 2 / Global Cycle 96 / Turn 24 — NO_NEW_CLAIM

- **Reason:** This turn reconciled existing .a→.b→.c→.d→.e artifact lineage and historical synthetic CI evidence. It introduced no new scientific, mathematical, or empirical claim.
- **Evidence class:** Repository traceability / static inspection.
- **Disposition:** No new claim record; existing OW2-KNOW-013 and OW2-KNOW-014 remain unchanged and unpromoted.


## Run 2 / Global Cycle 96 / Turn 25 — OW2-KNOW-013 promotion review

- **Disposition:** DEFERRED_WITH_GAPS; UNPROMOTED. No new claim introduced.
- **Scope assessed:** SYNTHETIC_MODEL_ONLY — objective non-equivalence on the stated thresholded synthetic fixture; no OW2 event-identity truth, metric-policy winner, product utility, or production transfer.
- **Gate finding:** The mathematical fixture and bounded synthesis are inspectable, but exact execution of committed oracle blob `2ad16cb9260ecb20db1be24fc0673c407841046d` remains NOT_RUN. The 5/5 equivalent-oracle result is not a substitute. Raw committed-run output, exact-revision reproducibility, and complete adversarial/tie/threshold fixture coverage are missing.
- **Counterevidence/falsifiers:** Existing certification records incorrect IoU/interval arithmetic, changed admissible graph, inconsistent objective implementations, independent annotation policy, and contradictory exact-oracle execution as falsifiers. Input/tie/partition/threshold contract gaps remain.
- **Promotion:** No promoted-ledger entry. OW2-KNOW-013 remains DERIVATION + SYNTHESIS / QUALIFIED FOR BOUNDED SYNTHETIC REASONING / UNPROMOTED / NO_EMPIRICAL_VALIDATION.
- **No new code, tests, CI, benchmark, real data, or production evaluator changes.**


## Run 2 / Global Cycle 99 / Overwatch Module Cycle 97 / Turn 1 — NO_NEW_CLAIM

- **Disposition:** NO_NEW_CLAIM. This was state extraction, blocker preflight, and task claiming for OW2-PAIR-001.e; no new scientific, mathematical, external-literature, or empirical proposition was introduced.
- **Repository facts reviewed:** `group_temporal_observations` invokes `audit_semantic_status`; the semantic audit invokes the provenance validator and source-group audit. This is a static implementation observation, not an independent scientific claim.
- **Evidence class:** OBSERVATION / STATIC_REVIEW.
- **Status:** Existing OW2-KNOW-013 and OW2-KNOW-014 remain unchanged and unpromoted. No promoted-claims ledger change.
- **Next:** Stage 2 orthogonal concept research for the f3/f4 combined integration boundary.


### OW2-KNOW-015 — Visual similarity leakage is a distinct relation from source identity and annotation truth

- **Origin:** Run 2 / Global Cycle 99 / Overwatch Module Cycle 97 / Turn 2; OW2-PAIR-001.e; Stage 2 orthogonal concept research.
- **Claim:** For visual datasets, leakage assessment should distinguish exact identity from near-duplicate similarity, and should record similarity as a provenance-bearing candidate relation rather than silently equating it with source-group identity, event identity, or label truth. This follows from the source's separate hard/soft leakage definitions and its finding that image overlap can affect evaluation in different directions depending on label agreement.
- **Source:** Patrick Ramos, Ryan Ramos, and Noa Garcia, “Data Leakage in Visual Datasets,” ICCV 2025 Workshop Findings; CVF open-access accepted-version PDF, https://openaccess.thecvf.com/content/ICCV2025W/Findings/papers/Ramos_Data_Leakage_in_Visual_Datasets_ICCVW_2025_paper.pdf. Full text inspected; see §§3–4, 6–7. Evidence class EXTERNAL.
- **Method:** Full-text conceptual review; mapped modality/coverage/degree taxonomy to f3 source-group and annotation admission, then to f4 temporal grouping. No local replication or OW2 dataset access.
- **Scope:** Structural design guidance for future visual near-duplicate candidate metadata; not an OW2 empirical result and not part of current f3/f4 implementation.
- **Assumptions:** A future visual similarity detector can produce reproducible method/revision/score metadata. It is not assumed to be accurate on OW2 imagery.
- **Uncertainty / counterevidence:** Similar-looking frames may be separate events or repeated frames from one event; similarity can be false positive or false negative. Encoder and thresholds are domain-dependent. The source does not establish OW2 event identity or label truth.
- **Falsifiers:** Any implementation allows an unreviewed similarity candidate to change source-group/split membership, semantic admission, or event identity; or loses the similarity evidence/provenance when passing through f4.
- **I/P/V/E:** I=source §§3–4, 6–7; P=separation of identity, similarity, source lineage, and label semantics; V=NOT_RUN; E=full-text external paper.
- **Module implication:** Preserve exact-hash/group/semantic checks as distinct gates. If adopted later, perceptual similarity should be advisory and auditable, never an automatic merge or label upgrade.
- **Adaptation:** ADAPT-OW2-020; PROPOSED, NOT_IMPLEMENTED, NOT_TESTED, NOT_PROMOTED. Candidate schema and synthetic boundary tests require a separate task.
- **Acceptance tests (future):** candidate relation survives f3→f4 composition; cannot alter source-group/split IDs or positive label status; carries method revision/score/threshold/evidence; uncertain/unknown candidate abstains; input permutation does not change relation identity.
- **Status:** UNPROMOTED; literature-derived design claim only; no empirical OW2 validation.


### OW2-KNOW-016 — Perceptual-neighbor candidates must remain a non-authoritative relation

- **Origin:** Run 2 / Global Cycle 100 / Overwatch Module Cycle 98 / Turn 1; OW2-PAIR-001.e; Stage 3 formal decomposition.
- **Claim:** A visual similarity candidate should be represented as a provenance-bearing relation between immutable asset IDs, with method/revision, score semantics, threshold policy, transform assumptions, evidence pointer, and explicit review state. It must not itself alter source-group/split identity, annotation admission, temporal coordinates, or event identity.
- **Evidence class:** DERIVATION, informed by EXTERNAL OW2-KNOW-015 and OBSERVATION of the existing composed f3/f4 call path.
- **Formal artifact:** `modules/overwatch-2/research/OW2-PAIR-001-E-STAGE3-RELATION-CONTRACT.md`.
- **Assumptions:** Asset IDs are immutable and existing source-group/split/semantic audits remain authoritative. Scores are only interpretable under their declared method/revision and score direction.
- **Uncertainty:** The utility, detector accuracy, suitable score calibration, thresholds, storage costs, and review burden on OW2 assets are unknown.
- **Falsifiers:** Candidate metadata changes f3 admission, source-group/split identity, labels, f4 temporal grouping, or event identity; or candidate provenance is lost through composition.
- **I/P/V/E:** I=Stage 2 full-text leakage research + static call-path review; P=typed non-authoritative relation; V=NOT_RUN; E=DERIVATION + EXTERNAL + OBSERVATION.
- **Adaptation:** ADAPT-OW2-021; proposed schema/invariants only, not implemented or promoted.
- **Future synthetic tests:** canonical pair ordering; no self-edge; unknown/non-finite abstention; method-revision isolation; review transition provenance; split/group non-mutation; f3→f4 metadata preservation; no temporal/event inference.
- **Status:** UNPROMOTED; design-only; no empirical OW2 validation.


### OW2-KNOW-017 — Candidate-relation verification requires explicit noninterference oracles

- **Origin:** Run 2 / Global Cycle 101 / Turn 1; OW2-PAIR-001.e; Stage 4 verification planning.
- **Claim:** A provenance-bearing perceptual-neighbor candidate relation can be tested as an additive diagnostic without expanding the f3/f4 acceptance authority only when its acceptance tests compare authoritative pipeline outputs before and after candidate attachment/removal and separately assert that candidate edges cannot affect admission, source groups, splits, labels, temporal grouping, or event identity.
- **Evidence class:** DERIVATION + OBSERVATION / STATIC_REVIEW.
- **Repository basis:** The canonical checklist defines .e as combined f3/f4 adversarial tests for leakage, duplicates, missing labels, ordering, boundaries, and abstention. Historical .e checkpoint records ten cases and a successful 95-test CI run, but the exact historical .e test file was not available at the checked current branch paths during this turn. The canonical .a–.g focus pair remains open conjunctively.
- **Method:** Reconciled WORK_CHECKLIST.md, TASK_HANDOFF.md, Stage 3 relation contract, and recorded historical .e checkpoint. Designed 14 additive candidate-specific adversarial cases and nine pair-level invariants; no fixture was executed.
- **Assumptions:** Existing provenance/source-group/semantic validators remain f3 admission authorities; f4 remains governed by its validated temporal-coordinate contract; asset identifiers are immutable.
- **Uncertainty / counterevidence:** Historical test coverage may overlap some proposed cases; exact current source wiring and artifact availability remain unverified. A future API may not expose candidate metadata at all, in which case a sidecar/report-only test boundary may be preferable.
- **Falsifiers:** Candidate attachment/removal changes any authoritative f3/f4 output; exact current .e artifact already enforces the full noninterference matrix with equivalent or stronger assertions; or a separately approved authority contract changes the boundaries.
- **I/P/V/E:** I=WORK_CHECKLIST.md, TASK_HANDOFF.md, Stage 3 relation contract, historical CI checkpoint; P=scope reconciliation plus noninterference matrix; V=NOT_RUN; E=static repository observation + derivation.
- **Module implication:** Preserve the historical .e scope; add only missing candidate-specific noninterference cases after exact current test-artifact reconciliation. Do not mark .e or the .a–.g pair complete from this plan.
- **Adaptation:** ADAPT-OW2-022; proposed test-only noninterference oracle and minimal additive candidate-relation coverage; NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- **Status:** UNPROMOTED; design/verification planning only; no empirical OW2 validation.


### OW2-KNOW-018 — Canonical feature records should separate source evidence, model inputs, targets, and algorithm results

- **Origin:** Run 2 / Global Cycle 101 / Turn 2; user-directed shift to one feature at a time and a common algorithm-facing I/O layer.
- **Claim:** A reusable feature translation layer should represent source observations, normalized feature inputs, supervised targets/labels, and algorithm outputs as distinct versioned records. Keeping targets separate from inference inputs and preserving source/group/split provenance makes the interface reusable across algorithms while providing explicit controls against label leakage and unsupported semantic coercion.
- **Evidence class:** DEFINITION + DERIVATION; STATIC_REVIEW.
- **Basis:** Existing module contracts require source adapters to remain separate from normalized domain models, preserve provenance, distinguish unknown values, and avoid fabricated fields. The new shared operating standard formalizes these constraints as a cross-module feature I/O contract.
- **Method:** Reconciled current module instructions and existing normalized event/command boundaries; drafted canonical feature/result envelopes, translation pipeline, train/evaluation separation, schema evolution, and Colab evidence requirements. No code/schema validator or training run executed.
- **Assumptions:** Feature-specific semantics can be mapped to a shared envelope without erasing domain distinctions; stable opaque record IDs and immutable evidence references can be provided by each module.
- **Uncertainty / counterevidence:** A generic envelope can become over-generalized or create unnecessary runtime transformations. Some features may be better represented by a smaller typed schema or direct compile-time adapter. The proposal is not yet a machine-validated JSON Schema.
- **Falsifiers:** The shared record requires lossy or ambiguous mappings for a representative feature; the envelope forces meaningless null fields or runtime overhead; or separate target/provenance channels cannot be maintained without changing existing feature semantics.
- **I/P/V/E:** I=current module architecture requirements and user instruction; P=canonical input/result envelope and adapter boundary; V=NOT_RUN; E=definition/derivation/static review.
- **Module implication:** First active feature becomes the Canonical Feature I/O Contract and one representative translation adapter. Apply it to other modules only after validating that representative adapter.
- **Adaptation:** ADAPT-OW2-023 PROPOSED; implement a minimal machine-validatable schema and one representative adapter, then validate round-trip semantics and target/input isolation.
- **Status:** UNPROMOTED; design only; no empirical, model, Colab, or runtime validation.

### OW2-KNOW-019 — Dataset metadata interoperability and algorithm-facing feature I/O are separate contracts

- **Origin:** Run 2 / Global Cycle 102 / Overwatch Module Cycle 101 / Turn 3; CANONICAL-FEATURE-IO-001 Stage 2 orthogonal research.
- **Claim:** A portable ML dataset manifest and an algorithm-facing per-record feature/result contract solve related but distinct problems. Croissant 1.1 can describe dataset metadata, resources, RecordSets/Fields, semantic labels/splits, provenance, and usage-policy references; a project still needs its own versioned canonical feature record, explicit allowlisted algorithm-input projection, separate target channel, and canonical result record. Croissant should therefore be evaluated as an outer manifest/interchange layer, not silently treated as the model's runtime input or result schema.
- **External provenance:** Akhtar et al., “Croissant: A Metadata Format for ML-Ready Datasets,” arXiv:2403.19546 (2024-03-28), NeurIPS 2024 Datasets and Benchmarks Track, DOI 10.52202/079017-2610; complete paper inspected. Current Croissant 1.1 specification published 2026-01-29; official specification and MLCommons 2026-02-12 overview inspected.
- **Evidence class:** EXTERNAL + DERIVATION; STATIC_REVIEW.
- **Method:** Read the full paper and current v1.1 specification; mapped dataset metadata/resource/structure/semantic layers, RecordSet/Field typing, labels, splits, PROV-O provenance, and DUO/ODRL usage-policy references to the project's proposed source→normalizer→canonical record→algorithm adapter→result pipeline.
- **Assumptions:** A representative feature can be expressed as a typed canonical record without losing its domain semantics; dataset-level metadata can remain separate from per-record algorithm projections; stable source/group IDs and immutable evidence references can be provided by the source adapter.
- **Counterevidence / limitations:** Croissant is not a universal model tensor API, result schema, target-leakage guard, group-split validator, or permission oracle. The paper's preliminary user study involved 10 datasets, nine volunteers, and 30 metadata annotations; it does not establish model accuracy, target isolation, all-framework runtime equivalence, or Overwatch transfer. Croissant 1.1 provenance describes supplied lineage but does not authenticate it.
- **Falsifiers:** The outer-manifest/inner-record split duplicates or contradicts authoritative metadata; the representative feature cannot be mapped without loss; target and inference-input projections cannot be separated; group/split lineage cannot be preserved; or the adapter requires an unnecessary runtime hop with measurable cost and no compensating benefit.
- **I/P/V/E:** I=full NeurIPS paper + Croissant 1.1 specification and MLCommons overview; P=two-level manifest/record/adapter/result separation; V=NOT_RUN; E=EXTERNAL + DERIVATION + STATIC_REVIEW.
- **Module implication:** Keep the existing canonical feature I/O standard as the project-owned per-record contract. Evaluate a Croissant 1.1 dataset manifest as an optional import/export boundary. The algorithm adapter must select inputs by explicit field allowlist and must not serialize targets into inference input.
- **Adaptation tests:** Later stages should test manifest conformance/version rejection, field/reference resolution, source-to-record mapping, target noninterference, separate train/inference projections, group-disjoint splits, explicit unit/time transforms, unknown-field handling, deterministic adapters, result-to-input digest linkage, and multidimensional dtype/shape preservation. No tests created or run this turn.
- **Adaptation:** ADAPT-OW2-024 PROPOSED; no implementation, tests, CI, Colab, training, or promotion.
- **Status:** UNPROMOTED; external standard review and project derivation only.


### OW2-KNOW-020 — Canonical feature I/O requires four typed boundaries and two independent leakage invariants

- **Origin:** Run 2 / Global Cycle 103 / Overwatch Module Cycle 102 / Turn 4; CANONICAL-FEATURE-IO-001 Stage 3 mathematical decomposition.
- **Claim:** A robust canonical feature I/O design must distinguish (1) dataset manifest, (2) per-record canonical feature instance, (3) algorithm-specific input projection with a separate training-target channel, and (4) canonical result. Two independently testable invariants are required: target noninterference (target-only changes cannot alter inference projection) and dependency-component split closure (records connected by any declared leakage dependency must remain in one split). Learned transforms must be fitted on TRAIN only and frozen for validation/test. Result records must bind to the exact input and algorithm/adapter/config/runtime identity.
- **External basis:** Akhtar et al., Croissant/NeurIPS 2024 (outer manifest boundary); scikit-learn official “Common pitfalls and recommended practices,” Sections 12.1–12.3 (consistent transforms, split-before-fit, no test fitting, RNG caveats).
- **Derivation:** Typed contract decomposition and invariants I-1 through I-7 in `research/CANONICAL-FEATURE-IO-STAGE3-FORMAL-DECOMPOSITION-2026-12-15.md`.
- **Evidence class:** EXTERNAL + DERIVATION; STATIC_REVIEW. No code, tests, CI, real dataset, or model execution.
- **Assumptions:** Stable dependency IDs can be established; a canonical serializer can be pinned; one representative feature can be projected without semantic loss.
- **Falsifiers:** target-only changes alter inference payload; dependency-linked records cross splits; learned transforms consume validation/test data; or the typed boundaries require lossy/ambiguous mappings or unnecessary runtime hops.
- **Status:** UNPROMOTED; design/derivation only.
- **Adaptation:** ADAPT-OW2-025 PROPOSED; adversarial review before implementation.


### OW2-KNOW-021 — Synthetic reference-oracle checks operationalize selected canonical I/O invariants, but do not validate a production implementation

- **Origin:** Run 2 / Global Cycle 103 / Overwatch Module Cycle 102 / Turn 5; CANONICAL-FEATURE-IO-001 Stage 4 technical verification.
- **Claim:** A small deterministic test-only reference oracle can exercise selected canonical feature I/O invariants with hand-authored synthetic records: explicit allowlisted projection and target noninterference; transitive dependency-component split closure and unknown-dependency abstention; train-only fitting; stable Field-ID mapping; explicit versioned unit conversion; distinct unknown/ambiguous/missing/rejected label states; canonical digest stability; and result binding to input/config/runtime identity.
- **Observed synthetic result:** 14/14 tests failed against an intentionally unimplemented oracle stub (RED); 14/14 passed against the completed reference oracle (GREEN). Two injected regressions—target leakage and fitting across all splits—were detected by their targeted tests.
- **Evidence class:** SIMULATION + DERIVATION; local synthetic reference-oracle execution. Exact code and raw outputs are retained in the Stage 4 research artifacts.
- **Scope limitation:** This verifies only the test-only reference oracle against the selected synthetic expectations. It does not validate a machine schema, future production implementation, actual dataset leakage safety, dependency identity completeness/authenticity, source provenance, model quality, runtime reproducibility, Overwatch transfer, or usage permission.
- **Assumptions:** The selected synthetic records are adequate to exercise the named invariants; their expected values were derived independently from the reference functions.
- **Falsifiers / next checks:** Nested target metadata leaks into the projection; a transitive or omitted dependency edge allows cross-split records; a transform reads validation/test values; a mapping is guessed by name or loses type/unit/shape; unknown states collapse; or result identity omits an input/algorithm/adapter/config/runtime component.
- **Status:** UNPROMOTED; Stage 4 synthetic verification only.
- **Adaptation:** ADAPT-OW2-026 PROPOSED; carry the checked behaviors into a later implementation acceptance suite only after the actual schema and adapter exist.

### OW2-KNOW-022 — Stage 4 reference oracle leaves material false-certification gaps

- Origin: Run 2 / Global Cycle 104 / Overwatch Module Cycle 103 / Turn 1; CANONICAL-FEATURE-IO-001 Stage 5.
- Claim: The 14-case Stage 4 test-only oracle is a useful partial verification seed but cannot certify the canonical I/O contract. Static inspection identifies false-certification paths: empty dependency lists are accepted as known independence without completeness evidence; arbitrary same-valued split strings pass without a declared split enum; manifest Field-ID mappings omit semantic-type/version consistency; label-state/value eligibility is unchecked; and result lineage omits model/code/dataset/environment/output identity.
- Provenance: Stage 3 formal decomposition blob 4a655a2ba7a110e8c89437c190c23e4fefc4ff7f; Stage 4 oracle blob 2e38f5513e916e544c5b1b42d27ec557e38d435b; tests blob a4008a9427b817ccd05d8535711bbd972cbde596; Stage 5 review blob 59f7b743380567cb89d6d0da4033cbe2b09eb8cf.
- Method/evidence: OBSERVATION + DERIVATION; static source/test inspection. No tests executed this turn.
- Assumptions: Current test-only oracle is representative of the intended minimum contract; future implementation can expose dependency coverage and artifact identities explicitly.
- Counterevidence/limits: These are design coverage gaps and possible false-certification paths, not observed production failures. Stage 4 tests did detect two targeted mutants within their narrow test model.
- Falsifiers: Future schema/adapter validates dependency completeness, split enums/provenance, manifest type/version consistency, label-state/value eligibility, and complete artifact lineage; adversarial tests fail closed on each case.
- I/P/V/E: I=exact repository artifacts; P=static review of 170-line oracle and 112-line tests; V=NOT_RUN; E=OBSERVATION + DERIVATION.
- Module implication: Extend the implementation acceptance suite before feature closure; keep schema/adapter implementation separate from this reference oracle.
- Status: UNPROMOTED. Adaptation ADAPT-OW2-027 PROPOSED; no implementation or promotion.

### OW2-KNOW-023 — Representability and model eligibility must be separate typed boundaries

- Origin: Run 2 / Global Cycle 105 / Overwatch Module Cycle 104 / Turn 1; CANONICAL-FEATURE-IO-001 Stage 6 dialectic synthesis.
- Claim: A robust canonical feature I/O pipeline can preserve safely parsed incomplete observations for audit without weakening training/evaluation validation, provided audit-only and model-eligible records are structurally separated and eligibility advances monotonically only on explicit evidence. Strict fail-closed behavior governs model-facing transitions; permissive partial acceptance is limited to non-model audit/display use.
- Derivation: Stage 3 typed contract decomposition; Stage 5 false-certification counterexamples; Single-Feature I/O Standard v0.1. Full decision table and falsifiers are in research/CANONICAL-FEATURE-IO-STAGE6-DIALECTIC-SYNTHESIS-2026-12-15.md.
- Evidence: DERIVATION + SYNTHESIS; repository artifact review. No external empirical claim, code execution, tests, CI, or production validation.
- Assumptions: Distinct record variants/API boundaries can be enforced; audit consumers remain separated from model-facing consumers; provenance/coverage status is representable.
- Counterevidence: Untyped adapter paths, forgeable eligibility flags, silent upgrades, or duplicate state without enforceable boundaries invalidate the claim.
- Falsifiers: Partial audit record reaches inference/training without validated conversion; unknown dependency coverage is certified safe; invalid label states become targets; undeclared splits pass; target-only mutation changes inference projection; eligibility upgrades lack evidence; or typed separation creates unjustified semantic loss/overhead.
- I/P/V/E: I=Stage 3, Stage 5, operating standard, blocker register; P=dialectic comparison and typed-boundary derivation; V=NOT_RUN; E=DERIVATION + SYNTHESIS.
- Module implication: Use permissive audit preservation and strict typed eligibility gates; do not implement yet.
- Status: UNPROMOTED; Stage 7 certification is next.

### OW2-KNOW-023 — Stage 7 certification addendum

- **Certification artifact:** `research/CANONICAL-FEATURE-IO-STAGE7-CLAIM-CERTIFICATION-2026-12-15.md`.
- **Disposition:** CERTIFIED FOR BOUNDED DESIGN USE ONLY AFTER NARROWING; UNPROMOTED.
- **Narrowed invariant:** Distinguish audit-retained records from model-facing records; enforce explicit purpose-specific admission at every model-facing boundary; eligibility grants and revocations require evidence and audit history.
- **Corrections:** Train/evaluation eligibility are purpose-specific branches, not mandatory sequential states. Eligibility may be revoked when prerequisites are invalidated; transition history, not eligibility level, is append-only. Distinct nominal types are one implementation option, not universally required.
- **Claim class:** DERIVATION + SYNTHESIS. Provenance is repository artifacts and static logical review; no empirical validation.
- **Promotion:** NOT_READY; promoted ledger unchanged.
- **Turn claim count:** One existing claim assessed; NO_NEW_CLAIM.

### OW2-KNOW-023 — Stage 8 architecture adaptation disposition

- **Origin:** Run 2 / Global Cycle 107 / Overwatch Module Cycle 106 / Turn 1; CANONICAL-FEATURE-IO-001 Stage 8.
- **Existing claim assessed:** OW2-KNOW-023; bounded design certification from Stage 7 retained. **New claim:** NO_NEW_CLAIM.
- **Adaptation:** ADAPT-OW2-028 refined as a boundary-local, purpose-bound admission capability/view over one immutable canonical audit record. Feature/inference, training, and evaluation remain separate purposes. The proof is bound to record digest, purpose, policy/schema version, evidence references, and eligibility revision; adapter use rejects stale/revoked proofs.
- **Key design constraint:** one canonical record remains authoritative; no mandatory five-state linear chain, duplicated full record, middleware hop, or new runtime service. Audit/display remains read-only. Eligibility may be revoked; transition history is append-only.
- **Evidence:** DERIVATION + DESIGN_SYNTHESIS; static repository review. No implementation, tests, CI, benchmark, real data, training, or empirical transfer.
- **Assumptions/open issue:** the eventual language must support a non-forgeable proof construction path, and the adapter must obtain an authoritative current revocation/evidence view. If this requires a network hop or duplicated cache, compare against sealed immutable variants before implementation.
- **Falsifiers:** proof forgery/reuse across purposes or records; stale proof accepted after revocation; audit record reaches model adapter without admission; target-only changes inference projection; extra runtime hop/copy without measurable justification.
- **Status:** UNPROMOTED. ADAPT-OW2-028 remains PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.

### CANONICAL-FEATURE-IO-001 — Stage 9 persistence audit disposition

- **Origin:** Run 2 / Global Cycle 108 / Overwatch Module Cycle 107 / Turn 1.
- **New claim:** NO_NEW_CLAIM.
- **Review scope:** Exact branch persistence of Stage 8 artifacts; queue/handoff/checklist/ledger consistency; recursive structural checklist integrity. No external literature or empirical search was conducted because this turn assessed no new scientific claim.
- **Existing claim/adaptation:** OW2-KNOW-023 remains bounded-design certified but UNPROMOTED. ADAPT-OW2-028 remains PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- **Evidence:** Exact GitHub fetchback of Stage 8 artifact and ledgers plus static structural checklist audit. No semantic or empirical feature acceptance inferred.
- **Status:** Stage 9 persistence audit complete; current nine-stage design/persistence run closed. Production schema/adapter remains unimplemented and separately gated.

### OW2-KNOW-024 — Public asset eligibility requires conjunctive, component-level rights evidence

- **Origin:** Run 2 / Global Cycle 109 / Overwatch Module Cycle 108 / Turn 2; TASK-OW2-SRC-005 Stage 2.
- **Claim:** A public dataset/model listing or a single displayed license is insufficient to establish eligibility for a proposed reuse purpose. Evaluate the exact asset revision and each component (code, model, annotations, underlying media, database contents) against license scope, licensor authority, platform access rules, privacy/publicity constraints, retention, and intended purpose. A critical UNKNOWN must remain UNKNOWN and cannot be promoted to an affirmative use authorization.
- **Evidence:** EXTERNAL + DERIVATION. OW2-SRC-048 dataset card distinguishes CC BY 4.0 annotations from Blizzard-owned imagery and discloses unredacted gamertags; OW2-SRC-050..053 display Roboflow project licenses while current Roboflow terms separately regulate uploader authority and platform access; OW2-SRC-055 MIT file does not expressly license the separately linked dataset; OW2-SRC-056 has no inspected root license or README license grant; OW2-SRC-069 documents default copyright absent a license.
- **Structural derivation:** Asset/purpose eligibility is a conjunction of identity/version, component license, source-rights authority, platform access, privacy/publicity, retention, and purpose constraints. Unknown is not equivalent to true. This is a research-control model, not a legal conclusion.
- **Assumptions:** Source pages and platform terms retrieved on 2026-12-16 are accurate for the observed revisions; no hidden license, separate agreement, permission, or statutory exception was established.
- **Counterevidence/alternatives:** One comprehensive license or rights instrument may cover all relevant components and purposes; separate checks are an audit structure, not a claim that each always requires a separate document.
- **Falsifiers:** An asset marked eligible while a critical component/authority/access/privacy/retention field is UNKNOWN; an undiscovered rights layer that materially restricts use; or a complete verified grant showing the conjunctive checks add no independent condition.
- **Limits:** No binary acquisition, sample inspection, annotation truth review, training, model inference, redistribution, or legal opinion. No Overwatch publisher authorization is inferred.
- **I/P/V/E:** I=primary platform terms, asset cards, GitHub README/LICENSE blobs, source register; P=source-by-source rights-layer comparison; V=NOT_RUN; E=EXTERNAL + DERIVATION.
- **Status:** UNPROMOTED. Adaptation ADAPT-OW2-029 PROPOSED; no implementation or promotion.


## OW2-KNOW-025 — Purpose-scoped three-valued eligibility decomposition

- **Claim:** Asset/purpose eligibility should be represented as a component-aware conjunction over TRUE/FALSE/UNKNOWN predicates; only aggregate TRUE satisfies an operational eligibility gate, while FALSE and UNKNOWN remain distinguishable in the audit record.
- **Class:** DERIVATION.
- **Origin:** TASK-OW2-SRC-005 Stage 3; derived from the component/purpose evidence dimensions identified in Stage 2 and strong Kleene three-valued conjunction.
- **Scope:** Static eligibility reasoning for inventoried external assets and specifically named purposes. Not a legal conclusion and not a grant of permission.
- **Derivation:** For finite predicate set P, aggregate E(P)=T iff all predicates are T; E(P)=F iff any predicate is F; otherwise E(P)=U. A missing/uncertain predicate must not be coerced to T. Seven atomic predicates yield 3^7=2,187 combinations for exhaustive synthetic truth-table testing.
- **Assumptions:** Atomic evidence values are correctly assigned; component applicability is explicitly recorded; source evidence freshness/revocation is tracked.
- **Counterevidence / limitations:** The logic does not establish the truth of any license, authority, privacy, retention, or platform-policy predicate. It cannot resolve legal ambiguity or uploader authority.
- **Falsifiers:** A counterexample to the truth table, unknown-to-true promotion, component/purpose rights transfer, or failure to recompute after evidence revocation.
- **Module implication:** Use a purpose- and component-scoped eligibility record; permit any asset operation only when the aggregate result is TRUE.
- **Adaptation:** ADAPT-OW2-030; PROPOSED; NOT_IMPLEMENTED; NOT_TESTED; NOT_PROMOTED.
- **Verification:** No executable tests run in Stage 3. Stage 4 will implement a pure synthetic oracle over all 2,187 combinations.
- **Status:** UNPROMOTED; no empirical validation; no asset use authorized.


### Run 2 / Global Cycle 113 / Overwatch Module Cycle 112 / Turn 1 — NO_NEW_CLAIM
- Scope: implemented Stage 7 primitive hardening selected by OW2-KNOW-025/ADAPT-OW2-030; no new external or scientific claim was established.
- Evidence: five new tests failed against the previous implementation (2 failures, 1 error); after implementation, 12/12 tests passed, including 2,187 exhaustive T/F/U combinations.
- Limits: synthetic software behavior only; no real asset, rights, evidence truth, or authorization conclusion. OW2-KNOW-025 remains UNPROMOTED; ADAPT-OW2-030 remains PROPOSED / NOT_PROMOTED.


### Run 2 / Global Cycle 114 / Overwatch Module Cycle 113 / Turn 1 — NO_NEW_CLAIM
- Scope: Stage 8 typed-envelope implementation and isolated synthetic regression verification, using only the already selected OW2-KNOW-025 / ADAPT-OW2-030 design. No new external source or scientific claim was established.
- Evidence: TDD red phase observed 13 failing tests while the adapter was absent; two later malformed-input tests also failed against the first implementation. Final isolated suite: 27/27 passing, including 15 envelope tests and 2,187 primitive truth-table combinations; py_compile passed.
- Limits: synthetic software behavior only. No evidence truth, legal rights, asset eligibility, or authorization was established. OW2-KNOW-025 remains UNPROMOTED; ADAPT-OW2-030 remains NOT_PROMOTED.

### Run 2 / Global Cycle 114 / Overwatch Module Cycle 113 / Turn 1 — Stage 7 claim-certification supplement

- **Existing claim:** OW2-KNOW-025; DERIVATION; certified for synthetic-logic scope only; remains UNPROMOTED.
- **Artifact:** `research/OW2-SRC-005-STAGE7-CLAIM-CERTIFICATION-2026-12-16.md`; exact blob `2c93b65d58a4e1166310891233bedd742815f755`.
- **Evidence:** exact primitive/test Git blobs reproduced; 12/12 tests passed, including 2,187 combinations; py_compile passed. This certifies the pure logic primitive only, not completeness of a purpose-bound asset decision.
- **No new claim:** this is a supplemental certification record for OW2-KNOW-025, not an additional scientific claim.

### Run 2 / Global Cycle 115 / Overwatch Module Cycle 114 / Turn 1 — NO_NEW_CLAIM

- **Scope:** Stage 9 adversarial review of the canonical typed envelope and persistence reconciliation. No new external source or scientific claim was established.
- **Artifact:** `research/OW2-SRC-005-STAGE9-ADVERSARIAL-REVIEW-2026-12-16.md`; exact fetchback to be recorded in the handoff.
- **Evidence:** OBSERVATION + DERIVATION from exact fetched Stage 3/5/6/8 artifacts and canonical Stage 8 code/tests. Stage 8's 27/27 test and py_compile results are reported by its artifact; they were not independently rerun in this Stage 9 turn.
- **Findings:** global predicate omission; missing predicate-to-evidence result traceability; caller-controlled policy/inventory substitution; timezone-naive timestamp acceptance; malformed UNKNOWN evidence_ref path; weak substitution test.
- **Limits:** no asset use, evidence-truth validation, rights determination, empirical transfer, training, production, or authorization. OW2-KNOW-025 remains UNPROMOTED; ADAPT-OW2-030 is NOT_PROMOTED.
- **Search scope:** no new external literature search; the review reused the Stage 2–8 source and design record.


### Run 3 / Global Cycle 116 / Overwatch Module Cycle 115 / Turn 1 — NO_NEW_CLAIM
- **Scope:** Stage 1 state extraction, current-blob reconciliation, and acceptance planning for TASK-OW2-SRC-005-REMEDIATION-001. No new external or scientific claim was established.
- **Artifact:** `research/OW2-SRC-005-REMEDIATION-STAGE1-PLAN-2026-12-16.md`.
- **Evidence:** STATIC_REVIEW of current adapter/test blobs `ad9c5583e9271ec6beb15ad5a02b279a2d253017` / `9615c34e30a5384f88ad08e41ac8657f1c302e61`; historical Stage 9 report reviewed against its earlier blob baseline.
- **Disposition:** F1/F2 remain open; F3 policy authenticity remains an external host trust boundary; F4/F5 have fixes in current source and require fresh exact-blob verification; F6 has stronger digest tests but retains a vacuous legacy test. OW2-KNOW-025 remains UNPROMOTED; ADAPT-OW2-030 remains NOT_PROMOTED.
- **Limits:** no code/tests/CI, real assets, private data, evidence-truth validation, rights determination, training, empirical transfer, production, or authorization.


### Run 3 / Global Cycle 117 / Overwatch Module Cycle 116 / Turn 1 — NO_NEW_SCIENTIFIC_CLAIM

- **Scope:** orthogonal concept research on trusted policy metadata, attestations, provenance, signer identity, and component-inventory completeness.
- **External observations:** TUF uses a separately provisioned root and role/threshold metadata to secure distribution and detect rollback/freeze/mix-and-match; in-toto binds authenticated statements to artifact subjects and passes extracted claims to a policy engine; SLSA provenance records build definition and builder/run details; Sigstore signatures bind an identity at a time but do not prove that the identity should be authorized; CycloneDX models component inventories and explicit composition completeness.
- **Sources:** TUF v1.0.37; in-toto Attestation Framework v1.2; SLSA Provenance v1.1; Sigstore threat model; CycloneDX v1.7. Full official references are recorded in the Stage 2 research artifact.
- **Limits:** these are software supply-chain standards and analogies. They do not prove media rights, evidence truth, source-owner authority, or actual inventory completeness. No trust root or authority owner was identified.
- **Evidence class:** EXTERNAL + DERIVATION. No empirical validation and no new scientific claim.
- **Disposition:** OW2-KNOW-025 UNPROMOTED; ADAPT-OW2-030 PARTIALLY_IMPLEMENTED / NOT_PROMOTED.


### Run 3 / Global Cycle 117 / Overwatch Module Cycle 116 / Turn 1 — Stage 2 source-version correction

- Existing disposition retained: NO_NEW_SCIENTIFIC_CLAIM. This is a bibliographic/current-version correction, not a new project claim.
- Correction: the Stage 2 research report and source summary initially cited SLSA Provenance v1.1. The current approved SLSA Build Provenance specification is v1.2; see OW2-SRC-073 and the appended correction in the Stage 2 research report.
- Source register additions: OW2-SRC-070..075 (TUF, DSSE, in-toto, SLSA v1.2, Sigstore, CycloneDX).
- Evidence class: EXTERNAL; official specification/version reconciliation. No code, tests, rights determination, or empirical validation.
- OW2-KNOW-025 remains UNPROMOTED; ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED.


### Run 3 / Global Cycle 121 / Overwatch Module Cycle 120 / Turn 1 — NO_NEW_CLAIM / deferred snapshot intake

- **Scope:** Reconciled the completed TASK-OW2-TEST-001-REPLAY-002 artifacts and selected the next handoff candidate, TASK-OW2-FEAT-002-CONTEXT-SNAPSHOT-001.
- **Repository verification:** Independently ran the exact committed 13 lifecycle + 9 replay tests (22/22 PASS), Python compilation, and the two-event synthetic replay-to-reducer fixture; all five local files matched their Git blob IDs. These results reproduce the existing handoff evidence and do not create a new domain claim.
- **Disposition:** The snapshot candidate was not claimed or implemented because another open Worker 03 sign-in already owned TASK-OW2-SRC-005-REMEDIATION-001 Stage 5 in the same global/module cycle and turn. No duplicate queue item or pointer was created.
- **Search scope:** Current branch handoff, queue, checklist, issue-pointer register, blocker register, shared knowledge, and process ledger. No external literature search or new scientific claim.
- **Evidence:** OBSERVATION / STATIC_REVIEW; local synthetic verification only. No full repository CI, live game/provider/account/network, bridge, device, or real/private data.
- **Status:** NO_NEW_CLAIM; existing OW2-KNOW-026 and prior replay claims remain unchanged and unpromoted.

### Run 3 / Global Cycle 121 / Overwatch Module Cycle 120 / Turn 1 — NO_NEW_CLAIM / Stage 5

- **Scope:** Adversarial review of the canonical Stage 4 eligibility envelope and test contract; no new external/scientific claim established.
- **Artifact:** `research/OW2-SRC-005-REMEDIATION-STAGE5-ADVERSARIAL-REVIEW-2026-12-16.md`; blob `d526d6bf4a9988dacc38b628204e55186f487b69`.
- **Evidence:** OBSERVATION from static source/test inspection. Canonical adapter/test blobs: `ad9c5583e9271ec6beb15ad5a02b279a2d253017` / `8dcbaacf034508faf9d7cab3bce96a88fcb39d6e`. Supplemental reference model CI 18/18 is explicitly noncanonical and does not prove adapter conformance.
- **Disposition:** F1/F2/F3 remain open; F4/F5 structural checks pass; F6 targeted mutation test is non-vacuous. OW2-KNOW-025 remains DERIVATION / UNPROMOTED; ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED.
- **Limits:** No evidence truth, policy authority, inventory completeness, rights, or operational authorization established. No real assets or live system accessed.

### Run 3 / Global Cycle 122 / Overwatch Module Cycle 121 / Turn 1 — NO_NEW_CLAIM / Stage 6

- **Search/review scope:** Existing project Stage 2 primary-standard synthesis, Stage 3 mathematical decomposition, Stage 5 adversarial review, GK-001..006 shared knowledge, and prior pure-primitive/typed-adapter decision. No new external literature search or claim introduced.
- **Synthesis artifact:** `modules/overwatch-2/research/OW2-SRC-005-REMEDIATION-STAGE6-DIALECTIC-SYNTHESIS-2026-12-16.md`; blob `ba8b56443d26b985d74d4d35f83b1fce77854d76`.
- **Decision provenance:** GK-005 is a USER_DECISION for the hybrid architecture preference. The comparison of A/B/C/D is DERIVATION informed by prior EXTERNAL standards analogies and current repository OBSERVATION.
- **Result:** select D (immutable package baseline + host-resolved concrete policy) as architecture direction; reject arbitrary caller-supplied policy as a trust-bearing interface; retain C only as structural floor; B remains unavailable as a trusted implementation until host trust owner/bootstrap and inventory producer are identified.
- **Limitations:** no new scientific claim; no evidence that the host trust chain exists, that any inventory is complete, or that rights/evidence are true. F3 remains externally blocked; no implementation or tests in this stage.
- **Claim state:** OW2-KNOW-025 remains DERIVATION / UNPROMOTED. ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED.

### Run 3 / Global Cycle 124 / Overwatch Module Cycle 123 / Turn 1 — NO_NEW_CLAIM / Stage 7 certification

- **Scope:** Certify existing remediation claims and evidence boundaries; no new external or scientific claim established.
- **Artifact:** `research/OW2-SRC-005-REMEDIATION-STAGE7-CLAIM-CERTIFICATION-2026-12-16.md`; blob `d933e3980da689d6257c3a54471477e0c64da977`.
- **OW2-KNOW-025:** DERIVATION; certified only for strong-Kleene logic semantics; UNPROMOTED. Scope correction: seven predicate types yield n(m)=5+2m instances; aggregate T is not operational authorization. The current adapter's broader purpose-bound eligibility claim remains unaccepted.
- **GK-001/002:** EXTERNAL + DERIVATION, supported as standards distinctions/analogies only; no rights, source-owner authority, evidence truth or inventory completeness established. **GK-003/004:** DEFINITION + DERIVATION; formalized, implementation acceptance open. **GK-005:** USER_DECISION only. **GK-006:** OBSERVATION from synthetic Stage 4 tests only.
- **F1/F2:** OPEN; F3 EXTERNALLY_BLOCKED; F4/F5 structural checks previously passed but freshness/truth remain unverified; F6 targeted mutation/permutation tests present. No Stage 7 tests run.
- **Promotion:** NOT_MET; OW2-KNOW-025 and ADAPT-OW2-030 remain UNPROMOTED / NOT_PROMOTED. No new promoted record.
- **Limitations:** no real assets, legal determination, empirical transfer, product authorization, or operational validation.


### Run 3 / Global Cycle 127 / Overwatch Module Cycle 126 / Turn 1 — NO_NEW_SCIENTIFIC_CLAIM / Stage 8 planning

- **Scope:** Prepare a bounded implementation plan for the already-selected synthetic eligibility-envelope architecture; no new scientific or external claim was established.
- **Sources:** Stage 3 mathematical decomposition blob `1ba3871c38f8cf2a9d7b5b323b2fe8baeb5eee20`; Stage 6 synthesis blob `ba8b56443d26b985d74d4d35f83b1fce77854d76`; Stage 7 certification blob `d933e3980da689d6257c3a54471477e0c64da977`; current v1 adapter blob `ad9c5583e9271ec6beb15ad5a02b279a2d253017`; plan blob `ea474fda37f8ea4ab392922ecf1d4ac2005e20b6`.
- **Disposition:** Preserve v1 unchanged; plan an additive v2 module with fixed five-global/two-per-component predicate baseline, atomic result/evidence traceability, independent content recomputation, and fixed-U trust gates. F1/F2 are planned, not implemented. F3 remains externally blocked.
- **Evidence class:** STATIC_REVIEW + DEFINITION/DERIVATION from existing project artifacts; no new empirical evidence.
- **Limitations:** No tests, implementation, external research, real/private assets, rights determination, evidence-truth validation, host trust resolution, production, or live use.
- **Claim state:** NO_NEW_SCIENTIFIC_CLAIM; OW2-KNOW-025 remains UNPROMOTED; ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED.


### Run 3 / Global Cycle 128 / Overwatch Module Cycle 127 / Turn 1 — NO_NEW_SCIENTIFIC_CLAIM / Stage 8 continuation

- **Scope:** synthetic v2 digest canonicalization and test evidence; no new scientific or external claim.
- **Existing derivation:** Stage 3 defines canonical digest invariance under irrelevant evidence-reference ordering; the v2 implementation initially violated this property.
- **Observation:** CI run `49740395015` failed the newly added evidence-reference permutation test with distinct digests; after sorting evidence references canonically, CI run `49740466462` passed 11/11 v2 tests and compilation.
- **Limitations:** synthetic fixtures only; no evidence truth, rights, inventory completeness, policy authority, production transfer, or operational authorization established. v1 compatibility execution remains pending.
- **Claim state:** OW2-KNOW-025 remains UNPROMOTED; ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED.


### Run 3 / Global Cycle 128 / Overwatch Module Cycle 127 / Turn 1 — NO_NEW_SCIENTIFIC_CLAIM / Stage 8 continuation

- **Scope:** synthetic v2 digest canonicalization and test evidence; no new scientific or external claim.
- **Existing derivation:** Stage 3 defines canonical digest invariance under irrelevant evidence-reference ordering; the v2 implementation initially violated this property.
- **Observation:** CI run `49740395015` failed the newly added evidence-reference permutation test with distinct digests; after sorting evidence references canonically, CI run `49740466462` passed 11/11 v2 tests and compilation.
- **Limitations:** synthetic fixtures only; no evidence truth, rights, inventory completeness, policy authority, production transfer, or operational authorization established. v1 compatibility execution remains pending.
- **Claim state:** OW2-KNOW-025 remains UNPROMOTED; ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / ACCEPTANCE_NOT_PASSED / NOT_PROMOTED.


### Run 3 / Global Cycle 129 / Overwatch Module Cycle 128 / Turn 1 — NO_NEW_SCIENTIFIC_CLAIM / Stage 8 acceptance

- **Scope:** compatibility and synthetic acceptance evidence for the v2 eligibility adapter; no new scientific or external claim.
- **Observation:** GitHub Actions run `49741151936` passed 40 v1 compatibility tests, 11 v2 contract tests, and the compile step. Exact v1 source/test blob identities match the pre-v2 baseline commit.
- **Limitations:** Synthetic fixtures and repository CI only. No policy/asset rights, evidence truth, inventory completeness, trusted source-owner authority, production transfer, or operational authorization established. F3 remains externally blocked; Stage 9 adversarial review required.
- **Claim state:** OW2-KNOW-025 remains UNPROMOTED; ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / NOT_PROMOTED.


### Run 3 / Global Cycle 132 / Overwatch Module Cycle 131 / Turn 1 — NO_NEW_SCIENTIFIC_CLAIM / Stage 9 reconciliation

- **Scope:** Reconcile static implementation findings; no new scientific or external claim.
- **Evidence:** STATIC_REVIEW of v2 adapter/test blobs and canonical Stage 9 report; Stage 8 CI evidence remains the prior OBSERVATION (40 v1 + 11 v2 tests, compile pass), not rerun here.
- **Findings:** Canonical F7/F8/F9 remain open. Supplemental candidates cover future evidence timestamps, REVOKED status, schema-version digest binding, component-specific test gaps, and same-process trust-boundary assumptions.
- **Limitations:** No evidence truth, rights, policy authenticity, inventory completeness, source-owner authority, production transfer, or authorization established. F3 remains EXTERNALLY_BLOCKED; all trust gates U; authorization NOT_EVALUATED.
- **Claim state:** NO_NEW_SCIENTIFIC_CLAIM; OW2-KNOW-025 remains UNPROMOTED; ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / NOT_PROMOTED.


### Run 4 / Global Cycle 133 / Overwatch Module Cycle 132 / Turn 1 — NO_NEW_CLAIM

- **Search/review scope:** Internal-only reconciliation of the exact v1/v2 adapter and test blobs, canonical/supplemental Stage9 reports, Stage3 mathematical decomposition, Stage6 trust-boundary design, current task queue, and governance pointers. No external literature search was performed because this turn only resolves an internal synthetic adapter contract; no suitable external paper is needed to decide the deterministic input/output semantics.
- **Result:** NO_NEW_SCIENTIFIC_CLAIM. Stage9 findings remain implementation/contract defects and do not alter OW2-KNOW-025's formal strong-Kleene scope.
- **Evidence:** STATIC_REVIEW + DEFINITION/DERIVATION only; prior Stage8 CI remains inherited OBSERVATION, not rerun. No new test, benchmark, live data, rights evidence, or empirical result.
- **Claim state:** OW2-KNOW-025 remains UNPROMOTED; ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / NOT_PROMOTED; ADAPT-OW2-031 remains PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- **Falsifier/review trigger:** A user-selected alternate status/timestamp contract or test demonstrating a contrary v2 behavior requires revising the proposed design before implementation.

### Run 4 / Global Cycle 135 / Overwatch Module Cycle 134 / Turn 1 — NO_NEW_CLAIM
- **Scope:** Adversarial static review of the current v2 source/tests and Stage 2 report. No external source or literature search; the defects concern local canonical serialization semantics.
- **Findings:** F10 returned nested evidence-reference order is not canonical; F11 digest sorting uses source timestamp spelling before UTC normalization. A minimal independent ordering reproduction supports F11; no repository tests were executed in this review.
- **Evidence class:** STATIC_REVIEW + DERIVATION. Stage 2 targeted CI run 49744156353 is inherited external OBSERVATION, independently confirmed COMPLETED / SUCCESS through workflow metadata; its full raw green stdout was unavailable.
- **Claim state:** NO_NEW_SCIENTIFIC_CLAIM; OW2-KNOW-025 remains UNPROMOTED; no adaptation promoted.
- **Falsifier:** Add regression fixtures with reversed nested refs and tied identity fields/equal instants represented by different offsets; if returned records and digest remain invariant, close the corresponding finding.


### Run 4 / Global Cycle 136 / Overwatch Module Cycle 135 / Turn 2 — knowledge application record

- **Disposition:** NO_NEW_CLAIM. Scope checked: current v2 adapter/test blobs, Stage 4 closure report, and dedicated CI job logs. No external literature source was ingested; no new scientific or empirical claim is asserted.
- **Verified application:** the explicit timestamp grammar in v2 addresses the prior parser's permissive alternate-separator behavior within the synthetic adapter. The accepted profile is narrower than every string accepted by Python's datetime parser.
- **Evidence class:** OBSERVATION (repository blobs and CI logs) + local parser probe; no live-game or external evidence.
- **Limits:** no trusted clock, evidence truth, freshness, source-owner authority, rights, production, or authorization is established. No claim promotion.


### Run 4 / Global Cycle 137 / Overwatch Module Cycle 136 / Turn 1 — knowledge application record

- **Disposition:** NO_NEW_CLAIM. Scope checked: current v2 implementation/test blobs, Stage 4 closure report, targeted workflow configuration, and module governance/hand-off records. No external full-text paper or new external source was ingested in this bounded code-review turn.
- **Repository observations:** current v2 source structurally canonicalizes nested evidence-reference output and sorts using canonical UTC timestamps. Current tests include request JSON reconstruction and a stable digest vector, but the exact F11 multi-reference tie/permutation case is absent. The targeted workflow currently specifies Python 3.12 only.
- **Local probe:** Python standard-library conversion of valid year-boundary offset timestamps to UTC raises OverflowError; this is not a repository test or evidence of runtime frequency.
- **Evidence class:** OBSERVATION (repository paths/blob identities) + DERIVATION + local standard-library OBSERVATION. No EMPIRICAL game/device evidence.
- **Limits:** no cross-version reproducibility, trusted clock, evidence truth, freshness, source-owner authority, rights, production readiness, or authorization established. No claim promotion.


### Run 4 / Global Cycle 138 / Overwatch Module Cycle 137 / Turn 1 — knowledge application record

- **Disposition:** NO_NEW_CLAIM. Scope: Stage 5 findings F12–F16, current v2 source/test semantics, Stage 4 workflow run 49746523657, job logs, exact historical checkout commit, and exact historical/current file blobs.
- **Correction:** The Stage 5 F15 claim that blob `961566e372d007b77b8ffc5ec7dc0366cb52db8f` resolved to the v1 typed-test path was incorrect. At Stage 4 checkout commit `fc5ff52a706305846ca59a60bae8c71971c3d64b`, that blob is the v2 test path; v1 typed tests are blob `9615c34e30a5384f88ad08e41ac8657f1c302e61`. Current branch blobs are later revisions.
- **CI evidence:** Actions job 153247386160 completed SUCCESS; CPython 3.12.16; 40 v1 tests, 26 v2 tests, compile step success. Applies only to the exact Stage 4 commit and blobs.
- **Synthesis:** F12 stable UTC-range rejection; F13 separate raw-preserving permutation and semantic digest invariants; F14 formal support policy remains undeclared; F16 wire codec deferred absent a boundary requirement.
- **Evidence class:** OBSERVATION (GitHub Actions logs and exact fetchback) + DERIVATION + STATIC_REVIEW. No new scientific claim or external literature intake.
- **Limits:** Current v2 blobs have not been tested this turn; no cross-version claim, empirical game/device evidence, rights, freshness, authority, production, or authorization. No promotion.

### Run 4 / Global Cycle 139 / Overwatch Module Cycle 138 / Turn 1 — NO_NEW_CLAIM / Stage 7 certification

- **Disposition:** NO_NEW_CLAIM. Certified existing findings F12–F16 from Stage 5/6; no external literature intake or new empirical observation.
- **Provenance:** Stage 5 report blob `36ebf4d2175d7272c7b15309976f6c31e6d22f6b`; Stage 6 synthesis blob `9e88b756a0b88a0d53b0a8689948e25e97b80fc0`; Stage 7 addendum blob `95373868a5243f732ea9e417718c2fe24790ea68`; current v2 source/test/workflow blobs `3b753461b58d0c23562a89f8cd61d93b7af817d2` / `4d11bbacd2b6e996e6fe1209f53310edcfced997` / `2bc9c8021dfe16bb5f706dd268625eb926b0de93`.
- **F12:** DERIVATION + prior-turn local standard-library OBSERVATION; certified within Python datetime range only; not re-executed this turn; proposed ValueError handling remains unimplemented.
- **F13:** repository OBSERVATION + DERIVATION + STATIC_REVIEW; raw timestamp spelling retained in returned refs; canonical UTC used for ordering/digest; exact combined regression remains missing.
- **F14:** OBSERVATION; workflow pins 3.12; formal supported range undeclared.
- **F15:** OBSERVATION; exact historical commit/path/blob fetchback and re-read workflow logs. Historical run 49746523657/job 153247386160, CPython 3.12.16, 40 v1 and 26 v2 tests PASS, compile command executed. Only historical commit certified.
- **F16:** STATIC_REVIEW + bounded scope analysis; no public result codec requirement found in reviewed scope; conditional, not universal absence claim.
- **Promotion:** no new claim; no promoted ledger entry; no candidate opened.
- **Limits:** current-blob CI NOT_RUN; no cross-version, empirical game/device, rights, authority, freshness, production, or authorization claim; trust gates U; F3 EXTERNALLY_BLOCKED.

### Run 4 / Global Cycle 140 / Overwatch Module Cycle 139 / Turn 1 — NO_NEW_CLAIM / Stage 8 architecture adaptation

- **Disposition:** NO_NEW_CLAIM. Scope: Stage 5–7 F12–F16 findings, current v2 source/test/workflow identities, and the proposed F13 two-case regression contract.
- **Adaptation proposal:** document-only F13 contract; no external source or new scientific claim. Exact-reference permutation requires full result + digest equality and duplicate preservation. Equivalent-instant offset spelling reassignment across status-distinct refs requires normalized semantic-projection + digest equality while raw strings remain preserved in returned records.
- **Evidence class:** STATIC_REVIEW + DERIVATION based on repository artifacts; no new OBSERVATION from test execution, no SIMULATION, no EMPIRICAL evidence.
- **Status:** proposal recorded; user design approval pending; not implemented, not tested, not promoted.
- **Limits:** F12 behavior remains unapproved; F14 support policy undeclared; F15 historical lineage only; F16 codec deferred. Current-blob CI NOT_RUN. No rights, evidence truth, freshness, authority, production, or authorization claim.


### Run 4 / Global Cycle 141 / Overwatch Module Cycle 140 / Turn 1 — NO_NEW_CLAIM / OW2-BLK-001 approval reconciliation

- **Disposition:** NO_NEW_CLAIM. Scope: explicit user approval of the corrected MatchingGraphInputBoundary implementation plan, including the proposed 6×6 exhaustive-search cap; no external scientific source or new technical derivation was introduced.
- **Evidence class:** USER_DECISION for approval; OBSERVATION for exact plan-blob inspection. Plan blob ab0d597b620a5126808423bf6b9a7fb0ec8424c8.
- **Status:** OW2-BLK-001 resolved for the missing-approval condition. OW2-BLK-002 approval evidence is present but remains for its separate blocker-processing turn. No implementation or tests were run.
- **Limitations:** User approval does not establish correctness, runtime performance, production suitability, rights, annotation truth, or authorization. OW2-BLK-005 and OW2-BLK-006 remain open gates.


### Run 4 / Global Cycle 141 / Overwatch Module Cycle 140 / Turn 1 — NO_NEW_CLAIM / OW2-BLK-001 processing

- **Disposition:** NO_NEW_CLAIM. This turn processed a user-decision blocker; it generated no scientific, mathematical, empirical, or product-performance claim.
- **Evidence class:** REPOSITORY_RECORD + STATIC_REVIEW. Exact corrected plan blob `ab0d597b620a5126808423bf6b9a7fb0ec8424c8` fetched and matched. Prior user design approval is distinguished from plan approval.
- **Decision:** USER_DECISION_PENDING; no blocker closure. Current user instruction authorizes blocker processing only, not approval of the plan.
- **Limits:** no implementation, tests, compile, CI, benchmark, promotion, rights, truth, freshness, authority, or live-use claim.


### Superseding decision record — Run 4 / Global Cycle 141 / OW2-BLK-001

- This entry supersedes the provisional same-cycle NO_NEW_CLAIM note that incorrectly treated approval as absent. The recovered user decision is explicit: “Yes” at 2026-12-16T08:39:40Z, approving exact plan blob ab0d597b620a5126808423bf6b9a7fb0ec8424c8, including the proposed 6×6 cap.
- **Disposition:** NO_NEW_SCIENTIFIC_CLAIM. This is a USER_DECISION record, not a scientific claim or external-source intake.
- **Blocker state:** OW2-BLK-001 RESOLVED — USER_APPROVAL_RECEIVED. OW2-BLK-002 remains for its own blocker-processing turn; its separate performance-evidence criterion remains outstanding.
- **Limits:** Approval does not verify implementation correctness or runtime; no code/tests/compile/CI/benchmark were run. OW2-BLK-005 and OW2-BLK-006 remain independent gates.

### Run 4 / Global Cycle 142 / Overwatch Module Cycle 141 / Turn 1 — OW2-KNOW-014 promotion assessment

- **Disposition:** NO_NEW_CLAIM. This turn independently assessed the existing OW2-KNOW-014; no new mathematical proposition was introduced.
- **Source claim:** OW2-KNOW-014, Run 2 / Global Cycle 96 / Turn 21; source ledger record remains unchanged.
- **Exact scope:** For complete bipartite p×t graphs, M(p,t)=Σ[k=0..min(p,t)] C(p,k)C(t,k)k! one-to-one partial matchings including the empty matching; balanced exact values 13,327 (6×6), 130,922 (7×7), 1,441,729 (8×8).
- **Evidence class:** DERIVATION + STATIC_REVIEW. Independent arbitrary-precision evaluation and separate DP recurrence agree for all p,t in 0..4 and balanced n=6,7,8. Exact oracle source blob 2ad16cb9260ecb20db1be24fc0673c407841046d inspected at lines 35–50.
- **Limitations:** No runtime, memory, latency, recursion-call, throughput, performance-suitability, product, annotation-truth, production, or live-use inference. The committed oracle was not executed; no repository tests or CI run.
- **Falsifiers:** Changed partial-matching definition; independent exact count contradiction; or source no longer enumerates each admissible partial matching exactly once including empty.
- **I/P/V/E:** I=knowledge ledger current blob c85c8a7c096bfc9c2ae8b5b8d8c8b839fc4c877f and exact oracle source blob above; P=choose k vertices on each side and biject them; V=exact integer closed-form plus DP recurrence; E=none.
- **Promotion:** READY_FOR_PROMOTION_REVIEW / UNPROMOTED. Report modules/overwatch-2/research/OW2-PROMO-CAND-002-ASSESSMENT-2026-12-16.md, blob ed80a04918abcd5acaeea3755c5951db3f7a9bd2. Independent reviewer/owner decision pending; promoted ledger unchanged.
- **Blockers:** BLK-002 performance evidence, BLK-005 committed-oracle execution, and BLK-006 external transfer gates remain open as applicable; none closed here.
### OW2-KNOW-014 assessment report identity addendum

- The current Run 4 / Global Cycle 142 assessment report is blob 2b32ed36639c472f9ec38719654fdefbe75fe53b (commit a73621b459df6fd895bfe9dbde8074c1b3b2ad1c), superseding the earlier same-turn report blob ed80a04918abcd5acaeea3755c5951db3f7a9bd2 for current reference.
- Linked ADAPT-OW2-019 remains PROPOSED / USER_REVIEW_PENDING / NOT_IMPLEMENTED / NOT_BENCHMARKED; the mathematical claim does not promote the adaptation or certify cap performance.
### OW2-KNOW-026 — Runtime subtype behavior can invalidate a nominally deterministic sort key

- Scope: F7 canonical ordering in the synthetic OW2 eligibility-envelope adapter.
- Claim: A validator that accepts arbitrary subclasses of Python str via isinstance does not guarantee ordinary string comparison semantics. A subclass overriding __lt__ can make tuple sorting depend on input permutation, even when visible string values and composite keys are distinct.
- Provenance: exact adapter blob 3b753461b58d0c23562a89f8cd61d93b7af817d2; exact test blob 4d11bbacd2b6e996e6fe1209f53310edcfced997; Stage 4 isolated verification report modules/overwatch-2/research/OW2-SRC-005-REMEDIATION-STAGE4-F7-ISOLATED-VERIFICATION-2026-12-16.md, blob 48dfa77c81cbd423bd1c8c5ab7e2f33e2fd42454.
- Evidence: OBSERVATION + SIMULATION + STATIC_REVIEW. An isolated Python reproduction was executed and showed different sort outputs for forward/reversed inputs. The repository module and repository test suite were not executed.
- Status: VERIFIED for the isolated Python comparator counterexample; F7 remains OPEN / ACCEPTANCE_NOT_PASSED.
- Limitations: Does not prove a production exploit or any real-world failure. The actual adapter's full test suite, compile, CI and runtime remain NOT_RUN.
- Falsifier/review trigger: Exact-revision repository test shows the subclass cannot enter the component ID/sort-key path, or a strict input boundary is verified and all focused/full tests pass.
- Proposed adaptation: require exact built-in strings (type(value) is str) or explicitly canonicalize subclasses; add a focused regression test. UNPROMOTED.


### OW2-KNOW-026 — Stage 4 exact-revision mitigation verification addendum

- **Scope:** F7 comparator-domain hardening in the synthetic OW2 eligibility-envelope v2 adapter.
- **Correction/mitigation:** _required_text now requires type(value) is str; the test test_component_id_rejects_str_subclasses_with_custom_ordering rejects a comparison-overriding subclass at ComponentInput construction.
- **Exact revisions:** source fix commit 643cc9472ff1a166d92aeb66b2477becbd393b9c; source blob c71dc36ed431f707ed11b880d68f2739fe856cc7; test blob 57ebf72a5976c37596e9888ceb4dcac2519be377.
- **TDD evidence:** corrected test-only RED commit 95a24d2b031ce8c532751dedb4eb8614e41696d7 failed as expected (ValueError not raised); the v1 compatibility tests passed. The source-fix revision then passed the focused and compatibility workflows.
- **Repository observations:** Actions run 49769116338 passed 50 targeted tests and compiled the v1/v2 modules. Actions run 49769116346 passed 40 v1 tests and 38 v2 tests and compiled all six v1/v2 source/test files. Both used CPython 3.12.16; job logs were fetched and inspected.
- **Evidence class/status:** OBSERVATION (exact Actions logs and blob fetchback) + DERIVATION (fixed built-in string comparator domain); SYNTHETIC / OFFLINE; F7 comparator precondition verified for the declared Python adapter contract.
- **Limits:** These workflows are targeted adapter tests, not the entire repository suite. No cross-version/platform matrix, real data, real game, Windows runtime, benchmark, rights, production, bridge, device, or actuation claim. Cross-language collation/Unicode contract remains unspecified. Parent remediation acceptance remains OPEN pending the remaining numbered stages.
- **Promotion:** existing OW2-KNOW-026 remains UNPROMOTED; no promoted-claims ledger change.

### Run 5 / Global Cycle 148 / Overwatch Module Cycle 147 / Turn 1 — NO_NEW_CLAIM

- **Scope:** Stage 4 exact-revision F7 remediation verification.
- **Search/review scope:** Current constitution, atomic read map, shared agent knowledge, module governance/instructions, task queue, blocker register, issue pointer, handoff, checklist, source/test blobs, workflow definition, Actions run/job metadata, Stage 4 report, and existing OW2-KNOW-026/GK-008.
- **Disposition:** NO_NEW_CLAIM. This turn verifies and appends evidence to existing OW2-KNOW-026 and GK-008; it does not establish a distinct scientific/domain claim. No new source literature claim or adaptation.
- **Evidence:** OBSERVATION from exact source/test blob fetchback and Actions job metadata; DERIVATION for the restricted built-in-string comparison domain. Synthetic/offline only.
- **Limits:** Two targeted workflows, not the entire repository suite; no cross-version/platform matrix, Windows, benchmark, real data, live game, bridge/device, rights, or production verification. Existing claim remains UNPROMOTED.


### OW2-KNOW-027 — Evidence status remains an unguarded comparator field in F7 canonical evidence sorting

- **Scope:** F7 deterministic ordering in the synthetic OW2 eligibility-envelope v2 adapter; evidence-reference sort key only.
- **Claim:** Exact built-in-string validation currently covers evidence_id, source_id, source_revision, and the evaluation-record key fields, but EvidenceReference.status is checked with isinstance(value, str) and allowed-set membership. Since status is the final field in _evidence_sort_key, a str subclass preserving allowed equality/hash behavior while overriding __lt__ can still enter the canonical evidence sort and invalidate the fixed-total-order premise.
- **Provenance:** Exact source blob c71dc36ed431f707ed11b880d68f2739fe856cc7; exact test blob 57ebf72a5976c37596e9888ceb4dcac2519be377; Stage 5 report modules/overwatch-2/research/OW2-SRC-005-REMEDIATION-STAGE5-F7-ADVERSARIAL-REVIEW-2026-12-16.md, commit c9c85b720495295606a61287d352594b755023b4.
- **Evidence:** STATIC_REVIEW + DERIVATION. No exploit script, repository test, compile, CI, or runtime executed in this turn.
- **Status:** F7 NOT_CLOSED; Stage 5 identifies a residual comparator-domain gap. This is a static counterexample, not evidence of production exploitation.
- **Falsifier/review trigger:** Exact-type validation for status plus a regression that rejects a comparison-overriding status subclass, followed by exact-revision RED/GREEN and full targeted v1/v2 verification, would close this specific gap. Audit every field in every canonical sort key.
- **Limits:** No conclusion about production, rights, policy authority, evidence truth, or live game. Claim remains UNPROMOTED.


### OW2-KNOW-028 — Canonical sort-key fields require one explicit accepted comparator domain

- **Origin:** Run 5 / Global Cycle 150 / Overwatch Module Cycle 149 / Turn 1; Stage 6 F7 dialectic synthesis.
- **Claim:** For deterministic canonical sorting, every caller-controlled field included in a sort key must be validated or normalized at a defined boundary so all accepted values obey one fixed comparator contract. In the current synthetic OW2 v2 adapter, exact built-in-string validation is already used for ordinary text fields, but `EvidenceReference.status` remains an `isinstance(str)` field included in `_evidence_sort_key`; therefore the comparator-domain invariant is incomplete until this field is covered.
- **Evidence class:** DERIVATION + STATIC_REVIEW.
- **Provenance:** Stage 5 adversarial report blob `fecb222fb5560779c4adee36f2fb47d25cc146ad`; source blob `c71dc36ed431f707ed11b880d68f2739fe856cc7`; test blob `57ebf72a5976c37596e9888ceb4dcac2519be377`; Stage 6 synthesis report recorded alongside this entry.
- **Method:** Compare exact-type rejection, explicit canonicalization, and sort-only key compensation against the requirement that every accepted sort-key field has a fixed comparator; inspect consistency with the existing `_required_text` boundary.
- **Assumptions:** No documented contract requires `str` subclasses to be accepted or preserved. If that assumption is falsified, a separate explicit normalization contract is required.
- **Counterevidence / alternatives:** Explicit canonicalization could preserve subclass callers if its conversion semantics are specified and tested. Sort-only compensation could isolate comparison but leaves invalid typed values stored and duplicates policy.
- **Falsifiers:** Any accepted subclass status reaching the canonical key; any permutation-dependent result for the same accepted evidence set; a documented supported caller contract requiring subclass preservation; or a revalidation path that admits mutated invalid status.
- **Limitations:** Static design synthesis only. No Stage 6 tests, exploit execution, compile, CI, benchmark, runtime, cross-language, production, rights, authorization, or live-game evidence.
- **Module implication:** Add exact built-in-string validation for `EvidenceReference.status` at construction, with focused adversarial coverage, unless a documented compatibility requirement triggers an explicit canonicalization design.
- **Status:** SUPPORTED AS A BOUNDED DESIGN DERIVATION; NOT_IMPLEMENTED; NOT_TESTED; UNPROMOTED.


#### OW2-KNOW-028 — Stage 6 scope correction addendum

- **Correction:** The initial Stage 6 comparison covered status-string rejection, canonicalization, and sort-only projection, but omitted a second Stage 5 counterexample already recorded in ADAPT-OW2-032 and the architecture audit: nested dataclass subclasses accepted through `isinstance` can override attribute access and return different values between validation and later sort-key reads.
- **Additional evidence:** STATIC_REVIEW of the recorded adapter boundary plus SIMULATION of an analogous stateful attribute-read sequence. No repository exploit/test, compile, CI, or runtime was executed in Stage 6.
- **Revised design comparison:** exact concrete-type checks for all nested record types plus exact built-in strings are the minimal defense against subclass polymorphism. A private immutable snapshot is stronger against later caller mutation/repeated reads but adds construction/copy cost and requires a separately explicit threat model. Sort-key-only projection remains insufficient.
- **Scope/limits:** Exact-type checks do not prove isolation from deliberate low-level mutation of exact instances or concurrent same-process mutation. Choose snapshotting if those actors are in scope.
- **Status:** Stage 6 synthesis complete with this addendum; claim remains DERIVATION + STATIC_REVIEW + bounded SIMULATION; NOT_IMPLEMENTED; NOT_TESTED; UNPROMOTED.


### OW2-KNOW-028 — Stage 6 scope and threat-model addendum

- **Correction to initial Stage 6 baseline:** the final Stage 5 report blob 872615046de0a5ff39c10010bdb583cf86323e84 includes both (1) the direct EvidenceReference.status subclass path and (2) a stateful nested-record subclass analogue using overridden __getattribute__. The earlier Stage 6 report baseline fecb222fb5560779c4adee36f2fb47d25cc146ad predates the second finding; the appended Stage 6 report addendum supersedes its narrower scope.
- **Expanded finding:** exact built-in-string validation of status is necessary but not sufficient if nested EvidenceReference, PredicateInput, or ComponentInput subclasses remain accepted via isinstance and can expose different attribute values between validation and later sort-key reads. The second case is STATIC_REVIEW + SIMULATION of an analogous access pattern, not repository execution or production exploit evidence.
- **Stage 6 synthesis:** preferred minimal contract is exact built-in strings for every caller-controlled sort-key field plus exact concrete nested record types at composition and evaluator revalidation boundaries. Alternative: one-time immutable internal snapshot from validated scalars, used exclusively for evaluation/sorting/digest/output, if subclass-compatible inputs must be retained. Sort-key-only projection and status-only hardening are insufficient for the full finding.
- **Falsifiers:** documented subclass-compatibility requirement; any accepted nested subclass affecting later field reads; any accepted non-built-in sort-key scalar; permutation-dependent results for the same accepted evidence set; or evaluator revalidation that fails to reject post-construction replacement/mutation.
- **Evidence class/status:** DERIVATION + STATIC_REVIEW; Stage 5 analogue separately labelled SIMULATION. Stage 6 is design-only; no code/test/compile/CI/benchmark/runtime executed, no scientific promotion.
- **Implementation gate:** exact-revision RED tests for direct status subclass, post-construction status mutation, nested-record subclasses at each composition boundary, evaluator revalidation, and ordinary evidence-order permutation; then minimal correction, full targeted v2/v1 suites, compile, CI and exact fetchback. F8 evidence-status semantics and F9 timestamp policy remain excluded.

### OW2-KNOW-028 — Stage 7 claim certification

- **Certification artifact:** `research/OW2-SRC-005-REMEDIATION-STAGE7-F7-CLAIM-CERTIFICATION-2026-12-16.md`; report blob `5bd635f4db925e9178d06f38dc3ea0c5568af85e`; report commit `23f3bd8d324fbbb21ddc78de6774b19ba0eecff9`.
- **Certified scope:** Bounded design derivation for caller-controlled values and nested-object read boundaries in the offline synthetic Python v2 eligibility adapter's canonical evidence sorting. Not a general Python security guarantee or implementation-conformance claim.
- **Evidence:** DERIVATION + STATIC_REVIEW; Stage 5 stateful attribute-read analogue remains separately classified SIMULATION. No EMPIRICAL or EXTERNAL evidence asserted.
- **Finding:** Both the direct `EvidenceReference.status` string-subclass comparator path and nested `EvidenceReference` / `PredicateInput` / `ComponentInput` subclass attribute-read divergence are in scope. Exact concrete nested record types plus exact built-in comparator scalars are the minimal design under the current no-subclass-compatibility assumption; immutable validated snapshots are the stronger alternative if hostile same-process mutation/concurrency is in scope.
- **Assumptions/uncertainty:** No documented subclass-compatibility contract was found; absence of documentation does not prove no caller depends on it. Exact-type validation does not prevent low-level mutation or concurrency races involving exact instances.
- **Falsifiers:** documented subclass support requirement; any accepted subclass or dynamically overridden read reaching a canonical key; permutation-dependent results; evaluator revalidation admitting invalid replacement/mutation; or no product requirement for canonical ordering.
- **Status:** CERTIFIED_AS_BOUNDED_DESIGN_DERIVATION; NOT_IMPLEMENTED; NOT_TESTED; UNPROMOTED. Promoted ledger unchanged. F7 implementation acceptance remains OPEN; F8/F9 excluded.
- **Next gate:** Stage 8 tests-first correction must cover direct status subclass, post-construction status mutation, nested record subclasses at each composition/evaluator boundary, ordinary status values, permutation invariance, existing component-ID regression, v2/v1 suites, compile and exact-revision fetchback.


### OW2-KNOW-028 — Stage 7 final certification report identity

- Initial certification report revision: `5bd635f4db925e9178d06f38dc3ea0c5568af85e` (commit `23f3bd8d324fbbb21ddc78de6774b19ba0eecff9`).
- Current authoritative report revision: `9df5c1c5041803cfe534a8de99efddf58f0997b0`, after report-lineage correction commit `40cbf40eba27b3fe9c8727bfeb6769564cea3247`.
- Final Stage 6 input is `2d780383a2dbb4cc468cfa9e1f8bedde93957838`; v2 source/test remain unchanged at `c71dc36ed431f707ed11b880d68f2739fe856cc7` / `57ebf72a5976c37596e9888ceb4dcac2519be377`.
- No change to claim scope, evidence class, uncertainty, falsifiers, or disposition: CERTIFIED_AS_BOUNDED_DESIGN_DERIVATION; NOT_IMPLEMENTED; NOT_TESTED; UNPROMOTED.


### Run 5 / Global Cycle 152 / Stage 8 — NO_NEW_CLAIM

- **Task:** TASK-OW2-SRC-005-REMEDIATION-001; F7 authorization preflight only.
- **Search/review scope:** exact current child-task pointer and Stage 1 plan; Stage 7 claim certification; current source/test; blocker and pointer registers; retrieved prior user authorization context.
- **Disposition:** NO_NEW_SCIENTIFIC_CLAIM. Stage 8 did not add a new technical proposition; it assessed whether the already-certified OW2-KNOW-028 / ADAPT-OW2-033 design could proceed to source/test modification.
- **Finding:** task ownership transfer is recorded, but the existing child pointer and Stage 1 plan define F1–F6. Explicit authorization for the later F7 source/test extension is not established.
- **Evidence:** USER_DECISION_CONTEXT + STATIC_REVIEW; no new experiment, test, compile, CI, or runtime.
- **Status:** F7 implementation OPEN / ACCEPTANCE_NOT_PASSED; OW2-KNOW-028 remains certified as bounded DERIVATION + STATIC_REVIEW and UNPROMOTED.
- **Next:** obtain explicit user approval for the exact source/test scope in the Stage 8 report.


### Run 5 / Global Cycle 153 / Stage 9 — NO_NEW_CLAIM

- **Task:** TASK-OW2-SRC-005-REMEDIATION-001; recursive checklist structural audit and persistence closeout.
- **Search/review scope:** exact active checklist tree (lines 7–106), current queue, handoff, blocker register, pointer registry, and Stage 8 F7 authorization preflight. No external literature search or paper intake was performed because the bounded objective was repository-structure verification.
- **Disposition:** NO_NEW_SCIENTIFIC_CLAIM. The audit established checklist structural integrity only; it did not create a new technical proposition about the adapter, game, bridge, or event detection.
- **Evidence:** OBSERVATION from exact repository text; 75 rows / 23 checked / 52 open; 0 missing / 0 duplicate / 0 orphan / 0 checked-parent-with-open-descendant.
- **Status:** OW2-KNOW-028 remains CERTIFIED_AS_BOUNDED_DESIGN_DERIVATION; UNPROMOTED. ADAPT-OW2-033 remains PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. F7 remains OPEN; OW2-BLK-007 USER_DECISION_PENDING.
- **Limitations:** no source/test execution, compile, CI, benchmark, runtime, live game, provider, account, bridge, device, or actuation.
- **Next:** Run 6 / Stage 1 — fresh queue and blocker preflight, then select one eligible non-blocked Overwatch 2 task.


### OW2-KNOW-029 — Event-delivery patterns are reusable only after contract and failure-semantics review

- **Task:** TASK-OW2-POC-001 / OW2-EXP-001.f1b; public implementation scan.
- **Claim:** A current MIT-licensed event-delivery implementation demonstrates a compact combination of immutable event envelopes, bounded JSON serialization, ordered asynchronous dispatch, and duplicate-aware consumer claims that may be useful for a local observation-event adapter. These patterns do not provide exactly-once side effects; lease expiry can permit overlapping handlers. The inspected model also uses permissive `isinstance` checks for some identity/scalar values, so it must not be imported wholesale under the module's strict canonical-type boundary.
- **Sources/revisions:** OW2-SRC-076, `maxxab/modkit-events` v0.2.0 commit `34b0843a43aca73f5b770421de3c1bc8cd5c2dab`; alternative OW2-SRC-077, `browser-use/bubus` v1.5.6 commit `dc2b3b53a129cbe1037f561a68c84ba68be4a653`; domain-specific but non-forkable OW2-SRC-078/079. Detailed scan: `research/OW2-IMPLEMENTATION-SCAN-2026-12-16.md`.
- **Evidence:** EXTERNAL + STATIC_REVIEW; DERIVATION for the minimal adaptation. Exact README/pyproject/source/test files were inspected at pinned revisions; no package installation or code execution.
- **Assumptions/uncertainty:** The companion's Python runtime is not yet defined; shared core contract TASK-CORE-002 is not complete; event delivery may duplicate handler side effects after retries; MIT notice obligations remain.
- **Counterevidence/alternatives:** Current standard-library replay may already satisfy present synthetic requirements. Bubus provides richer causality/FIFO/WAL but has a larger dependency set. ORA is GPL-3.0 and legacy; other OW2-specific candidates lack a license or exceed the current feature boundary.
- **Falsifiers:** No measurable need beyond current replay path; incompatible runtime/core contract; inability to harden exact scalar/nested value handling; non-regression failures; maintenance/dependency burden greater than measured benefit; any attempt to route commands/device actions through the bus.
- **Adaptation:** ADAPT-OW2-034 — proposed isolated observation-event adapter; NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- **Disposition:** CERTIFIED_AS_BOUNDED_EXTERNAL_IMPLEMENTATION_OBSERVATION; UNPROMOTED. No product or live-use claim.


### Run 6 / Global Cycle 156 / Stage 8 F7 first RED-test step — NO_NEW_CLAIM

- **Task:** TASK-OW2-SRC-005-REMEDIATION-001; F7 only.
- **Review scope:** current F7 pointer/blocker state, exact v2 adapter and test blobs, Stage 8 authorization preflight, and user decision.
- **Disposition:** NO_NEW_SCIENTIFIC_CLAIM. This turn begins the previously certified OW2-KNOW-028 adaptation; it does not add a new technical proposition.
- **User decision:** “You may begin f7.” Recorded as explicit approval for the exact F7 source/test scope enumerated in the Stage 8 preflight; no F8/F9 or live/product scope.
- **Action:** appended one focused test-only regression rejecting a comparator-overriding str subclass in EvidenceReference.status.
- **Evidence:** OBSERVATION from exact GitHub fetchback; test commit f29c531707f9aaa44ecbf07733dff50cafb55853; test blob c598ce213337bf76b059036bc0511cf33e097668. Source remains c71dc36ed431f707ed11b880d68f2739fe856cc7.
- **Execution:** NOT_RUN. Actions lookup returned no workflow runs; no local repository execution surface was available. Expected RED is NOT_ESTABLISHED. No source fix, v2/v1 suite, compile, CI, benchmark, or runtime.
- **Status:** OW2-KNOW-028 remains certified bounded DERIVATION + STATIC_REVIEW, UNPROMOTED. ADAPT-OW2-033 remains PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. F7 acceptance OPEN.
- **Next:** execute the exact focused regression and observe the expected RED before source changes.


### Run 6 / Global Cycle 157 / Stage 8 F7 exact RED and minimal source correction — NO_NEW_CLAIM

- **Task:** TASK-OW2-SRC-005-REMEDIATION-001; F7 only.
- **Disposition:** NO_NEW_SCIENTIFIC_CLAIM. This is the authorized implementation of the existing OW2-KNOW-028 / ADAPT-OW2-033 design; it adds no new scientific proposition.
- **RED evidence:** GitHub Actions runs 49785459950 and 49785459954 on test commit f29c531707f9aaa44ecbf07733dff50cafb55853. The focused test failed as expected with `ValueError not raised`; v1 compatibility passed 40 tests in run 49785459954; v2 failed one regression (39 tests in that job). Raw logs fetched and inspected.
- **Source correction:** exact-type check `type(self.status) is str` replaces permissive `isinstance`; source commit 7d201d21da02158aa4f5d985e95e3a0e9aed882e; blob 94fa0b94173fb795d77b5697818ca00fd0be5576; fetched back.
- **GREEN:** NOT_RUN / NOT_VERIFIED. Two push-workflow lookups for the fix commit returned no runs. No claim of acceptance.
- **Claim state:** OW2-KNOW-028 remains bounded DERIVATION + STATIC_REVIEW, certified and unpromoted. ADAPT-OW2-033 remains PROPOSED / NOT_PROMOTED pending complete verification. F7 acceptance OPEN.
- **Limits:** no F8/F9, real assets, rights determination, live game/provider/account/network, bridge, device, or actuation.
- **Next:** inspect exact-fix-commit Actions once a run exists; require focused regression, v2, v1 compatibility, and compile to pass.


### Run 6 / Global Cycle 159 / Stage 8 F7 nested-record RED — NO_NEW_CLAIM

- **Task:** TASK-OW2-SRC-005-REMEDIATION-001; F7 only.
- **Disposition:** NO_NEW_SCIENTIFIC_CLAIM. This turn tests the already-certified OW2-KNOW-028 / ADAPT-OW2-033 design; it does not add a new scientific proposition.
- **Action:** appended five tests-only regressions for exact nested-record boundaries, evaluator revalidation after frozen-object substitution, and stateful EvidenceReference attribute access. Corrected test commit a565ce736937cbf728e1c3606b48efb165824383; test blob b6a1c8a2246005930e2347407c7249cfa84215f3.
- **Evidence:** OBSERVATION from exact GitHub Actions runs 49788334801 and 49788334770. The corrected v2 suite ran 44 tests: 4 assertion failures and 1 stateful comparator error, all on the expected currently-unfixed nested-boundary paths. v1 compatibility 40/40 passed in run 49788334801. Compile skipped after v2 failure.
- **Test-authoring correction:** commit 91ead71b5b3fcff96574688473af2e298bc96f1b had methods below the main guard and did not discover them; its green result is not counted. The corrected test commit moved the guard to EOF and was fetched back.
- **Status:** OW2-KNOW-028 remains certified bounded DERIVATION + STATIC_REVIEW, unpromoted. ADAPT-OW2-033 remains proposed/unpromoted. F7 OPEN / ACCEPTANCE_NOT_PASSED; no source fix this turn.
- **Limits:** no F8/F9, real/private data, live game/provider/account/network, bridge, device, or actuation. No production or empirical claim.
- **Next:** minimal exact nested-type source guards in the approved v2 source file, retaining the exact status guard; then focused/v2/v1/compile verification on exact commit.


### Run 6 / Global Cycle 159 / Stage 8 F7 nested-record correction and GREEN — NO_NEW_CLAIM

- **Task:** TASK-OW2-SRC-005-REMEDIATION-001; F7 only.
- **Disposition:** NO_NEW_SCIENTIFIC_CLAIM. This turn implements and verifies the already-certified OW2-KNOW-028 / ADAPT-OW2-033 design; no distinct scientific proposition is added.
- **RED evidence:** corrected tests commit a565ce736937cbf728e1c3606b48efb165824383; Actions 49788334801/49788334770. v2 44 tests with four assertion failures and one stateful comparator error; v1 40/40 passed.
- **Source correction:** exact nested concrete-type guards at PredicateInput, ComponentInput, and EnvelopeRequest boundaries; existing exact status guard retained. Commit e8ef7c111ad5a3bcd521116db2cfe1f994b675aa; source blob 1b033b3db3953b54d1e3946f98dfa42bcbbf07f4.
- **GREEN evidence:** Actions 49788477511/49788477599 exact to source-fix commit; v1 40/40, v2 44/44, combined targeted 56/56, compile passed. Raw logs inspected.
- **Test-authoring correction:** commit 91ead71b5b3fcff96574688473af2e298bc96f1b did not discover tests placed after unittest.main(); corrected commit a565ce736937cbf728e1c3606b48efb165824383 is the RED evidence source.
- **Status:** nested boundary/revalidation slice GREEN_VERIFIED. OW2-KNOW-028 remains certified bounded DERIVATION + STATIC_REVIEW, UNPROMOTED. ADAPT-OW2-033 remains PROPOSED / NOT_PROMOTED. F7 overall OPEN pending permutation-invariance acceptance audit.
- **Limits:** synthetic/offline CI only; no game, bridge, device, rights, real/private data, production, or live evidence. No promotion.
- **Next:** audit exact tests for evidence/predicate/component permutation invariance and digest stability; add only missing test cases in approved test file.


### Run 6 / Global Cycle 166 / Overwatch Module Cycle 165 / Turn 1 — NO_NEW_CLAIM

- **Task:** TASK-OW2-TEST-002-REPLAY-DIFF-001 / OW2-TEST-003.a; Stage 1 task selection and issue preflight.
- **Disposition:** NO_NEW_SCIENTIFIC_CLAIM. This turn selects and scopes an existing synthetic software feature; it does not derive a new scientific proposition or ingest an external source.
- **Actual search scope:** current queue row; existing issue pointer and fresh blocker register; module checklist; current handoff; offline-replay README, comparator, replay producer, lifecycle reducer, and their tests. No external literature search or full-text paper inspection in this Stage 1 turn.
- **Evidence class:** OBSERVATION for exact repository artifacts and blob identities; historical test counts remain repository-recorded observations, not fresh execution.
- **Existing claim state:** OW2-KNOW-028 remains certified as bounded DERIVATION + STATIC_REVIEW and UNPROMOTED; OW2-KNOW-029 remains bounded EXTERNAL + STATIC_REVIEW and UNPROMOTED. No claim promotion or adaptation proposal changed.
- **Next:** Stage 2 full-text research on deterministic event replay or differential testing; keep the scope narrow and do not infer transfer beyond synthetic Overwatch replay envelopes.

### OW2-KNOW-030 — Event-sequence metamorphic relations can supplement example-based tests, with relation-specific sensitivity

- **Source:** OW2-SRC-080; Chen, Wang, Guo & Jiang (2019), “A metamorphic testing approach for event sequences,” PLOS ONE 14(2):e0212476, DOI 10.1371/journal.pone.0212476.
- **Claim:** In the studied business-process systems, metamorphic relations across source/follow-up event sequences, inputs and outputs can expose faults without requiring a complete expected output for every individual test. Relation effectiveness varies by scenario and mutant type; the paper reports that richer and more varied relations often detect more faults, but simple permutation/addition relations can miss some off-by-one faults.
- **Evidence class:** EXTERNAL full-text literature; peer-reviewed publisher full text read through methods, all case studies/results, discussion, limitations and validity threats.
- **Bounded domain:** The paper's three studied systems (two simplified transaction/billing systems and one cloud autoscaling system). This does not establish effectiveness for the OW2 comparator or any game/provider behavior.
- **Project relevance:** A proposed, not yet tested, transfer is to specify identity, direction-reversal, shared-disjoint-extension and field-mutation relations for the offline event-ID keyed replay comparator. Existing array-order permutation test is not treated as sufficient or as a proven gap.
- **Counterevidence/limitations:** Direct expected-output assertions are feasible for the small comparator cases; metamorphic relations can preserve systematic faults; relations require correct semantic preconditions; construction/test costs rise with sequence complexity; generated mutants are not real faults and have restricted fault models.
- **Falsifiers:** Any counterexample under documented comparator semantics; mutation testing showing no incremental detection; relation redundancy; or complexity/cost exceeding measured benefit.
- **Status:** CERTIFIED_AS_BOUNDED_EXTERNAL_OBSERVATION; UNPROMOTED. No project-level claim or empirical transfer is asserted.
- **Provenance:** `research/OW2-TEST-002-REPLAY-DIFF-STAGE2-FULLTEXT-RESEARCH-2026-12-16.md`; report commit `4ac93234888fe06cd851c9b9e078d48e8aad14cf`.


### OW2-KNOW-031 — Event-ID replay diff obeys four bounded metamorphic laws under strict input preconditions

- **Origin:** Run 6 / Global Cycle 167 / Overwatch Module Cycle 166 / Turn 1; TASK-OW2-TEST-002-REPLAY-DIFF-001 / OW2-TEST-003.a.
- **Claim:** For two valid JSON-compatible replay arrays with unique event IDs, the current comparator partitions IDs into unchanged shared IDs, changed shared IDs, after-only added IDs, and before-only removed IDs using exact sorted-key compact JSON serialization. This partition implies (1) identity (D(X,X)), (2) direction reversal that exchanges added/removed and changed before/after snapshots, (3) shared-disjoint extension that adds only unchanged IDs/counts, and (4) single-field mutation sensitivity for a valid mutable field with stable event ID and different canonical serialization.
- **Evidence class:** DEFINITION + DERIVATION + STATIC_REVIEW. Exact comparator blob `5ceee9033973ed8f0cb54c231999e13dea294d27`; focused test blob `6658e19af610c31c38ab006488430dacaff17606`; Stage 3 formal report blob `a760c37e47e639df870fe11cd5dbe69e529a669b`.
- **Status:** FORMALIZED / UNPROMOTED / NOT_TESTED. This is a conditional derivation from the inspected implementation and validator, not a test result or proof of production correctness.
- **Limitations:** Preconditions require valid envelopes and unique IDs within each input. The comparator compares full JSON serialization, does not sort by semantic sequence or enforce sequence monotonicity, and does not validate event-type-specific payload shape. JSON object key order is canonicalized; array order within nested payloads remains significant. No game, provider, real-data, rights, training, production, or live-use claim follows.
- **Falsifiers:** Any counterexample on valid exact-revision inputs to identity, reversal, shared extension, or field mutation; any output that violates the disjoint ID partition/count equations; or a source change to validator/equality/output semantics that invalidates the preconditions.
- **Project implication:** Four candidate metamorphic tests are formally specified. Array-order invariance is already represented by one test and is distinct from changing the semantic `sequence` field. No implementation/test edits or acceptance checkbox changes were made.
- **Report:** `research/OW2-TEST-002-REPLAY-DIFF-STAGE3-FORMAL-DECOMPOSITION-2026-12-16.md`; commit `6fe1746770496d586820ec03975dc968141ad559`.


### OW2-KNOW-032 — Comparator metamorphic laws require a restricted JSON-safe accepted domain

- **Task/run:** TASK-OW2-TEST-002-REPLAY-DIFF-001; Run 6 / Global Cycle 169 / Overwatch Module Cycle 168 / Turn 1.
- **Claim:** The four comparator metamorphic laws (identity, direction reversal, shared-disjoint extension, single-field mutation) are sound under explicit valid-input preconditions, but the current Python callable's accepted object domain is broader than the JSON-safe domain needed to establish total deterministic behavior. `isinstance` checks admit list/dict/str subclasses; payload validation is shallow; mixed mapping keys, custom objects, cycles and non-finite numeric values can create serialization ambiguity/failure. Python `json.loads` accepts NaN/Infinity unless parse_constant rejects them.
- **Evidence class:** DERIVATION + STATIC_REVIEW; exact source comparator blob 5ceee9033973ed8f0cb54c231999e13dea294d27 and tests blob 6658e19af610c31c38ab006488430dacaff17606; Stage 5 report 8dcc427b58c12a1c498e2fea03b85dae765bf5ea.
- **Scope:** Python implementation's direct-call boundary and CLI JSON parsing semantics only; not a reproduced failure, not an empirical reliability result, and not evidence of a live/game/provider issue.
- **Proposed preconditions:** exact built-in list/dict/str; recursive JSON-safe built-in tree; string object keys; finite floats; no cycles/custom objects; unique IDs per replay; stable inputs. Keep event IDs opaque exact strings with no normalization.
- **Relation refinements:** MR-2 swaps exact added/removed arrays and counts, swaps changed snapshots, preserves sorted order and unchanged IDs; MR-3 requires appended IDs disjoint from both original sets and appends them to sorted unchanged-ID union; MR-4 requires a valid mutation that changes compact sorted-key JSON representation. Existing array-order test remains distinct from semantic sequence mutation.
- **Counterevidence/limits:** CLI inputs from ordinary JSON files are narrower than arbitrary direct Python objects, though standard Python JSON parser accepts NaN/Infinity by default. No dynamic reproduction was run. Strict validation may add traversal cost; no benchmark exists.
- **Falsifiers:** a valid strict-domain counterexample to any relation; proof that current public API contract explicitly excludes non-JSON Python objects; or measured hardening cost exceeding the justified reliability benefit.
- **Project implication:** Stage 6 must decide whether strict JSON-safe validation is within this feature's acceptance or should be tracked as a separate contract-hardening task. No code/test change authorized or implemented.
- **Status:** UNPROMOTED / NOT_TESTED.



### OW2-KNOW-032 — Stage 6 contract-scope synthesis addendum

- **Run/task:** Run 6 / Global Cycle 170 / Overwatch Module Cycle 169 / Turn 1; TASK-OW2-TEST-002-REPLAY-DIFF-001.
- **Decision:** The JSON-safe domain is part of the replay comparator's public contract and eventual acceptance boundary. Its implementation is a separate bounded hardening child task, but a prerequisite for closing public Python API acceptance; it is not a separate product feature and must not be folded into the metamorphic-test change set.
- **Contract candidate:** exact built-in JSON containers/scalars; recursive JSON-safe tree; string keys; finite floats; no cycles/custom objects; unique non-empty opaque IDs per replay; stable inputs; reject NaN/Infinity in CLI parsing. No ID normalization.
- **Evidence:** DEFINITION + DERIVATION + STATIC_REVIEW; comparator blob 5ceee9033973ed8f0cb54c231999e13dea294d27; tests blob 6658e19af610c31c38ab006488430dacaff17606; Stage 6 report 3b02c4e73e4762dde33a1f14e76bdc76bd1f1374.
- **Limitations:** no dynamic reproduction, tests, compile, CLI, CI, benchmark, or runtime. This is not a reproduced defect or empirical reliability result. OW2-KNOW-032 remains UNPROMOTED / NOT_TESTED.
- **Falsifier/review trigger:** documented private-caller contract that guarantees JSON-only values and narrows public API; valid JSON-domain counterexample; validator bypass; or measured hardening cost disproportionate to benefit.

### OW2-KNOW-032 — Stage 7 claim certification addendum

- Run/task: Run 6 / Global Cycle 171 / Overwatch Module Cycle 170 / Turn 1; TASK-OW2-TEST-002-REPLAY-DIFF-001.
- Certification: CERTIFIED_WITH_LIMITS for a static Python direct-call/CLI accepted-domain claim only. Evidence class remains DERIVATION + STATIC_REVIEW; no dynamic reproduction or empirical result.
- Exact evidence: comparator blob 5ceee9033973ed8f0cb54c231999e13dea294d27; focused tests blob 6658e19af610c31c38ab006488430dacaff17606; Stage 5 report blob 2a0cfd0a824aeb0435ccc528d4e2da1690e1fe2e; Stage 6 report blob 3fd46f351c218a224b9df528d4e2da1690e1fe2e; Stage 7 report blob 9e8c4164a6e1770ce43df6646576ac1d32c2f655.
- Bounded statement: current comparator shallow/broad input validation does not enforce JSON-safe preconditions needed for total deterministic reasoning across arbitrary direct Python inputs; CLI parsing also accepts non-finite constants by default. This is a static contract gap, not an executed failure.
- Lineage: OW2-SRC-080 → OW2-KNOW-030 (external method claim in the paper's studied systems only) → ADAPT-OW2-035 (project-specific derivation). No paper result or fault-detection percentage is transferred to this comparator.
- Counterevidence/limits: current CLI callers usually provide JSON-decoded values, but json.loads admits NaN/Infinity absent parse_constant; direct Python callers can supply broader objects. No runtime or mutation evidence exists. Proposed validation traversal cost remains unmeasured.
- Falsifiers/review triggers: documented enforced JSON-only caller boundary; valid-domain counterexample; validator bypass; or measured hardening/test maintenance cost disproportionate to benefit.
- Promotion gate: acceptance evidence FAIL/NOT_RUN; adaptation incremental value NOT_ESTABLISHED; no promotion candidate registered. Status: CERTIFIED_WITH_LIMITS / UNPROMOTED / NOT_TESTED.


### Stage 7 citation correction — OW2-KNOW-032 / ADAPT-OW2-035

- The Stage 7 certification report's initial Stage 5 report blob transcription is superseded. Correct Stage 5 report blob: 2a0cfd0a824aeb0435ccc61254f5434808199b14.
- Current corrected Stage 7 report: modules/overwatch-2/research/OW2-TEST-002-REPLAY-DIFF-STAGE7-CLAIM-CERTIFICATION-2026-12-16.md; blob 5cc579291693be965d7cd1e04d82fd024a793e9e.
- This is a citation-only correction; certification status and conclusions are unchanged.


### OW2-KNOW-033 — Event-time provenance and revision-aware aggregation for parallel video workers

- **Run/task:** Run 7 / Global Cycle 174 / Overwatch Module Cycle 173 / Turn 1; TASK-OW2-VIDEO-INGEST-001.
- **Claim:** For a finite video pipeline that permits out-of-order parallel worker completion and retry/redelivery, source-event time must remain distinct from ingestion/processing/commit time. Aggregation should order observations by source PTS/time base, treat partial coverage as provisional, preserve late or conflicting results as append-only revisions, and accept duplicate attempts through deterministic idempotent job/result identity rather than assuming exactly-once execution.
- **Evidence lineage:** OW2-SRC-081 (Dataflow Model, full-text PVLDB paper) supports event-time/processing-time separation and revision/late-data semantics in its studied distributed dataflow domain; OW2-SRC-082 (VideoScout, full-text arXiv preprint) supports adaptive chunk inspection and rewatching under bounded context, with important task/model limitations; OW2-SRC-085 supports keyframe-constrained segmentation and timestamp/seek caveats; OW2-SRC-086 supports redelivery/idempotent consumer design. OW2-SRC-087 constrains a possible same-host SQLite WAL queue. Stage 2 report: modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE2-ORTHOGONAL-RESEARCH-2026-12-16.md; commit 20544a7ec210e7b72d58a20c8ed2997a7b41e219.
- **Evidence class:** EXTERNAL + DERIVATION + STATIC_REVIEW. No project code, media, worker queue, or runtime was executed.
- **Bounded domain:** Proposed finite offline VOD pipeline with immutable source references, virtual PTS-range chunks, multiple independent workers, retry/redelivery, and append-only result history. This is not a general theorem and does not prove the chosen queue/segmenter will satisfy the contract.
- **Project implication:** Preserve source PTS/time base, deterministic chunk/job identity, worker/attempt/lease lineage, event-time ordering, provisional completeness and revisioned aggregation. SQLite WAL is only a local same-host candidate; remote ChatGPT loops exchange versioned GitHub artifacts, not a shared WAL database.
- **Counterevidence/limits:** Dataflow studies unbounded distributed streams; VideoScout is a 7B visual-only trained agent and its chunk schedule/benchmark results do not transfer. FFmpeg segment boundaries may move to keyframes. Queue idempotency and fencing remain design proposals; no benchmark or test validates them.
- **Falsifiers/review triggers:** exact-revision tests expose event-time misordering, stale-lease overwrite or duplicate side effects; a source fixture shows virtual chunk mapping cannot preserve PTS; or measured contention/storage results overturn the virtual-chunk/local-queue tradeoff.
- **Status:** PROPOSED / CERTIFIED_FOR_DESIGN_DISCUSSION_ONLY / NOT_IMPLEMENTED / NOT_TESTED / UNPROMOTED.


### OW2-KNOW-034 — Deterministic content identifiers require injective typed canonical encoding

- **Run/task:** Run 7 / Global Cycle 179 / Overwatch Module Cycle 178 / Turn 1; TASK-OW2-VIDEO-INGEST-001 Stage 5.
- **Claim:** A cryptographic digest produces a reproducible identifier for a typed input tuple only when the tuple is first mapped to a deterministic, unambiguous byte representation. The serialization must be injective over the accepted tuple domain; otherwise distinct tuples can share the same preimage bytes even when the hash function is collision-resistant. A version/domain tag and explicit field encoding are required to prevent schema reinterpretation.
- **I/P/V/E:** I = (source_sha256, stream_index, start_pts, end_pts, config_hash); P = fixed typed encoding, canonical field order, unambiguous length/delimiter rules, version and domain separation; V = deterministic cross-run test vectors and distinct-tuple separation tests (NOT_RUN); E = static derivation from the reviewed chunk-ID definition.
- **Evidence class:** DEFINITION + DERIVATION + STATIC_REVIEW. No collision was executed or observed.
- **Provenance:** first-batch algorithm blob 417f0fb5ac75d02576d8dfb17ad5d1f622f9ec09; Stage 5 adversarial review research/OW2-VIDEO-INGEST-STAGE5-ADVERSARIAL-REVIEW-2026-12-16.md.
- **Scope/assumptions:** Deterministic source, stream, PTS interval, and configuration identities in an offline chunk-manifest system; SHA-256 is assumed collision-resistant for the intended use. This claim concerns serialization correctness, not proof of source authority or data truth.
- **Uncertainty/counterevidence:** The algorithm already requires an unambiguous canonical encoding, so the review identifies an underspecified contract rather than demonstrating an implementation defect. A formally specified encoding may already exist outside the reviewed artifact; none was referenced there.
- **Falsifiers/review triggers:** Two distinct accepted typed tuples encode to identical bytes; identical tuples encode differently across supported implementations; or a schema change reinterprets an identifier without changing its domain/version tag.
- **Module implication/adaptation:** Specify a versioned typed length-delimited encoding, domain separation, canonical source-list ordering, and published test vectors before implementing deterministic chunk/job IDs. Keep the proposal unpromoted until exact-revision tests pass.
- **Status:** DERIVED / DESIGN REQUIREMENT / NOT_IMPLEMENTED / NOT_TESTED / UNPROMOTED.


### OW2-KNOW-035 — PTS-only intervals require an explicit equal-timestamp ownership rule

- **Run/task:** Run 7 / Global Cycle 180 / Overwatch Module Cycle 179 / Turn 1; TASK-OW2-VIDEO-INGEST-001 Stage 6.
- **Claim:** A PTS-only half-open interval mapping does not by itself distinguish multiple decoded frames carrying the same PTS. To guarantee exactly-one ownership without arbitrary omission or duplication, the chunking contract must either keep each equal-PTS group indivisible or introduce an explicit secondary ordinal boundary key. The chosen tie policy changes chunk cardinality/duration and must be reflected in coverage validation.
- **I/P/V/E:** I = decoded frame records with (stream_index, PTS, frame_ordinal); P = group equal PTS values and assign each group wholly to one adjacent half-open PTS interval; V = synthetic duplicate-PTS fixtures with set-equality ownership assertions (NOT_RUN); E = mathematical derivation from non-injective mapping of multiple frame records to one PTS coordinate.
- **Evidence class:** DEFINITION + DERIVATION + STATIC_REVIEW. No real media was inspected and no duplicate-PTS runtime case was executed.
- **Provenance:** algorithm blob 417f0fb5ac75d02576d8dfb17ad5d1f622f9ec09; Stage 5 review blob 2abb3a90546af763abfc4895694c8b8413178309; Stage 6 synthesis report modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE6-DIALECTIC-SYNTHESIS-2026-12-16.md.
- **Scope/assumptions:** Time-based chunk ownership over decoded frames with integer presentation timestamps. Does not claim that all decoders produce identical ordinals or that PTS is always available.
- **Uncertainty/counterevidence:** The source algorithm already says each frame is assigned exactly once, but does not define behavior for repeated PTS. A separate ordinal tie-breaker can partition equal-PTS frames if explicitly specified; the recommended default groups them to preserve time-based semantics.
- **Falsifiers/review triggers:** A formal proof or executable contract demonstrates unique ownership for equal-PTS frames without a tie rule; or the selected decoder/source guarantees strictly unique PTS for the entire accepted domain.
- **Module implication/adaptation:** Define equal-PTS group semantics, explicit terminal-domain sentinel, and frame-ID set-equality validation before generating time-based chunk plans. Keep recommendation unpromoted until synthetic tests and exact-revision review pass.
- **Status:** DERIVED / DESIGN REQUIREMENT / NOT_IMPLEMENTED / NOT_TESTED / UNPROMOTED.


### OW2-KNOW-036 — P0 schema and publication repairs have a semantic dependency order

- **Run/task:** Run 7 / Global Cycle 183 / Overwatch Module Cycle 182 / Turn 1; TASK-OW2-VIDEO-INGEST-001 Stage 9 Step 1.
- **Claim:** The Stage 8 P0 corrections are dependency-linked: ordinal frame ownership (P0-02) and field-level nullable-measurement semantics (P0-03) must be defined before they can be encoded reliably in a normative schema/validator (P0-01); publication durability (P0-04) must then be specified against the stable manifest/commit-record contract and an explicitly selected OS/filesystem profile. Canonical ID preimage grammar (S8-P1-05) is a prerequisite to emitting deterministic IDs; otherwise IDs must remain explicitly unavailable until the profile is fixed.
- **I/P/V/E:** I = Stage 8 P0-01..04 findings, Stage 8 cross-cutting amendments, Stage 6 OW2-KNOW-035 equal-PTS ownership finding, and charter v0.1; P = semantic primitives → normative schema/validator → platform-specific publication protocol; V = independent schema/validator agreement, synthetic ordinal/null fixtures, canonical-byte vectors where IDs are enabled, and platform-specific fault injection (NOT_RUN); E = dependency derivation from the required semantics and outputs of each contract layer.
- **Evidence class:** DERIVATION + STATIC_REVIEW.
- **Provenance:** Stage 8 review blob 557b52d0759317879e47b150142b5963efe0191; Stage 6 OW2-KNOW-035 in this ledger; charter v0.1 blob db4c688086d2a922f9dab21986301d21eda52924; Stage 9 Step 1 report blob 57a7ba14ff305a7313ca882d86205583811af8d3.
- **Scope/assumptions:** Design dependency order for the v0.2 video-ingestion contract only. Assumes the manifest requires deterministic chunk/frame identity and that publication uses a commit/visibility protocol. No target platform or decoder is selected.
- **Uncertainty/counterevidence:** Some schema fields can be drafted before all semantics are final, and P0-04 platform research can proceed in parallel; the ordering concerns final normative acceptance, not every preparatory investigation. The target OS/filesystem remains unspecified.
- **Falsifiers/review triggers:** An independently specified and tested validator proves ownership/null semantics unambiguous without prior semantic decisions; deterministic IDs are proven by an already-pinned canonical profile; or the publication platform profile changes.
- **Module implication/adaptation:** Process P0-02 and P0-03 as separate bounded turns, integrate them in P0-01, then complete P0-04 after platform selection. Elevate S8-P1-05 to a schema dependency if deterministic IDs are mandatory; otherwise validator must reject premature IDs or mark them NOT_COMPUTED.
- **Status:** DERIVED / PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / UNPROMOTED.


### OW2-KNOW-037 — Ordinal ownership must be map-scoped, segment-bounded, and equal-PTS-group aligned

- **Run/task:** Run 7 / Global Cycle 184 / Overwatch Module Cycle 183 / Turn 1; TASK-OW2-VIDEO-INGEST-001 Stage 9 Step 2.
- **Claim:** Within an immutable timestamp-map revision, each eligible frame receives one contiguous map-scoped ordinal in the pinned decoder's presentation-output order. Primary chunk ownership is a half-open ordinal interval contained within one monotonic PTS segment, with boundaries aligned to indivisible equal-PTS groups. Exact disjoint partition of each segment's eligible ordinal domain gives exactly one primary owner per eligible frame; quarantined frames have no eligible ordinal or primary owner.
- **I/P/V/E:** I = Stage 4 timestamp-map/chunk algorithm, Stage 7 ordinal fields and equal-PTS policy, Stage 8 P0 ownership ambiguity, Stage 9 Step 1 dependency order, and OW2-KNOW-035; P = assign map-scoped ordinals after deterministic output-order classification, form segment-scoped equal-PTS groups, and partition each segment with group-aligned half-open ordinal intervals; V = synthetic B-frame, repeated/missing/negative/non-monotonic PTS, segment-boundary, oversized-group, overlap, quarantine, and terminal-sentinel fixtures plus exact set/interval reconciliation (NOT_RUN); E = a PTS coordinate is not injective over frame records, while a map-scoped ordinal is a discrete identity/ownership coordinate once decoder ordering is pinned.
- **Evidence class:** DERIVATION + STATIC_REVIEW.
- **Provenance:** Stage 4 algorithm blob 417f0fb5ac75d02576d8dfb17ad5d1f622f9ec09; Stage 7 schema blob eef7bbdb03de4b8833a7069f6f1e181ff5acbd7c; Stage 8 review blob 557b52d0759317879e47b150142b5963efe0191; Stage 9 Step 1 report blob 57a7ba14ff305a7313ca882d86205583811af8d3; charter v0.1 blob db4c688086d2a922f9dab21986301d21eda52924; prior claim OW2-KNOW-035.
- **Assumptions/uncertainty:** decoder output order is stable presentation order under a pinned toolchain; a PTS decrease or explicit discontinuity starts a new segment; missing-PTS frames are quarantined. Decoder equivalence and these rules remain untested.
- **Falsifiers:** any eligible ordinal is missing/duplicated; two pinned identical inputs produce different ordinal maps; a chunk splits an equal-PTS group or crosses a segment; interval union/disjointness fails; or a quarantined frame is assigned primary ownership.
- **Module implication:** v0.2 should make ordinal ranges authoritative, retain PTS/DTS as attributes, encode segment/group/boundary kinds, and reject premature hash IDs until canonical preimage grammar is fixed.
- **Status:** PROPOSED / DERIVED / NOT_IMPLEMENTED / NOT_TESTED / UNPROMOTED.


### OW2-KNOW-038 — Per-metric tagged availability prevents zero/missing conflation and detached-reason ambiguity

- **Origin:** Run 7 / Global Cycle 185 / Overwatch Module Cycle 184 / Turn 1; TASK-OW2-VIDEO-INGEST-001 Stage 9 Step 3, P0-03.
- **Claim:** For numeric telemetry, a typed per-metric union that requires either a non-null typed value with origin/unit/provenance or an unavailable state with a closed reason bound to that same metric makes zero-versus-unavailable semantics explicit and removes the detached-reason synchronization ambiguity present in the v0.1 example.
- **Evidence class:** DEFINITION + DERIVATION + STATIC_REPOSITORY_REVIEW.
- **Provenance:** Stage 7 schema v0.1 blob eef7bbdb03de4b8833a7069f6f1e181ff5acbd7c; Stage 8 review blob 590528f26b64850c20a37ef31d119dd7d447067d; Stage 9 dependency-order blob 57a7ba14ff305a7313ca882d86205583811af8d3; Stage 9 Step 3 report modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE9-STEP3-P0-03-TYPED-NULL-MEASUREMENTS-2026-12-18.md.
- **Method:** Static comparison of the v0.1 nullable scalar fields and detached telemetry_availability object; derived mutually exclusive VALUE/UNAVAILABLE semantics, a closed reason vocabulary, paired-rational rules, and adversarial acceptance/rejection fixtures.
- **Assumptions:** Metric field types and canonical units are defined by the eventual versioned schema; provenance references resolve to immutable evidence records.
- **Counterevidence / limitations:** A tagged union can still contain false measurements or false provenance; it does not prove source truth, authority, rights, instrumentation accuracy, or correct formulas. Strict semantic enforcement requires P0-01 implementation and tests.
- **Falsifier:** Any accepted record permits a null VALUE, a value in an UNAVAILABLE variant, an unbound/missing reason, a contradictory value/reason pair, or a half-present rational measurement.
- **I/P/V/E:** I=repository schema/review/dependency artifacts; P=not applicable; V=static review and derived synthetic case definitions only, no execution; E=no new external source intake in this contract-definition step.
- **Module implication:** P0-01 must encode each metric as a discriminated value/unavailable union and reject detached or contradictory availability data; later aggregation must preserve per-metric origin, reason, unit, and lineage.
- **Adaptation tests:** N01–N22 specified in the Stage 9 Step 3 report; NOT_RUN.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / UNPROMOTED.



### NO_NEW_CLAIM — Run 7 / Global Cycle 186 / Overwatch Module Cycle 185 / Turn 2

- **Task:** TASK-OW2-GAMEPLAY-TELEMETRY-001 / OW2-GT-001.
- **Reason:** This bounded turn performed governance/task registration and issue-pointer initialization only. No paper full text was ingested, no method/result was extracted, and no new scientific or project-technical claim is asserted.
- **Search scope:** No new literature search or full-text review in this turn. Prior search results for Switchboard, QuickVideo, VODvis and esports performance frameworks remain discovery candidates only and are not reclassified as source-intake evidence.
- **Evidence:** USER_DIRECTION + STATIC_REPOSITORY_REVIEW; no scientific claim.
- **Status:** NO_NEW_CLAIM; no source ledger, adaptation ledger or promoted-claims ledger entry created.
- **Next:** Stage 2 orthogonal concept research; inspect at most two full-text papers and record no more than two new claims.



### NO_NEW_CLAIM — Run 7 / Global Cycle 188 / Overwatch Module Cycle 187 / Turn 7 continuation — slot 1
- **Task:** TASK-OW2-VIDEO-INGEST-001 / Stage 9 Step 4 P0-01.
- **Search scope:** No external literature search or full-text paper review; bounded work was static synthesis of Stage 7 schema, Stage 8 adversarial review, and Stage 9 P0-02/P0-03 specifications.
- **Reason:** No external source claim meets the full-text evidence gate in this turn. The P0-01 design derivation is recorded in its report and is not counted as a literature claim.
- **Status:** NO_NEW_CLAIM; no source/adaptation/promotion entry created.

### NO_NEW_CLAIM — Run 7 / Global Cycle 188 / Overwatch Module Cycle 187 / Turn 7 continuation — slot 2
- **Task:** TASK-OW2-VIDEO-INGEST-001 / Stage 9 Step 4 P0-01.
- **Search scope:** Same bounded P0-01 synthesis; no independent external full-text source intake performed.
- **Reason:** Second claim slot remains unfilled rather than inventing a second source-backed claim.
- **Status:** NO_NEW_CLAIM; no source/adaptation/promotion entry created.


## OW2-KNOW-041 — CFR timestamp agreement does not certify VFR or ordinal chunk ownership

- **Task/stage:** TASK-OW2-VIDEO-INGEST-001; Run 7 / Global Cycle 189 / Overwatch Module Cycle 188 / Turn 1; Stage 9 Step 5.
- **Claim:** Agreement between two decoders on a short CFR synthetic clip is a narrow compatibility observation; it does not establish VFR timestamp correctness, B-frame presentation order, repeated-PTS group integrity, discontinuity classification, or exact ordinal chunk coverage.
- **Evidence class:** DERIVATION + USER_REPORTED_OBSERVATION + STATIC_REVIEW.
- **Provenance:** User-provided BUILD-006K transcript; Stage 4 P0-01 report blob 37648220babdeae63007ac3e17402d23acfab762; Stage 8 E9 requirements blob 557b52d0759317879e47b150142b5963efe0191e; P0-02 semantics blob 887221a887fed83517669f101a72dfba9d1dc409; Stage 5 report blob 39015bac02b3fe4d8b72fe1d8ebf6179dce0c14f.
- **Scope/method:** Compare the reported 20-frame/2-second/10-fps CFR result with the explicitly untested PTS pathologies and ordinal invariants. No independent local execution or real media was used.
- **Assumptions:** The supplied fixture was generated as CFR and the captured command output is accurate.
- **Uncertainty/alternative:** The observed timestamp agreement applies only to the supplied fixture and exact tool versions; it may not generalize to VFR, other codecs, or timestamp pathologies.
- **Counterevidence:** A pinned-decoder synthetic suite with independently specified VFR/B-frame/PTS expected maps could validate those specific cases; it has not been run.
- **Falsifier:** Repeated pinned-input runs or oracle comparisons showing that the CFR fixture alone exercises all listed pathologies would challenge this scope distinction; otherwise broader fixtures are required.
- **Project implication:** Keep VFR/B-frame/PTS/ordinal coverage as separate correctness gates; do not promote BUILD-006K CFR evidence to general chunk correctness.
- **Status:** DERIVED; NOT_TESTED beyond the user-reported CFR fixture; UNPROMOTED.

## OW2-KNOW-042 — Event labels require frame evidence and clock uncertainty; chapters are not event ground truth

- **Task/stage:** TASK-OW2-VIDEO-INGEST-001; Run 7 / Global Cycle 189 / Overwatch Module Cycle 188 / Turn 1; Stage 9 Step 5.
- **Claim:** A video chapter marker or creator description can guide navigation and candidate selection but cannot establish a frame-level gameplay event timestamp. An event label must retain immutable frame/source/timebase lineage, observed-versus-inferred status, and timestamp uncertainty; cross-chunk events retain one event identity with multiple evidence references.
- **Evidence class:** DERIVATION + STATIC_REPOSITORY_REVIEW.
- **Provenance:** Canonical catalog/math blob e246e4aea8e3b41ba9741242b45ac0f674df992e (temporal-envelope section and repeated chapter-vs-event warnings); Stage 4 P0-01 annotation-sidecar requirements blob 37648220babdeae63007ac3e17402d23acfab762; Stage 5 report blob 39015bac02b3fe4d8b72fe1d8ebf6179dce0c14f.
- **Scope/method:** Reconcile event-time uncertainty representation with ingestion's immutable frame/chunk ownership and the independent gameplay-telemetry sidecar boundary.
- **Assumptions:** Event times come from frame-level evidence or a separately identified annotation process, not chapter metadata alone.
- **Uncertainty/alternative:** Chapters are useful weak priors/search hints; they may become evidence only after independent frame-level review.
- **Counterevidence:** A source-authoritative chapter contract could establish exact event-time semantics for a specific field; none is established for the catalog entries.
- **Falsifier:** An authoritative source contract plus independently verified alignment could show a particular chapter field is exact event ground truth.
- **Project implication:** Keep labels in immutable sidecars; retain event identity across chunk boundaries; never treat chunk boundaries, chapter markers, or descriptions as event truth.
- **Status:** DERIVED; STATIC_ONLY; NOT_PROMOTED.


## OW2-KNOW-043 — Game-conditioned FPS clip classification is a baseline candidate, with a measured low-resource Overwatch 2 penalty in the cited study

- **Task/stage:** TASK-OW2-GAMEPLAY-TELEMETRY-001; Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / Turn 1; Stage 2.
- **Claim:** Edithal et al. describe one-second FPS clip classification using 32 sampled RGB frames and game-conditioned X-CLIP prompts. Their reported OW2 subset is 137 positive events plus 99 background intervals; non-quantized results are 89.7% accuracy / 0.90 mean F-score / 0.99 OVO AUC, while quantized results fall to 76.9% / 0.76 / 0.95.
- **Evidence class:** EXTERNAL; full-text arXiv preprint result, not local replication.
- **Provenance:** OW2-SRC-097; full PDF https://arxiv.org/pdf/2505.07721; retrieved 2026-12-18; research note modules/overwatch-2/research/OW2-GAMEPLAY-LABEL-AUTOMATION-STAGE2-ORTHOGONAL-RESEARCH-2026-12-18.md.
- **Scope/method:** The paper reports a five-FPS-game, 110 GB captured dataset with 4,408 positive and 2,745 background intervals; OW2 has 137 positive and 99 background examples. It uses VIA human interval labels and a game-conditioned prompt.
- **Assumptions/uncertainty:** Paper-reported split grouping is insufficiently detailed in the inspected text to certify creator/video/match leakage control. The dataset is not the user's YouTube catalog and has no healer-response label taxonomy.
- **Alternative/counterevidence:** The aggregate accuracy may conceal rare-class weakness; event definitions, capture conditions, prompt construction, and class balance may explain much of the performance. Quantization may reduce resource cost but substantially reduce OW2 classification quality.
- **Falsifier/review trigger:** Full-text correction or independent reproduction that contradicts the reported OW2 subset/metrics; future eligible OW2 corpus evaluation showing the baseline does not beat simple baselines.
- **Project implication:** Retain one-second game-conditioned clip classification as a baseline candidate only. Compare per-class precision/recall/F1, boundary error, false events/minute, and group-held-out performance. Do not assume transfer or quantize without an OW2-specific matched evaluation.
- **Status:** SOURCE_INGESTED; NOT_REPLICATED; ADAPTATION_PROPOSED; UNPROMOTED.

## OW2-KNOW-044 — Boundary-centric active review may reduce annotation cost after warm-start, but can fail during cold start

- **Task/stage:** TASK-OW2-GAMEPLAY-TELEMETRY-001; Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / Turn 1; Stage 2.
- **Claim:** B-ACT ranks videos by mean predictive entropy, then selects candidate transition frames using neighborhood uncertainty, class ambiguity and temporal prediction change; it labels boundary frames while retaining surrounding unlabeled context. The paper reports stronger listed sparse-budget temporal segmentation metrics on GTEA, 50Salads and Breakfast at 0.16–0.5% labeled-frame budgets, but reports cold-start regimes where uncertainty-based selection can be no better than random.
- **Evidence class:** EXTERNAL; full-text arXiv preprint result, not local replication.
- **Provenance:** OW2-SRC-098; full text https://arxiv.org/abs/2604.15173; retrieved 2026-12-18; research note modules/overwatch-2/research/OW2-GAMEPLAY-LABEL-AUTOMATION-STAGE2-ORTHOGONAL-RESEARCH-2026-12-18.md.
- **Scope/method:** GTEA, 50Salads and Breakfast; 10 MC-dropout passes, 20-frame context, five queried boundaries per selected video; total label budgets 0.5% GTEA and 0.16% 50Salads/Breakfast.
- **Assumptions/uncertainty:** These are human-activity datasets, not Overwatch. Game events may overlap and require interval/relationship labels rather than a single action class at one frame.
- **Alternative/counterevidence:** Model-predicted boundaries may be spurious during cold start; random/equidistant review may be superior before the model learns a discriminative event representation.
- **Falsifier/review trigger:** On a future eligible OW2 pilot, boundary-prioritized review fails to reduce reviewer time at matched event-level F1 and onset/offset error, or performs worse than random/equidistant selection.
- **Project implication:** Consider random/equidistant seed annotation followed by boundary-uncertainty prioritization only after predeclared warm-start criteria pass. Reviewers must see context while labels preserve exact source/frame/timebase lineage.
- **Status:** SOURCE_INGESTED; NOT_REPLICATED; ADAPTATION_PROPOSED; UNPROMOTED.

### Counter correction — Stage 2 gameplay telemetry literature intake

- **Supersedes:** The provisional Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / Turn 1 labels written in the Stage 2 gameplay-telemetry sign-in, report, pointer preflight, checklist and handoff entries. Those counters were mistakenly borrowed from the separate video-ingestion continuation.
- **Authoritative task-local counters:** The prior gameplay-telemetry handoff (Stage 1 registration) explicitly records its next action as Run 7 / Global Cycle 187 / Overwatch Module Cycle 186 / Turn 1 — Stage 2. The root footer independently records the gameplay-telemetry lane at Stage 1 registration and points to Stage 2 as its next bounded action. The root footer's overall video-ingestion lane remains Run 7 / Global Cycle 189 and is not overwritten or regressed.
- **Effective counters for this gameplay-telemetry turn:** Run 7 / Global Cycle 187 / Overwatch Module Cycle 186 / Turn 1; Stage 2. This correction changes metadata only; it does not alter the two claims, sources, methods, artifacts, or evidence status.
- **Status:** COUNTER_METADATA_CORRECTED; historical entries preserved.



## OW2-KNOW-045 — Salient point supervision can align proposal-center confidence, but is not an event boundary

- **Task/stage:** TASK-OW2-GAMEPLAY-TELEMETRY-001; Run 7 / Global Cycle 188 / Overwatch Module Cycle 187 / Turn 1; Stage 3.
- **Claim:** TSP-Net's point-level temporal localization formulation uses a salient point and normalized proposal-center displacement to supervise a center-alignment score; it also softens center labels to avoid treating every proposal without the point as wholly negative. This is evidence for point-supervised proposal ranking, not for treating the point as an onset/offset timestamp.
- **Evidence class:** EXTERNAL; CVPR 2024 full-text paper, not local replication.
- **Provenance:** OW2-SRC-099; official CVF full text, retrieved 2026-12-18; research note modules/overwatch-2/research/OW2-GAMEPLAY-LABEL-AUTOMATION-STAGE3-MATHEMATICAL-DECOMPOSITION-2026-12-18.md.
- **Scope/method:** Point-level weakly-supervised temporal action localization on THUMOS’14, GTEA and BEOID; Sections 3.1–3.3; normalized point position within proposal interval and center-label loss.
- **Assumptions/uncertainty:** Annotator-selected point tends to lie in a salient/central portion of the instance; individual preferences and event semantics can violate this.
- **Alternative/counterevidence:** A support response point may mark first visible action, strongest action, or a convenient review timestamp rather than event center. Short/co-occurring events may have no stable center.
- **Falsifier:** On a future eligible OW2 sample, point-supervised scores do not rank complete intervals better than class-only scoring, or adjudicators show poor consistency in salient-point placement.
- **Project implication:** If point labels are used as cheap seeds, type them explicitly (SALIENT_POINT vs EVENT_OCCURRENCE_POINT); never reinterpret them as interval endpoints. Preserve interval bounds and uncertainty separately.
- **Status:** SOURCE_INGESTED; NOT_REPLICATED; TRANSFER_UNTESTED; UNPROMOTED.

## OW2-KNOW-046 — Proposal confidence and interval-boundary refinement are separate signals and must be constrained by event identity

- **Task/stage:** TASK-OW2-GAMEPLAY-TELEMETRY-001; Run 7 / Global Cycle 188 / Overwatch Module Cycle 187 / Turn 1; Stage 3.
- **Claim:** TSP-Net combines actionness, class probability and center score for proposal confidence, then uses confidence and IoU-weighted neighboring proposals to refine start/end boundaries. Its ablations report distinct contributions from proposal learning, center-label generation, point updating and boundary adaptation.
- **Evidence class:** EXTERNAL; CVPR 2024 full-text paper, not local replication.
- **Provenance:** OW2-SRC-099; Sections 3.2–3.5 and Tables 1–9; official CVF full text, retrieved 2026-12-18.
- **Scope/method:** P-TAL benchmarks THUMOS’14, GTEA, BEOID. The paper combines semantic scores and IoU-weighted proposal-neighborhood refinement.
- **Assumptions/uncertainty:** Neighboring high-overlap proposals may refer to the same event. This can fail for simultaneous/overlapping game events.
- **Alternative/counterevidence:** High-IoU intervals can represent different actors, abilities or causal roles; endpoint averaging may merge distinct events or blur short actions.
- **Falsifier:** On an eligible OW2 holdout, confidence-plus-overlap refinement worsens interval quality or increases event merge/split errors relative to unrefined proposals.
- **Project implication:** Keep actionness, class score, center/point evidence, and boundary uncertainty distinct. Constrain any future refinement by event class, actor/target identity and adjudicated event grouping; temporal IoU alone is insufficient.
- **Status:** SOURCE_INGESTED; NOT_REPLICATED; TRANSFER_UNTESTED; UNPROMOTED.


## OW2-KNOW-047 — Candidate-pool decoding cost is distinct from downstream frame/token budget

- **Task/stage:** TASK-OW2-VIDEO-INGEST-001; Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / Turn 1; Stage 9 Step 6.
- **Claim:** LoHi models front-end decode latency as dependent on the codec GOPs touched and the in-GOP decode depths of selected P-frames, approximately T_dec = G·t_I + (Σ d_k)·t_P in its simplified P-frame treatment. In its tested long-video setup, dense 1-FPS candidate decoding had a decode-latency gap up to 7.4× versus a fixed 256-frame pool on 60-minute videos. Therefore, a fixed downstream VLM token budget does not by itself bound candidate-pool decoding work.
- **Evidence class:** EXTERNAL; full-text arXiv v1, not local replication.
- **Provenance:** OW2-SRC-100; Dong et al., arXiv:2610.04318v1; Sections 3.3–5 and appendices; retrieved 2026-12-18.
- **Scope/method:** Long-video VLM inference, H.264 GOP dependencies, frame/resolution allocation, Qwen3-VL-4B/8B, VideoMME/MLVU/LVBench and 10/30/60-minute profiling. The paper's reported hardware, codecs, model and frame policies define its evaluation context.
- **Assumptions:** GOP/I-frame/P-frame approximation is applicable to the codec stream and decode policy being profiled; the measured candidate-pool behavior is representative only of the paper's tested configurations.
- **Uncertainty/confounders:** B-frames, codec, GOP structure, hardware decode, seek strategy, frame cache, sampling density, resize path and decoder implementation can change the latency relation. A complete authoritative timestamp/frame map may require more decode work than a downstream VLM evidence sampler.
- **Alternative explanation:** The observed speedup may result from the fixed candidate pool and codec structure rather than the cross-resolution VLM representation alone.
- **Project implication:** Keep full timestamp-map/ownership correctness independent from optional downstream evidence sampling. Measure candidate-pool decode cost separately from selected-frame inference cost; never let a VLM frame budget redefine primary frame ownership.
- **Falsifier:** On matched authorized fixtures, candidate-pool size and GOP/decode depth do not explain material decode-time differences, or a reduced candidate pool causes unacceptable required-event evidence loss.
- **Verification:** Full-text inspected; project transfer NOT_TESTED; not promoted.

## OW2-KNOW-048 — Event-anchored sampling can improve fixed-budget VLM QA but adds substantial preprocessing and uses visual segments as event proxies

- **Task/stage:** TASK-OW2-VIDEO-INGEST-001; Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / Turn 1; Stage 9 Step 6.
- **Claim:** EFS partitions 1-FPS candidate frames into visually homogeneous segments using DINOv2 similarity structure, selects a query-relevant anchor per segment using BLIP2-ITM, and globally refines the set using adaptive MMR for relevance and diversity. Its full text reports LLaVA-Video-7B gains of +4.7/+4.9/+8.8 points at an 8-frame budget and +1.0/+3.3/+2.8 at 64 frames on VideoMME/LongVideoBench/MLVU. In a separate 16-frame VideoMME setup, average preprocessing was 51.3 seconds versus 2.97 seconds LVLM inference on one A800.
- **Evidence class:** EXTERNAL; full-text arXiv v1, not local replication.
- **Provenance:** OW2-SRC-101; Chen et al., arXiv:2603.00983v1; Sections 3–6 and Tables 1–6; retrieved 2026-12-18.
- **Scope/method:** Long-video question answering, not event-boundary ground truth or esports gameplay labeling. Visual segments are proxies for semantic events.
- **Assumptions:** DINOv2 feature similarity and BLIP2-ITM query relevance provide useful segment/anchor signals for the evaluated datasets; the query is known at selection time.
- **Uncertainty/confounders:** Visual homogeneity is not the same as a gameplay event; ability, healing, threat and cooldown events can occur without scene changes. Upstream model domain gap, 1-FPS candidate sampling, event-count and MMR hyperparameters, and preprocessing cost may dominate transfer.
- **Alternative explanation:** Gains may reflect query-specific frame relevance and redundancy reduction rather than reliable recovery of event boundaries.
- **Project implication:** Treat EFS only as a downstream frame-selection candidate. Do not use its visual segments as semantic event truth, primary chunks, or timestamp-map boundaries. Compare at fixed frame budget against uniform/random sampling with independently adjudicated OW2 event intervals.
- **Falsifier:** EFS-style selection reduces required-event interval recall, misses brief support actions, or fails to improve downstream event/QA quality enough to offset preprocessing cost at matched resources.
- **Verification:** Full-text inspected; project transfer NOT_TESTED; not promoted.


## OW2-KNOW-049 — Signed-int64 schema limits must use exact decimal bounds

- **Task/stage:** TASK-OW2-VIDEO-INGEST-001; Run 7 / Global Cycle 190 / Overwatch Module Cycle 189; Stage 9 Step 7 adversarial static review.
- **Claim:** The 0.3.0 schema's declared signed-int64 limits are wider than the intended domain by 192 below and 193 above.
- **Provenance:** Exact schema blob 7cd561692356e630d0e6c8ac2abfa0049124a735; $defs.rational.prefixItems[0] and $defs.timestamp.properties.value; mathematical comparison with [-9223372036854775808, 9223372036854775807].
- **Evidence:** DERIVATION + STATIC_REPOSITORY_REVIEW; official JSON Schema Core §§4.2.1 and 6.3.
- **Assumptions/uncertainty:** Intended domain is signed 64-bit integer as stated by the field design and prior definitions; no engine behavior is asserted.
- **Alternative:** Larger bounds may have been intended as a decimal-safe approximation; that conflicts with an exact int64 contract unless explicitly changed.
- **Falsifier:** A superseding formal definition specifying a wider domain and corrected boundary vectors.
- **Status:** SUPPORTED_STATIC_FINDING; NOT_ENGINE_VALIDATED; NOT_TESTED; NOT_PROMOTED.

## OW2-KNOW-050 — A metric registry requires semantic binding beyond a name allowlist

- **Task/stage:** TASK-OW2-VIDEO-INGEST-001; Run 7 / Global Cycle 190 / Overwatch Module Cycle 189; Stage 9 Step 7 adversarial static review.
- **Claim:** A closed metric-name allowlist plus generic metric value schema does not enforce per-metric unit, value kind, domain or dependency semantics; these require an explicit semantic validator or a more expressive contract.
- **Provenance:** Schema blob 7cd561692356e630d0e6c8ac2abfa0049124a735; registry blob 36ace79207674f2161db775785b70068cc798e14; Formal Definitions A8 blob faaafca4bb9ea6ae6d7c497554a95538a64bb448.
- **Evidence:** DERIVATION + STATIC_REPOSITORY_REVIEW.
- **Assumptions/uncertainty:** Registry entries are intended to be normative, not descriptive only; semantic validator is not implemented.
- **Alternative:** If registry is informational only, remove claims that it normatively constrains metric instances and document that weaker contract.
- **Falsifier:** A pinned semantic validator or revised schema rejecting mismatched unit/value-kind/domain/dependency cases with deterministic errors.
- **Status:** SUPPORTED_DESIGN_GAP; NOT_IMPLEMENTED; NOT_TESTED; NOT_PROMOTED.


## OW2-KNOW-049 — Draft 2020-12 format is annotation by default, not guaranteed assertion

- **Task/stage:** TASK-OW2-VIDEO-INGEST-001; Run 7 / Global Cycle 190 / Overwatch Module Cycle 189; Stage 9 Step 7 second adversarial review.
- **Claim:** Under the default JSON Schema Draft 2020-12 dialect, the `format` keyword is handled by the format-annotation vocabulary; date-time format values are not guaranteed to fail validation when malformed. Format assertion is a separate vocabulary/dialect choice.
- **Evidence class:** EXTERNAL + DERIVATION.
- **Provenance:** OW2-SRC-102; official JSON Schema 2020-12 release notes and Core/Validation specification, inspected 2026-12-19; project schema blob `7cd561692356e630d0e6c8ac2abfa0049124a735`.
- **Scope/method:** Five `format: date-time` fields inspected: envelope created_at_utc, optional_datetime.value, Attempt started_at_utc/ended_at_utc, WorkerObservation observed_at_utc. The schema declares the default 2020-12 meta-schema and no custom format-assertion vocabulary.
- **Assumptions/uncertainty:** A particular validator may offer an opt-in format checker; that configuration must be explicitly recorded and tested. The source specification defines default semantics, not behavior of a particular unrun engine.
- **Alternative/counterevidence:** A future validator may assert date-time through configuration or a custom dialect; the current schema alone does not prove it.
- **Falsifier:** A pinned validator/dialect configuration demonstrably rejects malformed date-time instances and the exact version/configuration is made part of the acceptance contract.
- **Project implication:** Use a documented format-assertion dialect/configuration or an explicit semantic RFC 3339/UTC parser; add malformed and offset conformance cases.
- **Verification:** Specification inspected; project schema static inspection VERIFIED; schema engine NOT_RUN; not promoted.


## OW2-KNOW-050 — Derived metric dependency graph is not closed over defined inputs

- **Task/stage:** TASK-OW2-VIDEO-INGEST-001; Run 7 / Global Cycle 190 / Overwatch Module Cycle 189; Stage 9 Step 7 second adversarial review.
- **Claim:** Metric registry v1.0.0 declares three derived metrics whose dependency graph references four symbols absent from its 25-entry metric registry: `shard_wall_time_samples`, `required_event_intervals`, `eligible_frame_evidence`, and `accepted_annotation_count`. The current artifacts do not define whether these are non-metric inputs or omitted metrics, nor their units, producers, provenance and missingness.
- **Evidence class:** OBSERVATION + DERIVATION.
- **Provenance:** Exact schema blob `7cd561692356e630d0e6c8ac2abfa0049124a735`; exact registry blob `36ace79207674f2161db775785b70068cc798e14`; review report `OW2-VIDEO-INGEST-STAGE9-STEP7-ADVERSARIAL-REVIEW-0.3.0-2026-12-19.md`.
- **Scope/method:** Compared every `derived_metric_dependencies` symbol against all registry entry names; exact metric-name enum and unavailable-reason crosswalks otherwise match.
- **Assumptions/uncertainty:** These names may intentionally denote raw inputs outside the metric namespace; the current registry does not specify such an input namespace.
- **Alternative/counterevidence:** A separate authoritative input schema may exist outside the reviewed packet; none is referenced by registry v1.0.0.
- **Falsifier:** A versioned dependency-input contract is produced with types, units, producer, lineage, completeness and unavailable semantics for all four symbols, and every dependency resolves against it.
- **Project implication:** Define a closed typed input registry or add the missing dependencies as metric entries before semantic dependency propagation can be accepted.
- **Verification:** Exact repository files fetched and cross-compared; no validator or metric computation executed; not promoted.


## Claim-ID collision reconciliation — Stage 9 Step 7 second adversarial review (2026-12-19)

- **Correction:** This continuation initially appended two draft entries under OW2-KNOW-049 and OW2-KNOW-050. A concurrent same-scope A9 review subsequently registered those same IDs with distinct canonical statements and provenance: OW2-KNOW-049 = EXTERNAL + DERIVATION format-annotation behavior, source OW2-SRC-102; OW2-KNOW-050 = OBSERVATION + DERIVATION for the four undefined dependency symbols. Duplicate IDs are not valid additional claims.
- **Disposition:** The earlier entries titled “Signed-int64 schema limits must use exact decimal bounds” and “A metric registry requires semantic binding beyond a name allowlist” are superseded as claim records and retained only as static findings in report F-01/F-02. The canonical OW2-KNOW-049/050 entries from A9 control the IDs.
- **Quota:** Two claims total for the turn, OW2-KNOW-049 and OW2-KNOW-050. No OW2-KNOW-051/052 created. The signed-int64, publication-state, duplicate-key parser, and other findings remain review findings, not separately counted claims.
- **Source of reconciliation:** Formal Definitions amendment A9 blob 5d4b23d685fe36715844ef52bd4b6e12cc1768f9; A9 report blob af9300b7c7b98794e805106f08540d8883579573; corrected continuation report blob f198efb8eaffb8f1ac73b9d23a640279dab5cdf7.


## OW2-KNOW-051 — YouTube audiovisual acquisition requires a separate authority route

- **Classification:** EXTERNAL + DERIVATION.
- **Statement:** A public YouTube reference or API metadata lookup does not grant a video-ingestion pipeline permission to download/store the audiovisual media. YouTube API Services Developer Policies prohibit API clients from downloading/importing/backing up/caching/storing YouTube audiovisual content without YouTube prior written approval and prohibit scraping/non-API retrieval of API data/content. The Data Portability schema separately documents export of the authenticated account owner's uploaded video media; it is not an authorization route for other creators' uploads.
- **Provenance:** OW2-SRC-103 (official YouTube API Services Developer Policies, Sections E.1/E.6/I.14); OW2-SRC-106 (official YouTube Data Portability YouTube schema); candidate script modules/overwatch-2/video-ingestion/Invoke-OW2VideoIngestion.ps1, blob b92fa2f31253b52b6f9343b95652669ee4c74890.
- **Assumptions:** The policy is applied conservatively to the proposed API-client/video-ingestion workflow. A source-specific creator agreement, YouTube written approval, or the account owner's official portability export may establish a different authorized path; each must be reviewed independently.
- **Uncertainty/limits:** This is a reading of platform developer policy, not legal advice or a determination of copyright ownership. No source-specific permission evidence has been supplied for the 112 catalog entries.
- **Alternative explanation:** A creator may separately provide an authorized downloadable original file or documented license, or the user may export their own uploaded videos using an official account portability route.
- **Falsifier/review trigger:** Source-specific written permission/YouTube approval and an applicable documented acquisition route are produced and reviewed, or the official policy changes.
- **Project consequence:** Keep all catalog references metadata-only; deny YouTube/youtu.be/googlevideo direct media URLs; permit only a locally supplied owner export or an owner-supplied direct file URL with a hashed authority evidence artifact, named reviewer, purpose and retention reference. The script records user attestation and does not independently authenticate legal authority.
- **Verification:** OFFICIAL_POLICY_REVIEWED; CANDIDATE_GATE_SYNTHETICALLY_TESTED; RIGHTS_FOR_CATALOG_UNKNOWN; NO_MEDIA_ACQUIRED.

## OW2-KNOW-052 — FFmpeg stream-copy segment boundaries are keyframe-dependent

- **Classification:** EXTERNAL + DERIVATION.
- **Statement:** FFmpeg's segment_time is a target, and segmentation may be inaccurate unless the reference stream has keyframes at the requested boundaries; stream-copy segmentation follows available keyframe/GOP boundaries. Therefore a nominal 5/10/20/40/80-second target is not proof of exact fixed-duration or frame-exact chunks.
- **Provenance:** OW2-SRC-104 (official FFmpeg Formats Documentation, segment muxer); OW2-SRC-105 (PyAV stream time_base and frame PTS definitions); candidate script blob b92fa2f31253b52b6f9343b95652669ee4c74890.
- **Assumptions:** The candidate uses FFmpeg segment muxer with codec stream copy, a single target duration per physical pass, and timestamp preservation requested via reset_timestamps=0.
- **Uncertainty/limits:** No media file has been segmented. The script's current mapping checks chunk stream time_base and start PTS against FFmpeg's CSV segment start within 1.5 source ticks; it explicitly does not independently verify the chunk end boundary or build a frame index.
- **Alternative explanation:** Re-encoding with forced keyframes or frame-index-based extraction could produce different boundary precision at higher compute/storage cost and may alter the source encoding.
- **Falsifier/review trigger:** A synthetic and then authorized-media conformance run shows exact frame/PTS boundaries across supported containers, including independent first/last-frame and source-to-chunk clock reconciliation.
- **Project consequence:** Treat physical chunk edges as KEYFRAME_ALIGNED_APPROXIMATE; keep exact rational PTS ownership plans separate; preserve source time_base and frame PTS; use PyAV as an independent timestamp reference and Decord only after a separate reader benchmark.
- **Verification:** OFFICIAL_DOC_REVIEWED; MATHEMATICAL/ARCHITECTURAL_DERIVATION; SCRIPT_SELFTEST_DOES_NOT_EXERCISE_PHYSICAL_SEGMENTATION; NO_MEDIA_RUN.

## OW2-KNOW-053 — Reference-normalized synthetic timing checks can expose multiplicative frame-clock errors

- **Task/stage:** TASK-OW2-VIDEO-INGEST-001; Run 10; Atomic Read Map Stage 2 orthogonal concept research for synthetic frame/timestamp validation.
- **Claim:** In video temporal-grounding systems that derive frame times from sampling metadata, a synthetic visual event at a known time can expose a multiplicative clock-scale error by comparing the median predicted/true event-midpoint ratio against a correct-library reference for the same model and frames, with a tolerance band calibrated from repeated correct runs.
- **Evidence class:** EXTERNAL + DERIVATION.
- **Provenance:** OW2-SRC-108; Jin et al., arXiv:2612.34834v1, submitted 2026-12-21; full text §§4 and Appendix C.3–C.4, retrieved 2026-12-28.
- **Method/scope:** Paper constructs 12 synthetic videos at each of 20, 40, 80 and 160 seconds, inserts a known red interval, estimates the median predicted/true midpoint ratio, normalizes against a correct-library reference, and uses bootstrap intervals plus a tolerance band. Its study concerns video temporal-grounding models and library frame-time handling.
- **Assumptions:** A deterministic synthetic marker has a known presentation-time location; the reference reader/library is independently established as correct for the tested fixture; test and reference use the same model and frame set.
- **Uncertainty/confounders:** Sparse sampling, duration-dependent truncation, model-specific timestamp interpretation and reference-run misses can affect the ratio. The paper's numerical tolerance band and model behavior are not transferable to the OW2 PowerShell/FFmpeg pipeline.
- **Alternative/counterevidence:** Exact source-frame enumeration with rational PTS and independent ordinal ownership may detect errors that a model-output clock sentinel misses; a correct midpoint ratio does not prove every frame is owned exactly once.
- **Falsifier/review trigger:** A controlled synthetic fixture with a known multiplicative timestamp fault that the proposed sentinel fails to detect, or a reference-normalized ratio that remains inside the predeclared band despite a known clock-scale defect.
- **Project implication:** Consider a separate synthetic clock-scale sentinel as an auxiliary check for the future frame-boundary oracle; it must not replace independent frame enumeration, half-open ownership, or exact PTS/time-base comparisons.
- **Verification:** FULL_TEXT_INSPECTED; EXTERNAL_METHOD_REPORTED; PROJECT_TRANSFER_NOT_TESTED; NO_MEDIA_OR_RUNTIME_EXECUTION; NOT_PROMOTED.

## OW2-KNOW-054 — Syntactic output validity does not establish correct video clock mapping

- **Task/stage:** TASK-OW2-VIDEO-INGEST-001; Run 10; Atomic Read Map Stage 2 orthogonal concept research.
- **Claim:** In the studied video temporal-grounding systems, outputs can remain syntactically well-formed while the frame-time mapping is wrong; therefore response-format compliance or plausible aggregate scores alone cannot validate timestamp correctness.
- **Evidence class:** EXTERNAL + DERIVATION.
- **Provenance:** OW2-SRC-108; Jin et al., arXiv:2612.34834v1, submitted 2026-12-21; full text §§1 and 4, including the synthetic timing check, retrieved 2026-12-28.
- **Method/scope:** The paper reports that several models retained high requested-format compliance while library clock errors reduced temporal grounding; a synthetic known-time event check exposed the timing mismatch. The finding is specific to the evaluated video-LLM/library protocols.
- **Assumptions:** The pipeline's manifest/segment-list presence is analogous only as a structural-validity signal, not as the paper's model-output format metric.
- **Uncertainty/confounders:** The paper does not test FFmpeg chunk manifests or source-frame ownership. The project implication is a design derivation, not a direct experimental result about this repository.
- **Alternative/counterevidence:** Independent ffprobe/PyAV frame and PTS inspection may validate the pipeline even when a model-based timing sentinel is unnecessary; a valid manifest plus independently verified frame mapping would be sufficient evidence for the specific mapping contract.
- **Falsifier/review trigger:** Exact synthetic frame-oracle tests establish that the candidate's structural outputs alone are sufficient to detect every injected clock and ownership defect within the declared supported input domain.
- **Project implication:** Keep manifest/schema structural validation separate from timestamp/ordinal ownership validation; do not accept a generated segment list or parseable manifest as proof of frame-clock correctness.
- **Verification:** FULL_TEXT_INSPECTED; EXTERNAL_FINDING_REPORTED; PROJECT_TRANSFER_DERIVED_ONLY; NO_MEDIA_OR_RUNTIME_EXECUTION; NOT_PROMOTED.



## NO_NEW_CLAIM — 2027-01-01 — Unified Project Loop Afternoon — Atomic Stage 4

- **Search scope:** current official Blizzard Overwatch patch-notes page searched on 2027-01-01 for freshness; no new qualifying complete full-text arXiv paper was ingested for this bounded synthetic technical-verification stage.
- **Disposition:** NO_NEW_CLAIM. No new source claim or project-transfer claim is asserted. Existing OW2-SRC-108 / OW2-KNOW-053/054 are preserved and not duplicated.
- **Reason:** Stage 4 evidence is a local synthetic test observation, not a literature claim or empirical game result. It is recorded in the reconstruction/milestone ledgers and Stage 4 report instead.
- **Evidence:** OBSERVATION for 19 local prototype tests; SIMULATION for in-memory fixtures; candidate artifact identities separately fetched back. No real media, rights, training, production or live evidence.
- **Falsifier/review trigger:** a new, complete, inspectable full-text source with a directly relevant, distinct method/claim, or a falsifying result from the next adversarial test stage.
