# Timestamp Alignment Sensitivity Protocol — Research Cycle 57

Status: PREDECLARED BEFORE EXECUTION; OFFLINE SYNTHETIC ONLY.

## Objective
Test whether the bounded-uncertainty-window method's apparent recall advantage and false-pair burden are sensitive to miscalibrated uncertainty radii and one-to-many distractor ambiguity. Preserve Overwatch 2 and Fortnite Zero Build as separate strata.

## Frozen design
- Base fixture generator and paired comparator: timestamp_alignment_benchmark.py at blob 70bd36d6f31de641cbe30e7c50db2a6800edaac7.
- Independent batch: 2 games × 7 scenarios × 20 cases = 280 fixtures.
- Salt SHA-256 commitment: ece6929a98537f95c4039fe83581e42e17c1af5dc0d1a7502c6eb2b7af8f886e.
- Methods: fixed_offset baseline; bounded_uncertainty_window with declared radii multiplied by 0.25, 0.5, 1, 2, and 4.
- Preserve the 0.20 s pair tolerance and 0.35 s maximum-radius rejection cap from Cycle 56.
- One-to-many adversarial extension: for each fixture, add a second distinct B observation copied from each eligible B event, with a deterministic small local-time displacement and identical truth identity; add a paired distractor observation with a distinct truth identity at the same nominal corrected time. This deliberately creates ambiguous candidate neighborhoods; no claim is made that the construction models a real provider.
- All methods receive identical base fixtures and the same deterministic ambiguity transformation. Raw per-case matched pairs must be retained.

## Primary metrics
Per game/scenario/factor: true pairs, false pairs, eligible shared events, precision, recall, abstention count, cases with false pairs, maximum false pairs in one case, and minimum case recall. Also report paired changes from fixed-offset and nominal bounded-window.

## Acceptance and falsifiers
- Verify the independent salt against the committed SHA-256 commitment.
- Verify 280 fixtures per ambiguity condition, 20 cases per game/scenario, and identical case IDs across factors/methods.
- Reconcile raw pair identities to TP/FP counts.
- Retain all adverse cases and report tails; do not select a factor based only on aggregate recall.
- A factor is not recommended if its false-pair burden increases without an explicit task-derived cost model.
- If outcomes are invariant across all factors, the proposed sensitivity mechanism is not supported under this generator.

## Evidence boundary
SIMULATION only. Salt commitment is a local precommitment, not an independent trusted timestamp. Synthetic clock/noise/uncertainty and ambiguity values are not measurements of either game or provider. No live game, account, network, capture, bridge, driver, or device access is included.
