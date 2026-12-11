# Timestamp Alignment Sensitivity — Exploratory Cycle 57

**Status:** EXPLORATORY_RESULT; NOT_ACCEPTANCE_COMPLETE  
**Evidence:** SIMULATION (independent in-memory reimplementation; committed benchmark script not executed)  
**Protocol:** TIMESTAMP_ALIGNMENT_SENSITIVITY_PROTOCOL_CYCLE57.md  
**Base source:** timestamp_alignment_benchmark.py blob 70bd36d6f31de641cbe30e7c50db2a6800edaac7  
**Independent salt commitment:** ece6929a98537f95c4039fe83581e42e17c1af5dc0d1a7502c6eb2b7af8f886e  
**Salt:** ca184e9c703061f2d812548055f1fc15497ae7cf0d19321c5a58053b8c379a25

## Execution scope

- 280 synthetic base fixtures: 2 game labels × 7 scenarios × 20 cases.
- One-to-many ambiguity transform: duplicate each eligible B-side event observation with a distinct observation ID and add a nearby distinct-truth distractor.
- Compared fixed-offset against bounded-window uncertainty-radius multipliers 0.25, 0.5, 1, 2, and 4.
- Each method was evaluated on the same transformed fixtures.
- The analysis ran in an isolated Python tool runtime. It did **not** execute the committed benchmark file or a committed experiment runner. The generated raw per-case/matched-pair records were not persisted as a repository artifact. Therefore the numerical outcomes below are exploratory and not a verified reproduction.

## Results — Overwatch 2 synthetic stratum

| Method | True pairs | False pairs | Eligible | Precision | Recall | Cases with false pairs | Max false pairs/case | Min case recall | Abstentions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fixed offset | 701 | 234 | 968 | 0.7497 | 0.7242 | 103 | 6 | 0.0000 | 0 |
| Bounded ×0.25 | 819 | 144 | 968 | 0.8505 | 0.8461 | 76 | 6 | 0.0000 | 0 |
| Bounded ×0.5 | 886 | 90 | 968 | 0.9078 | 0.9153 | 45 | 5 | 0.2500 | 0 |
| Bounded ×1 | 915 | 82 | 968 | 0.9178 | 0.9452 | 48 | 4 | 0.2500 | 0 |
| Bounded ×2 | 684 | 48 | 968 | 0.9344 | 0.7066 | 32 | 5 | 0.0000 | 40 |
| Bounded ×4 | 711 | 29 | 968 | 0.9608 | 0.7345 | 21 | 2 | 0.0000 | 40 |

## Results — Fortnite Zero Build synthetic stratum

| Method | True pairs | False pairs | Eligible | Precision | Recall | Cases with false pairs | Max false pairs/case | Min case recall | Abstentions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fixed offset | 685 | 223 | 966 | 0.7544 | 0.7091 | 104 | 6 | 0.0000 | 1 |
| Bounded ×0.25 | 797 | 141 | 966 | 0.8497 | 0.8251 | 73 | 6 | 0.0000 | 1 |
| Bounded ×0.5 | 872 | 82 | 966 | 0.9140 | 0.9027 | 42 | 6 | 0.1250 | 1 |
| Bounded ×1 | 893 | 86 | 966 | 0.9122 | 0.9244 | 47 | 6 | 0.1250 | 1 |
| Bounded ×2 | 671 | 51 | 966 | 0.9294 | 0.6946 | 33 | 4 | 0.0000 | 41 |
| Bounded ×4 | 701 | 34 | 966 | 0.9537 | 0.7257 | 24 | 2 | 0.0000 | 41 |

## Interpretation

1. Under this particular synthetic ambiguity construction, the ×0.5 and ×1 settings retained the strongest recall; ×2 and ×4 triggered the existing 0.35 s uncertainty cap for many observations, increasing abstentions and reducing recall.
2. Larger multipliers reduced false-pair totals partly because the hard cap rejected more observations. This is not evidence that wider uncertainty intervals improve precision; the cap creates a reject/abstain tradeoff.
3. No single factor dominates all dimensions. ×1 had the highest recall in both strata; ×4 had the highest precision and lowest false-pair totals, but substantially lower recall and more abstentions.
4. The one-to-many construction increased ambiguity and false-pair burden compared with the prior unaugmented experiment. Because the generator and transform are synthetic and were independently reimplemented, this is only a sensitivity lead.

## Limitations and verification gaps

- The committed benchmark script was inspected but not executed; this run used an independent in-memory reimplementation of its generator/matcher logic.
- Raw per-case matched-pair records were generated during analysis but were not committed or retained as a repository artifact.
- No exact-revision unit tests, CI, independent code review, confidence intervals, power analysis, or independent holdout were run.
- The ambiguity transform is a deliberately adversarial toy construction, not a measured source/provider behavior.
- All timestamps, offsets, uncertainty radii, distractors, and game labels are synthetic. No empirical Overwatch 2 or Fortnite Zero Build properties are established.
- No production code, module contract, runtime, live game/account, network, bridge, driver, or device was touched.

## Disposition

Keep the result as exploratory only. Do not promote a synthetic claim, select a production factor, or alter runtime architecture. The next task is to implement this exact protocol in a committed research runner, retain raw per-case matched-pair output, add invariant tests for the ambiguity transform and uncertainty-cap behavior, then execute exact-revision CI. Only after that should the claim ledger receive a verified synthetic result.
