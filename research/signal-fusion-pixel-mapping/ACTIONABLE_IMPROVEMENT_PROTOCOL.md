# Actionable Improvement Vector and Randomized Evidence Protocol

Status: **RESEARCH GOVERNANCE DESIGN / NOT A CLAIM OF MEASURED IMPROVEMENT**

## 1. Objective

Improvements must alter actionable working artifacts or their demonstrated use. Do not optimize toy-model scores as substitutes for improvements to task instructions, reusable skills, mathematical harnesses, simulations, or governance/orchestration.

The improvement vector is multi-surface:

    G = (G_task, G_skill, G_math, G_sim, G_governance)

Each component is evaluated with its own observable outcomes and acceptance criteria. Components are not automatically commensurable and must not be collapsed into one scalar without an explicit user-approved utility model.

### Surface definitions

| Surface | Actionable change | Observable evaluation |
| --- | --- | --- |
| Task instructions | Decomposition, sequencing, prerequisites, acceptance tests, recovery instructions | Completion, correctness, rework, failure classification, time/cost where measurable |
| Skills | Reusable procedures, domain knowledge, tool selection, validation, recovery | Transfer to held-out tasks and repeatability across contexts |
| Mathematical harnesses | Invariants, proofs, constraints, counterexample generators, metric definitions | Proof/test pass rate, counterexample detection, soundness checks, bounded error |
| Simulations | Realistic task-derived scenarios, adversarial conditions, policy comparisons | Raw outcomes across randomized seeds, robustness and uncertainty |
| Governance/orchestration | Provenance, promotion, rollback, branching, reproducibility, override handling | Invalid promotions caught, state recoverability, branch isolation, override fidelity |

A change may affect multiple surfaces. Record direct effects and interaction effects separately.

## 2. No toy-model substitution

A simplified harness is permitted for unit-testing a mathematical property, but its success is evidence only for that property and test domain. It is not a proxy for user-task performance.

Every benchmark must identify:
- the actual artifact changed (instruction, skill, harness, simulator, or governance file);
- the real task family or system behavior it is intended to improve;
- the baseline artifact and exact revision;
- observable outcome variables and raw event-level results;
- the limits of transfer from the benchmark to actual use.

If no meaningful observable outcome exists, classify the proposed improvement as unmeasured rather than inventing a proxy score.

## 3. Salted randomized evaluation

Purpose: prevent seed selection, scenario ordering, or cherry-picked examples from manufacturing apparent gains.

Recommended protocol:

1. Define the task-derived scenario generator, outcome metrics, acceptance rules, and analysis before running candidates.
2. Generate a random evaluation salt from an independent source. Publish a cryptographic commitment to the salt before evaluation; keep the salt private until the run set is frozen.
3. Derive reproducible seeds from the revealed salt and stable case identifiers using a documented cryptographic hash/KDF. Record generator version and derivation method.
4. Pair baseline and candidate on the same seed/case set. Randomize execution order to reduce order and environment effects.
5. Reserve a separate holdout salt/seed set not used for development or threshold tuning.
6. Run enough independent seeds/cases to support the predeclared precision or power target. Do not pick a sample count after seeing favorable outcomes.
7. Publish the salt, seed derivation, raw per-seed outcomes, exclusions, failures, and analysis after the evaluation is frozen.
8. Repeat across independent salt batches. Report between-batch variation, not only the best batch.

A salt commitment prevents post hoc seed substitution only if the commitment and evaluation protocol are timestamped or otherwise independently anchored before results are known. A salt alone does not prevent a dishonest scenario generator, selective exclusions, or benchmark leakage.

## 4. Paired and factorial comparisons

For candidate c and baseline b on paired seed i:

    delta_i = outcome(c, i) - outcome(b, i)

Report the full distribution of paired deltas, not only the mean. Use confidence intervals appropriate to the outcome and dependence structure. Resample at the task/session/recording cluster level when observations within a cluster are correlated.

When changes touch multiple surfaces, use factorial or staged ablations where feasible:
- baseline;
- task-instruction change only;
- skill change only;
- mathematical-harness change only;
- simulation/policy change only;
- governance change only;
- combined candidate.

This distinguishes individual contributions from interactions. If the experiment cannot isolate a component, label attribution unresolved.

## 5. Promotion evidence levels

- DEFINITION: metric, protocol, or artifact specification.
- DERIVATION: mathematically justified property under stated assumptions.
- UNIT_VERIFICATION: exact implementation property tested on declared inputs.
- SIMULATION: generated outcomes under documented synthetic or replay conditions.
- EMPIRICAL: measured outcomes on representative, permission-compliant real tasks/data.
- REPLICATION: independently repeated evaluation with disclosed seeds and raw outcomes.

Promotion claims must state which level supports each claim. Simulation cannot be renamed empirical evidence. A favorable average does not erase harmful tails, regressions, or per-game/per-task failures.

## 6. Multi-objective promotion

Keep a vector of outcomes and uncertainty. Use Pareto dominance to eliminate candidates that are no better on any required dimension and worse on at least one. Preserve non-dominated alternatives rather than forcing a single winner.

A scalar utility score is optional and requires:
- explicit objective and cost weights;
- a sensitivity analysis over plausible weights;
- hard constraints stated separately;
- user approval of the trade-off.

Do not use aggregate gains to conceal a critical regression in one surface or game profile.

## 7. User authority, overrides, and forks

The user may override, replace, suspend, or fork any project-level rule, threshold, instruction, skill, harness, simulation policy, promotion criterion, or branch convention, subject to platform-level and applicable safety constraints.

Required behavior:
- never represent a project-level rule as immutable against the user's direction;
- make overrides explicit and scoped, but do not obstruct them with hidden gates;
- preserve the prior revision and record the override's provenance when feasible;
- allow a fork to diverge without forcing synchronization with its parent;
- inherit history and evidence as provenance, not as mandatory policy;
- do not silently merge fork decisions back into the parent;
- clearly identify which branch and policy set produced each result;
- if the user requests deletion or replacement, follow that direction within supported capabilities and explain any irreversible consequence before acting where practical.

The governance system exists to preserve evidence and make consequences inspectable, not to take authority away from the user. This section does not override platform/system constraints or grant permissions to access third-party systems.

## 8. Minimum experiment record

Every claimed improvement records:
- experiment ID and parent/fork ID;
- baseline and candidate artifact revisions;
- surface(s) changed;
- task/domain scope and exclusions;
- generator and harness versions;
- salt commitment, later salt disclosure, and seed derivation;
- raw per-case/per-seed outputs;
- metrics, uncertainty intervals, and adverse tails;
- exclusions and reasons;
- direct effects, interaction effects, and attribution limits;
- evidence class and promotion decision;
- user overrides and branch lineage.

## 9. Current project application

Apply this protocol to the Overwatch 2 and Fortnite Battle Royale Zero Build research only. Keep game-specific event semantics separate. Current signal-fusion results remain synthetic. The next implementation work should correct common-evidence-basis scoring, add adversarial fixtures, and compare policy variants on paired salted seeds. No production merge or live actuation follows from this protocol.
