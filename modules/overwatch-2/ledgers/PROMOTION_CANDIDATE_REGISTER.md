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


## Run 2 / Global Cycle 96 / Turn 25 — OW2-PROMO-CAND-001 assessment

- **Preflight:** OW2-PTR-GOV-010; receipt recorded in `ISSUE_BLOCKER_POINTERS.md`. Decision PROCEED_WITH_LIMITS for synthetic-model-only review.
- **Claim:** OW2-KNOW-013 — MC, MT, and LC objectives can select different optima on the same thresholded synthetic graph; the objective choice can therefore change TP/FP/FN for that fixture.
- **Lineage:** Source claim and certification record fetched; linked Stage 3–6 derivation, fixture/oracle, adversarial review, synthesis, and external analogy identities checked. Historical duplicate OW2-KNOW-010/011 attribution remains ambiguous and preserved.
- **Scope:** SYNTHETIC_MODEL_ONLY. No claim about human event identity, OW2 annotation truth, metric policy, product utility, or production behavior.
- **Gate review:**
  1. Source/provenance: PARTIAL_PASS — certification and lineage exist; external analogy is explicitly non-transferable and duplicate historical IDs remain ambiguous.
  2. Claim/method/assumptions/limitations: PASS for the bounded synthetic statement.
  3. Exact scope and immutable lineage: PASS, with the duplicate-ID caveat retained.
  4. Counterevidence/falsifiers: PARTIAL — documented in certification, but exact input/tie/partition/threshold contract and adversarial fixture coverage remain incomplete.
  5. Adaptation tested where applicable: NOT_APPLICABLE to this synthetic-only claim; no project applicability is asserted.
  6. Predeclared acceptance criteria with inspectable evidence: FAIL — the exact committed oracle blob `2ad16cb9260ecb20db1be24fc0673c407841046d` has not been executed; the 5/5 result is from an independently transcribed equivalent, not the committed artifact. Raw committed-run results and exact-revision reproducibility are absent.
  7. Safety/policy/privacy/capability: PASS_WITH_LIMITS for offline synthetic reasoning only; rights and live-use remain UNKNOWN/DEFERRED and are not cleared.
  8. Explicit decision/scope: recorded here as DEFERRED_WITH_GAPS.
- **Disposition:** DEFERRED_WITH_GAPS — NOT PROMOTED. Exact committed oracle execution/raw results, adversarial/tie/threshold fixture coverage, exact revision reproducibility, and a tightened certification record remain open. No entry added to the promoted ledger.
- **Next:** Keep candidate unpromoted; do not modify the production evaluator. Candidate 002 remains a separate next-turn assessment.
