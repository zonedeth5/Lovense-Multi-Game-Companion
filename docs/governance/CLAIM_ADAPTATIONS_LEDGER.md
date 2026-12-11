# Claim Adaptations Ledger

Status: initialized 2026-12-11; append-only by default.
Purpose: record project-specific interpretations of external source claims without altering source records or implying promotion.

## Required record fields

- Adaptation ID; source claim ID(s); source ledger path(s).
- Target module/game and architecture layer.
- Exact source claim being adapted and its stated domain.
- Project-specific hypothesis/derivation; what is and is not transferred.
- Proposed feature, requirement, test, harness, or decision.
- Assumptions, dependencies, counterevidence, alternative explanations, and falsifiers.
- Acceptance criteria and evaluation design, including baseline and metrics.
- Evidence class/status; current implementation/test status.
- Risk, policy disposition, capability/safety non-regression conditions.
- Promotion eligibility and reason; reviewer/approval state; linked promoted-claim ID if applicable.

## Rules

1. Never overwrite source/intake claims. Correct by appending a dated correction with lineage.
2. An arXiv record must identify version/date and publication/peer-review status. ArXiv hosting alone is not peer review.
3. Distinguish paper-domain support from transfer to Overwatch 2, Fortnite Zero Build, or the Lovense bridge.
4. Simulated results support only the exact simulated model and assumptions.
5. No automatic promotion. A completed full-text intake is necessary but not sufficient.
6. Preserve rejected and deferred adaptations with rationale.
7. Each module builder appends relevant adaptations; research steward may cross-reference but does not replace module intake.

## Initial state

No adaptation records created by this file initialization. Existing research claims and implementation notes remain in their original ledgers.

## ADAPT-OW2-001 — Optionality and cue-load evaluation for user-configured feedback

- **Source claim ID:** OW2-SRC-014; source note: `modules/overwatch-2/sources/OW2-LIT-001_LEVEL_UP_ACCESSIBILITY.md`.
- **Target:** MOD-OW2; future user-experience and offline evaluation layers.
- **Source-domain claim:** In one custom 3D third-person shooter study, haptic/visual accessibility cues helped participants without audio, while combined extra cues did not improve performance for participants with audio and could impair performance in the tested condition. Subjective efficacy ratings did not reliably predict objective performance.
- **Project adaptation (hypothesis, not fact):** Keep every cue optional and user-configurable; support disable/simplify controls; avoid assuming that adding more simultaneous cues improves usefulness; serialize or rate-limit coincident noncritical cues only after a matched offline comparison.
- **Not transferred:** The paper does not establish Overwatch 2 performance effects, Overwolf support, Blizzard permission, Lovense-device ergonomics, competitive-integrity safety, or any universal cue rate/intensity.
- **Proposed evaluation:** On synthetic event sequences and a non-live mock UI, compare (A) no cue, (B) one cue at a time, and (C) simultaneous cue presentation. Record missed/ambiguous cue classification, queue delay, user configuration effort, and adverse overload reports in a later authorized usability study. Do not involve live game data or device actuation in this stage.
- **Assumptions/dependencies:** Shared bridge contract and user controls must exist before any physical output; exact game/provider identity and publisher policy remain unresolved; any user study requires separate consent and appropriate protocol.
- **Counterevidence/alternatives:** Some users may prefer multiple simultaneous cues; the source study's findings may not generalize; serialization may add delay or obscure event order.
- **Falsifiers:** A matched evaluation finds no meaningful reduction in confusion/overload from optionality or serialization, or finds material event-loss/delay regressions; user testing shows the proposed controls are not usable.
- **Acceptance criteria:** No hidden/tactical information; no live game/provider/account access; no device actuation; deterministic offline fixtures; report adverse cases and per-user preference separately from objective performance.
- **Evidence:** EXTERNAL source-domain support + DEFINITION / INFERRED project hypothesis. Implementation and project validation NOT_RUN.
- **Policy disposition:** OFFLINE_DESIGN_ONLY; live game-derived haptics remain LIVE_DISABLED. This adaptation cannot bypass publisher or bridge gates.
- **Promotion eligibility:** NOT_ELIGIBLE_FOR_PROJECT_PROMOTION; no Overwatch-specific evaluation and no project acceptance evidence. Preserve as candidate, not promoted claim.
- **Review:** Awaiting user/module review; no automatic acceptance.
