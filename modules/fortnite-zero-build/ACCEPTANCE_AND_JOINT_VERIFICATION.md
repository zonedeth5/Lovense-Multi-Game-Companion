# Fortnite Zero Build — Acceptance Standard and Deferred Joint Verification

**Module:** MOD-FTN-ZB  
**Record:** FTNZB-OUT-003  
**Version:** 1.0  
**Status:** PROPOSED ACCEPTANCE STANDARD; final module acceptance is reserved to the user  
**Scope:** Fortnite Battle Royale Zero Build only  
**Authority:** STATE_CONSTITUTION.md v1.3; module governance v1.1; user direction recorded 2026-12-10

## 1. Decision authority and acceptance states

The user is the final acceptance judge. The development loop may prepare evidence, run authorized offline tests, compare alternatives, identify defects, and issue a readiness recommendation. It may not accept, release, enable live use, or promote the module on the user's behalf.

Keep these states distinct:

1. **ENGINEERING_INCOMPLETE** — required design, implementation, documentation, or offline evidence is missing.
2. **OFFLINE_ACCEPTANCE_CANDIDATE** — all required offline acceptance criteria pass and all blockers are explicitly recorded.
3. **JOINT_VERIFICATION_PENDING** — offline acceptance is ready, but source/provider, bridge, user environment, or live policy confirmation remains outstanding.
4. **JOINT_VERIFIED_WITH_SCOPE** — the user and agent completed only the individually approved joint tests; record the exact scope and limitations.
5. **USER_ACCEPTED** — the user explicitly approves the stated module version, feature set, limitations, and intended use.
6. **REJECTED_OR_REVISION_REQUIRED** — the user rejects the candidate or evidence identifies a required correction.

A successful offline test, a complete checklist, a high comparison score, or a readiness recommendation cannot move the module to USER_ACCEPTED.

## 2. Hard gates — no weighted score can offset failure

Every gate below is pass/fail. Any failure or unknown that affects the proposed feature keeps that feature disabled or unknown.

| Gate | Required evidence | Failure disposition |
|---|---|---|
| Scope and semantics | Zero Build-only source/mode mapping; no standard-build or Overwatch semantic leakage; explicit unknown/abstain cases | Reject affected mapping; abstain |
| Publisher/provider policy | Dated source/output-specific assessment; authoritative clarification where public policy is ambiguous | LIVE_DISABLED / BLOCKED |
| Source legitimacy | Documented source identity, version, supported fields, health/freshness, provenance, licensing/terms | Do not consume unsupported or stale source |
| Consent and authority | Explicit user control, selected profile/target, action-specific authorization, revocation path | No dispatch |
| Safety | No silent retarget; fail-closed unknowns; emergency stop; Stop priority; no unsafe automatic replay after uncertain delivery; bridge owns device safety | Block release |
| Bridge boundary | Versioned shared adapter; no module-owned device transport; no bypass of core authorization or safety | Block release |
| Privacy | Purpose limitation, minimal fields, redaction, bounded retention, no unnecessary identifiers/raw payloads | Block affected capture |
| Security and isolation | No protected-process access, injection, anti-cheat interaction, undocumented endpoint use, traffic interception, credential exposure, or live-account automation | Reject prohibited method |
| Evidence integrity | Reproducible versioned fixtures, raw per-case results, provenance, uncertainty, counterexamples, and exact artifact readback | Evidence incomplete |

## 3. Quality dimensions and comparative evaluation

The user's stated preferences are applied as evaluation dimensions, not as permission to weaken hard gates:

1. **Feature completeness:** coverage of the approved workflow and feature inventory, including degraded/manual fallback paths.
2. **Robustness:** behavior under missing, stale, ambiguous, contradictory, duplicated, delayed, reordered, bursty, and malformed inputs.
3. **Reliability:** startup/shutdown, source loss, recovery, cancellation, overload, queue pressure, and deterministic failure handling.
4. **Ease of use:** setup steps, understandable status, discoverability, configuration burden, accessibility, recovery guidance, and predictable controls.
5. **Efficiency / low overhead:** CPU/GPU, memory, battery where applicable, bandwidth, storage, event latency, cold start, polling, and retained telemetry.
6. **Novelty / frontier capability:** credible use of advanced methods where they solve a defined problem and beat a simpler baseline.
7. **Maintainability and extensibility:** modularity, versioning, compatibility, diagnostics, testability, and bounded change cost.

### Evaluation method

- Use a multi-objective comparison and report the Pareto frontier; do not collapse tradeoffs into one opaque score.
- A 1–5 ordinal score may be used for review, but every score must link to evidence and uncertainty. Scores are not a substitute for hard gates.
- Compare up to five genuinely distinct approaches when useful; do not manufacture variants to fill a quota.
- Use matched fixtures, paired seeds, randomized order where applicable, session/match-level holdouts for data-driven methods, raw per-case outputs, and adverse-tail reporting.
- Establish a simple, deterministic baseline first. Advanced methods must demonstrate measurable improvement on the same cases and must not regress safety, abstention, privacy, or usability.
- Label all thresholds and weights as PROPOSED until the user approves them and project baselines justify them. No unmeasured performance claims.

## 4. Candidate methods and technology options

These are options to investigate, not selected dependencies or implementation claims. Preserve competing candidates until comparative evidence and the user review support a choice.

### 4.1 Observation and source options

| Candidate | Strength | Main limitation / gate |
|---|---|---|
| Documented Overwolf GEP events | Structured, low-volume event source | Current health, exact client mapping, field freshness, and publisher policy remain gates |
| Other publisher/provider-approved API | Potentially richer or more stable semantics | Must be documented and explicitly policy assessed |
| Manual user-directed input | Clear user intent and low inference risk | Higher user effort; design a low-friction fallback |
| User-authorized screen capture | Broad compatibility potential | Privacy, capture permission, visual ambiguity, and compute cost |
| Offline video analysis | Repeatable research and regression fixtures | Not live evidence; source may be correlated with screen capture |
| Audio-derived events | May expose cues not present in structured events | Noisy, game-mix dependent, privacy and false-positive risk |
| Multimodal combination | Can resolve some single-source ambiguities | Correlated evidence, synchronization, privacy, and added complexity |

No undocumented game API, protected-process read, traffic interception, or anti-cheat interaction is an eligible live-source option.

### 4.2 Event extraction and inference options

- Exact deterministic field/playlist rules with unknown-by-default behavior.
- Typed finite-state machines for lifecycle and mode transitions.
- Temporal filters and hysteresis to suppress transient source noise.
- Bayesian filtering or hidden Markov models for uncertainty over time.
- Classical supervised baselines such as logistic regression or gradient-boosted trees, only with labelled, permitted data.
- Compact vision/OCR pipelines for authorized screen/video fixtures.
- Audio feature extraction and compact audio classifiers for authorized offline recordings.
- Small quantized on-device neural models; compare CPU, GPU, and accelerator execution.
- Vision transformers, audio transformers, compact multimodal encoders, and state-space sequence models as research candidates.
- Early fusion, late fusion, mixture-of-experts, and evidence-gated fusion.
- Out-of-distribution detection, selective prediction, and conformal prediction for calibrated abstention where assumptions and calibration data are available.
- Distillation, pruning, low-rank adaptation, and quantization only when matched benchmarks demonstrate a useful quality/resource tradeoff.

No model confidence is treated as calibrated without suitable validation. A model must not override an explicit source conflict or policy block.

### 4.3 Runtime and data-path options

- Direct callback/event subscription versus bounded polling; prefer documented event delivery where reliable, but measure lifecycle and freshness.
- Immutable event records versus mutable latest-state snapshots; retain provenance and freshness in either case.
- Bounded in-memory ring buffer versus append-only local event log; compare replay/debug value against storage and privacy cost.
- JSON for inspectability versus compact binary serialization such as CBOR/Protocol Buffers; benchmark actual payload sizes and maintenance burden before choosing.
- Single-threaded event loop versus bounded worker pool; avoid concurrency unless it improves measured throughput without weakening ordering or cancellation.
- CPU-first processing versus optional GPU/NPU acceleration; acceleration must justify startup, memory, packaging, and power costs.
- Local-only processing versus optional explicitly consented export; local-only is the default.

### 4.4 Verification and reliability methods

- Deterministic unit and contract tests.
- Property-based and metamorphic testing.
- Fuzzing malformed, unknown, oversized, and contradictory inputs.
- Differential tests across independent implementations.
- Mutation testing to assess whether tests detect meaningful defects.
- Recorded-fixture replay and deterministic time control.
- Fault injection for provider loss, clock jumps, cancellation, queue saturation, and partial delivery.
- Model checking or bounded state-space exploration for authorization, lifecycle, and uncertain-delivery invariants.
- Performance profiling and allocation/retention accounting.
- Usability walkthroughs and recovery-task timing with the user.

## 5. Required offline acceptance evidence

Before the module can be recommended as an OFFLINE_ACCEPTANCE_CANDIDATE, the implementation must provide:

- Every approved workflow mapped to implemented behavior or an explicit documented exclusion/deferment.
- Source identity/version/health handling and source-specific policy disposition.
- Versioned raw-observation and normalized-event contracts with provenance and unknown-field behavior.
- Zero Build-specific event taxonomy and explicit abstention for ambiguous mode.
- Lifecycle, timestamp uncertainty, ordering, deduplication, stale-event rejection, bounded buffering, cancellation, and overload behavior.
- User-facing setup/configuration/status/error/recovery flows, including a manual fallback where applicable.
- Consent, enable/disable, emergency stop, target/authorization boundaries, and safe defaults.
- Privacy/redaction/retention tests and minimal-telemetry evidence.
- Offline deterministic tests for normal, missing, unknown, conflict, duplicate, stale, reordered, delayed, burst, malformed, source-loss, reconnect, cancellation, bridge rejection, and uncertain delivery.
- Baseline comparison for accuracy/false-positive/false-negative/abstention, delay, CPU/GPU, memory, bandwidth, storage, and startup.
- Raw per-case outputs, seeds, versions, test commands, limitations, counterexamples, and exact repository readback.
- Architecture-overhead audit distinguishing measured results from static review.

Safety invariants must have zero violations in the declared offline test corpus. This is a corpus result, not a universal guarantee. For ambiguous or unsupported input, the required behavior is abstention, not a guessed event.

## 6. Deferred joint-verification register

No live game, account, provider, bridge, or device test is authorized by this document. Every row below requires a separate explicit user approval for that specific test after reviewing the exact purpose, source, expected behavior, data captured, policy risk, safety controls, rollback, and stop procedure.

| ID | Verification | Preconditions | Evidence to retain | Status |
|---|---|---|---|---|
| JVG-FTNZB-001 | Confirm current provider health and exact client mapping | Authoritative current provider status or provider clarification; user present if local discovery is required | Timestamped status, version, source ID, client mapping evidence, limitations | NOT_RUN |
| JVG-FTNZB-002 | Resolve source/output policy question | Authoritative written publisher/provider clarification for the exact read-only source and proposed output | Sanitized request/response and feature-level disposition | BLOCKED |
| JVG-FTNZB-003 | Joint local source discovery and event observation | Offline acceptance candidate; approved documented source; user present; exact test approval | Source/version, selected test fields, timestamp, redacted result, explicit stop outcome | NOT_AUTHORIZED |
| JVG-FTNZB-004 | Joint bridge contract verification | Shared bridge contract and core P0 scheduler gates pass; user present; mock test first; explicit test approval | Request/receipt/result, target/session generation, rejection and uncertainty behavior | NOT_AUTHORIZED |
| JVG-FTNZB-005 | Joint end-to-end user workflow review | JVG-001 through JVG-004 resolved as applicable; user-selected test scope; emergency stop and rollback reviewed | Setup/usability notes, failures, latency/health observations, exact scope | NOT_AUTHORIZED |
| JVG-FTNZB-006 | Final user acceptance decision | Offline evidence complete; all blockers disclosed; joint results or explicit accepted limitations reviewed | User decision, exact version/commit, accepted feature list, known limitations, date | AWAITING_USER |

A joint test does not authorize a different source, output, target, feature, account, game mode, or later test. Any change requires a new approval decision.

## 7. Final user review packet

The final review packet must contain:

- Exact repository commit and module version.
- Feature-by-feature implementation and evidence matrix.
- Hard-gate results, unresolved policy/source items, and explicit exclusions.
- Pareto comparison of retained approaches and rejected alternatives.
- Reliability, usability, and resource results with raw outputs and uncertainty.
- Privacy/retention statement and data-flow diagram.
- Known defects, residual risks, recovery behavior, and rollback procedure.
- Deferred joint-verification register with exact status.
- A clear recommendation: ACCEPT, ACCEPT WITH EXPLICIT LIMITATIONS, REQUEST REVISION, or REJECT.

Only the user may record the final decision. Until then, module state remains NOT_ACCEPTED.

## 8. User preference record

- Robust, complete feature coverage and reliability are primary quality requirements.
- Ease of use and low overhead are first-class requirements, not late polish.
- Keep many plausible methods/options visible long enough to compare them.
- Prefer efficient solutions, but do not sacrifice useful capability or safety for superficial simplicity.
- Investigate frontier technology where there is a concrete hypothesis, baseline, measurable benefit, and reproducible evidence.
- The user is the final acceptance judge.

## 9. Evidence boundary

This document defines acceptance and deferred verification. It does not establish implementation completeness, current provider health, publisher permission, live compatibility, bridge operation, or device behavior. Those remain separate evidence-bearing checklist items.
