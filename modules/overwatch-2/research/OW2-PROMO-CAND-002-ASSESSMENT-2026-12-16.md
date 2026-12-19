# OW2-PROMO-CAND-002 — Promotion-Candidate Assessment

**Run:** 4  
**Global cycle / module cycle / turn:** 142 / 141 / 1  
**Stage:** 8 of 9 — dedicated promotion-candidate processing  
**Parent task:** TASK-OW2-SRC-005-REMEDIATION-001  
**Candidate:** OW2-PROMO-CAND-002  
**Source claim:** OW2-KNOW-014  
**Pointer:** OW2-PTR-GOV-010  
**Disposition:** READY_FOR_PROMOTION_REVIEW — NOT_PROMOTED

## 1. Candidate identity and exact bounded claim

The source ledger's OW2-KNOW-014 states:

> For a complete bipartite graph with p prediction vertices and t truth vertices, the number of possible one-to-one partial matchings, including the empty matching, is M(p,t)=Σ[k=0..min(p,t)] C(p,k)C(t,k)k!. For balanced n×n graphs, this gives 13,327 matchings at 6×6, 130,922 at 7×7, and 1,441,729 at 8×8.

**Certified wording for review:** For a complete bipartite graph with p prediction vertices and t truth vertices, the number of one-to-one partial matchings, including the empty matching, is

M(p,t) = Σ from k=0 to min(p,t) of C(p,k) C(t,k) k!.

For balanced graphs, M(6,6)=13,327, M(7,7)=130,922, and M(8,8)=1,441,729.

This is a finite combinatorial count. It does **not** establish a runtime, memory, latency, recursion-call, throughput, or safe-cap guarantee. It does not select a matching objective or establish event identity, annotation truth, metric policy, product utility, production behavior, or live-use permission.

**Scope proposed for promotion:** SYNTHETIC_MODEL_ONLY — exact combinatorial model and stated integer values. The oracle-specific source observation is a supporting STATIC_REVIEW, not a claim of runtime behavior.

## 2. Provenance and lineage

- Source claim: OW2-KNOW-014, modules/overwatch-2/ledgers/KNOWLEDGE_APPLICATION_LEDGER.md, current blob c85c8a7c096bfc9c2ae8b5b8d8c8b839fc4c877f, source entry lines 292–305.
- Origin: Run 2 / Global Cycle 96 / Turn 21; OW2-PAIR-001.f Stage 8 adjacent mathematical review.
- Exact implementation inspected: modules/overwatch-2/experiments/verify_matching_objectives.py, blob 2ad16cb9260ecb20db1be24fc0673c407841046d.
- Relevant source lines: 35–50. all_matchings takes the unmatched branch for each prediction, then each admissible unused truth; it appends a result at the terminal prediction index, including the empty matching, and returns the materialized output list.
- Promotion register: modules/overwatch-2/ledgers/PROMOTION_CANDIDATE_REGISTER.md, prior blob bab4cfe69f18440b34643975f09b2621b52a7dab.
- Canonical gate: docs/governance/PROMOTED_CLAIMS_LEDGER.md, blob abcbb48ebd1d78695dd3fa077ea120ceb216118c.
- No external literature claim is relied upon. The claim is established by a self-contained finite combinatorial derivation and exact integer evaluation.

## 3. Derivation

A matching of cardinality k is formed by:

1. choosing k of the p prediction vertices: C(p,k);
2. choosing k of the t truth vertices: C(t,k);
3. choosing one bijection between the selected sets: k!.

The product counts all matchings of cardinality k. Distinct cardinalities are disjoint, and k ranges from zero through min(p,t). At k=0, the product is 1, representing the empty matching. Summing yields the stated formula.

For balanced n×n graphs, the exact contributions by matching cardinality are:

| k | n=6 | n=7 | n=8 |
|---:|---:|---:|---:|
| 0 | 1 | 1 | 1 |
| 1 | 36 | 49 | 64 |
| 2 | 450 | 882 | 1,568 |
| 3 | 2,400 | 7,350 | 18,816 |
| 4 | 5,400 | 29,400 | 117,600 |
| 5 | 4,320 | 52,920 | 376,320 |
| 6 | 720 | 35,280 | 564,480 |
| 7 | — | 5,040 | 322,560 |
| 8 | — | — | 40,320 |
| **Total** | **13,327** | **130,922** | **1,441,729** |

All terms are nonnegative exact integers; the totals include the empty matching.

## 4. Independent exact-integer cross-check

The formula and all three balanced totals were independently evaluated using arbitrary-precision integer arithmetic in the analysis runtime. A separate dynamic-programming recurrence was also evaluated.

Let D(i,j) be the number of partial matchings after processing i prediction vertices and using exactly j truth vertices. Initialize D(0,0)=1 and all other states to zero. For each next prediction vertex:

D(i+1,j) = D(i,j) + (t-j+1)D(i,j-1),

with out-of-range states treated as zero. The first term leaves the prediction unmatched; the second pairs it with one of the t−j+1 unused truth vertices.

The recurrence totals matched the closed-form sums for every p,t pair in 0..4 and for the balanced cases n=6,7,8. The balanced dynamic-programming cardinality rows exactly match the table in Section 3.

Reproduction snippet:

~~~python
from math import comb, factorial

def closed_form(p, t):
    return sum(
        comb(p, k) * comb(t, k) * factorial(k)
        for k in range(min(p, t) + 1)
    )

def dp_count(p, t):
    row = [0] * (t + 1)
    row[0] = 1
    for _ in range(p):
        nxt = row.copy()  # leave this prediction unmatched
        for j in range(t):
            nxt[j + 1] += row[j] * (t - j)
        row = nxt
    return sum(row), row

for n in (6, 7, 8):
    print(n, closed_form(n, n), dp_count(n, n))
~~~

**Recorded results:**
- n=6: formula 13,327; DP 13,327; cardinality row [1, 36, 450, 2400, 5400, 4320, 720].
- n=7: formula 130,922; DP 130,922; cardinality row [1, 49, 882, 7350, 29400, 52920, 35280, 5040].
- n=8: formula 1,441,729; DP 1,441,729; cardinality row [1, 64, 1568, 18816, 117600, 376320, 564480, 322560, 40320].
- Additional cross-check: formula and DP totals agreed for all 25 pairs p,t ∈ {0,1,2,3,4}.

This is a mathematical calculation, not a repository test, benchmark, CI run, or execution of the committed oracle. The calculation transcript is recorded here; no separate raw process log was generated.

## 5. Oracle correspondence — static review only

The inspected source implementation at blob 2ad16cb9260ecb20db1be24fc0673c407841046d has the following structure:

- Each prediction is visited once in index order.
- The recursion first explores the unmatched branch.
- It then explores each truth index whose edge is admissible and whose truth index is not already used.
- At the terminal prediction index, the selected pair tuple is appended to the output list.
- The empty matching is therefore represented by the path that takes the unmatched branch for every prediction.
- On a complete admissible p×t graph, every truth index is available at each matching decision except those already used. Every one-to-one partial matching has exactly one corresponding sequence of per-prediction choices.

This is a static source-to-model correspondence argument. The exact committed oracle was **not executed** in this turn. No claim is made about measured runtime, memory use, recursive-call count, or behavior under a different implementation revision.

## 6. Assumptions, limitations, alternatives, and falsifiers

**Assumptions**
- A matching is a set of one-to-one prediction/truth pairs.
- A vertex may be unmatched or occur in at most one pair.
- The graph is complete when applying the stated maximum count; sparse graphs admit no more matchings than the complete graph with the same vertex counts.
- The source oracle's relevant enumeration behavior remains as inspected at the exact blob above.

**Limitations / counterevidence**
- A 6×6 cap is a design choice, not a mathematically unique threshold.
- The 13,327 count is not a runtime or memory bound. Python object overhead, recursive traversal, allocation, hardware, and environment were not measured.
- A sparse graph larger than 6×6 may have fewer admissible matchings than a dense smaller graph.
- The count says nothing about which objective (maximum cardinality, maximum total IoU, or lexicographic) is appropriate.
- The user-approved 6×6 plan cap and this combinatorial claim are separate from proof of performance suitability.

**Alternatives**
- For an oracle that needs only an optimum rather than every matching, a polynomial-time assignment/optimization method may avoid materializing the full matching set. That is a different algorithmic contract and is not assessed or promoted here.
- A separately measured search budget could be considered for larger synthetic cases; no budget or performance threshold is selected by this claim.

**Falsifiers / review triggers**
- The mathematical definition changes from one-to-one partial matchings.
- An independent exact enumeration or derivation contradicts the formula or stated values.
- The inspected oracle no longer enumerates each admissible partial matching exactly once, or no longer includes the empty matching.
- The claim is reused to assert runtime, memory, performance safety, production limits, or product behavior; such transfer would exceed the certified scope and require separate evidence.

## 7. Six-blocker preflight

Preflight receipt: modules/overwatch-2/ledgers/ISSUE_BLOCKER_POINTERS.md, Run 4 / Global Cycle 142 entry, OW2-PTR-GOV-010.

| Blocker | Current register status | Relevance to this bounded mathematical claim |
|---|---|---|
| OW2-BLK-001 | RESOLVED — USER_APPROVAL_RECEIVED | Not a gate for the derivation. The approved plan is not evidence of performance. |
| OW2-BLK-002 | Register says USER_DECISION_PENDING; later explicit user approval includes the 6×6 cap; performance evidence still absent | Cap approval is recorded, but no runtime/memory claim is made. Do not close this blocker here. |
| OW2-BLK-003 | RESOLVED — TRACEABILITY_RECONCILED | Unrelated. |
| OW2-BLK-004 | EVIDENCE_PENDING | User-reported script evidence is unrelated; no such evidence inferred. |
| OW2-BLK-005 | NOT_RUN_OR_NOT_RECORDED | Exact committed-oracle execution remains unverified. Static inspection supports the narrowly stated source correspondence; no execution or test claim is made. |
| OW2-BLK-006 | EXTERNAL_EVIDENCE_GATE | Blocks real-data truth, metric policy, rights, empirical transfer, production, and live use; all are explicitly excluded. |

Decision: PROCEED_WITH_LIMITS for the derivation and static review only. No blocker status changed in this candidate turn.

## 8. Promotion-gate assessment

| Gate | Result | Basis |
|---|---|---|
| 1. Inspectable provenance / source classification | PASS_WITH_LIMITS | Original derivation and exact source blob are identified; no external literature claim is asserted. |
| 2. Exact claim, methods, assumptions, limitations | PASS | Claim narrowed and formal derivation stated. |
| 3. Explicit scope and immutable lineage | PASS | OW2-KNOW-014 lineage; SYNTHETIC_MODEL_ONLY scope. |
| 4. Counterevidence, alternatives, falsifiers | PASS | Explicitly recorded in Section 6. |
| 5. Project adaptation separately derived/tested | NOT_APPLICABLE | No product, real-data, or performance adaptation is promoted. |
| 6. Predeclared criteria and inspectable evidence | PASS | Independent exact-integer evaluation, separate DP recurrence, 25 small p/t cross-checks, and exact source inspection recorded. |
| 7. Safety/policy/privacy/capability regression | PASS_WITH_LIMITS | Pure math/static source scope; no private data, live operations, or product permission claim. |
| 8. Promotion decision and scope | READY_FOR_INDEPENDENT_REVIEW | This agent records readiness for promotion review, not self-approval or promotion. |

**Disposition:** READY_FOR_PROMOTION_REVIEW — NOT_PROMOTED. The mathematical claim's bounded derivation and values pass the technical checks recorded here. The promoted-claims ledger remains unchanged pending an independent reviewer/owner decision on this exact wording and scope. The 6×6 performance-suitability question remains open under OW2-BLK-002.

## 9. Verification and safety record

- Exact knowledge claim and source code blobs fetched from community-development.
- Independent formula/DP arithmetic executed in the analysis runtime using exact integer operations.
- No repository tests, compile, CI, benchmark, or committed-oracle execution performed.
- No source/test/workflow changes.
- No real/private assets, game, provider, account, network, bridge, device, or actuation accessed.
- Trust/authenticity/completeness/subject-binding gates remain U; authorization remains NOT_EVALUATED; F3 remains EXTERNALLY_BLOCKED.
- No new scientific claim introduced; this turn assesses the existing OW2-KNOW-014 claim.

## 10. Next action

After this candidate disposition is recorded, the next Stage 8 governance action is the dedicated governance closeout/POC handoff specified by the queue. Do not repeat candidate 001. Do not combine OW2-BLK-002 performance-evidence processing with this candidate assessment.


## 11. Adaptation-separation addendum

The linked adaptation record ADAPT-OW2-019 was fetched from docs/governance/CLAIM_ADAPTATIONS_LEDGER.md, blob 7bf72412a3da6fac46df3293cc42e975b7a658b8, lines 373–382.

- ADAPT-OW2-019 remains PROPOSED / USER_REVIEW_PENDING / NOT_IMPLEMENTED / NOT_BENCHMARKED.
- It proposes an isolated-oracle pre-enumeration bound and retains three alternatives: fixed per-side vertex caps, deterministic search-node/candidate budget with fail-closed abort, and a separate polynomial-time assignment solver.
- Its acceptance requirements include preflight before enumeration, stable limit error, no partial/truncated objective result, boundary tests, raw rejection/error retention, and no performance assertion absent benchmarking.
- This assessment does not promote ADAPT-OW2-019 or assert its implementation acceptance. The explicit user approval of the corrected MatchingGraphInputBoundary plan is a distinct authorization record; it does not supply runtime/memory evidence or satisfy the adaptation's implementation/benchmark acceptance criteria.
- Therefore the candidate's promoted scope remains the mathematical count only. The 6×6 design choice remains unbenchmarked and separately gated under OW2-BLK-002.
