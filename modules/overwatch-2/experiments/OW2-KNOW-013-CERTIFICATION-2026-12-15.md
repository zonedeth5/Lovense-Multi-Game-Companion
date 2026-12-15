# OW2-KNOW-013 — Claim certification record

**Run / cycle / turn:** Run 2 / Global Cycle 96 / Turn 14  
**Stage:** 7 of 9 — Claim certification  
**Claim:** OW2-KNOW-013 — Matching objective selection is a metric-policy decision  
**Certification disposition:** QUALIFIED / UNPROMOTED / NO_EMPIRICAL_VALIDATION  
**Evidence class:** DERIVATION + SYNTHESIS; linked EXTERNAL source analogy; synthetic arithmetic only

## 1. Bounded claim and scope

Maximum-cardinality (MC), maximum-total-IoU (MT), and lexicographic cardinality-then-IoU (LC) matching encode different optimization priorities. On the shared thresholded synthetic graph recorded in the Stage 3–6 artifacts, MC and LC select two matches with total IoU 16/63, while MT selects one match with total IoU 19/21. Therefore, the objective choice can change event-level TP/FP/FN even when the candidate/truth intervals and admissible graph are held fixed.

This supports only objective non-equivalence on the stated synthetic fixture. It does not identify which objective best represents human event identity, annotation policy, product utility, or Overwatch 2 performance.

## 2. Provenance and lineage

- Source-domain analogy: Mounir et al. (2023), “Towards Automated Ethogramming: Cognitively-Inspired Event Segmentation for Streaming Wildlife Video Monitoring,” publisher full-text review recorded in the Turn 9 handoff. Its event/boundary matching method is EXTERNAL and domain-specific; it is not OW2 evidence.
- Mathematical construction: Run 2 / Global Cycle 96 / Turn 10 handoff; half-open synthetic intervals, common partition and threshold rules, and exact rational IoU values.
- Test design: `experiments/OW2-PAIR-001-F-OBJECTIVE-COMPARISON-TEST-DESIGN-2026-12-15.md`.
- Supplemental oracle: `experiments/verify_matching_objectives.py`, fetched blob `2ad16cb9260ecb20db1be24fc0673c407841046d`. An independently transcribed equivalent oracle passed 5/5 cases; exact execution of the committed file remains NOT_RUN.
- Adversarial review: `experiments/OW2-PAIR-001-F-ADVERSARIAL-DESIGN-REVIEW-2026-12-15.md`; identifies unresolved threshold, stable-ID, partition-shape/defaulting, canonical tie, fixture-coverage, numeric, and size-guard requirements.
- Synthesis: `experiments/OW2-PAIR-001-F-DIALECTIC-SYNTHESIS-2026-12-15.md`, fetched blob `4e4be2583b1f19994ae1b5ff1dbc72877fae6e3e`.
- Knowledge lineage: OW2-KNOW-009 (external analogy), OW2-KNOW-010/011 (historical duplicate IDs; both entries preserved), OW2-KNOW-012 (supplemental exact-rational oracle), and OW2-KNOW-013 (synthesis). Duplicate identifiers are not silently canonicalized; attribution to duplicate 010/011 entries remains ambiguous without a human-approved alias map.

## 3. Evidence assessment

- **DERIVATION:** The three objective definitions differ by construction; the fixture's exact rational edge weights yield distinct optima. The derivation is bounded to the stated graph and definitions.
- **SYNTHESIS:** Stage 6 reconciles the external analogy, mathematical counterexample, partial oracle evidence, and adversarial findings. Synthesis does not add independent empirical support.
- **EXTERNAL:** The wildlife event-segmentation paper supports only a source-domain example of one-to-one event/boundary matching. Its dataset, labels, frame rate, and conclusions do not transfer to OW2.
- **SIMULATION:** The equivalent locally transcribed oracle's 5/5 result is synthetic and is not execution of the exact committed repository artifact.
- **EMPIRICAL:** NONE. No real OW2 annotations, footage, or human event-identity adjudication were used.

## 4. Uncertainty, counterevidence, and falsifiers

The correct priority between event count and localization quality depends on the annotation semantics and evaluation objective. MC may be appropriate when every admissible event detection should count; MT may be appropriate when aggregate localization quality is primary and fewer matches are acceptable; LC explicitly adds overlap as a secondary objective after event count. These are conditional interpretations, not a product decision.

Falsifiers or material revisions include: incorrect interval/IoU arithmetic; a different admissible graph after validating partition and threshold inputs; inconsistent implementation of any objective; an independent annotation protocol demonstrating a different event-identity policy; or exact committed-oracle execution contradicting the reported equivalent fixture results.

## 5. Promotion gate

**Decision: DO NOT PROMOTE.** The claim is qualified for internal mathematical/synthetic reasoning only. The project-specific objective remains unselected. Promotion is blocked by incomplete exact committed-oracle execution, unresolved input/tie contracts and fixture families, absence of independent OW2 event-identity annotations and metric policy, and lack of project-specific empirical validation. No product or production transfer is asserted.

## 6. Preserved boundaries

Production evaluator unchanged. No real/private data, Windows, training, live game/provider/account/network, bridge, device, or actuation operation. Rights and live-use disposition remain UNKNOWN / DEFERRED or BLOCKED as recorded elsewhere. False-events/minute remains NOT_COMPUTED without a verified frame-rate/duration mapping.

## 7. Next stage

Stage 8 of 9 — Architecture adaptation. Identify at most one smallest defensible additive adaptation to the evaluation design without selecting an objective, changing the production evaluator, or weakening any source/label, privacy, safety, or policy boundary. Keep exact committed-oracle verification open.
