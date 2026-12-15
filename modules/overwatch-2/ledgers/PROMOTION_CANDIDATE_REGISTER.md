# Overwatch 2 Promotion Candidate Register

Status: ACTIVE REGISTER — Run 2 / Global Cycle 96 / Turn 22.
This is a review queue, not a promoted-claims ledger. No claim is promoted by being listed here.

## Processing contract

Process one candidate per dedicated bounded turn. For each candidate, verify source lineage, exact claim wording and scope, evidence class, methods/assumptions/limitations, counterevidence, alternatives, falsifiers, acceptance criteria, reproducibility, safety/policy gates, and transfer limits.
Compare the candidate against `docs/governance/PROMOTED_CLAIMS_LEDGER.md`. Record one disposition: READY_FOR_PROMOTION_REVIEW, DEFERRED_WITH_GAPS, REJECTED_WITH_REASON, or NOT_A_PROMOTION_CANDIDATE. Only a claim that passes every applicable gate may be submitted to the promoted ledger; explicit scope must be recorded. Never equate QUALIFIED with PROMOTED.

## Candidate queue

| Candidate ID | Source claim | Current evidence/status | Scope under consideration | Key missing gates | Initial disposition |
|---|---|---|---|---|---|
| OW2-PROMO-CAND-001 | OW2-KNOW-013 | DERIVATION + SYNTHESIS; QUALIFIED for bounded synthetic objective divergence; UNPROMOTED; NO_EMPIRICAL_VALIDATION. | SYNTHETIC_MODEL_ONLY, narrowly bounded to the stated synthetic fixtures/oracle semantics. | Exact committed oracle execution; inspectable raw results; adversarial/tie/threshold fixture coverage; exact revision reproducibility; explicit falsifiers and limitations in certification record. | DEFERRED_WITH_GAPS; assess in its own promotion-processing turn. |
| OW2-PROMO-CAND-002 | OW2-KNOW-014 | DERIVATION + STATIC_REVIEW; INGESTED; UNPROMOTED; NO_EMPIRICAL_VALIDATION. | Mathematical combinatorial count only, not performance or product behavior. | Independent derivation/check of formula and values; claim wording must exclude runtime/memory inference; falsifiers and exact calculation record. | DEFERRED_WITH_GAPS; assess in its own promotion-processing turn. |

## Exclusions / non-claim candidates

- ADAPT-OW2-018 is a user-approved design adaptation, not a scientific/source claim; promotion is NOT_APPLICABLE.
- ADAPT-OW2-019 is a proposed design adaptation sourced from OW2-KNOW-014; do not promote the adaptation as if it were the source claim.
- PI-2026-12-15-OW2-009 is a process-improvement proposal, not a scientific claim; evaluate in the process-improvement ledger, not the promoted-claims ledger.
- No candidate has been added to `docs/governance/PROMOTED_CLAIMS_LEDGER.md`.

## Dedicated turn allocation

1. Promotion-processing turn A: assess OW2-PROMO-CAND-001 (OW2-KNOW-013) against every applicable gate; produce evidence-gap disposition only unless all gates pass.
2. Promotion-processing turn B: assess OW2-PROMO-CAND-002 (OW2-KNOW-014) independently; verify arithmetic and bounded claim wording.
3. Continue one candidate per turn; after each disposition, select the next queued candidate by priority and record its ID in the footer.

## Turn 22 disposition

- Candidate register initialized; both candidates remain deferred.
- No promotion decision made and no promoted-claims ledger entry created.
- Next dedicated promotion-processing turn: OW2-PROMO-CAND-001, after the blocker-processing turn.
