# OW2-PAIR-001.f — Dialectic synthesis of interval-matching objectives

**Run / cycle / turn:** Run 2 / Global Cycle 96 / Turn 13  
**Numbered stage:** Stage 6 of 9 — Dialectic synthesis  
**Status:** SYNTHESIS COMPLETE; NO OBJECTIVE SELECTED  
**Evidence class:** DERIVATION + SYNTHESIS; no empirical validation

## 1. Inputs reconciled

- Stage 2 external concept: Mounir et al. (2023), continuous-video event segmentation; one-to-one event and boundary matching are methodological analogies, not OW2 validation.
- Stage 3 derivation: maximum-cardinality (MC), maximum-total-IoU (MT), and lexicographic cardinality-then-IoU (LC) are distinct objectives.
- Stage 4 design: matched synthetic graph and exact-rational counterexample; an independently transcribed equivalent oracle reported 5/5 PASS, but exact execution of the committed repository script was NOT_RUN.
- Stage 5 adversarial review: stable IDs, canonical ties, threshold domain, partition-array validation, missing fixture families, numeric semantics, and exhaustive-oracle size guard remain open.

## 2. Competing positions

| Objective | Primary value optimized | Strongest case | Main cost / failure mode |
|---|---|---|---|
| MC | Number of admissible one-to-one event matches | Preserves maximum event count when every above-threshold match is treated as an event detection | Does not optimize overlap among cardinality-optimal solutions; arbitrary tie selection can worsen boundary quality |
| MT | Sum of temporal IoU, with unmatched vertices allowed | Rewards aggregate localization overlap | Can sacrifice event count; the Stage 3 fixture yields one match rather than two |
| LC | Cardinality first, then total IoU | Preserves maximum event count and refines overlap among maximum-cardinality solutions | Adds a secondary objective and requires explicit exact/tolerance and tie semantics |

These are objective choices, not solver names. “Hungarian,” “augmenting path,” or “bipartite matching” does not by itself specify the objective, unmatched policy, or final representative.

## 3. Shared counterexample and what it proves

For P1=[100,200), P2=[30,130), T1=[105,205), T2=[180,280), and tau=1/10, the admissible IoUs are P1-T1=19/21, P1-T2=1/9, and P2-T1=1/7.

- MC selects two matches with total IoU 16/63.
- MT selects one match with total IoU 19/21.
- LC selects two matches with total IoU 16/63.

This proves that MC/LC and MT can produce different event counts and therefore different TP/FP/FN. It does not prove which count or overlap trade-off best represents human event identity or product utility.

## 4. Synthesis

1. **Keep MC as the current implementation baseline only because it is the existing declared contract.** This is a compatibility statement, not an endorsement or evidence of superiority.
2. **Retain MT as a legitimate alternative** only if the evaluation policy explicitly values total overlap enough to permit fewer detected events.
3. **Retain LC as a legitimate alternative** if the evaluation policy prioritizes event count and then uses overlap as a secondary localization criterion. Under a shared feasible graph, LC preserves maximum cardinality and maximizes total IoU among those cardinality-optimal matchings; it is not equivalent to pure MC when MC tie selection is unconstrained.
4. **Do not select a winner now.** The choice depends on independently supported event-identity annotations, declared metric priorities, threshold calibration, and verified input/tie contracts. None is established by the current synthetic fixtures or external paper.
5. **Keep objective value separate from canonical representative.** A stable ID tie rule must not silently add cardinality or IoU as an undeclared secondary objective. Report objective optimum, selected representative, unmatched IDs, and any enumerable multiplicity separately.
6. **Keep event correctness separate from boundary quality and observation coverage.** Boundary errors apply only to matched pairs; unmatched IDs and abstention remain explicit. False-events/minute remains NOT_COMPUTED without verified frame-rate/duration mapping.

## 5. Unresolved evidence and blockers

- The committed exact-rational oracle has not yet been executed from its fetched repository revision.
- The oracle's positional-index identity model and truthiness-based partition defaults remain adversarial findings; stable-ID canonical ties and malformed-input rejection are not verified.
- The nine designed fixture families are not all implemented/executed.
- Synthetic intervals do not establish annotation truth, real event identity, threshold suitability, or game-domain validity.
- Production floating-point threshold/tie stability, Windows execution, performance, real data, training, live provider/game/account/network, bridge, and device behavior remain NOT_RUN/BLOCKED.
- Stage 4 technical-verification evidence is partial. This Stage 6 synthesis does not close that gate.

## 6. Protocol reconciliation

The governing `docs/governance/ATOMIC_READ_MAP.md` defines Stage 6 as Dialectic synthesis. The prior Turn 12 handoff's suggested next action labels Stage 6 “Technical verification.” This turn follows the governing nine-stage sequence and records that label as a sequencing inconsistency, not a governance amendment. The technical-verification work remains an explicit open requirement and must not be reported complete.

## 7. Next bounded action

Stage 7 of 9 — Claim certification. Certify the evidence class, provenance, uncertainty, falsifiers, and promotion status of OW2-KNOW-013 and the linked objective-comparison claims. Do not select an objective or implement the isolated oracle in this stage.
