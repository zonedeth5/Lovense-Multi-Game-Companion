# OW2-PAIR-001.e — Stage 4 Verification Plan and Adversarial Acceptance Matrix

**Run:** 2 / Global Cycle 101 / Turn 1  
**Stage:** 4 of 9 — Verification planning  
**Task:** OW2-PAIR-001.e  
**Disposition:** VERIFICATION PLAN ONLY; NOT IMPLEMENTED; NOT EXECUTED; NOT PROMOTED

## 1. Scope reconciliation

The canonical work item is **OW2-PAIR-001.e: test leakage, duplicates, missing labels, ordering, boundary cases, and abstention across the combined f3/f4 pipeline**. Its historical checkpoint records an integration test artifact with 10 tests and GitHub Actions run 49467123752 / job 152278192652 as SUCCESS (95/95 repository tests and Python compilation PASS) on commit b009a1186341a441ac6ad4ad798727005befc793.

That historical result is evidence of a prior synthetic checkpoint, not proof of current branch contents, exact artifact availability, complete pair acceptance, or real-data validity. The canonical checklist explicitly keeps .a–.g open as a conjunctive focus pair. Existing component checkpoints (.a/.b/.c/.d) and .e integration checkpoint are not to be reclassified or overwritten.

Canonical experiment tasks remain separate:
- OW2-EXP-001.f3: audit the 47/48-class ability/effect dataset family, including label semantics, class balance, exact/perceptual duplicates, source grouping, and usable splits.
- OW2-EXP-001.f4: build temporal event grouping and evaluate event-level metrics.

The Stage 3 `PerceptualNeighborCandidate` is an additive proposed diagnostic relation. It does not redefine .e, replace exact-hash/source-group/semantic gates, or close .e. This Stage 4 plan reconciles the historical .e contract and adds candidate-relation-specific cases only where they are not already covered.

## 2. Existing coverage to preserve (do not duplicate blindly)

The historical .e checkpoint reports 10 integration tests covering:
1. Composed provenance, source-group, semantic-lineage, and TEMP-A path.
2. Source-group/split leakage.
3. Exact-byte duplicate leakage.
4. Source-group/timebase/clock/label partition isolation.
5. Unknown, ambiguous, unreviewed, and rejected-state abstention.
6. Timestamp-only and mixed-coordinate abstention.
7. Input-permutation behavior.
8. Uncertainty, evidence references, and parent-lineage retention.
9. Fixed-gap false-merge counterexamples.
10. Fixed-gap fragmentation counterexamples.

Prior component checkpoints separately report provenance-envelope validation (.a), exact source-group validation (.b), semantic/lineage validation (.c), and TEMP-A frame-index grouping (.d). These historical reports are not re-executed or upgraded by this plan.

**Evidence limitation:** Stage 4 reconciled checklist/handoff records and the Stage 3 relation contract. The exact historical .e test file and its source commit were not available at the checked `community-development` paths during this turn; therefore the old test names/assertions and present branch contents are NOT independently verified here.

## 3. Test oracle and isolation rules

Use one composed synthetic fixture with immutable asset/record IDs, source-group and split assignments, semantic status, temporal coordinate metadata, evidence references, uncertainty, and parent lineage. Build a baseline snapshot before candidate metadata is attached.

For every candidate-relation test:
- Compare the pre/post source-group IDs, split IDs, admission decisions, semantic status, timestamps/frame indices, and TEMP-A membership exactly.
- Compare candidate records separately from authoritative pipeline outputs.
- Use explicit method/revision/threshold/transform metadata; do not compare scores across incompatible configurations.
- Treat missing, malformed, incompatible, or non-finite evidence as UNKNOWN/ABSTAIN.
- Preserve a distinct event-identity oracle. Candidate similarity and REVIEWED_LINK status are not event truth.
- Assert deterministic canonical serialization and candidate IDs under input permutation.
- Avoid production-data assumptions, image acquisition, model inference, threshold calibration, or claims of detector accuracy.

## 4. Additive adversarial matrix

| ID | Adversarial input / mutation | Required assertion | Failure meaning |
|---|---|---|---|
| CAND-01 | Reverse left/right asset order and permute candidate input order | Canonical undirected pair and candidate ID remain identical; output ordering is deterministic | Pair identity/order depends on incidental input order |
| CAND-02 | Self-edge; repeated pair in both orientations; repeated identical record | Self-edge rejected; duplicate undirected candidate is deterministically rejected or deduplicated under a documented rule without changing asset identity | Invalid graph identity or duplicate relation ambiguity |
| CAND-03 | Missing, NaN, +Inf, -Inf, or out-of-domain score; missing score semantics | Candidate becomes UNKNOWN/ABSTAIN; no implicit zero, negative, or accepted similarity | Invalid score is treated as evidence |
| CAND-04 | Same numeric score from different method IDs, model revisions, score directions, or threshold-set revisions | No direct comparison or shared threshold interpretation absent a separately validated calibration contract | Incompatible scores are conflated |
| CAND-05 | Missing/malformed evidence_ref, method/revision, transform profile, or threshold metadata | Candidate remains non-authoritative and abstains; required provenance is not silently defaulted | Candidate is unauditable or defaults conceal missing evidence |
| CAND-06 | High-similarity candidate spans different source groups and/or train/test splits | Diagnostic leakage flag may be emitted; source groups and split assignments remain byte-for-byte unchanged | Similarity mutates grouping or split authority |
| CAND-07 | Exact-byte duplicate has distinct asset IDs | Exact-identity/source-group audit remains authoritative; perceptual relation does not replace exact duplicate finding | Similarity relation masks exact-identity evidence |
| CAND-08 | Candidate attached to a record rejected by provenance or semantic admission | Existing f3 rejection remains; candidate cannot rescue or upgrade admission/label status | Candidate bypasses f3 admission |
| CAND-09 | Candidate review status set to REVIEWED_LINK without actor/time/evidence; unknown status; attempted direct CANDIDATE→REVIEWED_LINK mutation | Invalid transition rejected/abstained; valid transition requires separate review event and provenance | Review status can be forged or silently promoted |
| CAND-10 | REVIEWED_LINK candidate connects observations at distant or incompatible times | f4 creates no temporal adjacency, group membership, onset/offset, or event identity from the edge | Similarity is mistaken for temporal/event evidence |
| CAND-11 | Candidate metadata passed through f3→f4 composition | Candidate metadata is preserved as diagnostic metadata, while f3 admission and f4 outputs are unchanged | Metadata loss or hidden behavioral coupling |
| CAND-12 | Candidate graph contains a cross-split edge, conflicting lineage, or unknown source/split context | Preserve observed context and uncertainty; raise review/abstention signal only; do not rewrite lineage | Candidate graph rewrites provenance or hides unknown context |
| CAND-13 | Candidate relation removed, reordered, or duplicated while authoritative observations remain fixed | Authoritative f3/f4 outputs remain invariant | Pipeline depends on advisory relation |
| CAND-14 | Threshold policy changes while method/revision remain fixed | Candidate identity/provenance records the threshold-set revision; prior candidate evidence is not silently relabeled | Policy revision is lost or historical assessment mutates |

### Pair-level invariants

- **I1 — Admission authority:** existing provenance, source-group, and semantic validators remain the only f3 admission authorities.
- **I2 — Group/split immutability:** candidate edges never mutate source_group_id, split_id, or their lineage.
- **I3 — Temporal authority:** f4 uses only its existing validated temporal coordinates and grouping contract.
- **I4 — Label authority:** similarity and candidate review do not establish annotation truth or upgrade labels.
- **I5 — Abstention:** malformed, unknown, incompatible, or missing evidence never becomes a positive or negative claim by default.
- **I6 — Provenance:** every candidate can be traced to method/revision, score semantics, threshold policy, transform assumptions, evidence, and review provenance.
- **I7 — Determinism:** canonical candidate IDs/serialization are invariant to input permutation.
- **I8 — Noninterference:** removing or changing candidate metadata cannot alter authoritative f3/f4 results.
- **I9 — Separation:** exact duplicate, source-group relation, perceptual similarity, temporal adjacency, and event identity remain distinct concepts.

## 5. Minimal execution order for a later authorized implementation stage

1. Reconcile the current branch's exact .e test artifact and dependency imports; record the actual current blob and source commit.
2. Run the existing .e test file and full repository suite unchanged to establish a current baseline; preserve raw logs and exact commit identity.
3. Add candidate-relation tests as a separate test class/file, using the existing composed fixture where possible.
4. Run focused candidate tests, existing .e tests, then full repository tests and compile checks.
5. Verify the production call path has no candidate-to-admission or candidate-to-temporal coupling; static source inspection alone is not a substitute for execution.
6. Record exact commands, environment, commit, raw test results, and any failures. A test plan or model-equivalent check is not a repository test result.
7. Keep canonical .e and .a–.g checkboxes open until the existing conjunctive acceptance gate is met and independently audited.

## 6. Explicit non-goals and safety boundaries

No implementation, code edit, test execution, CI run, benchmark, model inference, dataset download, image inspection, private/real-data use, Windows execution, training, live game/provider/account/network, bridge, device, or actuation occurred in this stage. Rights remain UNKNOWN / DEFERRED / RESEARCH_ONLY where previously recorded. No production evaluator or source-group/split/label/temporal behavior is changed.

## 7. Evidence classification and falsifiers

- **OBSERVATION:** checklist/handoff history records the existing .e coverage and historical CI checkpoint; current branch file availability for the historical .e test was not independently confirmed.
- **DERIVATION:** the additive cases follow from the Stage 3 non-authoritative relation contract and the existing f3/f4 authority boundaries.
- **SIMULATION / EMPIRICAL:** none in this stage; no fixture was executed.
- **External evidence:** no new external source ingested.

The plan is falsified or must be revised if the exact current .e artifact has materially different scope; if the actual f3/f4 API cannot carry candidate metadata without altering authoritative results; if asset IDs are not immutable; or if a separately approved contract establishes a distinct authority model. Any such change requires a new scoped review, not silent expansion of .e.

**Disposition:** Stage 4 plan complete as documentation only. ADAPT-OW2-021 remains PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED. No pair acceptance or scientific promotion is claimed.
