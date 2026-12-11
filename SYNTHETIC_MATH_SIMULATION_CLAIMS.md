# Synthetic, Mathematical, and Simulation Claims Ledger

Owner: Governance Queue Steward
Branch: research/signal-fusion-pixel-mapping
Status: initialized 2026-12-11; research-only; no production promotion implied.

## Scope

This ledger is the authoritative intake location for synthetic, mathematical, formal/derivational, unit-verification, and simulated claims developed on this research branch. It is separate from external paper/source claims and from empirical Overwatch 2 or Fortnite Zero Build observations.

## Required claim record

- Stable claim ID; date; parent task/run/cycle; related claim IDs.
- Claim statement and exact scope.
- Definitions, assumptions, axioms, domain, units, and boundary conditions.
- Full derivation/proof or reproducible computational procedure.
- Counterexamples, edge cases, alternative derivations, and falsifiers.
- Exact repository commit and file/blob identities.
- For simulations: model equations, generator, parameters, seed derivation, random seed(s), scenario IDs, raw per-case outputs, exclusions, and execution environment.
- Uncertainty/sensitivity analysis, limitations, and known model misspecification.
- Evidence class: DEFINITION, DERIVATION, UNIT_VERIFICATION, or SIMULATION.
- Verification status: VERIFIED, INFERRED, NOT_RUN, or BLOCKED.
- Explicit statement of what the claim does not establish.
- Adaptation links and next bounded verification step.

## Rules

1. Preserve prior claims and raw outputs; append corrections rather than rewriting history.
2. A derivation is only as sound as its stated assumptions and proof steps.
3. Unit tests establish only the properties they exercise.
4. Simulation results establish behavior of the implemented model under the generated cases, not actual game or device behavior.
5. Never relabel these records as external literature claims, empirical game observations, or replications.
6. Keep Overwatch 2 and Fortnite Zero Build synthetic scenarios separately tagged; pooled summaries are supplemental.
7. Retain failed, adverse, null, and rejected outcomes.
8. Research branch work remains isolated from production.

## Initial cross-references

- `CLAIM_INTAKE_LEDGER_CYCLE55.md` — external literature/source claims; retain their EXTERNAL classification.
- `mask_conditional_conformal.py` and tests — mask-conditional conformal prediction prototype.
- `timestamp_alignment.py` and tests — timestamp freshness/alignment prototype.
- `five_method_tensor_benchmark.py` — synthetic structural comparison harness; not a trained multimodal system.
- `STATE.yaml` — current research-branch persistence state.

No historical claim is retroactively imported or promoted by this file initialization. Existing source records remain unchanged.
