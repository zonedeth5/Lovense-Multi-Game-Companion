# Scientific Claim Ledger Entry — SCI-2026-12-10-002

**Date:** 2026-12-10  
**Status:** PROVISIONAL — primary-source review completed; no independent replication  
**Research scope:** One peer-reviewed paper ingested in this run. Other cited papers below are supporting/counterevidence context, not additional papers counted as the primary ingestion.

## 1. Exact primary citation

Aker, S. C., Richards, C., Marozeau, J., Faux, D., & Misdariis, N. (2024). “Evaluation of audio-tactile congruences for a wearable musical interface.” *Journal of New Music Research*, 53(5), 327–343. https://doi.org/10.1080/09298215.2025.2540440

Bibliographic note: the DTU research portal lists the journal issue as 2024 and gives the citation above; the publisher page reports online publication on 6 August 2025 and acceptance on 23 July 2025. Preserve this apparent issue/online-publication discrepancy rather than silently resolving it.

Primary full text (publisher, open access): https://www.tandfonline.com/doi/full/10.1080/09298215.2025.2540440  
Institutional repository record and full-text access (DTU): https://orbit.dtu.dk/en/publications/evaluation-of-audio-tactile-congruences-for-a-wearable-musical-in/

## 2. Research question and authors' stated hypothesis

The authors tested whether auditory pitch mapped to tactile elevation along the back would improve preference for audio-tactile music. They also examined intensity congruence and timing alignment.

**Authors' hypothesis:** participants would prefer an upright pitch-height map (higher pitch -> higher tactile location) over upside-down or randomized pitch-height mappings.

## 3. Methods

- **Participants:** 21 adults; 11 men and 10 women; mean age 25.4 years, SD 2.5. Eleven were classified as musicians (at least six years of regular instrument practice) and ten as non-musicians. All reported normal hearing.
- **Apparatus:** custom Multimodal Harness with nine voice-coil transducers; five along the spine were active, spaced 7 cm apart. The four rib/clavicle modules were inactive.
- **Stimuli:** three deliberately constructed melodies; audio through headphones and tactile stimuli through the harness. Tactile tones were 100 Hz sine waves. Three dimensions were varied: intensity congruence, timing alignment, and pitch-height mapping.
- **Calibration/control:** participants completed tactile intensity matching; a location-order task assessed ability to identify actuator position. Most participants made at least one location-ordering error.
- **Procedure/measures:** MUSHRA-style preference ratings from -60 to +60 relative to a reference; hidden reference and timing-incongruent anchor; participants could replay stimuli. Outcomes were preference ratings, with analyses including repeated-measures ANOVA, Holm-corrected pairwise t-tests, and a linear model including song and musicianship effects.
- **Design constraints:** only three simple melodies, a torso harness, fixed 100 Hz tactile carrier, and one laboratory setup. The sample was small and recruited from an existing contact registry.

## 4. Findings reported by the authors

- Intensity-congruent tactile stimuli were rated more positively.
- Timing alignment contributed to ratings, with the linear-model timing effect interacting with musicianship.
- The planned pitch-height preference hypothesis was **not supported** in the post-hoc pairwise comparisons: pairs differing only in pitch-height congruence did not show significant differences.
- A modelled upright pitch-height effect appeared for Song 3, but the effect differed by musicianship (positive for non-musicians, negative interaction for musicians). The authors caution that this isolated interaction is difficult to interpret without a stronger mechanism.
- The authors conclude that intensity and timing are important alignment parameters; they do not claim that pitch-height mapping is universally useless.

## 5. Limitations and alternative explanations

- N=21 limits precision and generalizability.
- Only three simple melodies were used; results may differ for complex, familiar, genre-diverse music.
- The harness' actuator locations and torso contact differ materially from a single wearable actuator or Lovense device.
- Participants had difficulty localizing some actuators, which may have weakened pitch-height correspondence.
- Body-location preferences may confound correspondence judgments.
- Musicianship and instrument-specific spatial associations may change the mapping; the observed Song 3 interaction was inconsistent.
- Tactile frequency was fixed; frequency-by-location interactions were not tested.
- Tactile adaptation/fatigue was noted by the authors.
- Statistical nonsignificance for pitch-height is not evidence of equivalence or proof of no effect.

## 6. Data and code availability

The DTU institutional repository identifies a final published full-text version (2.89 MB) under a CC BY licence. The publisher page exposes a downloadable CSV for Table 3. In the primary-source material inspected for this entry, I did not identify a public participant-level raw-data repository, analysis-code repository, or explicit comprehensive data/code availability statement. Therefore, availability of raw participant data and code is recorded as **not established from inspected source**, not as definitively unavailable.

## 7. One novel falsifiable engineering claim

**Claim SCI-002-C1:** For a wearable music integration, intensity-congruent and time-aligned tactile rendering should be the default baseline; pitch-to-body-location mapping should remain an optional experimental mode rather than a required/default feature, because the available wearable-interface evidence indicates that intensity and timing are more dependable predictors of preference than pitch-height correspondence.

This is an engineering inference from the paper, not the authors' exact claim and not a demonstrated Lovense result.

### Explicit falsifiers

The claim should be rejected or materially revised if a preregistered, adequately powered, within-subject study across multiple music styles and wearable actuator configurations shows that:
1. pitch-height mapping independently produces a repeatable, practically meaningful preference or engagement gain after controlling for intensity and timing; and
2. that gain generalizes across participant groups rather than appearing only in a narrow song/group interaction; or
3. removing pitch-height mapping produces a meaningful decrement in preference/engagement relative to the added complexity and calibration cost.

## 8. Evidence pool: support and counterevidence

### Supporting evidence
- **EMPIRICAL / primary:** Aker et al. report intensity congruence as a positive predictor and no reliable general preference benefit for pitch-height congruence in their wearable harness experiment.
- **EXTERNAL / convergent:** Aker et al. (2022), “Effect of audio-tactile congruence on vibrotactile music enhancement,” *Journal of the Acoustical Society of America*, 152(6), 3396. DOI: https://doi.org/10.1121/10.0016444. The study's abstract reports that tactile intensity incongruence and temporal misalignment had the largest negative effects on ratings for its tested melody. This supports prioritizing intensity and timing, but uses a different apparatus/stimulus design.

### Counterevidence / boundary evidence
- **EMPIRICAL / adjacent:** Kim, D.-G., Lee, J., Yun, G., Tan, H. Z., & Choi, S. (2024). “Sound-to-Touch Crossmodal Pitch Matching for Short Sounds.” *IEEE Transactions on Haptics*, 17(1), 2–7. DOI: https://doi.org/10.1109/TOH.2023.3338224. This study investigates spectral sound-to-touch pitch matching using 175 pairs (25 sounds x 7 vibration frequencies) and cross-validation. It shows that sound-to-touch spectral matching is a meaningful research question, so the present paper should not be generalized into a claim that all pitch-related audio-haptic mappings are ineffective. It does not, from the inspected abstract, establish that pitch-to-body-location mapping improves music preference.
- **OBSERVATION / primary study limitation:** the Song 3 upright pitch-height interaction and participant-group differences leave open the possibility of effects for particular tempo, melody structure, or listener groups.
- **DERIVATION:** body location, actuator resolution, and user preference could mediate whether spatial mapping is useful on a different device.

## 9. Evidence classification

| Item | Classification | Status |
|---|---|---|
| Participant count, apparatus, protocol, reported ratings/model results | EMPIRICAL (as reported by primary authors) | Source-inspected, not independently reanalysed |
| Paper citation and publication metadata | EXTERNAL | DTU and publisher records inspected; date discrepancy retained |
| Intensity/timing as baseline design priorities | DERIVATION from EMPIRICAL evidence | Provisional |
| Optional rather than default pitch-height mapping | DERIVATION / engineering hypothesis | Provisional, falsifiable |
| Sound-to-touch spectral pitch mapping study | EXTERNAL + EMPIRICAL (adjacent evidence) | Abstract/metadata inspected |
| Independent Lovense-device validation | OBSERVATION | Not performed |
| Simulation evidence | None | Not performed |

## 10. Verdict and confidence limits

**Verdict: PROVISIONALLY SUPPORTED as a conservative product-design decision, not proven as a universal perceptual law.**

Confidence is moderate that intensity congruence and timing alignment deserve priority in a first wearable music prototype, based on this paper and related audio-tactile work. Confidence is low-to-moderate that pitch-height should be optional rather than default across all devices and genres. Confidence is low regarding transfer to Lovense hardware because no Lovense device was tested.

No meta-analysis, raw-data reanalysis, or independent replication was performed in this run.

## 11. Next falsification tests

1. Obtain participant-level data and analysis code from the authors if available; independently reproduce reported models and contrasts.
2. Preregister a within-subject test with audio-only, congruent intensity/timing baseline, pitch-height added, and deliberately incongruent timing/intensity controls.
3. Test multiple genres, tempos, and both simple and complex music; include musicianship/instrument-family stratification.
4. Use the actual target wearable device only after separate safety and compatibility review; do not infer that a chair/harness result transfers to Lovense.
5. Calibrate intensity per user and actuator; measure end-to-end timing latency.
6. Define practical effect thresholds and sample size in advance. Do not treat p>0.05 as equivalence.
7. Preserve user opt-out, intensity limits, and independent control of any optional mapping.

## 12. Sources

- Primary full text: https://www.tandfonline.com/doi/full/10.1080/09298215.2025.2540440
- DTU repository record/full-text access: https://orbit.dtu.dk/en/publications/evaluation-of-audio-tactile-congruences-for-a-wearable-musical-in/
- Aker et al. (2022) PubMed: https://pubmed.ncbi.nlm.nih.gov/36586853/
- Kim et al. (2024) PubMed: https://pubmed.ncbi.nlm.nih.gov/38039163/
