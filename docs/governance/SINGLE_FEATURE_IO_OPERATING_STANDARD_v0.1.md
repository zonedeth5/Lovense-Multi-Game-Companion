# Single-Feature Development and Canonical I/O Standard v0.1

**Status:** User-directed operating standard; proposed schema, not yet implementation-approved  
**Effective:** 2026-12-15  
**Scope:** Worker01 core command safety, Worker02 Fortnite Zero Build, Worker03 Overwatch 2, and future feature modules  
**Supersedes:** The 2026-12-14 focus-pair operating amendments as the active work-selection strategy. Those historical instructions remain in repository history and are not deleted.

## 1. Operating rule: one feature at a time

Each worker selects and advances **one independently identifiable feature** at a time. Do not require two-feature convergence, pair-level closure, or parallel feature optimization as a prerequisite. A feature may have internal components and dependencies, but the active acceptance target is one feature contract and its own end-to-end behavior.

For each feature, proceed in this order:
1. State the user-visible or module capability and its exact boundary.
2. Identify authoritative input sources and evidence limitations.
3. Define its canonical input and output records using this standard.
4. Define the feature-specific translation adapter.
5. Implement the smallest vertical slice, where implementation is permitted.
6. Validate schema, semantics, provenance, uncertainty, failure behavior, and non-regression.
7. Where training is relevant and explicitly authorized, create a reproducible dataset/algorithm adapter and compare against a simple baseline.
8. Close or explicitly defer the feature with evidence and a single next action before selecting another feature.

No requirement exists to keep a second feature active merely because it was previously paired. Existing dependencies remain real dependencies; do not erase them or falsely declare a feature independent.

## 2. Canonical translation pipeline

SOURCE INPUT → FEATURE-SPECIFIC NORMALIZER → CANONICAL FEATURE RECORD → ALGORITHM ADAPTER → CANONICAL RESULT RECORD

- **Source adapter:** understands a provider/API/file-specific payload.
- **Normalizer:** maps only fields whose meaning is established; preserves unknowns and evidence references.
- **Canonical feature record:** stable, versioned interchange representation independent of any one algorithm or source provider.
- **Algorithm adapter:** converts canonical records to the tensors, arrays, tokens, or typed objects required by one selected algorithm. It must not silently change meaning.
- **Canonical result record:** stores the algorithm result, version, confidence/uncertainty, abstention, and provenance in a common shape.

A module may implement only the relevant portion. Do not add a runtime translation hop when a compile-time/offline adapter or direct schema mapping is sufficient.

## 3. Proposed canonical record

The following is a conceptual JSON shape; feature-specific schemas may add typed fields but may not remove the required provenance and uncertainty semantics.

~~~json
{
  "schema": "canonical-feature-record",
  "schema_version": "0.1.0",
  "record_id": "stable-opaque-id",
  "feature": {
    "feature_id": "module.feature.name",
    "feature_version": "0.1.0",
    "task": "classification|regression|ranking|event|command_intent|other"
  },
  "source": {
    "source_id": "provider-or-fixture-id",
    "source_version": "version-or-unknown",
    "observation_id": "opaque-source-observation-id",
    "observed_at": "RFC3339-or-null",
    "evidence_ref": "immutable-reference-or-null"
  },
  "input": {
    "values": {},
    "field_status": {},
    "units": {},
    "encoding": "declared-format"
  },
  "target": {
    "values": {},
    "label_status": "KNOWN|UNKNOWN|AMBIGUOUS|MISSING|REJECTED|NOT_APPLICABLE",
    "label_source": "human|authoritative-source|synthetic|none",
    "label_version": "version-or-null"
  },
  "context": {
    "group_id": "leakage-control-group-or-null",
    "split": "train|validation|test|unassigned",
    "sequence_id": "sequence-or-session-id-or-null",
    "time_index": "numeric-or-null"
  },
  "transform": [
    {
      "name": "normalizer-or-transform",
      "version": "version",
      "parameters_ref": "immutable-config-reference"
    }
  ],
  "quality": {
    "status": "VALID|PARTIAL|UNKNOWN|ABSTAIN|REJECTED",
    "confidence": "numeric-or-null",
    "uncertainty": {},
    "warnings": []
  }
}
~~~

The example is illustrative, not a JSON Schema or a claim that every field is available. Actual schemas must define types, ranges, nullability, enumerations, and validation rules before implementation.

## 4. Canonical algorithm result

~~~json
{
  "schema": "canonical-feature-result",
  "schema_version": "0.1.0",
  "record_id": "same-input-record-id",
  "feature_id": "module.feature.name",
  "algorithm": {
    "algorithm_id": "algorithm-name",
    "algorithm_version": "pinned-version",
    "artifact_digest": "sha256-or-null",
    "config_ref": "immutable-config-reference"
  },
  "output": {
    "values": {},
    "class_scores": {},
    "units": {}
  },
  "decision": {
    "status": "PREDICTED|ABSTAINED|FAILED|NOT_RUN",
    "selected_label": "label-or-null",
    "confidence": "numeric-or-null",
    "uncertainty": {},
    "reason": "explicit-reason-or-null"
  },
  "provenance": {
    "input_record_digest": "digest",
    "adapter_version": "version",
    "runtime": "declared-runtime",
    "seed": "integer-or-null"
  }
}
~~~

## 5. Training and evaluation separation

- Inputs/features and targets/labels must be stored separately. Never expose target fields to an inference adapter unless the task explicitly requires them.
- Split by the highest relevant dependency group (source, subject, session, match, recording, or event family), not by row alone.
- Preserve group IDs and split provenance through every adapter.
- Unknown, ambiguous, missing, or rejected labels are not silently converted into negative labels.
- Fit normalization, vocabulary, feature selection, calibration, and other learned transforms on training data only; apply frozen transforms to validation/test.
- Pin dataset snapshot, schema version, code revision, algorithm revision, hyperparameters, random seed, runtime, and raw result files.
- Compare a simple deterministic baseline before claiming an algorithmic improvement.
- Report task-appropriate metrics, calibration/uncertainty, abstention coverage, failure cases, and confidence intervals where meaningful. Do not optimize one metric while concealing leakage or class imbalance.
- Synthetic data validates mechanics, not real-world predictive performance.

## 6. Compatibility and translation rules

- Every adapter declares accepted schema versions and explicit mapping rules.
- Unknown source fields are retained only as opaque evidence or safely ignored; they are not guessed into canonical fields.
- Unit conversion, categorical mapping, timestamp conversion, and lossy transformations must be explicit, versioned, and testable.
- Preserve original source evidence separately from normalized values.
- Unsupported or malformed input returns a structured ABSTAIN/REJECTED result, never fabricated defaults.
- Schema evolution is additive where possible. Breaking changes require a new major schema version and a migration map.
- A feature may emit multiple canonical records only when each has stable identity and a declared semantic purpose.

## 7. Acceptance gates for each feature

A feature is not complete until:
1. Its scope and semantics are documented.
2. Input/output schemas are machine-validatable.
3. Positive, negative, missing, malformed, unknown, and boundary cases are covered.
4. Provenance and source-to-output traceability are retained.
5. Determinism/reproducibility is checked where applicable.
6. No unintended information leaks into labels, splits, or algorithm inputs.
7. The adapter does not change domain meaning or safety authority.
8. Raw test results and exact versions are recorded.
9. Any Colab/local execution is evidenced by the actual runtime, hardware, dependencies, dataset snapshot, command/notebook, and outputs.
10. Unverified, synthetic, external, and empirical claims remain explicitly distinct.

## 8. Google Colab execution policy

Colab is the preferred hosted experiment environment when the user-authorized PC/browser controller or a direct authorized Colab session is actually connected. Do not claim access based on a remembered setup, open browser expectation, or prior plan.

Before execution, verify:
- The connected computer/browser context is available.
- The intended Colab notebook and runtime are identifiable.
- The user-authorized Drive/GitHub artifact inputs are the exact intended versions.
- Runtime type, accelerator, Python, framework, dependencies, and available memory are inspected.
- No package install, data download, notebook execution, Drive write, or remote action is performed outside the authorized scope.

If the controller/session is unavailable, continue with schema design, notebook preparation, deterministic local/static checks, and explicit COLAB_EXECUTION=BLOCKED_NO_CONNECTED_CONTROLLER. Never fabricate runtime/GPU results. Do not ask the user to run local commands when the user has said they cannot.

## 9. Current first implementation target

The first target is the **Canonical Feature I/O Contract and translation adapter** itself. Keep this as one feature. Define and validate its smallest versioned schema and one representative adapter before applying it to every module. Do not simultaneously implement unrelated gameplay, device, or model features.

## 10. Evidence and status vocabulary

Use VERIFIED, USER_REPORTED, INFERRED, NOT_RUN, and BLOCKED for evidence status. Use DEFINITION, DERIVATION, OBSERVATION, SIMULATION, EMPIRICAL, and EXTERNAL for claim class. Proposed schemas are definitions/design artifacts, not validated implementations. Colab training is not empirical validation until exact run evidence and evaluation are retained.
