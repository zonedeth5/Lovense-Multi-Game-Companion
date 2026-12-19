# OW2 Video Ingestion — Stage 9 Step 3: P0-03 Typed Nullable-Measurement Semantics

**Date:** 2026-12-18  
**Task:** TASK-OW2-VIDEO-INGEST-001  
**Pointer:** OW2-PTR-TASK-OW2-VIDEO-INGEST-001  
**Run / cycle:** Run 7 / Global Cycle 185 / Overwatch Module Cycle 184 / Turn 1  
**Stage:** 9 of 9 — synthesis and v0.2 amendment/acceptance plan  
**Step:** 3 — P0-03 typed nullable-measurement semantics  
**Branch:** community-development  
**Opening repository write/receipt commit:** 3d34a742fd9dd614910c3f3b4ab4a623f3545b4e

## 1. Bounded objective and disposition

Define the meaning and invariants for nullable numeric measurements and telemetry in the Stage 7 candidate record. The immediate defect is that v0.1 permits null telemetry values but does not structurally bind the reason for each unavailable value to that exact field.

This is a semantic proposal for a future v0.2 contract. It does not edit or replace Stage 7 v0.1, define the P0-01 normative machine schema/validator, define P0-04 platform publication/recovery, or authorize implementation.

**Disposition:** P0-03 semantics proposed; static derivation only; not implemented, tested, benchmarked, or promoted.

## 2. Current v0.1 defect

The Stage 7 candidate contains nullable values across source observations, timestamp-map counts, execution timings, resource telemetry, and validation metrics. It also contains a top-level `resources.telemetry_availability` object, currently empty in the example.

The prose says unavailable telemetry is null plus a reason, but the example does not establish a mandatory one-to-one mapping between each null metric and its reason. A detached availability map can omit a field, use a misspelled key, drift from the metric, or ambiguously apply one reason to multiple metrics.

A null value must never be interpreted as numeric zero. However, the converse is also important: a valid measured zero must remain representable.

## 3. Scope: what receives typed measurement semantics

Apply the proposed measurement envelope to numeric facts whose value is observed, measured, derived, or estimated, including:

- Source measurements: byte count, dimensions, observed frame count, and rational frame-rate values where these are actual observations rather than declared configuration.
- Timestamp-map counts: eligible frames, quarantined frames, missing-PTS frames, repeated-PTS groups, non-monotonic transitions, and discontinuities.
- Execution timings: queue wait, setup, seek, decode, processing, flush, wall time, and rework.
- Resource measurements: CPU time, RAM/GPU peaks, disk read/write bytes, cache/temp/output bytes, managed allocated bytes, and free-space observations.
- Validation counts and numeric error measurements, including timestamp error.

Do not apply this P0-03 contract indiscriminately to identifiers, digests, authority references, codec/container labels, configuration values, job state, publication state, or Boolean validation outcomes. Those are not numeric measurements and require their own field-specific presence or outcome semantics. Their null/presence gaps remain open where not otherwise resolved.

## 4. Proposed abstract type

Every in-scope metric is a typed `Measurement<T>` with one of two mutually exclusive variants:

### 4.1 Value variant

```json
{
  "state": "VALUE",
  "value": 0,
  "origin": "MEASURED",
  "unit": "bytes",
  "evidence_ref": "sha256:<digest>",
  "method_ref": "sha256:<digest>"
}
```

Required semantics:

- `value` is present and non-null; its type and range are fixed by the metric definition.
- `origin` is one of `SOURCE_REPORTED`, `MEASURED`, `DERIVED`, or `ESTIMATED`.
- `unit` is mandatory and must match the metric's canonical unit; a producer cannot silently change units.
- A value must carry provenance. `evidence_ref` identifies the raw/source evidence or input record; `method_ref` identifies the measurement or derivation method.
- `ESTIMATED` values additionally require an uncertainty representation and the estimator/model revision.
- A valid zero is represented as `state: VALUE` with `value: 0`; zero is not a missing-value sentinel.
- A value variant must not contain an unavailability `reason`.

### 4.2 Unavailable variant

```json
{
  "state": "UNAVAILABLE",
  "reason": "NOT_ATTEMPTED",
  "detail_ref": "sha256:<sanitized-diagnostic>"
}
```

Required semantics:

- `reason` is mandatory and belongs to the closed vocabulary below.
- `value` must be absent, not null.
- The reason is nested in the metric's own envelope. A detached global map is not authoritative.
- `detail_ref` is optional and may point to a sanitized diagnostic; it must not contain credentials, private media, or raw sensitive payloads.
- An unavailable variant must not contain `origin` or `unit` as if a value had been observed.

The eventual P0-01 validator must reject mixed variants, extra value/reason fields, missing required fields, wrong scalar types, and null values inside the value variant.

## 5. Closed unavailable-reason vocabulary

| Reason | Meaning | Example |
|---|---|---|
| `NOT_REQUESTED` | The measurement was intentionally excluded by the selected configuration. | GPU telemetry disabled in the run profile. |
| `NOT_ATTEMPTED` | The measurement was expected or eligible, but no measurement attempt occurred. | Job never started; execution status is NOT_RUN. |
| `NOT_REPORTED_BY_SOURCE` | The source was inspected, but it did not provide this field. | Source metadata lacks a declared frame rate. |
| `SOURCE_EXPLICIT_UNKNOWN` | The source explicitly reports the value as unknown. | Source metadata contains an explicit unknown state. |
| `NOT_APPLICABLE` | The metric has no semantic meaning for this case. | GPU-memory measurement for a CPU-only worker. |
| `UNSUPPORTED` | The pinned toolchain or platform cannot provide the metric. | Selected decoder exposes no requested telemetry. |
| `REDACTED` | The value was intentionally withheld under privacy or policy rules. | Identifier-bearing metadata excluded from output. |
| `MEASUREMENT_FAILED` | An attempt occurred but failed to produce a valid measurement. | Counter read failed or instrumentation raised an error. |
| `INVALID_SOURCE_VALUE` | A value was supplied but failed the metric's type/range/semantic checks. | Negative byte count or malformed rational denominator. |
| `INCOMPLETE_COVERAGE` | A partial observation exists but cannot support a complete metric. | Timestamp map incomplete; event coverage not certified. |
| `ZERO_DENOMINATOR` | A derived ratio is mathematically undefined because its denominator is zero. | Owned-frame fraction when decoded-frame count is zero. |
| `INSUFFICIENT_SAMPLES` | Required sample population is absent or below the declared minimum for the claimed statistic. | p95 selection claim without the predeclared sample minimum. |
| `DEPENDENCY_UNAVAILABLE` | One or more required input measurements are unavailable. | Throughput cannot be calculated because wall time is unavailable. |

Do not add free-form reason strings to the canonical enum. A later need for a new reason requires a versioned schema amendment and explicit compatibility decision. Diagnostic detail belongs in a referenced, sanitized record.

## 6. Origin and provenance semantics

- `SOURCE_REPORTED`: the source explicitly supplied the value. This does not independently prove the source's truth or authority.
- `MEASURED`: the pipeline directly measured or counted the value using a declared instrument/toolchain.
- `DERIVED`: the value is calculated deterministically from other identified measurements under a versioned formula.
- `ESTIMATED`: the value is inferred or estimated by a model or estimator; uncertainty and estimator revision are required.

A hash or provenance reference proves binding to bytes/records only; it does not prove truth, authority, rights, or permission. Preserve source identity, method revision, toolchain fingerprint, attempt identity, and evidence references at the parent record and metric level as needed to reconstruct the value.

## 7. Paired and dependent measurements

1. Rational values are atomic measurement values, not independently nullable numerator and denominator fields. A rational measurement contains both integers in one `Measurement<Rational>`; denominator must be positive. A valid zero numerator is allowed.
2. If a ratio's denominator is zero, represent the derived ratio as `UNAVAILABLE / ZERO_DENOMINATOR`; do not emit zero, infinity, NaN, or a fabricated epsilon.
3. If a derived metric depends on one or more unavailable inputs, represent it as `UNAVAILABLE / DEPENDENCY_UNAVAILABLE` and retain references to the missing dependencies.
4. A metric that requires complete source/chunk coverage must be `INCOMPLETE_COVERAGE` when the underlying manifest or timestamp map is incomplete, even if a partial count is available. The partial count may be retained as a separately named partial observation; it must not be mislabeled as the complete metric.
5. Related numerator/denominator or paired counters must share one availability envelope. A half-present rational pair is invalid.
6. Units are fixed per metric. Time values use the declared canonical time unit; byte values use bytes; counts use integer counts. Unit conversion must be explicit, deterministic, and recorded in the method revision.
7. Signed PTS values are not ordinary nonnegative duration/counter metrics. Preserve their signed integer and rational time-base semantics under the timestamp-map contract; do not apply nonnegative counter constraints to PTS.

## 8. Treatment of the existing telemetry availability map

The v0.1 `telemetry_availability` object is not a source of truth for per-field status.

For a future v0.2 design, prefer removing the detached map and putting the state/reason inside each metric's typed envelope. If a compact summary map is retained for reporting, it must be mechanically derived from the canonical per-metric envelopes, must not be independently writable, and must be checked for exact key/value agreement. The canonical field envelope always wins.

## 9. Deterministic synthetic acceptance/rejection cases

No executable tests were run. These are proposed fixtures for the later P0-01 validator and Stage 9 technical-verification stage.

| ID | Input condition | Expected disposition |
|---|---|---|
| N01 | Measured byte count is exactly zero with valid evidence and method references. | ACCEPT as VALUE(0); not treated as missing. |
| N02 | Byte count is null with no reason. | REJECT. |
| N03 | Metric says UNAVAILABLE but has a value. | REJECT. |
| N04 | Metric says VALUE but value is null or absent. | REJECT. |
| N05 | Metric says UNAVAILABLE with unknown reason string. | REJECT. |
| N06 | Two metric fields share a detached reason but one field is omitted from the map. | REJECT under v0.2; detached map cannot establish field status. |
| N07 | Execution never starts; timing metrics use NOT_ATTEMPTED. | ACCEPT. |
| N08 | Measurement intentionally excluded by config; reason is NOT_REQUESTED. | ACCEPT. |
| N09 | Source was inspected and did not report frame rate. | ACCEPT as NOT_REPORTED_BY_SOURCE; do not substitute a guessed FPS. |
| N10 | Source explicitly says a metric is unknown. | ACCEPT as SOURCE_EXPLICIT_UNKNOWN; distinct from missing field. |
| N11 | CPU-only worker has no GPU-memory metric. | ACCEPT as NOT_APPLICABLE, not zero. |
| N12 | Platform cannot expose GPU telemetry. | ACCEPT as UNSUPPORTED, not NOT_APPLICABLE. |
| N13 | Counter collection attempted but failed. | ACCEPT as MEASUREMENT_FAILED with sanitized diagnostic reference. |
| N14 | Source supplies a negative byte count. | ACCEPT only as an INVALID_SOURCE_VALUE disposition; never as a numeric VALUE. |
| N15 | Derived ratio denominator equals zero. | ACCEPT as ZERO_DENOMINATOR; reject numeric zero/NaN/infinity substitution. |
| N16 | Derived metric depends on unavailable wall time. | ACCEPT as DEPENDENCY_UNAVAILABLE with dependency references. |
| N17 | Timestamp map is incomplete but a partial frame count exists. | Partial count may be retained; complete-coverage metric must be INCOMPLETE_COVERAGE. |
| N18 | Rational numerator exists but denominator is absent. | REJECT as malformed pair; do not silently create a partial value. |
| N19 | Estimated value has no uncertainty or estimator revision. | REJECT. |
| N20 | Metric has a valid measured value and an unavailable reason simultaneously. | REJECT as contradictory union variant. |
| N21 | A derived value lacks its formula/method revision or input references. | REJECT. |
| N22 | Two records represent the same metric but use incompatible units without an explicit conversion lineage. | REJECT or quarantine for adjudication; never compare or aggregate as equivalent. |

## 10. Adversarial boundaries and falsifiers

The proposal is falsified or incomplete if any of the following is allowed:

- Zero and unavailable collapse to the same representation.
- A metric can be null without its own reason.
- A reason can exist without identifying the exact metric it qualifies.
- A value and an unavailable reason coexist.
- A rational pair can be half present.
- A derived metric is emitted despite a zero denominator or unavailable dependency.
- Partial coverage is represented as complete.
- An estimate is emitted without uncertainty and estimator lineage.
- A consumer can reinterpret units without a recorded conversion.
- Aggregation discards or overwrites unavailable reasons, measurement origins, or provenance.

Alternative retained: keep direct scalar fields plus a strict per-field status object. This can be compact, but it creates parallel structures whose keys and lifecycle must be synchronized. The typed per-field union is preferred because the value and its availability state are inseparable in the logical record. No implementation or schema library has been selected.

## 11. Dependency and change-control boundary

- P0-02 ordinal ownership semantics remain separately proposed; this P0-03 record does not silently certify or test them.
- P0-03 must be defined before P0-01 so the eventual validator has an unambiguous value/unavailable union to enforce.
- P0-01 normative schema and semantic validator remain out of scope for this step.
- P0-04 platform-specific publication/recovery remains out of scope.
- Stage 7 v0.1 remains preserved unchanged.
- The canonical pipeline remains unchanged. No fork, vote, merge, or candidate promotion occurred.
- OW2-BLK-006 remains ACTIVE. No media bytes, real/private data, training, annotation adjudication, empirical transfer, production, or live use is authorized by this document.

## 12. Evidence and limitations

**Evidence class:** DERIVATION + STATIC_REPOSITORY_REVIEW.  
**Repository facts inspected:** Stage 7 candidate schema v0.1, Stage 8 adversarial review, Stage 9 dependency-order report, Stage 9 P0-02 report, immutable pipeline charter v0.1, current queue/checklist/handoff, and current blocker/pointer records.  
**Tests / compile / CI / benchmark / platform probe:** NOT_RUN.  
**Media bytes:** NONE_ACQUIRED_OR_INSPECTED.  
**Rights / authority:** UNKNOWN / DEFERRED; OW2-BLK-006 ACTIVE.  
**50 GB:** planning ceiling only; capacity and resource feasibility NOT_MEASURED.

The semantic proposal is not a legal or policy determination, not a production-ready schema, and not empirical evidence that the pipeline can process 50 GB.

## 13. One new knowledge claim

### OW2-KNOW-038 — Per-metric tagged availability prevents zero/missing conflation and detached-reason ambiguity

- **Claim:** For numeric telemetry, a typed per-metric union that requires either a non-null typed value with origin/unit/provenance or an unavailable state with a closed reason bound to that same metric makes zero-versus-unavailable semantics explicit and removes the detached-reason synchronization ambiguity present in the v0.1 example.
- **Class:** DEFINITION + DERIVATION + STATIC_REVIEW.
- **Provenance:** Stage 7 schema v0.1 blob `eef7bbdb03de4b8833a7069f6f1e181ff5acbd7c`; Stage 8 review blob `590528f26b64850c20a37ef31d119dd7d447067d`; Stage 9 dependency-order blob `57a7ba14ff305a7313ca882d86205583811af8d3`; this report.
- **Assumptions:** Metric field types and canonical units are defined by the eventual versioned schema; provenance references resolve to immutable evidence records.
- **Counterevidence / limitations:** A tagged union can still contain false measurements or false provenance; it does not prove source truth, authority, rights, instrumentation accuracy, or correct formulas. Strict semantic enforcement requires P0-01 implementation and tests.
- **Falsifier:** Any accepted record permits a null VALUE, a value in an UNAVAILABLE variant, an unbound/missing reason, a contradictory value/reason pair, or a half-present rational measurement.
- **Status:** PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / UNPROMOTED.

## 14. Next dependency

Next bounded Stage 9 action: synthesize P0-02 and P0-03 semantics into the minimum P0-01 normative schema/validator requirements only after this P0-03 definition is reviewed; preserve unresolved ID grammar and platform-specific P0-04 dependencies. No implementation or media access.
