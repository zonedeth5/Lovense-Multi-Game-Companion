# OW2-LIT-001 — Full-text literature note

**Title:** Level-Up! Comparing accessibility features based on gameplay performance  
**Authors:** Jasmine Granados, Dominic Canare, Lisa Vangsness  
**Venue:** *Journal of Accessibility and Design for All*, 14(2), 1–15 (2024)  
**DOI:** https://doi.org/10.17411/jacces.v14i2.400  
**Publication record:** received 2022-05-04; accepted 2024-02-19; published 2024-11-11  
**Full text inspected:** https://www.jacces.catac.upc.es/index.php/jacces/article/download/400/290/2927  
**License shown in article:** CC BY-NC 4.0  
**Evidence class:** EXTERNAL; full-text inspection, not a project experiment.

## Research question and method

The study tested whether visual and haptic accessibility cues affected performance in a custom 3D third-person shooter, with and without audio. It recruited 39 hearing participants and 4 hard-of-hearing participants. Cue conditions varied visual and haptic directional indicators; audio availability was manipulated between groups. Participants completed a tutorial and 20 two-minute levels. Presentation order was counterbalanced using a William's Latin Square design. Performance was modelled with multilevel censored gamma regression, with participant-level random intercepts and workload/gameplay-experience terms.

The haptic cue was directional (left/right controller vibration) and signalled an approaching enemy crossing a predetermined threshold. Simultaneous cues were serialized rather than emitted at once.

## Reported findings

- For participants without audio, haptic and visual accessibility cues were associated with reduced damage taken; the paper reports a larger improvement for haptics than visual cues in its planned comparisons.
- For participants with audio, additional cues did not show a comparable performance benefit; combining visual and haptic cues was associated with worse performance in the reported condition.
- Participants' subjective efficacy ratings did not reliably track measured performance.
- Qualitative responses identified difficulty distinguishing left from right haptic cues for some participants.
- The paper emphasizes that the test game was simple, conveyed limited directional information, and is not sufficient to establish generalizability to complex games or FPS titles. The hard-of-hearing subgroup was small (n=4).

## Relevance to this module

The paper supports treating cue design as a user-configurable accessibility/experience question rather than assuming more cues are always better. It motivates offline evaluation of cue rate, distinguishability, optionality, serialization under simultaneous events, and the ability to disable or simplify cues. It also supports collecting objective task outcomes separately from subjective preference in any future authorized user study.

## Non-transferability and limitations

- The study used a custom third-person shooter, not Overwatch 2, and did not use Overwolf GEP or Lovense devices.
- It does not evaluate publisher policy, game-provider authorization, external haptic integration, competitive integrity, or the effect of cues on Overwatch ranked performance.
- Its sample is small, especially the hard-of-hearing subgroup; its results do not justify a universal cue design or claim that any specific Overwatch event-to-haptic mapping is permitted.
- No numerical paper result is copied into project acceptance thresholds.

## Candidate adaptation

See `ADAPT-OW2-001` in `docs/governance/CLAIM_ADAPTATIONS_LEDGER.md`. The adaptation is a design/test hypothesis only. No implementation, live use, or claim promotion follows from this paper.
