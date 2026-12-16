# Stage 8 duplicate implementation collision — reconciliation record

**Run:** 2  
**Global cycle:** 114  
**Overwatch module cycle:** 113  
**Turn:** 1  
**Status:** RECONCILIATION_REQUIRED — NOT_CANONICAL  
**Branch:** community-development

## Discovery

The live branch already contained a complete Stage 8 implementation and report before this turn's writes:

- Canonical adapter: `research/eligibility-oracle/eligibility_envelope.py`, blob `b916448ad3eb6b409b99588e39701a8c5cdbc6ef`.
- Canonical tests: `research/eligibility-oracle/test_eligibility_envelope.py`, blob `790b9d552148a99ad403da54843bb58df3e2385c`.
- Canonical Stage 8 report: `research/OW2-SRC-005-STAGE8-TYPED-ENVELOPE-2026-12-16.md`, blob `0cf94a1331d2631896a96d8ca604fc22f63e9337`.

The current checklist still labels Stage 8 as next, while the current handoff and architecture ledger record Stage 8 complete and Stage 9 next. This is a repository-state inconsistency. The canonical Stage 8 files were not inspected before the duplicate writes.

## Duplicate writes made in this turn

Two additional files were created, without overwriting the canonical files:

- `research/eligibility-oracle/typed_envelope.py`, commit `254a8acc50cb1469f6adaee32778d259b1ec536e`.
- `research/eligibility-oracle/test_typed_envelope.py`, commit `bf8565a334533edb728759a7982c17d64a379ea8`.

These files are an unreviewed duplicate candidate, not the canonical implementation. They must not be integrated or used by product code. Preserve them for audit until a deliberate reconciliation decision is made; do not delete or overwrite either implementation in this record.

## Local verification of the duplicate candidate

An isolated Python 3.13 workspace was used. The test-first placeholder run failed (exit 1, 16 errors) because the placeholder lacked the imported adapter classes/constants; this demonstrates absence of the implementation, but is not counted as a clean behavioral RED assertion suite.

After restoring the candidate implementation:

- `python -m unittest -v`: 27/27 tests passed, including 15 duplicate-envelope tests, 12 primitive tests, and 2,187 exhaustive seven-predicate combinations.
- `python -m py_compile eligibility_oracle.py typed_envelope.py test_typed_envelope.py`: exit 0.
- A spreadsheet-runtime warmup diagnostic appeared during Python startup; the commands themselves returned exit 0.

These results apply only to the duplicate candidate in the isolated workspace. They do not rerun or independently validate the canonical adapter.

## Material design differences requiring review

- Canonical adapter accepts an explicit caller-supplied immutable `EnvelopePolicy`; duplicate candidate hard-codes one purpose, component set, predicate set, and policy/schema version.
- Canonical adapter supports `APPLICABLE`, `NOT_APPLICABLE`, and `UNKNOWN` applicability; duplicate candidate uses a separate `NOT_APPLICABLE` predicate state and lacks explicit UNKNOWN applicability.
- Canonical adapter preserves evidence references and rejects conflicting reuse of an evidence ID while allowing identical references across components; duplicate candidate rejects every repeated evidence ID.
- Duplicate candidate adds `STALE`/`REVOKED` status rejection despite the Stage 6 decision that freshness/revocation semantics require a separately versioned authoritative policy. This is an unsupported policy assumption and must not be promoted.
- The two adapters therefore are not behaviorally interchangeable.

## Disposition

- Canonical Stage 8 remains the implementation recorded in the existing handoff and report.
- Duplicate candidate is `UNREVIEWED / NOT_CANONICAL / NOT_INTEGRATED`.
- No checklist checkbox is changed and no Stage 8 completion claim is added.
- No claim or adaptation is promoted.
- Parent `TASK-OW2-SRC-005` remains open.
- The next legitimate task is Stage 9 adversarial review of the canonical adapter, after reconciling checklist/handoff/queue status.
- Rights, evidence truth, source-owner authority, annotation truth, and operational authorization remain UNKNOWN / NOT_EVALUATED. No asset use or permission is inferred.
- No real/private assets, network/provider/account, game, bridge, device, training, or actuation were used.
