# Stage 9 — Step 1: P0 amendment dependency order

**Run / cycle / turn:** Run 7 / Global Cycle 183 / Overwatch Module Cycle 182 / Turn 1  
**Task:** TASK-OW2-VIDEO-INGEST-001  
**Stage:** 9 of 9 — synthesis and v0.2 amendment/acceptance plan  
**Scope:** Establish only the dependency order for the four Stage 8 P0 corrections. This is a design synthesis; it does not write the v0.2 schema, choose a decoder/platform, implement code, or authorize media access.

## Inputs inspected

- Stage 7 candidate v0.1: `modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE7-CANDIDATE-CONTRACT-BENCHMARK-SCHEMA-v0.1-2026-12-17.md`, blob `eef7bbdb03de4b8833a7069f6f1e181ff5acbd7c` (as cited by Stage 8).
- Stage 8 adversarial review: `modules/overwatch-2/research/OW2-VIDEO-INGEST-STAGE8-ADVERSARIAL-REVIEW-2026-12-17.md`, blob `557b52d0759317879e47b150142b5963efe0191`.
- Immutable pipeline charter v0.1: `modules/overwatch-2/video-ingestion/PIPELINE_CHANGE_CONTROL_CHARTER_v0.1.md`, blob `db4c688086d2a922f9dab21986301d21eda52924`.
- Existing Stage 6 knowledge claim OW2-KNOW-035: equal-PTS frames require explicit group/ordinal ownership semantics.

## Dependency finding

The four P0 issues are not independent. The v0.2 work should proceed in this order:

1. **P0-02 — authoritative frame ownership semantics.** Define the timestamp-map ordinal domain, total presentation order and tie-breaker, per-frame PTS/DTS/group identity, half-open chunk ownership `[start_ordinal,end_ordinal)`, terminal ordinal, and whether boundaries must align to equal-PTS groups. This determines what a chunk actually owns.
2. **P0-03 — typed nullable-measurement semantics.** Define the field-level value/status/reason/source contract and controlled availability states, including the difference between measured zero and unavailable. This is a separate semantic primitive but must be settled before the normative record schema is frozen.
3. **P0-01 — normative schema plus semantic validator.** Encode the settled ownership and measurement rules as required fields, types, enums, bounds, nullability, conditional constraints, unknown-field policy, and positive/negative conformance vectors. A prose example is insufficient.
4. **P0-04 — platform-specific publication durability.** Define the publication/recovery state machine only after the manifest/commit-record contract is stable and a target OS + filesystem profile is explicitly selected. Specify write/flush/rename/directory durability ordering, crash guarantees, reader visibility, and unsupported-platform behavior; then fault-inject each transition.

### Cross-cutting dependency: P1-05 canonical ID preimage grammar

Stage 8 classified canonical ID preimage grammar as P1, but it is a dependency of any normative schema that requires deterministic IDs. Therefore, before P0-01 is declared complete, one of two explicit conditions must hold:

- freeze the canonical serialization/ID preimage grammar and publish cross-language golden vectors; or
- keep derived IDs explicitly `NOT_COMPUTED` / unavailable in v0.2 until that profile is frozen, with the validator rejecting premature ID claims.

Do not silently imply stable ID conformance from a schema that has not fixed the bytes being hashed.

## Dependency graph

```text
P0-02 ordinal ownership semantics ─┐
                                  ├─> P0-01 normative schema + validator ─┐
P0-03 typed-null semantics ───────┘                                      ├─> P0-04 publication/recovery profile
P1-05 canonical ID profile (if IDs are emitted) ─────────────────────────┘
Target OS/filesystem selection ────────────────────────────────────────────┘
```

P0-02 and P0-03 can be specified in separate bounded turns. P0-01 integrates both. P0-04 additionally depends on a pinned platform/filesystem profile. No platform is selected by this report.

## Acceptance sequencing

- P0-02: synthetic repeated-PTS, absent/negative PTS, discontinuity, B-frame, equal-PTS boundary, and terminal-group fixtures; prove each eligible ordinal is owned exactly once or explicitly quarantined.
- P0-03: validator cases for every availability status, missing reason/source, contradictory value/status, measured zero, and required-but-absent fields.
- P0-01: positive/negative schema vectors; independent validators agree on acceptance; canonical bytes and ID vectors agree across supported implementations where IDs are enabled.
- P0-04: platform-specific crash/fault injection at each durable transition; recovery is idempotent; no uncommitted or incomplete revision is visible as committed.

## Epistemic status and limits

- **Evidence class:** DERIVATION + STATIC_REVIEW.
- **Status:** PROPOSED dependency order; not a verified implementation property.
- **One claim:** OW2-KNOW-036 is appended to the module knowledge ledger.
- **Tests/compile/CI/benchmark/platform probe:** NOT_RUN.
- **Media bytes:** NONE_ACQUIRED_OR_INSPECTED.
- **Rights/authority:** UNKNOWN / DEFERRED; OW2-BLK-006 remains ACTIVE.
- **Pipeline baseline:** v0.1 preserved; no canonical change, fork, vote, or merge.
- **Falsifier:** An independently specified v0.2 contract demonstrates that schema validation and durable publication can be made unambiguous without first fixing the identified ownership/null semantics, ID encoding condition, or platform durability guarantees.

**Next bounded action:** Specify only P0-02's ordinal ownership contract, including equal-PTS group identity and terminal ordinal semantics; do not proceed to P0-03 in that turn.
