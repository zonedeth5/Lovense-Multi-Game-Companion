# Timestamp Alignment Strategy Comparison — Cycle 56 Turn 4

**Evidence class:** SIMULATION + UNIT_VERIFICATION  
**Research branch:** `research/signal-fusion-pixel-mapping`  
**Protocol:** `TIMESTAMP_ALIGNMENT_BENCHMARK_PROTOCOL_CYCLE56.md`  
**Scope:** offline synthetic fixtures only; Overwatch 2 and Fortnite Zero Build kept as separate strata.

## Execution record

- 280 paired fixtures: 2 games × 7 scenario families × 20 cases.
- 3 strategies scored on every identical fixture: 840 strategy-case evaluations.
- Exact predeclared salt commitment verified in the full-run test.
- GitHub Actions run [48712654666](https://github.com/zonedeth5/Lovense-Multi-Game-Companion/actions/runs/48712654666): SUCCESS; Python 3.12; 38 unit tests passed. The test suite includes the full 280-fixture run and checks the frozen salt commitment and per-stratum cardinality.
- The separate repository simulator command also ran its six illustrative fixtures (five accepted, one abstained, zero wrong accepted); these are unrelated to the 280-case timestamp-alignment metrics.
- Full detailed local raw JSON: SHA-256 `45f612e3a99505b013f5151470b7410b14cb0fc6b9cbd2d27633fea37e43d482`; 1,584,519 bytes. It retains per-case method outcomes and matched observation-pair identities. The exact file is attached to the current ChatGPT conversation as a local result artifact; it is not a Git-tracked repository file.

## Aggregate results by game

### Overwatch 2 synthetic stratum

| Method | True pairs | False pairs | Eligible shared events | Precision | Recall | Cases with false pair | Worst false pairs in one case | Minimum case recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Arrival-time only | 426 | 31 | 965 | 93.22% | 44.15% | 25/140 | 2 | 0.000 |
| Fixed offset | 898 | 8 | 965 | 99.12% | 93.06% | 8/140 | 1 | 0.500 |
| Bounded uncertainty window | 948 | 18 | 965 | 98.14% | 98.24% | 16/140 | 2 | 0.750 |

### Fortnite Zero Build synthetic stratum

| Method | True pairs | False pairs | Eligible shared events | Precision | Recall | Cases with false pair | Worst false pairs in one case | Minimum case recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Arrival-time only | 393 | 26 | 955 | 93.79% | 41.15% | 21/140 | 3 | 0.000 |
| Fixed offset | 879 | 21 | 955 | 97.67% | 92.04% | 14/140 | 4 | 0.250 |
| Bounded uncertainty window | 932 | 18 | 955 | 98.11% | 97.59% | 16/140 | 2 | 0.625 |

The eligible-event denominators differ because dropout scenarios remove some shared observations. No pooled cross-game primary metric is reported.

## Stress-case observations

- **Clock skew:** bounded-window recall was 89.4% versus fixed-offset 71.3% in Overwatch 2, and 85.6% versus 68.1% in Fortnite Zero Build. Neither produced false pairs in these particular generated strata.
- **Distractors:** bounded-window recovered one additional true pair in Overwatch 2 but produced five false pairs versus four for fixed-offset. In Fortnite Zero Build it produced the same 160 true pairs as fixed-offset but five false pairs versus three.
- **Mixed stress:** bounded-window recovered more true pairs but also produced more false pairs in Overwatch 2 (108 true / 13 false versus 88 / 4). In Fortnite Zero Build it recovered more true pairs while producing fewer false pairs than fixed-offset (92 / 13 versus 67 / 18).
- **Arrival-time-only:** consistently lost recall under the chosen asynchronous delay/jitter settings. This is expected from the synthetic generator and is not a claim about actual provider streams.

## Interpretation and Pareto tradeoffs

- Arrival-time-only is a useful simple baseline but is weak under these chosen asynchronous delay/jitter fixtures.
- Fixed-offset is a strong precision-oriented baseline in the Overwatch 2 synthetic stratum.
- Bounded uncertainty windows improve recall in both synthetic strata and reduce the worst per-case false-pair count relative to fixed-offset in the Fortnite stratum, but they increase false-pair incidence in some Overwatch 2 cases and some distractor/mixed-stress cases.
- No method dominates every metric. Fixed-offset and bounded-window lie on a precision/recall/failure-tail tradeoff frontier; no production choice is selected.
- The bounded method trusts declared uncertainty radii; it does not estimate or calibrate them. A wrong uncertainty model can widen the acceptance window and admit false matches.

## Limitations

- All clocks, offsets, offset-estimation errors, arrival delays, jitter, uncertainty radii, dropouts, and distractors are synthetic parameters.
- Game-specific profile differences are deliberately chosen fixture settings, not measured or inferred game/provider properties.
- Twenty cases per game/scenario are not a power analysis or adequate basis for statistical generalization.
- No confidence intervals, independent holdout, repeated independent salt batches, measured clock calibration, source-latency observation, or live event capture was performed.
- Greedy one-to-one matching is a deterministic comparator, not a globally optimal assignment algorithm.
- No game, account, network, media capture, bridge, driver, or device interaction occurred.
- No production runtime behavior changed.

## Reproduction

The protocol freezes scenario parameters, 0.20 s pair tolerance, 0.35 s uncertainty cap, 20 cases per game/scenario, and the SHA-256 salt commitment. Run:

```bash
python timestamp_alignment_benchmark.py --salt <revealed-32-byte-hex-salt> --cases-per-stratum 20 --output timestamp_alignment_results.json
```

The predeclared salt is disclosed in the protocol and test source for exact reproducibility. A second independent salt batch and calibrated clock traces are required before any claim beyond this synthetic result.
