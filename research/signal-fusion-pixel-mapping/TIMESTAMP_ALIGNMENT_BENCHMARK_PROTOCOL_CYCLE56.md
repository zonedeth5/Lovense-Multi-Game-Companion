# Timestamp Alignment Paired Benchmark Protocol — Cycle 56 Turn 4

Status: PREDECLARED BEFORE FIXTURE EVALUATION; OFFLINE SYNTHETIC ONLY.

## Objective
Compare three deterministic strategies on identical paired asynchronous-stream fixtures, separately stratified for Overwatch 2 and Fortnite Battle Royale Zero Build:
1. `arrival_time_only`: pair using absolute difference in arrival timestamps.
2. `fixed_offset`: correct each source event timestamp with its supplied point offset estimate, then pair by absolute corrected-time difference.
3. `bounded_uncertainty_window`: construct corrected-time intervals using each supplied offset uncertainty radius; pair when interval gap is within the fixed tolerance; reject an observation if either radius exceeds the predeclared cap.

## Predeclared design
- Games/strata: `overwatch_2`, `fortnite_zero_build`; never pool as the primary comparison.
- Scenario families: `nominal`, `arrival_jitter`, `clock_skew`, `offset_uncertainty`, `dropout`, `distractor`, `mixed_stress`.
- Cases per game/scenario: 20.
- Total fixtures: 2 × 7 × 20 = 280.
- Each fixture contains two asynchronous streams and up to eight shared event identities plus scenario-controlled missing events and distractors.
- Every strategy receives the same fixture. Pair assignment is deterministic greedy one-to-one matching, sorted by distance then stable observation IDs.
- Primary outputs: true pairs, false pairs, missed shared events, eligible shared events, precision, recall, abstention, raw matched observation pairs, and adverse per-case/stratum summaries.
- No method may remove or rewrite adverse cases.

## Frozen synthetic parameters
- Pair tolerance: 0.20 seconds.
- Maximum accepted uncertainty radius for bounded-window strategy: 0.35 seconds.
- Synthetic per-game profiles:
  - Overwatch 2: arrival jitter scale base 0.18 s; source clock offsets A=+1.25 s, B=-0.70 s.
  - Fortnite Zero Build: arrival jitter scale base 0.31 s; source clock offsets A=-0.85 s, B=+1.60 s.
- Scenario multipliers/offset-estimation error/uncertainty/dropout/distractor counts are frozen in `timestamp_alignment_benchmark.py` and copied into the result manifest.
- These values are synthetic stress-test parameters only. They are not measured or inferred properties of either game or its providers.

## Salt commitment
- SHA-256 commitment: `794ca88ff7f5a6560f84bb93383e7e4e0384f75679dbda641b72875527456400`.
- The 32-byte salt is withheld until after this protocol is committed. The benchmark output will disclose it for reproducibility.
- This repository commit records the commitment before execution; it is not an independent trusted timestamping service.

## Acceptance and falsifiers
- Exact fixture count and per-game/per-scenario cardinality must match the frozen design.
- All three strategies must score identical fixture IDs.
- Raw pair lists must reconcile exactly to true/false pair totals.
- Report false-pair tails, minimum and lower-tail case recall, and abstention; averages alone are insufficient.
- Unit tests and exact-revision CI must pass before the result is treated as verified software execution.
- A synthetic win does not establish real clock accuracy, real source availability, event semantics, gameplay accuracy, or device behavior.
- If bounded uncertainty is mis-specified, the method may be worse than fixed-offset or arrival-time alignment; this is an intended falsifier, not a hidden exception.

## Evidence boundary
Evidence class: SIMULATION plus UNIT_VERIFICATION for tested invariants only. No external or empirical game claim is made. No game/account/device/network/capture/bridge access is part of this task.
