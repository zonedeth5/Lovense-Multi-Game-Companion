# Simulation Runbook

All runs in this directory are synthetic. Do not call results empirical or representative of either game.

## Generate independent salts

Generate two salts locally and keep the holdout salt separate during development:

    python -c "import secrets; print(secrets.token_hex(32))"

Use one for development and a different one for holdout. Publish both SHA-256 commitments before executing either evaluation:

    python five_method_tensor_benchmark.py --salt DEVELOPMENT_HEX --commit-only
    python five_method_tensor_benchmark.py --salt HOLDOUT_HEX --commit-only

Anchor the two returned commitments in a timestamped record before the run. Do not use the default auto-generated salt for a precommitted experiment.

## Execute paired comparisons

    python five_method_tensor_benchmark.py --salt DEVELOPMENT_HEX --holdout-salt HOLDOUT_HEX --cases-per-scenario 100 --output five_method_results.json

The result contains raw case-level predictions for all five methods on identical case IDs, per-game/per-scenario counts, paired deltas versus weighted common-basis fusion, and a descriptive normal-approximation interval. The default case count is not a power calculation.

## Validation boundary

The repository CI checks deterministic unit tests and the original six illustrative fixtures. The five-method benchmark tests exercise deterministic salt derivation and method invariants. A successful CI run establishes code/test behavior only. It does not validate model accuracy, calibration, real game data, live capture, bridge connectivity, or physical device behavior.

For decision-grade comparisons, use a predeclared sample-size calculation, multiple independent salt batches, a separately sealed holdout, paired cluster-aware uncertainty, adverse-tail reporting, and per-game results. Preserve the raw JSON result with its exact code revision and salt commitments.
