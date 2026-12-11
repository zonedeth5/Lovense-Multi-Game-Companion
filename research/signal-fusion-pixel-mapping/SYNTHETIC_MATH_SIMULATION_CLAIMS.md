# Synthetic, Mathematical, and Simulation Claims Ledger

Owner: Governance Queue Steward
Branch: research/signal-fusion-pixel-mapping
Status: initialized 2026-12-11; research-only; no production promotion implied.

## Scope

Authoritative intake for synthetic, mathematical, formal/derivational, unit-verification, and simulated claims developed on this research branch. Separate from external paper/source claims and empirical Overwatch 2 or Fortnite Zero Build observations.

## Required record fields

- Stable claim ID; date; task/run/cycle; related claim IDs.
- Bounded claim statement and scope.
- Definitions, assumptions, axioms, domain, units, and boundary conditions.
- Full derivation/proof or reproducible computational procedure.
- Counterexamples, edge cases, alternatives, and falsifiers.
- Exact repository commit and file/blob identities.
- For simulations: model equations, generator, parameters, seed derivation, seeds, scenario IDs, raw per-case outputs, exclusions, and execution environment.
- Uncertainty/sensitivity analysis, limitations, and model-misspecification risks.
- Evidence class: DEFINITION, DERIVATION, UNIT_VERIFICATION, or SIMULATION.
- Verification status: VERIFIED, INFERRED, NOT_RUN, or BLOCKED.
- Explicit statement of what the claim does not establish.
- Adaptation links and next bounded verification step.

## Rules

1. Preserve prior claims and raw outputs; append corrections rather than rewriting history.
2. A derivation is only as sound as its assumptions and proof steps.
3. Unit tests establish only the properties they exercise.
4. Simulation establishes behavior of the implemented model under generated cases, not actual game/device behavior.
5. Never relabel these records as external literature claims, empirical game observations, or replications.
6. Keep Overwatch 2 and Fortnite Zero Build synthetic scenarios separately tagged; pooled summaries are supplemental.
7. Retain failed, adverse, null, and rejected outcomes.
8. Research branch work remains isolated from production.

## Initial cross-references

- `CLAIM_INTAKE_LEDGER_CYCLE55.md` — external literature/source claims; retain EXTERNAL classification.
- `mask_conditional_conformal.py` and tests — mask-conditional conformal prediction prototype.
- `timestamp_alignment.py` and tests — timestamp freshness/alignment prototype.
- `five_method_tensor_benchmark.py` — synthetic structural comparison harness; not a trained multimodal system.
- `STATE.yaml` — research-branch persistence state.

No historical claim is retroactively imported or promoted by initialization. Existing source records remain unchanged.
