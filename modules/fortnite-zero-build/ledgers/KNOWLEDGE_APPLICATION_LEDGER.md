# Fortnite Zero Build — Knowledge Application Ledger

**Purpose:** One bounded source/knowledge claim per worker turn, with explicit transfer tests. This ledger is module-specific and does not replace the shared source, adaptation, or promoted-claims ledgers.

## Rules
- Append exactly one source/knowledge claim per completed turn. If no suitable claim is found, append one explicit NO_NEW_CLAIM record with actual search scope.
- Preserve source intake, project adaptation, and promotion as separate states and records.
- Each record includes provenance, exact claim, scope, method, assumptions, uncertainty, counterevidence, falsifiers, I/P/V/E, module implication, adaptation, acceptance tests, and status.
- No claim is promoted because it is plausible, cited, or synthetically successful. Apply the shared promotion gate.
- Project-specific adaptation is PROPOSED until tested against module fixtures. Literature findings remain EXTERNAL.

## Claim register

### FTNZB-KNOW-001 — Event-schema evolution requires an explicit strategy with trade-offs
- **Source:** Michiel Overeem, Marten Spoor, Slinger Jansen, and Sjaak Brinkkemper, “An Empirical Characterization of Event Sourced Systems and Their Schema Evolution — Lessons from Industry.”
- **Stable source:** arXiv:2104.01146v1, submitted 2021-04-02; published in Journal of Systems and Software, volume 178 (2021), DOI: 10.1016/j.jss.2021.110970.
- **Full text:** https://arxiv.org/pdf/2104.01146
- **Publisher record:** https://www.sciencedirect.com/science/article/pii/S0164121221000674
- **Retrieval/inspection:** Full-text 20-page paper previously inspected in the module's FTNZB-LIT-005 intake; current source metadata and relevant schema-evolution findings rechecked 2026-12-14.
- **Exact bounded claim:** In the studied event-sourced systems, practitioners used multiple event-schema evolution tactics (versioned events, weak schema, upcasters, in-place transformation, and copy-and-transform); the study reports differing benefits and liabilities and does not identify one universally best tactic.
- **Evidence class:** EXTERNAL (qualitative empirical study; not a Fortnite or this-product experiment).
- **Method/sample:** Constructivist grounded-theory study drawing on 22 interviews with 25 engineers and 19 event-sourced systems; this is practitioner evidence, not a randomized comparison or quantitative benchmark.
- **Scope:** Event-sourced software systems in the study. It does not establish that this companion should adopt full event sourcing or that any one technique is optimal here.
- **Assumptions/uncertainty:** Transferability to a provider-driven, primarily transient event pipeline is untested. The study's interview/sample context may not cover the exact reliability, privacy, or latency constraints of this module.
- **Counterevidence/trade-offs:** Upcasting can add runtime cost and schema complexity; weak schemas can pollute application logic or be feature-incomplete; in-place transformation can mutate historical data and risk data loss. The paper describes several techniques precisely because trade-offs differ.
- **Falsifiers:** A module-specific comparative test may show that explicit versioned envelopes plus pure upcasters add unacceptable complexity/latency without improving compatibility, or that simpler strict rejection is safer and sufficient for all supported source versions.
- **I/P/V/E:** I=PASS (retrieved source text/metadata correspond to the cited paper); P=PASS for source identity at arXiv/publisher record level; V=PASS only for the narrow report of the study's findings; E=PASS for that narrow external claim, UNKNOWN for project transfer.
- **Module implication (DERIVATION / PROPOSED):** Keep the normalized event envelope explicitly versioned; preserve source observations separately; if an older envelope must be consumed, use an explicit pure upcaster registry rather than silently mutating source payloads. Reject unsupported versions and preserve provenance. Do not add a durable event store or full event-sourcing architecture on the basis of this paper.
- **Relationship to active pair:** Session/match lifecycle determines whether an observation belongs to the current match epoch; the mode/context projection consumes only admitted, versioned observations. Versioning and pure upcasting must preserve the lifecycle epoch/provenance fields so context cannot be replayed into a later match.
- **Acceptance tests proposed:** golden v1/v2 envelope fixtures; exact upcast mapping; deterministic output; no source-object mutation; unknown-version abstention; provenance/epoch preservation; idempotent repeated projection; no identifiers/raw payload leakage; latency comparison against strict rejection baseline.
- **Adaptation status:** PROPOSED; no implementation or benchmark claimed by this claim record.
- **Promotion:** NOT_ELIGIBLE_FOR_PROJECT_PROMOTION. External-domain finding only; project transfer unverified.

### FTNZB-KNOW-002 — Current context binding requires both provider generation and local match epoch equality
- **Source/provenance:** `architecture/contracts/SESSION_MATCH_LIFECYCLE_CONTRACT_v0.1.0.md` §§2–3; `poc/session-match-lifecycle/lifecycle_model.py` fields `provider_generation`, `active_epoch_id`, and derived `observation_eligible`. The source contract and model were fetched from `community-development` before implementation; model blob `fe1069478b8b6390baaecafbb26a4a37e5a63e4e`.
- **Exact bounded claim:** A context observation belongs to the current match only when its provider generation equals the lifecycle's current provider generation and its local match epoch equals the lifecycle's active epoch; matching either identifier alone is insufficient. The lifecycle eligibility predicate must also be true.
- **Evidence class:** DEFINITION + DERIVATION. This is a contract-derived engineering claim, not external empirical evidence.
- **Method:** Compare the lifecycle contract's independent generation/epoch identities with the existing reference model; implement exact equality checks and exercise them using synthetic unit and lifecycle integration cases.
- **Scope:** Offline context-binding boundary for this module. Does not prove production integration, source event authenticity, freshness, or policy permission.
- **Assumptions/uncertainty:** The caller supplies the lifecycle model's authoritative eligibility predicate and the observation's generation/epoch metadata. Their production provenance and propagation are not yet integrated or verified.
- **Counterevidence/trade-offs:** Extra identity propagation adds fields and a call boundary; if an upstream contract already guarantees an equivalent atomic binding, duplicating checks may be unnecessary. Epoch-only comparison is unsafe across provider reconnects; generation-only comparison is unsafe across multiple matches in one provider generation.
- **Falsifiers:** Demonstrate a supported lifecycle/provider contract where a single identifier is globally unique across both reconnects and match epochs, or show that the caller cannot supply trustworthy binding metadata without introducing a larger failure surface.
- **I/P/V/E:** I=PASS for exact source artifacts read; P=PASS for repository blob identity; V=PASS for 12/12 synthetic tests of the implemented pure gate and lifecycle reference-model boundary; E=UNKNOWN for production transfer and live behavior.
- **Module implication (DERIVATION / PROPOSED):** Preserve the lifecycle model as the sole epoch authority; require exact generation and epoch equality before exposing projected context; return no context on any missing, stale, malformed, or ineligible input.
- **Adaptation status:** Implemented as an isolated POC boundary; runtime call-path integration remains OPEN. Not promoted.
- **Acceptance evidence:** `poc/mode-playlist-context/FTNZB-PAIR-001-A-RESULTS-2026-12-14.md`; 9 unit tests + 3 lifecycle integration tests = 12/12 PASS; Python bytecode compilation PASS.
- **Promotion:** NOT_ELIGIBLE_FOR_PROJECT_PROMOTION. Synthetic boundary evidence only; production integration and external validation remain open.


### FTNZB-KNOW-003 — Epic documents game phase as a subset of broader game state
- **Source/provenance:** Epic Games, Fortnite Documentation, “game states” (https://dev.epicgames.com/documentation/fortnite/game-states) and “game phase” (https://dev.epicgames.com/documentation/en-us/fortnite/game-phase); retrieved 2026-12-14. Intake note: `sources/FTNZB-LIT-006-EPIC-GAME-STATE-AND-PHASE-SEMANTICS-2026-12-14.md`.
- **Exact bounded claim:** Epic's documentation explicitly describes game phases as a subset of game states and lists pre-game, warm-up, and gameplay as phases; the indexed game-states page describes a broader set of states.
- **Evidence class:** EXTERNAL (official first-party documentation).
- **Method:** Official documentation search-result retrieval plus page open. The phase page was readable; the game-states page body was not readable in the open result, so its vocabulary is supported only by the indexed official page excerpt.
- **Scope:** Fortnite/UEFN documentation semantics only. It does not establish that the Fortnite BR provider/API used by this module exposes equivalent fields or semantics.
- **Assumptions/uncertainty:** Dynamic docs without immutable revision; exact correspondence to BR external telemetry and provider lifecycle is UNKNOWN.
- **Counterevidence:** UEFN island semantics may differ from BR client/provider event semantics; a provider may expose one combined enum or another vocabulary.
- **Falsifiers:** An authoritative provider/API contract showing no independent phase dimension, or defining a materially different mapping, would invalidate transfer of this separation to that adapter.
- **I/P/V/E:** I=PARTIAL (official indexed source and readable phase page); P=PASS for publisher identity; V=PASS for the narrow documented phase-subset relation; E=UNKNOWN for companion/provider applicability.
- **Module implication (DERIVATION / NOT YET ADAPTED):** Keep lifecycle state and phase semantically separate only if the supported provider contract exposes both; do not map UEFN state names directly into BR provider enums without an explicit equivalence contract.
- **Acceptance tests proposed:** source-contract mapping table; distinct state/phase fixtures; unknown/future-value abstention; tests proving phase updates cannot create or reset match epochs; provider-contract mismatch test.
- **Adaptation status:** NONE; source intake only.
- **Promotion:** NOT_ELIGIBLE_FOR_PROJECT_PROMOTION. Official documentation scope is narrower than the target provider integration.

### FTNZB-KNOW-004 — Bind context through the authoritative lifecycle model, not caller-copied lifecycle facts

- **Source/provenance:** Existing pure binding gate `poc/mode-playlist-context/epoch_binding.py`; authoritative lifecycle reference model `poc/session-match-lifecycle/lifecycle_model.py`; lifecycle contract §§2–3; mode/context design §§5–7. Source blobs inspected before this turn: binding `4b72382b31d6b80fe930fdbe61a0afff766add2a`; lifecycle model `fe1069478b8b6390baaecafbb26a4a37e5a63e4e`.
- **Exact bounded claim:** A context projection should read provider generation, active match epoch, and observation eligibility directly from the authoritative lifecycle model at the binding boundary. Requiring callers to copy and pass these three lifecycle facts independently creates an avoidable divergence surface. Context is released only when mode is positively confirmed, the observation generation equals the model's current generation, the observation epoch equals the model's active epoch, and lifecycle eligibility is exactly true.
- **Evidence class:** DEFINITION + DERIVATION + SIMULATION. No empirical/live evidence.
- **Method:** Added `bind_context_to_lifecycle_model` as a narrow composition wrapper around the existing exact-identity gate. It reads lifecycle fields from the supplied model, rejects missing/invalid model objects, rejects non-confirmed mode context, and returns no context on rejection. Added deterministic tests for valid binding, generation mismatch, reconnect, new epoch, non-confirmed mode, invalid model, and ended match.
- **Scope:** Offline Fortnite Zero Build POC. Does not authenticate provider events, establish live freshness, integrate a runtime call path, or authorize output.
- **Assumptions/uncertainty:** The caller supplies the actual authoritative lifecycle model object and the observation's generation/epoch references from validated provenance. Production object ownership and thread/atomicity guarantees remain unverified.
- **Counterevidence/trade-offs:** A separately validated immutable admission snapshot could be equivalent if it is atomically derived from the same lifecycle authority. Direct object access may need synchronization if future runtime calls are concurrent.
- **Falsifiers:** Show a supported runtime path where caller-copied facts are guaranteed to be an atomic immutable snapshot with equivalent rejection semantics and no drift risk; or show that direct model access cannot be synchronized safely.
- **I/P/V/E:** I=PASS for exact repository source artifacts inspected; P=PASS for code/test GitHub fetch-back; V=PASS for 7/7 new deterministic offline tests and Python compilation; E=UNKNOWN for production/runtime transfer.
- **Module implication:** Keep the lifecycle model as the sole owner of generation, active epoch, and eligibility. Do not copy lifecycle state into the context payload. Unknown, stale, ended, reconnect-invalidated, or mismatched context abstains.
- **Adaptation status:** Implemented as an offline POC wrapper; runtime integration remains OPEN. Not promoted.
- **Acceptance evidence:** `poc/mode-playlist-context/test_lifecycle_model_binding.py`; 7/7 tests PASS in local Python 3.13 using the inspected lifecycle-model source; exact code/test readback verified. Existing 9 binding and 3 lifecycle integration cases remain separately recorded in the prior result artifact.
- **Promotion:** NOT_ELIGIBLE_FOR_PROJECT_PROMOTION. Synthetic boundary evidence only.
