# Shared Agent Knowledge — Mandatory Cross-Loop Context

**Version:** 1.0  
**Status:** Active, append-only shared knowledge register  
**Scope:** Every LLM/agent/worker, module, automation, and manual continuation in this repository.  
**Read requirement:** This complete document must be read at the start of every turn, after sign-in and before substantive work. The Atomic Read Map is the enforcement pointer.  
**Purpose:** Preserve important group knowledge and decisions across parallel loops so they do not depend on private chat history or get repeatedly rediscovered.

## Operating rules

1. Read this document on every turn. Record the exact blob/revision in `docs/governance/LLM_AGENT_SIGN_IN_REGISTER.md`. If unavailable or unread, do not begin substantive work.
2. Entries are append-only. Correct an entry by adding a superseding entry with an explicit `supersedes` reference; do not silently rewrite history.
3. Promote only durable, relevant knowledge: decisions, invariants, verified repository facts, reusable technical findings, blockers, and lessons that materially affect other loops.
4. Every entry must state scope, evidence class, source/provenance, confidence/status, limitations, and a falsifier or review trigger. Distinguish USER_DECISION, DEFINITION, DERIVATION, OBSERVATION, SIMULATION, EMPIRICAL, and EXTERNAL evidence.
5. Do not copy secrets, credentials, personal data, private media, or sensitive account data into this document. Use stable repository IDs and file references.
6. This register informs work; it does not override the constitution, foundations, module governance, task acceptance criteria, safety gates, or user decisions.
7. Keep entries concise enough to read every turn. Detailed derivations remain in their canonical source artifacts.

## Group knowledge entries

### GK-001 — Integrity, authenticity, authority, and authorization are distinct

- **Date / source task:** 2026-12-16; TASK-OW2-SRC-005-REMEDIATION-001 Stage 2.
- **Scope:** Cross-loop security and provenance reasoning; applied to the OW2 synthetic eligibility adapter.
- **Claim:** A content digest can bind exact content but does not authenticate who supplied it. A valid signature or authenticated identity can establish a signer/identity relationship under a configured trust policy, but does not itself establish source-owner authority, truth of the assertion, rights, or authorization for a requested purpose.
- **Evidence:** EXTERNAL + DERIVATION. TUF 1.0.37; in-toto Attestation Framework 1.2; SLSA Build Provenance v1.2; Sigstore threat model. Project synthesis recorded in `modules/overwatch-2/research/OW2-SRC-005-REMEDIATION-STAGE2-ORTHOGONAL-CONCEPT-RESEARCH-2026-12-16.md` (source artifact blob `c2a9ad8d13d2e8a31edb8372b0a0cf704a5d4c06`; version correction for SLSA v1.2 in queue/handoff).
- **Status:** SUPPORTED architectural distinction; not a legal determination or proof that any particular signer is authorized.
- **Limitations:** Transfer from software supply-chain standards to media/asset rights is an analogy. A configured trust policy still requires a separately identified owner and valid authority.
- **Falsifier / review trigger:** A source standard or validated domain policy demonstrating that the same primitive necessarily establishes both identity and domain authority would require revisiting the decomposition; do not infer that from a signature alone.

### GK-002 — Inventory integrity does not establish inventory completeness

- **Date / source task:** 2026-12-16; TASK-OW2-SRC-005-REMEDIATION-001 Stage 2 and Stage 3.
- **Scope:** Asset/component inventory, dataset manifests, package inventories, and provenance records.
- **Claim:** A digest can commit to a declared inventory, including an incomplete one. Completeness is a separate claim about whether all relevant components for the exact subject/revision have been enumerated; it requires an identified producer/process and an independently justified completeness basis.
- **Evidence:** EXTERNAL + DERIVATION. CycloneDX 1.7 composition semantics and the Stage 2 synthesis; Stage 3 mathematical decomposition blob `1ba3871c38f8cf2a9d7b5b323b2fe8baeb5eee20`.
- **Status:** SUPPORTED as a data-integrity distinction; any particular inventory's completeness remains UNKNOWN until verified.
- **Limitations:** A producer-declared COMPLETE state is still a claim. No external trusted inventory producer has been identified for the current OW2 adapter.
- **Falsifier / review trigger:** Independent enumeration or an authoritative producer contract may validate a particular inventory; absent that, completeness must remain UNKNOWN or INCOMPLETE.

### GK-003 — Preserve atomic predicate/evidence traceability and abstain on unknowns

- **Date / source task:** 2026-12-16; TASK-OW2-SRC-005-REMEDIATION-001 Stage 3.
- **Scope:** Synthetic eligibility and policy-evaluation records.
- **Claim:** A reproducible aggregate must preserve every required atomic predicate state, its evidence reference(s), and the exact policy/inventory identity used. For strong-Kleene conjunction, any F yields F; all T yields T; otherwise U. Missing required inputs or untrusted policy/inventory gates must not silently collapse to T. An aggregate is not operational authorization.
- **Evidence:** DEFINITION + DERIVATION. Stage 3 mathematical decomposition artifact `modules/overwatch-2/research/OW2-SRC-005-REMEDIATION-STAGE3-MATHEMATICAL-DECOMPOSITION-2026-12-16.md`, blob `1ba3871c38f8cf2a9d7b5b323b2fe8baeb5eee20`.
- **Status:** FORMALIZED; NOT_IMPLEMENTED / NOT_TESTED in the current remediation task.
- **Limitations:** The model does not establish truth of evidence, policy authority, asset rights, or production suitability.
- **Falsifier / review trigger:** Stage 4 synthetic tests or later implementation showing non-deterministic aggregation, omitted required predicate states, or loss of evidence lineage would falsify implementation conformance.

### GK-004 — Seven predicate types scale with component count

- **Date / source task:** 2026-12-16; TASK-OW2-SRC-005-REMEDIATION-001 Stage 3.
- **Scope:** OW2 eligibility envelope schema.
- **Claim:** The current seven-dimension contract consists of five global predicate types plus two component-scoped predicate types. With m inventoried components, the required atomic predicate-instance count is n(m)=5+2m; it is seven only when m=1.
- **Evidence:** DEFINITION + DERIVATION; Stage 3 artifact blob `1ba3871c38f8cf2a9d7b5b323b2fe8baeb5eee20`.
- **Status:** FORMALIZED; awaiting Stage 4 synthetic verification.
- **Limitations:** The predicate taxonomy is the current project contract, not a claim that all possible legal or policy dimensions are exhausted.
- **Falsifier / review trigger:** A user-approved schema change or a documented required predicate category absent from the model requires a versioned schema update and new tests.

### GK-005 — User-selected hybrid policy architecture (between resolver and embedded baseline)

- **Date / source:** User direction, 2026-12-16, in the active ChatGPT project conversation.
- **Scope:** TASK-OW2-SRC-005-REMEDIATION-001 policy/inventory trust boundary.
- **Decision:** Use a hybrid of approach B and C. The adapter/package owns a versioned, immutable **policy schema and mandatory baseline constraints** (C-like: known structure and non-weakenable required predicates). Concrete policy instances, authority/identity, version, and any purpose-specific additions are resolved by a host-controlled resolver from a separately provisioned trusted registry (B-like). Callers may select an allowed policy identifier/purpose but may not pass an arbitrary policy object or redefine required predicates. The evaluator validates the resolved manifest against the embedded schema/baseline, binds the exact manifest identity/digest and trust result into the output, and preserves every atomic predicate/evidence mapping.
- **Trust boundary:** The host trust owner, registry authority, trusted-root bootstrap, inventory producer, signer, and any cryptographic mechanism remain UNIDENTIFIED / NOT_SELECTED. No digest, caller-provided label, or signature alone establishes rights or source-owner authority. If the resolver cannot establish a trusted manifest, policy trust is U and the evaluator abstains. A missing external trust owner is not solved by hardcoding an agent-selected key or policy.
- **Evidence:** USER_DECISION for the architecture preference; DERIVATION for the proposed separation. Not implemented or tested.
- **Status:** USER_DIRECTED_DESIGN / PENDING_STAGE_4_SYNTHETIC_TESTS_AND_LATER_IMPLEMENTATION.
- **Limitations:** This is a design choice for the synthetic adapter, not a production authorization architecture or legal policy.
- **Falsifier / review trigger:** If the host cannot provision a trusted registry/resolver, the trusted gate remains U and no positive trust result may be returned. Any attempt to pass caller-controlled policy objects or weaken the embedded required schema violates this decision.

## Maintenance and supersession

Append new `GK-NNN` entries only for durable group knowledge. Use `supersedes: GK-NNN` when correcting an earlier entry. Preserve historical entries and link the authoritative source artifact. Do not duplicate the entire task handoff here.


### GK-006 — Stage 4 test evidence confirms the current envelope is component-only and aggregate-only

- **Date / source task:** 2026-12-16; TASK-OW2-SRC-005-REMEDIATION-001 Stage 4.
- **Scope:** Current synthetic OW2 eligibility adapter contract.
- **Finding:** The current adapter accepts a component inventory and per-component predicate set, then returns one aggregate eligibility value plus a deduplicated evidence-reference index. It does not yet expose separate global predicates, per-predicate result records with their evidence associations, or distinct policy/inventory trust and completeness outputs.
- **Evidence:** OBSERVATION from the local synthetic Stage 4 test run against exact current adapter and primitive blobs (adapter ad9c5583e9271ec6beb15ad5a02b279a2d253017; primitive 10ec495200a62c0a2fb7357b008810ecfceb5ed3). Test blob 8dcbaacf034508faf9d7cab3bce96a88fcb39d6e. 13 tests: 8 passed, 5 expected assertion failures, zero errors on the final RED run; py_compile exit 0. Raw-results repository file is a normalized transcript, not a byte-identical capture.
- **Status:** VERIFIED as a current interface gap; not evidence of a production failure or rights issue.
- **Limitations:** Tests use synthetic fixtures only. Full repository suite/CI NOT_RUN. The test contract is not yet implemented; no real assets, source-owner authority, evidence truth, or authorization are established.
- **Falsifier / review trigger:** A later exact-blob implementation that preserves all five global predicates, all per-component predicates, atomic result/evidence mappings, and separate trust gates—and passes the Stage 4 suite plus adversarial review—would close this observed interface gap.


### GK-007 — Unique composite keys make canonical evaluation ordering permutation-invariant

- **Date / source task:** 2026-12-16; TASK-OW2-SRC-005-REMEDIATION-001 Stage 3, F7.
- **Scope:** Finite sets of atomic predicate-evaluation records in the synthetic OW2 eligibility-envelope v2 adapter.
- **Claim:** If every emitted record has a non-empty composite key, the key is injective over the emitted record set, and each key field is compared under one fixed total order, sorting by that key yields a unique sequence independent of input collection permutation. For this adapter the key is (scope, scope_id, predicate_name); fixed global/component scopes, unique component IDs, and unique per-scope predicate names establish key uniqueness under the validated schema.
- **Evidence:** DEFINITION + DERIVATION + STATIC_REVIEW. Exact source blob 3b753461b58d0c23562a89f8cd61d93b7af817d2; exact test blob 4d11bbacd2b6e996e6fe1209f53310edcfced997; Stage 3 report blob 358c519c8f25b35d7735e616f99ac25931be142c.
- **Status:** DERIVED under current Python string/tuple comparison semantics; implementation and regression test are present in inspected blobs; test execution NOT_RUN; F7 acceptance NOT_PASSED.
- **Limitations:** Does not establish cross-language collation/Unicode-normalization equivalence, performance, or correctness for causal event logs. No runtime or empirical result is claimed.
- **Falsifier / review trigger:** Any accepted duplicate full key, or any two permutations of the same accepted records producing different returned evaluation tuples, falsifies conformance. Stage 4 exact-revision synthetic tests are required before verification.


### GK-008 — F7 comparator precondition is not enforced for str subclasses (supersedes the current-implementation conclusion in GK-007)

- **Date / source task:** 2026-12-16; TASK-OW2-SRC-005-REMEDIATION-001 Stage 3 adversarial correction.
- **Scope:** F7 returned atomic evaluation ordering in the synthetic OW2 eligibility-envelope v2 adapter.
- **Correction:** GK-007's conditional theorem remains valid when each key field obeys one fixed total order, and key uniqueness remains supported by the schema. However, the current _required_text check uses isinstance(value, str), so a str subclass is accepted. A subclass may override __lt__; component IDs are used directly in the sort key. The current accepted object domain therefore does not guarantee a fixed total comparator. An isolated reported reproduction with a comparison-overriding str subclass produced different sorted output after input reversal.
- **Evidence:** STATIC_REVIEW of source blob 3b753461b58d0c23562a89f8cd61d93b7af817d2; adversarial reproduction recorded in Stage 3 report blob ff3744fafa7a2ebcc7ab9f3352026f506b764204. This assistant did not independently execute the reproduction or repository tests in this turn.
- **Status:** F7 NOT_CLOSED; key uniqueness DERIVED; permutation invariance CONDITIONAL / NOT_ESTABLISHED over the full accepted input domain. Minimal proposed hardening: require exact built-in str (type(value) is str) or normalize to built-in str at construction; prefer exact type unless compatibility requires normalization. Add a regression test that supplies a str subclass as a component ID and expects rejection.
- **Limitations:** No source/test fix, repository test, compile, CI, benchmark, or runtime verification has been performed. Stage 4 execution remains blocked until an authorized execution environment is available; no production or live-use conclusion.
- **Falsifier / review trigger:** A corrected exact-type/canonicalization boundary plus a passing exact-revision regression test would close this comparator precondition only; broader F7 permutation tests remain required.


### GK-008 verification addendum — exact built-in-string boundary now tested

- **Date/source task:** 2026-12-16; TASK-OW2-SRC-005-REMEDIATION-001 Stage 4, F7.
- **Correction:** The current v2 shared text validator was changed from isinstance(value, str) to exact type(value) is str. This removes caller-defined string-subclass comparison methods from all values accepted through that shared text boundary. The focused ComponentInput regression rejects a str subclass overriding __lt__.
- **Exact evidence:** RED commit 95a24d2b031ce8c532751dedb4eb8614e41696d7 failed the new regression with the expected “ValueError not raised” assertion. GREEN source-fix commit 643cc9472ff1a166d92aeb66b2477becbd393b9c passed Actions runs 49769116338 (50 targeted tests + compile) and 49769116346 (40 v1 tests + 38 v2 tests + compile); both used CPython 3.12.16. Source blob c71dc36ed431f707ed11b880d68f2739fe856cc7; test blob 57ebf72a5976c37596e9888ceb4dcac2519be377.
- **Evidence class/status:** OBSERVATION from exact repository CI logs + DEFINITION/DERIVATION for the narrowed accepted comparator domain. SYNTHETIC/OFFLINE; no empirical game evidence. GK-008's comparator-gap finding is mitigated within this Python adapter contract; F7 remains subject to Stage 5 adversarial review and full remediation acceptance.
- **Limitations:** The two workflows cover the adapter's v1/v2 targeted compatibility tests, not the entire repository. Cross-version/platform behavior, cross-language collation/Unicode normalization, benchmark/performance, rights, production, and live use remain unverified. No promotion.


### GK-009 — Comparator validation must cover every field in every canonical sort key

- Date/source: 2026-12-16; TASK-OW2-SRC-005-REMEDIATION-001 Stage 5, OW2-KNOW-027.
- Scope: Python canonical sorting of typed evidence and evaluation records.
- Claim: Hardening one sort-key field does not establish a fixed comparator domain for the entire key. Every caller-controlled field included in a sort key must be validated or converted under an explicit compatibility contract. In the OW2 v2 adapter, EvidenceReference.status still uses isinstance(str) and is included in _evidence_sort_key, so a comparison-overriding str subclass remains admissible despite exact-type checks on other text fields.
- Evidence: STATIC_REVIEW + DERIVATION; source blob c71dc36ed431f707ed11b880d68f2739fe856cc7; test blob 57ebf72a5976c37596e9888ceb4dcac2519be377; Stage 5 report commit c9c85b720495295606a61287d352594b755023b4.
- Status: SUPPORTED as a static counterexample; not executed as a test/exploit and not a production claim. F7 remains open for the residual field.
- Limitations: The observation concerns one synthetic Python adapter; no runtime behavior, rights, authorization, or live-game conclusion.
- Falsifier/review trigger: A validated boundary for every sort-key field plus exact-revision adversarial tests and fetchback would close this gap. Re-audit when sort-key composition changes.


### GK-009 verification addendum — nested record subclasses can invalidate a validated sort key

- Date/source: 2026-12-16; Run 5 / Global Cycle 149 / Stage 5 F7 review.
- Scope: Python synthetic OW2 eligibility-envelope v2 nested record validation and canonical sorting.
- Finding: In addition to the direct EvidenceReference.status str-subclass gap, nested EvidenceReference, PredicateInput, and ComponentInput records are accepted with isinstance. A stateful subclass can expose a built-in string during __post_init__/revalidation and a comparison-overriding str subclass when the evaluator later reads a sort-key field. An isolated analogous Python model reproduced that validation/read-order pattern.
- Evidence: STATIC_REVIEW + DERIVATION + SIMULATION; exact adapter blob c71dc36ed431f707ed11b880d68f2739fe856cc7; simulation was a minimal analogue, not execution against the repository adapter.
- Status: F7 remains OPEN. Robust boundary candidates: require exact concrete nested record types and exact built-in strings for every sort-key field, or snapshot validated scalar fields into exact internal records and sort only those.
- Limitations/falsifier: No repository test or exploit execution; no production claim. Re-audit if nested type policy or canonical key composition changes. Exact-revision RED/GREEN tests are required before closure.


### GK-010 — Child-task ownership transfer is not implementation-scope expansion

- **Date/source:** 2026-12-16; Run 5 / Global Cycle 152 / MOD-OW2 Stage 8 F7 authorization preflight.
- **Scope:** Cross-loop task ownership, scope control, and repository mutation authorization.
- **Claim:** An explicit user transfer of ownership for a child task does not, by itself, expand the child task's documented objective or approve later-discovered source/test changes outside its pointer and plan. A continuation request may authorize the next bounded preflight without authorizing the conditional implementation that preflight is designed to gate.
- **Evidence:** USER_DECISION_CONTEXT + STATIC_REVIEW. The current child pointer and Stage 1 plan specify F1–F6; the later F7 source/test proposal is distinct. Prior user context establishes transfer of child ownership but no explicit approval of the exact F7 source/test scope.
- **Status:** Applied as a governance constraint in this preflight; not a change to protected foundations.
- **Limitations:** A later explicit user decision can authorize the exact F7 scope. This rule does not prohibit independent documentation/design work or already-authorized F1–F6 work.
- **Falsifier/review trigger:** A clear user approval of the exact F7 source/test paths and change set supersedes the pending authorization status for that bounded work only.


### GK-011 — Explicit user authorization for F7 state/applicability exact-string boundary extension

- **Date / task:** 2026-12-16; Run 6 / Global Cycle 164–165; `TASK-OW2-SRC-005-REMEDIATION-001`, F7 only.
- **User decision:** The user explicitly approved extending the F7 exact built-in `str` boundary to `PredicateInput.state` and `PredicateInput.applicability`, with tests-first regressions and exact-commit CI verification.
- **Scope:** Only `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope_v2.py` and `test_eligibility_envelope_v2.py`; exact source fix commit `6cb7aa10b996e5c2f2512a9578154b6f6066bf66`; RED test commit `4482159b464066bed903bb1730bc8f1d44eb9223`.
- **Evidence class/status:** USER_DECISION_CONTEXT + OBSERVATION. Exact-commit Actions targeted and compatibility runs `49793794133` / `49793794035` succeeded; logs and fetchback were inspected. Applied only to the stated synthetic F7 boundary.
- **Limitations:** This does not authorize F8/F9, any other path or source expansion, production integration, real/private assets, training, rights claims, live game/provider/account/network, bridge, device, or actuation. OW2-BLK-006 remains active; live-use authorization remains NOT_EVALUATED.
- **Falsifier / review trigger:** Any scope expansion beyond the two named files/fields, changed compatibility contract, regression in exact-revision tests, or explicit user revocation requires a new decision and preflight.


### GK-012 — Video-pipeline changes require fork isolation, evidence promotion, and loop majority

- **Date/source:** 2026-12-16; explicit user decision during Run 7 / Global Cycle 171 / MOD-OW2 video-ingestion Stage 1.
- **Scope:** TASK-OW2-VIDEO-INGEST-001 and the future Overwatch offline video discovery/intake/chunking/multi-loop processing pipeline.
- **Decision:** The canonical pipeline baseline and its change-control process are immutable by default. Candidate changes are isolated in a fork/branch; exact reproducible evidence, adversarial review, and applicable source/adaptation/claim promotion gates must pass before registered loops vote. Canonical adoption requires a strict majority of the registered loops and a reviewed, minimal-diff merge with migration/rollback and post-merge verification. Rejected/deferred candidates and their evidence remain preserved.
- **Evidence class:** USER_DECISION for the governance rule; DEFINITION for its recorded sequence. No technical pipeline change has been tested or adopted.
- **Limitations:** Voting is a governance decision, not evidence or a truth test. Registered loop electorate/quorum has not yet been enumerated. This decision does not amend project-wide protected foundations, grant media rights, or authorize live use.
- **Related artifact:** modules/overwatch-2/video-ingestion/PIPELINE_CHANGE_CONTROL_CHARTER_v0.1.md.
- **Review trigger/falsifier:** Any direct canonical-pipeline mutation without a passed evidence gate and recorded majority vote violates this decision. Amendments require an explicitly authorized successor charter version; preserve v0.1.


### GK-013 — Preserve source event time and make parallel video results revision-aware

- **Date/task:** 2026-12-16; Run 7 / Global Cycle 174 / Overwatch Module Cycle 173; TASK-OW2-VIDEO-INGEST-001.
- **Scope:** Offline finite VOD chunking and multi-loop worker orchestration.
- **Finding:** Keep source PTS/time base (event time) separate from ingest, worker and aggregate commit times (processing/audit time). Parallel jobs can finish out of order and retries can redeliver work; sort observations by source time, use deterministic idempotency keys, and preserve attempts/results as immutable revisions. Partial coverage remains provisional. For finite VOD, determine completeness from the explicit expected chunk manifest and required job set; do not treat an approximate watermark or last-arrived result as proof of completeness.
- **Media segmentation:** FFmpeg's segment muxer starts segments on keyframes; requested split times may drift to a later keyframe, and resetting timestamps can make each segment local-zero. Prefer virtual PTS-range chunks initially; if physical segments are later justified, preserve a source-to-segment time mapping and verify with ffprobe.
- **Cross-loop boundary:** SQLite WAL supports a local same-host worker queue but not remote/network-filesystem coordination. Remote ChatGPT loops should exchange immutable GitHub branch/commit artifacts under the video-ingestion charter.
- **Platform constraint:** YouTube Developer Policies prohibit API clients from copying audiovisual content without prior written YouTube approval; cross-content-owner API Data aggregation, derived metrics and scraping are restricted/prohibited. Non-authorized API Data has a 30-calendar-day refresh/delete limit. Default MVP should accept YouTube references only and keep media bytes out of the pipeline absent specific authority and policy review.
- **Evidence:** OW2-SRC-081..087; full-text Dataflow Model and VideoScout inspected; official YouTube, FFmpeg, RabbitMQ and SQLite documentation inspected. Stage 2 report: modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE2-ORTHOGONAL-RESEARCH-2026-12-16.md.
- **Status/limits:** EXTERNAL + DERIVATION + STATIC_REVIEW; design guidance only, NOT_IMPLEMENTED / NOT_TESTED. Dataflow is an unbounded-stream model adapted conceptually to finite media; VideoScout is an arXiv preprint with no verified venue and no Overwatch transfer evidence. No rights determination or runtime claim.
- **Review trigger:** exact-revision tests disprove event-time ordering/idempotency/coverage requirements, media fixtures expose PTS mapping failures, or a platform-policy review approves a narrower documented YouTube API/content-owner arrangement.


### GK-014 — Every MOD-OW2 project turn reads current governance, updates process memory, targets two claims, and emits the complete YAML footer

- **Date / source:** 2026-12-18; explicit user instruction in the active Overwatch project conversation.
- **Scope:** All future MOD-OW2 research and project turns.
- **Decision:** At the beginning of every project turn, read the complete current Overwatch module primary governance document and the complete Shared Agent Knowledge process-memory document; verify and record exact blob revisions. After work, append durable process knowledge when warranted or record `NO_NEW_MEMORY_CHANGE`. Target two new high-signal source-backed claims per turn, maximum two; if fewer than two satisfy the evidence gate, record the actual search scope and `NO_NEW_CLAIM` for each unfilled slot rather than fabricating. End every project response with the complete valid YAML persistence footer, and update/fetch back the canonical root footer after repository work.
- **Precedence:** This user-authorized MOD-OW2 rule supersedes the earlier one-claim-per-turn wording only for this module's turns. One bounded task/stage, claim ownership, source/adaptation/promotion separation, and all safety/rights gates remain unchanged.
- **Evidence class/status:** USER_DECISION; governance change requested explicitly. No new scientific or empirical claim is made by this process rule.
- **Canonical implementation:** `modules/overwatch-2/MODULE_PRIMARY_GOVERNANCE_v1.2.md`; `docs/governance/ATOMIC_READ_MAP.md` MOD-OW2 overlay.
- **Limitations:** Two claims are a quality-gated target, not permission to infer or invent evidence. Full-text review and ledger routing remain mandatory.
- **Falsifier / review trigger:** Any future user-approved successor rule, a conflict with a protected foundation, or evidence that the two-claim cadence degrades source quality or task acceptance requires explicit review; do not silently relax the evidence gate.



### GK-015 — Keep video chunk ownership and semantic event labels as separate immutable revision layers

- **Date/task:** 2026-12-18; TASK-OW2-VIDEO-INGEST-001 Stage 9 Step 4 P0-01.
- **Scope:** Overwatch VOD chopping, timestamp-map ownership, worker outputs, and downstream gameplay annotations.
- **Finding:** A chunk is a media-processing ownership unit, not a gameplay event. Primary frame ownership should be represented by map-revision-scoped ordinal intervals; event labels should remain separate immutable sidecars referencing source, timestamp-map, chunk, and frame evidence. Events may cross chunk boundaries and must retain one event identity with multiple evidence spans; context overlap cannot create duplicate ground truth. Metadata/chapter text cannot substitute for observed frame-level labels.
- **Evidence class:** DEFINITION + DERIVATION + STATIC_REPOSITORY_REVIEW; P0-01 design report, blob 37648220babdeae63007ac3e17402d23acfab762; P0-02 report blob 887221a887fed83517669f101a72dfba9d1dc409; P0-03 report blob 1083ca0d82c73aec4f0c2a39f7f0176f19b4da31.
- **Limitations:** Proposed schema/validator semantics only. No code, synthetic conformance execution, real media, human adjudication, or empirical label accuracy. The user-provided BUILD-006K transcript validates only a small CFR decoder/timestamp fixture, not event labels or chunk-boundary correctness.
- **Falsifier/review trigger:** Any valid event label lacks immutable frame/chunk lineage; one event is split into duplicate identities solely by chunking; overlap becomes primary ownership; or an ambiguous/missing label is promoted to observed truth.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / UNPROMOTED.


### GK-015 — Separate decoder timestamp smoke tests from ownership conformance and event-label truth

- **Date/task:** 2026-12-18; TASK-OW2-VIDEO-INGEST-001 Stage 9 Step 5.
- **Scope:** Synthetic video-toolchain validation, chunk ownership, and downstream Overwatch annotation lineage.
- **Durable rule:** A short CFR encode/decode and timestamp-agreement test is a narrow toolchain smoke test. It does not validate VFR, B-frame presentation order, repeated/missing/negative/non-monotonic PTS, segment boundaries, or exact ordinal ownership. Those require separate synthetic fixtures with independently specified expected frame maps and ownership partitions.
- **Annotation boundary:** Video chapter markers and creator descriptions are navigation/metadata evidence, not frame-level gameplay event truth. Event labels require immutable frame/source/timestamp-map lineage, observed-versus-inferred state, clock identity, and uncertainty. One event may cross chunk boundaries while retaining one event identity and multiple evidence references; chunk boundaries do not define event boundaries.
- **Evidence:** DERIVATION + USER_REPORTED_OBSERVATION + STATIC_REPOSITORY_REVIEW. User-provided BUILD-006K CFR transcript; Stage 5 report modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE9-STEP5-ADVERSARIAL-CROSSWALK-2026-12-18.md; canonical catalog/math blob e246e4aea8e3b41ba9741242b45ac0f674df992e.
- **Status/limits:** Design rule and bounded evidence interpretation only. VFR/ownership conformance, frame-level annotation, rights, and real-media truth remain NOT_TESTED / UNKNOWN / DEFERRED. OW2-BLK-006 remains active.
- **Falsifier/review trigger:** A pinned independent oracle suite may validate specific VFR/ownership cases; an authoritative source contract may establish exact event-time semantics for a chapter field. Until then, preserve the separation and abstain from stronger claims.


### GK-016 — Typed deterministic identity preimages must be separated from descriptive metadata and operational state

- **Date/task:** 2026-12-18; TASK-OW2-VIDEO-INGEST-001 Stage 9 Step 6.
- **Scope:** Stable source, content, timestamp-map, chunk-plan, ownership, job and result identities across research/ingestion workers.
- **Durable rule:** A content-addressed ID must hash a closed, versioned, type-specific identity projection, not an entire mutable operational record. Include a fixed domain tag, entity type, profile/schema version and exact parent revision references. Keep source-reference identity separate from exact media-content digest. Unknown required identity fields yield NOT_COMPUTED; never substitute null, empty strings, zeros or defaults.
- **Serialization decision:** Proposed OW2-CID-CBOR-1 uses RFC 8949 §4.2.1 core deterministic encoding with an explicitly restricted data model, map ordering, integer bounds and duplicate-key rejection. This is a design selection only; cross-language vectors and malformed-input tests remain NOT_RUN.
- **Evidence:** DERIVATION + STATIC_REPOSITORY_REVIEW + EXTERNAL standard; formal definitions register amendment A5; RFC 8949; Stage 9 Step 6 report.
- **Limitations:** No encoder implementation, cross-language reproduction, hash collision test, media bytes, rights determination, storage/publication platform selection or empirical throughput measurement. A hash is not authenticity, authorization or a digital signature.
- **Falsifier/review trigger:** Any two conforming implementations produce different bytes/IDs for the same typed identity; an unknown required field produces an ID; a child ID fails to change when its identity-bearing parent revision changes; or an ID collision conflict overwrites prior content. Keep the profile proposed until exact cross-language conformance passes.
- **Status:** DESIGN_RULE_RECORDED; IMPLEMENTATION_NOT_RUN; UNPROMOTED.

### GK-017 — User-directed five-claim ceiling and measured knowledge-throughput accounting for OW2 video labeling

- **Date/source:** 2026-12-18; explicit user instruction in the active Overwatch project conversation.
- **Scope:** TASK-OW2-VIDEO-INGEST-001 and downstream TASK-OW2-GAMEPLAY-TELEMETRY-001; video chunking, temporal event labeling, annotation efficiency, and model-assisted review.
- **Decision:** Ingest up to five new high-signal claims per turn. Five is a ceiling, not a quota; never pad the batch or duplicate an existing source claim. Keep one bounded objective per turn and preserve the separation between ingestion/chunk ownership and downstream semantic event annotation. Batch shared source metadata once per source packet and let atomic claims reference that packet while retaining all claim-specific assumptions, uncertainty, counterevidence, alternatives, falsifiers, implications, and evaluation criteria.
- **Throughput accounting:** Measure unique accepted claims/hour, accepted claim words/bytes, shared source-review minutes, claim-specific verification minutes, writing/ledger minutes, shared-source overhead per claim, accepted bytes per review minute, duplicate/rejected rate, and required-field completeness. Raw claim size is descriptive, not a quality score. Missing required fields block acceptance. Unmeasured values remain NOT_MEASURED.
- **Hourly scheduling outcome:** User requested hourly recurring continuation. Automation creation was attempted on 2026-12-18 but rejected with automation_schedule_not_available; the current plan supports only once/daily/weekly/monthly/yearly. No task was created; do not claim hourly scheduling or silently substitute a slower cadence.
- **Evidence class/status:** USER_DECISION for cadence/claim ceiling and STATIC_TOOL_OBSERVATION for scheduling limitation; DEFINITION for the measurement protocol. The adaptation ledger records ADAPT-OW2-043..047 and the throughput protocol in docs/governance/CLAIM_ADAPTATIONS_LEDGER.md.
- **Limitations:** No observed throughput baseline, reviewer-minute measurement, or model/annotation experiment exists yet. This process rule does not authorize media bytes, rights-dependent annotation, training, real-data backtests, production, or live-game activity. OW2-BLK-006 remains active.
- **Falsifier/review trigger:** Measured multi-turn data showing lower required-field completeness, increased duplicate/error rates, or lower accepted knowledge per review effort under this protocol requires a process review; a changed plan capability may permit a new scheduling attempt.


### GK-018 — Unified OW2 video research/ingestion process and no-auto-merge branch reconciliation

- **Date/task:** 2026-12-18; user-directed continuation of `TASK-OW2-VIDEO-INGEST-001`, after Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / Turn 1 Stage 9 Step 7.
- **Scope:** Overwatch video discovery, metadata cataloging, rights-gated ingestion design, timestamp/chunk ownership, semantic annotation boundaries, decoder/toolchain candidates, research claims, PTS, and Git branch reconciliation.
- **Decision/process:** The unified operating procedure is `modules/overwatch-2/video-ingestion/UNIFIED_VIDEO_RESEARCH_INGESTION_PROCESS_v0.1.md`. Every execution uses ORIENT → DECOMPOSE → INVESTIGATE → CHALLENGE → VERIFY → SYNTHESIZE → COMPILE_STATE while retaining the existing nine-stage one-stage/one-bounded-task governance overlay. `community-development` remains the active task branch; `main` is a divergent baseline, not a replacement state pointer. Branches are evidence sources, not automatic merge targets. Adopt only minimal, exact-file deltas after current-head comparison, provenance review, tests, and the existing fork/evidence/promotion/majority-vote gate.
- **Repository observations:** At the comparison baseline, community-development was 2,819 commits ahead of main and main was 7 ahead. The Stage 3 repository-inspection report has identical blob content on both branches; the F7 certification differs, with a corrected community version; main's root footer has stale counters. Two separate dependency-manager candidates exist: `feature/shared-media-toolchain` and `feature/encoding-dependency-manager`; they overlap and use different WinGet package IDs, so neither is selected or installed. `work/ow2-offline-replay-event-id-boundary` contains a different comparator/test candidate and remains a downstream synthetic candidate, not merged. `research/signal-fusion-pixel-mapping` retains its separate synthetic/math claim ownership.
- **Current P0-01 state:** Candidate A (9 record types, schema 0.2.0, 36 descriptors) and Candidate B (11 record types, 36 descriptors) remain preserved, noncanonical, and untested. No successor, validator, decoder oracle, or cross-language CBOR conformance has been executed. P0-04 remains open; OW2-BLK-006 remains active.
- **Evidence:** USER_DECISION (request to unify) + OBSERVATION (GitHub branch/contents comparisons and exact fetchbacks) + DERIVATION (merge-risk and process mapping). No new external-paper claim, media playback, acquisition, annotation adjudication, test, benchmark, or empirical validation occurred in this turn.
- **Status/limits:** Process v0.1 is additive and does not amend protected foundations. No branch merge, cherry-pick, dependency install, media-byte acquisition, rights determination, training, production, or live operation was performed. Process-efficiency improvement remains UNMEASURED.
- **Falsifier/review trigger:** Re-fetch all branch heads before any adoption. A changed head, exact-file equivalence, passing exact-revision tests, a changed governance decision, or measured evidence that this reconciliation process reduces errors/rework should trigger a versioned review; do not infer those outcomes from this entry.


### GK-019 — Windows PowerShell 5.1 GitHub Actions provides exact-target offline test execution when local runtime is unavailable

- **Date/source task:** 2026-12-18; TASK-OW2-PS1-POC-001.
- **Scope:** PowerShell 5.1 offline/synthetic test workflows for repository-owned scripts; not live endpoint, game, bridge, or device verification.
- **Reusable method:** Use a path-filtered GitHub Actions workflow on `windows-latest` with `shell: powershell` to invoke Windows PowerShell 5.1; print `$PSVersionTable.PSVersion`; run the exact dependency-free test file; inspect job logs; bind the result to the exact tested commit and file blobs. Keep the test process offline.
- **Observed evidence:** Actions run 50430754847 completed SUCCESS for commit 449eb7b2cc0acbd174add0409911e4377cf4d0c9; runner reported Windows PowerShell 5.1.0.26100.34029 and `PASS: 39 assertions`. Prior RED runs 50430576634 and 50430665210 established the expected missing-core failure before implementation.
- **Status:** VERIFIED for this repository workflow and test set; reusable method candidate, not a guarantee for other runners/repositories. Related process candidate PI-2026-12-18-OW2-011 remains PROPOSED / NOT_PROMOTED.
- **Limitations:** Does not prove full GUI behavior, other Windows versions, endpoint interoperability, TLS identity, device actuation, live-game permission, or production readiness. CI run cost and user-effort savings are NOT_MEASURED.
- **Falsifier/review trigger:** Workflow no longer runs Windows PowerShell 5.1, logs cannot establish exact runtime/commit, or repeated runs become non-deterministic; revalidate before reuse.


### GK-020 — P0-01 schema structural validation must be separated from metric, parser and publication semantics

- **Date/source:** 2026-12-19; TASK-OW2-VIDEO-INGEST-001, Stage 9 Step 7 second adversarial static review.
- **Scope:** OW2 video-ingestion manifest schema 0.3.0, metric registry v1.0.0 and P01-01..P01-36 conformance descriptors.
- **Finding:** A JSON Schema can enforce record shape and local conditional fields, but cannot by itself prove metric-name-to-registry unit/value-kind/domain/dependency consistency, reject duplicate serialized object keys after object materialization, or establish durable publication. Date-time format annotation is also not a guaranteed assertion under the default Draft 2020-12 vocabulary. Keep these as distinct semantic-validator, raw-parser and publication-commit gates.
- **Evidence:** DERIVATION + STATIC_REPOSITORY_REVIEW + EXTERNAL_STANDARD. Exact schema blob 7cd561692356e630d0e6c8ac2abfa0049124a735; registry blob 36ace79207674f2161db775785b70068cc798e14; vector blob f228eced3680887ca715f88234c5d8697ce1f9d2; official JSON Schema Core §§4.2.1, 6.3 and 11.3, and Validation §§7.2.1–7.2.2.
- **Status:** SUPPORTED DESIGN-GAP CLASSIFICATION; schema 0.3.0 remains DRAFT / NOT_CANONICAL / NOT_ENGINE_VALIDATED. OW2-KNOW-049 and OW2-KNOW-050 hold the two specific new claims.
- **Limitations:** Static review only. No schema engine, semantic validator, parser fixture, vector execution, tests, compile, CI, benchmark, media or runtime validation.
- **Falsifier/review trigger:** A pinned Draft 2020-12 engine plus raw parser and semantic validator that pass deterministic positive/negative cases for these boundaries; any change to the schema/registry/vector packet requires re-review.


### GK-021 — Superseding correction to GK-020: P0-01 registry dependencies and claim ownership

- **Date/source:** 2026-12-19; TASK-OW2-VIDEO-INGEST-001, Stage 9 Step 7 A9 cross-review reconciliation.
- **Supersedes:** GK-020 claim-ID references and its incomplete statement about metric dependency declarations; GK-020 remains historical.
- **Correction:** Metric registry v1.0.0 has a top-level derived_metric_dependencies map. The actual defect is that three derived metrics reference four dependency symbols absent from the 25 metric entries and no separate typed raw-input registry defines their type, units, producer, provenance and missingness. A generic metric instance still does not enforce registry-specific value_kind, unit and domain. Do not describe the registry as having no dependency declarations.
- **Claim ownership:** OW2-KNOW-049 and OW2-KNOW-050 are already assigned by the A9 review to format-annotation behavior (OW2-SRC-102) and undefined derived-metric dependency inputs, respectively. Duplicate same-ID claims from a parallel continuation are superseded; the two canonical entries are the only new claims counted for this turn.
- **Evidence:** STATIC_REPOSITORY_REVIEW + DERIVATION + EXTERNAL_STANDARD. Registry blob 36ace79207674f2161db775785b70068cc798e14; A9 report blob af9300b7c7b98794e805106f08540d8883579573; A9 formal definitions blob 5d4b23d685fe36715844ef52bd4b6e12cc1768f9.
- **Status:** SUPPORTED DESIGN-GAP CORRECTION; schema 0.3.0 remains DRAFT / NOT_CANONICAL / NOT_ENGINE_VALIDATED.
- **Limitations/falsifier:** No schema engine, semantic validator, parser fixture, vector execution or media validation. Re-review if registry inputs are formally typed or schema/registry versions change.


### GK-022 — Concurrent Stage 9 Step 7 adversarial reviews require one consolidated remediation handoff

- **Date/task:** 2026-12-19; TASK-OW2-VIDEO-INGEST-001, Stage 9 Step 7 second adversarial static review.
- **Scope:** P0-01 schema 0.3.0, metric registry v1.0.0 and P01-01..P01-36.
- **Finding:** Two same-scope static review reports were appended concurrently against the same exact input blobs: the six-finding follow-up report `OW2-VIDEO-INGEST-STAGE9-STEP7-SECOND-ADVERSARIAL-STATIC-REVIEW-2026-12-19.md` (blob f198efb8eaffb8f1ac73b9d23a640279dab5cdf7) and the expanded F01–F11 report `OW2-VIDEO-INGEST-STAGE9-STEP7-ADVERSARIAL-REVIEW-0.3.0-2026-12-19.md` (blob af9300b7c7b98794e805106f08540d8883579573). The reports overlap but do not have identical finding granularity. Formal Definitions A9 and the claim-ID reconciliation identify F01–F11 as the consolidated remediation set and OW2-KNOW-049/050 as the only two claims for the turn.
- **Decision:** Preserve both reports and their history. Do not choose between schema 0.3.1 and 0.4.0 by inference or edit the schema. Next turn first creates one consolidated F01–F11 remediation matrix/delta proposal, including the parser-level duplicate-key gate and executable fixture requirements, then recommends a versioned successor while preserving 0.3.0 and all P01 IDs.
- **Evidence:** STATIC_REPOSITORY_REVIEW; exact schema/registry/vector blobs unchanged; report blobs above; Formal Definitions A9 blob 5d4b23d685fe36715844ef52bd4b6e12cc1768f9; claim reconciliation in KNOWLEDGE_APPLICATION_LEDGER.md.
- **Status/limits:** RECONCILIATION_REQUIRED; no schema engine, semantic validator, parser fixture, vector execution, media or runtime validation. OW2-BLK-006 ACTIVE; rights UNKNOWN/DEFERRED; P0-04 OPEN.
- **Falsifier/review trigger:** A versioned consolidated matrix that maps every finding to a single requirement, severity, structural/semantic/parser layer, exact vector/test and acceptance criterion closes this coordination gap. Any new review or changed artifact revision requires another crosswalk.


### GK-023 — Public YouTube references are not acquisition authorization

- **Date/task:** 2026-12-19; TASK-OW2-VIDEO-INGEST-001; user-directed single-file PowerShell candidate.
- **Finding:** YouTube API Services Developer Policies prohibit API clients from downloading/importing/backing up/caching/storing YouTube audiovisual content without YouTube prior written approval and prohibit scraping/non-API retrieval of API data/content. The official Data Portability schema lists uploaded video media for the authenticated account owner's export; it does not authorize downloads of other creators' videos.
- **Implementation caution:** Treat the 112-entry video catalog as metadata/reference-only. Keep authority UNKNOWN until source-specific permission and purpose are reviewed. Candidate PS1 denies YouTube/youtu.be/googlevideo direct-file URLs and accepts only a local owner export or an owner-supplied direct media file with a hashed evidence artifact, reviewer, purpose and retention reference.
- **Evidence:** OW2-SRC-103, OW2-SRC-106; candidate script blob b92fa2f31253b52b6f9343b95652669ee4c74890; Windows PowerShell 5.1 candidate CI run 50476723737 / job 155749684392 tests the authority gate synthetically only.
- **Limitations:** Evidence-file hashing does not authenticate the truth or legal sufficiency of the permission. The script's USER_ATTESTED_NOT_INDEPENDENTLY_VERIFIED status must remain explicit. No source media downloaded.
- **Status:** VERIFIED_FOR_POLICY_TEXT_AND_SYNTHETIC_GATE; no legal determination or rights clearance.

### GK-024 — FFmpeg segment_time is a target, not an exact temporal guarantee

- **Date/task:** 2026-12-19; TASK-OW2-VIDEO-INGEST-001; candidate chunk/label orchestrator.
- **Finding:** FFmpeg documents that segment_time splitting may be inaccurate unless the reference stream has keyframes at the target times; stream-copy segmentation follows keyframe/GOP availability. Preserve rational time_base and presentation PTS; nominal FPS is descriptive, not a substitute for source clock.
- **Implementation caution:** Keep virtual half-open PTS ownership intervals separate from physical FFmpeg chunks. Mark physical chunks KEYFRAME_ALIGNED_APPROXIMATE. Candidate script checks time_base and segment-start correspondence within 1.5 source ticks, but explicitly leaves end-boundary verification and full frame-index construction open.
- **Evidence:** OW2-SRC-104, OW2-SRC-105; candidate script blob b92fa2f31253b52b6f9343b95652669ee4c74890; 15 synthetic assertions passed on Windows PowerShell 5.1, but none exercise FFmpeg media segmentation.
- **Limitations:** No synthetic video file or authorized media was segmented; no PyAV/Decord comparison, boundary-drift measurement, throughput or storage benchmark.
- **Status:** VERIFIED_FOR_OFFICIAL_DOCS_AND_STATIC_DESIGN; PHYSICAL_RUNTIME_NOT_RUN.
