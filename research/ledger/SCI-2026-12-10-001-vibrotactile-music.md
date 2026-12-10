# Scientific Claim Ledger
Entry ID: SCI-2026-12-10-001
Date: 2026-12-10
Status: PROVISIONAL — literature-supported hypothesis; not independently validated in the Lovense application

## Paper ingested
Siedenburg, K., Bürgel, M., Özgür, E., Scheicht, C., & Töpken, S. (2024). “Vibrotactile enhancement of musical engagement.” *Scientific Reports*, 14, 7764. Published 2 April 2024. DOI: https://doi.org/10.1038/s41598-024-57961-8
Open full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC10987628/
Publisher page: https://www.nature.com/articles/s41598-024-57961-8

## Paper's central empirical result
The study tested 41 listeners across four conditions: headphones only, mono vibrotactile rendering, multi-source vibrotactile rendering, and incongruent vibrotactile rendering. Congruent mono and multi vibration conditions both increased the study's musical-engagement factor relative to headphones-only (reported t(40)>8.2, p<0.001, d>1.3). Mono and multi were statistically indistinguishable on the two derived dimensions (paired comparisons p>0.20). Incongruent vibration reduced ratings relative to congruent conditions. The sample consisted of two cohorts of young adults; the stimulation apparatus was a custom chair with four mechanically decoupled surfaces. The authors note limitations including one fixed vibration level, naturalistic music variation, and individual differences.

## Candidate novel, falsifiable engineering claim
For a Lovense-bridge music integration, a simple time-aligned mono vibration mapping may capture most of the user-perceived engagement benefit available from a more complex spatial/multi-channel mapping, provided the vibration remains perceptually congruent with the music. This is a transfer hypothesis, not a result demonstrated by the paper.

### Falsifiable prediction
In a preregistered within-subject evaluation using a Lovense-compatible device and the same audio excerpts:
1. Congruent mono vibration will improve predeclared engagement/groove ratings versus audio-only.
2. Mono and multi-channel mappings will fall within a predeclared non-inferiority margin on engagement ratings.
3. Deliberately time/intensity-incongruent mappings will score lower than congruent mappings.

Reject the engineering claim if mono fails to improve engagement versus audio-only, or if multi-channel mapping exceeds mono by more than the preregistered meaningful-difference margin.

## Supporting evidence
- Primary paper: mono and multi conditions both had substantially higher engagement scores than headphones-only; mono and multi were statistically indistinguishable in this experiment (p>0.20). This supports testing a simpler mono path before investing in spatial complexity.
- Related study: Aker et al. (2022), “Effect of audio-tactile congruence on vibrotactile music enhancement,” *Journal of the Acoustical Society of America*, 152(6), 3396. DOI: https://doi.org/10.1121/10.0016444. The abstract reports that incongruence in tactile intensity and temporal alignment had the largest negative effect on preference for the tested melody. This supports treating timing and intensity alignment as key design variables.

## Counterevidence and limitations
- The primary paper used a custom four-surface chair, not a Lovense wearable. Body placement, actuator bandwidth, contact mechanics, intensity limits, and perceptual effects may differ materially.
- A nonsignificant mono-versus-multi difference (p>0.20) is not proof of equivalence or non-inferiority; the study did not establish a formal equivalence margin.
- The study used 41 listeners and a fixed vibration level; generalization to other ages, preferences, devices, and listening contexts is uncertain.
- Incongruent vibration reduced preference/engagement, so arbitrary audio-to-vibration mappings are not supported.
- The Aker et al. study used a simple sine-wave melody and a small actuator held between thumb and forefinger; it is convergent but not a direct replication of the chair study or a Lovense device evaluation.
- No direct experiment has yet tested this proposed mapping in the Lovense Multi-Game Companion.

## Verdict
**Supported as a low-cost design hypothesis; not proven as a product claim.** Evidence supports prioritizing a simple, congruent mono prototype and testing it before building spatially complex music mapping. It does not establish that a Lovense device will reproduce the reported effect, nor that mono is equivalent to multi-channel output.

## Confidence and evidence class
- Paper's reported within-study findings: EMPIRICAL (as reported by authors; not independently reanalysed here).
- Cross-paper timing/intensity interpretation: EXTERNAL + SYNTHESIS.
- Proposed Lovense mono-first design claim: HYPOTHESIS / DERIVATION from external empirical results.
- Confidence: moderate for the narrow observation that this study found no detectable mono/multi difference; low-to-moderate for transfer to Lovense hardware.

## Next falsification tests
1. Retrieve and inspect the paper's public dataset and analysis code; independently reproduce key condition contrasts and confidence intervals.
2. Design a within-subject pilot with randomized audio-only, congruent mono, congruent multi, and incongruent conditions using the actual supported Lovense hardware.
3. Define engagement, groove, preference, comfort, and adverse-effect measures before collecting data.
4. Determine actuator output limits and verify that the signal path cannot trigger unintended device-control behavior.
5. Set a justified non-inferiority margin and sample size before testing mono versus multi; do not infer equivalence from p>0.05.
6. Test multiple music genres, listening contexts, and participant preferences; permit opt-out and intensity adjustment.

## Sources
- Siedenburg et al. (2024), full text: https://pmc.ncbi.nlm.nih.gov/articles/PMC10987628/
- Siedenburg et al. (2024), publisher: https://www.nature.com/articles/s41598-024-57961-8
- Aker et al. (2022), PubMed abstract: https://pubmed.ncbi.nlm.nih.gov/36586853/
