# FTNZB-LIT-003 — Prioritized finite-state-machine test-path generation

- **Source ID:** FTNZB-LIT-003
- **Title:** Prioritized Variable-length Test Cases Generation for Finite State Machines
- **Authors:** Vaclav Rechtberger, Miroslav Bures, Bestoun S. Ahmed, Youcef Belkhier, Jiri Nema, Hynek Schvach.
- **arXiv:** 2203.09596v1; submitted 2022-03-17.
- **Full text:** https://arxiv.org/abs/2203.09596 and https://arxiv.org/pdf/2203.09596
- **Venue/status:** The paper states it was accepted at the 6th International Workshop on Testing Extra-Functional Properties and Quality Characteristics of Software Systems (ITEQS), associated with IEEE ICST 2022. The exact peer-review process and a separate proceedings DOI were not independently confirmed in this intake; arXiv hosting alone is not treated as peer-review evidence.
- **Retrieved:** 2026-12-14.
- **Inspection:** Complete arXiv HTML full text inspected (504 extracted lines), including model, algorithms, experiments, discussion, related work, and conclusion. No abstract-only inference.

## Research question and method

The paper presents Prioritized State Machine Test (PSMT), a method for generating finite-state-machine test paths while jointly controlling (1) permitted path start/end states, (2) priority states/transitions that must be visited, and (3) a minimum/maximum path length. It compares six path-set reduction variants (no reduction, random, sorted, Chvatal/set-cover, genetic algorithm, simulated annealing) against an N-switch reduction baseline. It evaluates Basic and Extended coverage criteria.

## Dataset and evaluation

- 180 FSM problem instances: six industrial automotive models and modified variants (24 instances), 12 data-transmission / mission-management models, and 144 artificially generated models.
- The models were evaluated with two path-length ranges: 2–6 and 4–8 transitions.
- Metrics included total/average path steps, unique transitions, repeated-transition ratio, activation of simulated single-transition defects (Type 1), activation of two-transition consistency defects (Type 2), and defect activations per test step.
- Genetic Algorithm and Simulated Annealing variants were run three times because of nondeterminism; averages were reported.
- Defects were fictional faults injected into FSM models, not observed production defects.

## Findings

- No universally best algorithm emerged. The Sorted PSMT variant often reduced total test-path steps and performed well on Type 1 simulated defects, but the N-switch baseline performed better for Type 2 defects in several Basic-coverage configurations.
- Type 2 consistency defects were detected much less often than Type 1 defects across the tested algorithms; the authors caution that classical FSM path testing may be insufficient for such faults and point toward specialized data-consistency testing.
- The preferred coverage criterion and path-length range changed the relative results. A portfolio of methods is suggested rather than a universal winner.

## Limitations and counterevidence

- Results depend on the selected 180 models, priority assignments, path-length ranges, and one distribution of fictional defects per problem instance.
- More extensive experiments and different defect/priority distributions are explicitly needed.
- Industrial model topology was partly abstracted due to confidentiality.
- The reported path-count/efficiency improvements are source-study results; they do not predict coverage, defect detection, latency, or reliability for this Fortnite module.
- This study does not establish provider event semantics, runtime correctness, or live-game behavior.

## Project relevance

The lifecycle reference model is a finite-state machine with safety-critical transitions (qualifying matchStart, matchEnd barrier, reconnect invalidation, mode ambiguity, gap latch/recovery). The paper supports a future test-design approach that explicitly maps test paths to required states and transitions, constrains setup/terminal states, and bounds path length. It also warns against relying on ordinary transition coverage alone for cross-event consistency faults; separate stale-generation, duplicate identity, gap-recovery, and epoch-consistency tests remain necessary.

## Evidence classification

- **EXTERNAL:** full-text paper and its reported experiments.
- **DERIVATION / PROPOSED:** project-specific use of prioritized transition/path coverage.
- **NOT_RUN:** no PSMT generator, comparative coverage study, mutation campaign, or project-specific defect-distribution experiment executed in this turn.
- **Promotion:** not eligible; no project claim is promoted from this literature intake.
