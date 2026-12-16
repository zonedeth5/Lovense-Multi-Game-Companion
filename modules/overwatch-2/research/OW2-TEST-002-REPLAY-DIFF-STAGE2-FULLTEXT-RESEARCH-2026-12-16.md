# Stage 2 — Full-text research for deterministic offline replay comparison

- **Run / cycle / turn:** Run 6 / Global Cycle 166 / Overwatch Module Cycle 165 / Turn 1.
- **Task:** `TASK-OW2-TEST-002-REPLAY-DIFF-001` / `OW2-TEST-003.a`.
- **Stage:** 2 of 9 — full-text research and standards comparison.
- **Opening branch head:** `903458f113cda416eb56ca77f0f36b96d5e2e09c`; sign-in commit `cd90ed7501e55570faecdd901d7969683c926c22`.
- **Disposition:** `STAGE2_RESEARCH_COMPLETE; ONE_EXTERNAL_CLAIM_INGESTED; ADAPTATION_PROPOSED_NOT_IMPLEMENTED; NO_SOURCE_OR_TEST_CHANGES`.
- **Evidence classes:** EXTERNAL (peer-reviewed full-text article); STATIC_REVIEW (repository comparator/test contract); DERIVATION (candidate metamorphic relations).
- **Safety:** offline synthetic records only. No real/private assets, game/provider/account/network/process, bridge, device, or actuation.

## 1. Full-text source

**OW2-SRC-080 — Chen, Jing; Wang, Yinglong; Guo, Ying; Jiang, Mingyue (2019). “A metamorphic testing approach for event sequences.” PLOS ONE 14(2): e0212476. DOI: 10.1371/journal.pone.0212476.**

- Publisher full text: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0212476
- DOI: https://doi.org/10.1371/journal.pone.0212476
- Publication: peer-reviewed, open access; published 2019-02-19 under Creative Commons Attribution License.
- Retrieval: 2026-12-16.
- Full text inspected: abstract, introduction, background, event-sequence graph model, methods, all three case studies, experimental results, summary, discussion, limitations, validity threats, related work, conclusion, and references. Publisher page reports 978 lines; the substantive article was read through its conclusion and validity discussion, not inferred from the abstract alone.

## 2. Research question and method

The paper addresses the test-oracle problem for event-sequence/business-process systems. It defines a metamorphic relation between a source test case `(E,I)` and a follow-up `(E',I')`: when the specified input/event-sequence relation holds, the corresponding output relation should also hold. A violation is evidence of a fault without requiring a complete expected output for every individual test.

The authors distinguish three classes:
1. Fixed single-event sequence.
2. Fixed multi-event sequence.
3. Varied event sequences.

Their process is: identify business-process scenarios; construct source event sequences; define a relation across event sequences, inputs, and outputs; generate source and follow-up test cases; execute both; compare the resulting output sequences against the relation. The paper uses event-sequence graphs and basis-path ideas for scenario construction, random testing for source inputs, mutation analysis for two case studies, and fault-detection rate for the cloud-system case study.

## 3. Experimental observations reported by the paper

- **Case 1:** simplified electricity billing/payment system. The study generated 548 non-equivalent mutants and 200 test groups for each metamorphic relation. The combined relations killed 39.23% of mutants; individual relations varied substantially. Richer relations and varied event sequences generally detected more faults, but some transformations were insensitive to particular mutant classes.
- **Case 2:** simplified interbank transaction system. Mutation scores varied by event sequence and relation; selected relations reached high scores, including up to 89% for an ATM-withdrawal relation and 85.88% for one deposit/cancellation relation. These are case-specific results, not universal expected detection rates.
- **Case 3:** elastic cloud management/autoscaling system. Three program versions were compared using relations over resource scaling and response time. The tests exposed configuration/permission/data-availability issues in earlier versions and a VM image/startup latency issue in the later version.

The authors' cross-case summary is that relations involving more varied event sequences and richer input/output relations often detect more faults. They also explicitly report that relation effectiveness varies by mutant type and that simple input permutation/addition transformations can miss off-by-one faults.

## 4. Assumptions and limitations

- Metamorphic relations must be derived from valid domain semantics; an incorrect relation can produce false positives or false confidence.
- More complex or varied relations may improve fault detection but increase construction and test-generation cost.
- Event-sequence dimensionality creates a combinatorial growth problem; the paper leaves the optimal sequence length/cost balance open.
- Two studies use simplified systems and generated mutants. Mutants resemble but are not equivalent to real faults and may omit fault classes.
- The cloud study is a single real-world system case and does not establish transfer to unrelated applications.
- The paper identifies internal-validity risks in MTES implementation, test generation/execution/output comparison; external-validity limits in the studied systems and mutant generation; and construct-validity risks in relation design and chosen metrics.
- The paper does not study this repository's JSON envelope comparator, event-ID matching, exact schema validation, duplicate-ID rejection, or deterministic serialization.

## 5. Narrow application to the existing replay comparator

Current repository artifacts inspected:
- Comparator: `modules/overwatch-2/poc/offline-replay/compare_replays.py`, blob `5ceee9033973ed8f0cb54c231999e13dea294d27`.
- Focused tests: `modules/overwatch-2/poc/offline-replay/test_compare_replays.py`, blob `6658e19af610c31c38ab006488430dacaff17606`.
- Producer: `replay.py`, blob `f404c31d2e98e988111107fb7ac2a6acb9d8ff80`.
- Lifecycle reducer: `lifecycle.py`, blob `caf3786e18a4286e9e63d41a751c6a169b2fb72e`.
- Focused test suite currently contains 12 tests. Historical 12/12, CLI smoke, and compilation results are recorded in the handoff; they were not re-executed during this research stage.

The comparator is a deterministic, event-ID-keyed two-snapshot diff, not a business-process execution engine. Therefore the paper's domain-specific financial/cloud relations do not transfer directly. A limited methodological transfer is justified: supplement example-based expected outputs with explicit metamorphic relations over the comparator's own semantics.

Candidate relations for a later test-design stage (not implemented here):
- **Identity:** `D(X, X)` contains every unique input ID as unchanged and has no added, removed, or changed records.
- **Direction reversal:** `D(B, A)` exchanges added and removed sets; each changed record swaps its before/after values; unchanged IDs remain unchanged; before/after counts exchange.
- **Array-order invariance:** independently permuting either input array does not change the result. One focused test already covers a simple reversal; it is not a full generated/property-based exploration.
- **Shared-disjoint extension:** if a set of fresh IDs with identical records is appended to both sides, the diff categories remain the same for existing IDs and only the unchanged count/IDs grow by that shared set. Requires explicit disjoint-ID preconditions.
- **Field mutation sensitivity:** changing one allowed field for an ID present on both sides must classify that ID as changed and preserve exact before/after records. Existing test coverage demonstrates payload mutation only.

Important semantic boundary: do not treat reordering the events' `sequence` values as equivalent to permuting the JSON array. The former changes envelope content and may represent a semantic ordering change; the latter changes only presentation order of the same set of records. The comparator should continue to preserve and compare sequence values.

## 6. Counterevidence and alternative explanations

- The comparator already has an explicit example-based permutation test and deterministic sorting. The paper does not establish that more metamorphic tests are necessary for this narrow comparator; that is a candidate coverage improvement, not a demonstrated defect.
- The comparator has a straightforward oracle for category classification on small hand-built cases. MTES is most valuable where complete expected outputs are expensive or unavailable; here it should supplement, not replace, direct assertions.
- A metamorphic test can pass while a systematic bug preserves the same relation. The paper itself reports variable sensitivity, including relations that fail to detect off-by-one or condition mutants.
- Different ordering of the JSON array must not be confused with changing event sequence numbers or actual event order.

## 7. Claim and adaptation disposition

- **OW2-KNOW-030:** bounded external claim: event-sequence metamorphic testing can supplement example-based tests when expected outputs are difficult or expensive to specify; the paper's case studies report fault-detection variation by relation, event-sequence diversity, and input/output richness. Evidence: EXTERNAL full-text literature. Scope: the paper's studied business-process systems only. UNPROMOTED.
- **ADAPT-OW2-035:** proposed adaptation: add narrowly specified identity, direction-reversal, shared-disjoint-extension, and field-mutation metamorphic tests to the offline replay comparator if Stage 3 decomposition confirms their preconditions and expected-value benefit. Status: PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- **No implementation approval is implied.** This Stage 2 research turn changed no source, tests, schema, dependencies, checklist checkboxes, or runtime architecture.
- **Falsifiers/review triggers:** a counterexample to any proposed relation under the comparator's documented semantics; evidence that the relation duplicates existing assertions without increasing fault detection; a mutation experiment showing no additional kill/coverage value; or test complexity disproportionate to the feature.

## 8. Stage 2 conclusion

The paper supports a **methodological option**, not a product correctness claim. A small set of algebraic/metamorphic properties is a plausible addition to the existing deterministic comparator suite, but it should be formally specified before test changes and measured against representative injected faults. No broad MTES efficiency or fault-detection percentage is transferred to this repository.

**Next:** Stage 3 formal decomposition of the candidate comparator relations and their preconditions; no source/test changes until the exact test plan is defined.
