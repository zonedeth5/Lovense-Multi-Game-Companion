# FTNZB-LIT-004 — Human trust/workload feedback and system transparency

- **Source ID:** FTNZB-LIT-004
- **Title:** Human Trust-based Feedback Control: Dynamically varying automation transparency to optimize human-machine interactions
- **Authors:** Kumar Akash, Griffon McMahon, Tahira Reid, Neera Jain.
- **arXiv:** 2006.16353v1 [cs.HC], submitted 2020-06-29.
- **Full text:** https://arxiv.org/pdf/2006.16353
- **Publication status:** The preprint states it was accepted for publication in IEEE Control Systems Magazine. Final issue/volume/pages/DOI were not independently confirmed in this intake; arXiv version is not itself the final journal record.
- **Retrieved:** 2026-12-14.
- **Inspection:** Complete PDF text inspected (1016 extracted lines), including model, experimental procedure, parameter estimation, reward/controller design, results, limitations, conclusions, and appendices.

## Research question and method

The paper proposes a partially observable Markov decision process (POMDP) to model two latent human states—trust and workload—during interaction with a decision-aid system. Observable behaviors (recommendation compliance and response time) update belief estimates. A controller then varies the amount of information presented by the interface (low, medium, high transparency) to balance decision correctness and response time.

## Study and data

- Within-subject online simulated reconnaissance task with three missions; each mission involved 15 building decisions.
- 221 participants completed the online study; 25 participants were removed under the paper's response-time outlier criterion, leaving 196 × 3 participant-mission sequences for model estimation.
- The simulated decision-aid was 70% accurate. Participants received different fixed transparency levels across missions; mission order was randomized after a common six-trial tutorial.
- Trust observations were based on agreement/disagreement with the recommendation; workload observations used response time and an ex-Gaussian model.
- Three closed-loop policies were compared with fixed low, medium, and high transparency, under three reward weights.

## Findings

- More interface information is not universally better. High transparency could support better decisions in the study but also increase response time/workload; lower transparency could be faster but risk less-informed decisions.
- The best transparency level depended on the estimated trust/workload state, recommendation context, prior experience, and the reward weighting.
- The authors explicitly note that the trust and workload states were assumed conditionally independent for tractability; real coupling may exist. Their controller sometimes changed transparency quickly even though model parameters had been estimated using fixed-transparency data.
- The study used an online computer simulation; the authors identify ecological-validity limitations and call for tests in immersive and real-world settings.

## Limitations and counterevidence

- This is a context-specific decision-aid experiment, not a game companion, provider-health UI, or event lifecycle study.
- The human trust/workload model depends on behavioral proxies and modeling assumptions; it does not justify inferring a user's mental state from arbitrary interaction telemetry.
- More detail can increase cognitive workload and distract users; static or excessive transparency is not guaranteed to improve outcomes.
- No quantitative result from the paper is transferred to Fortnite Zero Build or this product.

## Project relevance and bounded adaptation

- The project should communicate machine/source state clearly enough to prevent users inferring healthy operation from silence, stale events, or an apparently active match.
- Keep the status projection compact: one explicit state, a short reason, and a recovery hint. Expose the reason for degraded/unknown states without dumping raw provider payloads or overwhelming the user.
- Do not implement adaptive disclosure based on inferred user trust/workload. The paper's latent-state estimator and controller are out of scope and unsupported by this product's evidence.
- Keep status presentation strictly downstream of lifecycle truth. The UI cannot upgrade UNKNOWN to ACTIVE, clear a gap latch, or grant command/bridge/device authority.

## Evidence classification

- **EXTERNAL:** complete arXiv full text and reported human-subject simulation study.
- **DERIVATION / PROPOSED:** concise, explicit status/reason/recovery projection; no adaptive trust/workload estimator.
- **NOT_RUN:** user comprehension study, accessibility/usability evaluation, UI integration, latency/load measurement, and live/provider testing.
- **Promotion:** no claim promoted; transfer to this product remains unverified.
