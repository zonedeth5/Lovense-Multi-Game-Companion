# Five-Method Tensor Proxy Benchmark Protocol

Status: **IMPLEMENTED HARNESS / SYNTHETIC ONLY / NOT PAPER REPRODUCTION**

## Methods

1. `weighted_common`: common-modality weighted additive score.
2. `outer_product_interaction`: fixed main-effect and pairwise-product contraction of an augmented modality tensor.
3. `tucker_low_rank_proxy`: fixed rank-2 bottleneck over a three-coordinate modality feature representation.
4. `cp_rank1_consensus`: weighted geometric/rank-one consensus.
5. `coupled_shared_private`: shared weighted latent score plus a bounded modality-private dispersion term.

Methods 2–5 are transparent structural proxies. They do not train parameters, reproduce the referenced papers, or establish the papers' reported results. The benchmark uses generic synthetic labels (event_A/B/C) under separate game-profile generators; this does not assert shared game semantics.

## Scenario families

Each game profile receives the same scenario families and case counts:

- nominal;
- correlated visual source (video is an exact duplicate of screen);
- missing modalities;
- noisy modalities;
- contradictory audio;
- stale-source proxy (video and telemetry unavailable; no timestamp model is claimed);
- domain shift.

The generator is deterministic conditional on a salt and case ID. Paired methods use identical generated cases and randomized seed derivation. Screen/video dependence is an explicit stressor, not an estimate of real-world dependence.

## Salt protocol

For each independent batch, generate a cryptographically random salt of at least 16 bytes. Before running the benchmark, publish the commitment:

    python five_method_tensor_benchmark.py --salt <HEX> --commit-only

Publish the returned SHA-256 commitment and timestamp/anchor it independently. Do the same for a distinct holdout salt. Only after commitments are fixed, run:

    python five_method_tensor_benchmark.py --salt <DEVELOPMENT_HEX> --holdout-salt <HOLDOUT_HEX> --cases-per-scenario 100 --output results.json

The output reveals both salts, their commitments, generator version, raw per-case outcomes, aggregate counts, and paired deltas versus the additive baseline. Keep the holdout salt unavailable during method or parameter development. A commitment created and stored only after the run is not a valid precommitment.

The default case count is a convenience, not a power calculation. Do not call it statistically sufficient. Before a decision-grade experiment, declare the desired precision/power and calculate the sample size. Repeat with independent salt batches.

## Reported comparisons

For each non-baseline method, paired differences are reported against `weighted_common` for:
- correct accepted decisions;
- acceptance rate;
- pooled and per-game strata.

The included normal-approximation interval is descriptive and may be poor for small samples or dependent clustered observations. For a decision-grade report, use an appropriate paired bootstrap or randomization interval, cluster by match/session/recording when relevant, and retain adverse-tail analysis.

Raw counts include cases, accepted, abstained, correct accepted, and wrong accepted, split by game and scenario. A correct abstention is not counted as a correct accepted prediction.

## Hard limits

- All outputs are **SIMULATION**.
- No empirical game recordings or labels are included.
- No probability calibration is established.
- No actual game-specific event mapping is established by event_A/B/C.
- No capture, game-process, bridge, driver, or device I/O occurs.
- No synthetic-only promotion to production.
