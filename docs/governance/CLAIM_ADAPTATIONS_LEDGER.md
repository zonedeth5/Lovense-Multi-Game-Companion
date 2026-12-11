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
