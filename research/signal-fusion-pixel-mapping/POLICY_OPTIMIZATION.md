# Mathematical Policy Optimization (Research Proposal)

Status: **DESIGN / DERIVATION; NOT CALIBRATED; NOT PROMOTION EVIDENCE**

## Purpose

Optimize the complete offline event-decision policy rather than tuning each threshold independently. The policy must expose the trade-offs among false acceptance, missed events, abstention, latency, and robustness. It must not convert a synthetic score into a probability or treat simulated outcomes as empirical observations.

Scope remains Overwatch 2 and Fortnite Battle Royale Zero Build. Each game requires its own labelled evaluation and policy report. This document does not authorize game-process access, live capture, bridge integration, or device actuation.

## 1. Separate hard constraints from optimizable trade-offs

Hard constraints are not terms in a weighted objective and cannot be traded away:

- invalid, stale, unsupported, or unauthorized inputs fail closed;
- ambiguous evidence abstains;
- no live actuation or production integration in this research branch;
- no event mapping is promoted without a per-game semantic and policy review;
- a synthetic result is never relabelled as empirical evidence.

Within those constraints, evaluate the policy vector:

    J(theta) = (FPR(theta), FNR(theta), Abstain(theta),
                Delay(theta), RobustnessLoss(theta))

where theta includes score, margin, coverage, and any future calibration parameters. Report the vector and its uncertainty; do not collapse it to one scalar unless the relative costs have been explicitly supplied and justified.

## 2. Cost-sensitive choice, only when costs are declared

For a labelled evaluation set with N examples, define a decision cost matrix C(a,y), where a is an accepted event or abstention and y is the adjudicated truth. Then:

    empirical_risk(theta; C) = (1/N) * sum_i C(decision_theta(x_i), y_i)

Choose theta minimizing empirical risk only subject to the hard constraints and a predeclared validation protocol. If costs are unknown, do not invent them: report the Pareto frontier and show which policy is preferred under each explicitly stated cost scenario.

False acceptance and missed detection generally have different consequences. Abstention is not automatically a failure; its cost depends on the application. A scalar weighted score can hide this distinction.

## 3. Common evidence basis before candidate ranking

The current simulator computes a separate denominator for each event candidate while computing coverage from the union of modalities present anywhere in the candidate set. This can make candidate scores incomparable.

Conservative correction for the next implementation:

    M_common = intersection of modalities present for every candidate
    score(e) = sum_{m in M_common} w_m * x[e,m] / sum_{m in M_common} w_m
    coverage = sum_{m in M_common} w_m

If the common set is empty or fails the coverage gate, abstain. This sacrifices some available evidence but ensures every candidate is ranked on the same modality basis. A later missing-data model may replace this rule only after validation.

## 4. Correlated modalities must not count as independent confirmations

Screen-derived and offline-video features may originate from the same frames. Their agreement is not two independent observations. The current weighted average has no correlation correction.

Preferred evidence hierarchy:

1. Keep source provenance and timestamps for every feature.
2. Group features sharing an underlying source or extraction pipeline.
3. Estimate dependence on labelled training data, separately from held-out evaluation data.
4. If calibration data support it, estimate a joint conditional likelihood for the correlated group, rather than multiplying or summing marginal evidence as if independent.
5. Combine groups only where conditional-independence assumptions are tested and defensible; otherwise model the joint distribution across groups.
6. If dependence cannot be estimated, use a conservative group cap or abstain, clearly labelling that cap as a heuristic rather than a calibrated correction.

Do not select a numerical correlation penalty from intuition. Estimate it from data, quantify uncertainty, and test under distribution shift.

## 5. Threshold selection and uncertainty

Do not choose the score, margin, or coverage thresholds by maximizing accuracy on the same fixtures used to report performance.

Required protocol:

- split by match/session/recording, not adjacent frames, to prevent leakage;
- tune thresholds on training/validation partitions only;
- freeze the policy before held-out testing;
- report per-game and pooled results separately;
- report raw TP, FP, TN, FN, accepted, abstained, and total counts;
- report precision, recall, F1, false-positive rate, abstention rate, and decision delay with confidence intervals;
- use clustered or block resampling by recording/session where observations are dependent;
- include adversarial cases for correlated signals, noise, contradictions, stale timestamps, missing channels, and domain shift;
- report the single-modality and simple unweighted baselines on the same held-out cases.

A small synthetic fixture set can test code paths and expose counterexamples. It cannot estimate deployment performance, calibration, or reliable confidence intervals for real gameplay.

## 6. Promotion rule

A policy is eligible for further research review only when the exact source revision is reproducibly tested and the raw outputs are retained. Empirical claims additionally require representative, permission-compliant, independently labelled offline recordings and a frozen held-out evaluation.

No threshold or model is eligible for production merge on synthetic evidence alone. No live-use claim follows from a successful unit test, simulator run, or mathematical derivation.

## Evidence ledger

- DEFINITION: hard constraints, decision metrics, and validation protocol.
- DERIVATION: common-basis normalization and cost-sensitive empirical-risk formulation.
- SIMULATION: only results produced by the offline simulator on explicitly synthetic fixtures.
- EMPIRICAL: not established.
- EXTERNAL: no external game-policy permission or source authorization is established by this document.
