# CANONICAL-FEATURE-IO-001 — Stage 3 formal decomposition

**Run/cycle/turn:** Run 2 / Global Cycle 103 / Overwatch Module Cycle 102 / Turn 4  
**Stage:** 3 of 9 — Mathematical decomposition  
**Status:** DESIGN / DERIVATION ONLY; no implementation or tests  
**Prior boundary:** Stage 2 claim OW2-KNOW-019 separates the optional Croissant dataset manifest from the project-owned per-record feature/result contracts.

## 1. Contract objects and types

Let a dataset manifest be
`M = (D, V_M, R, F, S_M, P_M)`, where:

- `D` is a stable dataset identifier and `V_M` its manifest/specification version;
- `R` is the declared resource/record-set inventory;
- `F` is the typed field dictionary, including stable field IDs and semantic types;
- `S_M` is optional dataset-level split metadata;
- `P_M` is supplied provenance and usage-policy metadata.

`M` describes a dataset collection. It is not itself a model input tensor, a per-record observation, or a prediction.

For record (i), define the canonical feature instance:
`C_i = (I_i, V_C, f_i, X_i, Y_i, E_i, G_i, S_i, T_i, Q_i)`, where:

- `I_i`: stable record/observation identity;
- `V_C`: canonical schema version; `f_i`: feature ID and feature version;
- `X_i`: normalized input-feature values with declared type, shape, dtype, and units;
- `Y_i`: optional target/label channel, with explicit status and source;
- `E_i`: source evidence and original source values/references;
- `G_i`: dependency-group identities (source, subject, session, match, recording, event family, etc.);
- `S_i`: split assignment plus assignment provenance, or UNASSIGNED;
- `T_i`: ordered, versioned transformation history;
- `Q_i`: validity, missingness, uncertainty, warnings, and abstention/rejection state.

The dataset manifest may reference records and describe fields/splits; it does not override the canonical record's explicit field mapping or erase record-level provenance.

## 2. Four distinct transformations

### 2.1 Manifest mapping

`A_M: (M, raw_i) -> (field_map_i, evidence_i, status_i)`

The mapping is defined by stable manifest Field IDs and declared semantic types, not by approximate field-name similarity. Missing, dangling, ambiguous, unsupported-version, or type-incompatible mappings produce explicit rejection/abstention.

### 2.2 Canonical normalization

`N_f: (raw_i, A_M, config_N) -> C_i`

`N_f` is feature-specific and versioned. It preserves original evidence separately from normalized values. Unit, coordinate, timestamp, dtype, and shape changes require named/versioned transforms. It may not fabricate unavailable values or convert UNKNOWN/MISSING labels into negative labels.

### 2.3 Algorithm projection

For algorithm adapter (a), define an explicit allowlist (L_a) over canonical input fields and a deterministic projection:
`P_a(C_i) = encode_a(select_La(X_i), config_a)`.

The model-facing payload is derived from `X_i`, not by serializing the entire `C_i`. Record identity, evidence, group/split metadata, and targets may travel in a separate audit envelope where needed, but must not silently become model features. The training interface may expose `Y_i` separately as `(P_a(C_i), Y_i)`; the inference interface exposes only `P_a(C_i)`.

### 2.4 Canonical result

`R_i = (I_i, H_i, A_i, O_i, D_i, U_i, Z_i)`, where:

- `I_i` is the input-record digest and schema/feature version;
- `H_i` identifies the algorithm, algorithm version, adapter version, and configuration digest;
- `A_i` identifies the runtime and seed/determinism declaration;
- `O_i` contains typed output values and units;
- `D_i` contains PREDICTED / ABSTAINED / FAILED / NOT_RUN and any selected decision;
- `U_i` contains confidence/uncertainty and warnings;
- `Z_i` is result provenance.

A result is not a mutation of the input record. It is a separately versioned object linked to the exact input and execution configuration.

## 3. Required invariants

### I-1 — Target noninterference

For any two canonical records (C,C') with identical schema/feature versions and identical allowlisted input values, but arbitrary differences in target/label fields:
`P_a(C) = P_a(C')`.

This is a structural invariant, not a statistical correlation test. It should be checked by metamorphic tests after implementation. A target-only edit must not change serialized inference input, tensor values, or inference adapter behavior. Training labels are supplied through a separate typed channel.

### I-2 — Split/dependency closure

Construct an undirected dependency graph (G=(V,E)), where each vertex is a record and an edge connects two records that share any declared leakage dependency (e.g. same recording, match, session, subject, or source family). All vertices in each connected component must have one split assignment:
`u ~_G v  =>  split(u) = split(v)`.

This connected-component formulation prevents transitive leakage where A shares a session with B and B shares a recording family with C. If dependency identity is unknown or incomplete, split independence is NOT_CERTIFIED; records remain UNASSIGNED/quarantined or are conservatively grouped. A manifest split label alone does not prove group-disjointness.

### I-3 — Train-only learned transforms

For learned transform parameters (	heta):
`theta = fit({P_a(C_i) : split(i) = TRAIN})`.

Validation/test data may be passed only to the frozen transform:
`Z_i = transform_theta(P_a(C_i))`.

No validation/test record may influence fitted normalization statistics, imputation, feature selection, vocabulary, calibration, or model selection. This follows the official scikit-learn guidance to split before preprocessing, never fit on test data, and apply the training-fitted transform consistently to later partitions. It is a general design constraint; this project has not yet implemented a pipeline.

### I-4 — Mapping/type preservation

Every projected field has a declared source Field ID, canonical field ID, semantic type, dtype, shape, and unit. Conversion is a named/versioned operation. Unsupported or lossy conversion is rejected/abstained rather than silently coerced.

### I-5 — Provenance and result linkage

Each canonical record traces to source evidence and transform history. Each result references the canonical input digest and exact algorithm/adapter/config/runtime identity. Digest serialization must be canonical and versioned before digest equality can be relied upon.

### I-6 — Unknown-state preservation

UNKNOWN, MISSING, AMBIGUOUS, REJECTED, and NOT_APPLICABLE remain distinct. An unknown field is not a default value, a negative label, or evidence of absence.

### I-7 — Determinism declaration

For a fixed canonical input, adapter version, algorithm/configuration, runtime, and seed, deterministic fields must reproduce. If an algorithm is intentionally nondeterministic, the result must declare that and preserve the seed/RNG policy; do not claim bitwise reproducibility without an exact runtime guarantee.

## 4. Contract boundaries and non-goals

- Croissant (if used) is the outer dataset-manifest boundary.
- The canonical feature instance is the project-owned per-observation interchange record.
- The algorithm-input projection is a minimal, explicit, algorithm-specific view.
- The training target channel is separate from inference input.
- The canonical result is a separate immutable output record.
- No universal model tensor format, model quality, permission, or Overwatch semantic truth is established here.
- No production middleware hop is mandated; an offline/direct adapter is preferred unless evidence justifies runtime translation.

## 5. Testable acceptance conditions for later stages

1. Unsupported manifest/schema versions fail explicitly.
2. Missing, dangling, ambiguous, or semantically incompatible Field-ID mappings fail closed.
3. One synthetic raw observation maps to one canonical record while preserving source evidence.
4. Target-only mutation leaves inference projection byte-for-byte unchanged under a pinned canonical serializer.
5. Training labels are available only through the separate training interface.
6. All connected components of the dependency graph are split-homogeneous; unknown dependency identity cannot be marked leakage-safe.
7. Learned transforms are fitted only on TRAIN and reused unchanged on VALIDATION/TEST.
8. Units, time, coordinates, dtype, and shape are preserved or transformed by named/versioned rules.
9. Unknown/missing/ambiguous labels remain distinct and never become negative by default.
10. Repeated deterministic adapter calls produce equal projections and deterministic result fields.
11. Result records bind to input digest and algorithm/adapter/config/runtime metadata.
12. Unsupported or malformed input yields structured ABSTAINED/FAILED, never fabricated defaults.

## 6. Evidence and limits

- **External:** scikit-learn, *Common pitfalls and recommended practices*, Sections 12.1–12.3, official documentation. It states that preprocessing must be consistent across train/test/production, that data should be split before preprocessing, and that learned transforms must not be fitted on test data. It also documents reproducibility subtleties around random-state handling.
- **External:** Akhtar et al., *Croissant: A Metadata Format for ML-Ready Datasets*, NeurIPS 2024 Datasets and Benchmarks Track; Croissant 1.1 specification. Used only for the outer manifest boundary.
- **Derivation:** I-1 through I-7 and the typed four-contract decomposition are project design requirements derived from the above sources and the existing canonical I/O standard.
- **Not established:** machine-valid schema, implementation correctness, target noninterference in code, leakage-safe real dataset, model performance, Colab execution, GPU availability, or Overwatch transfer.
- **Execution:** no implementation, tests, CI, benchmark, data download/ingestion, training, Colab, GPU, Windows, live provider/game/account/network, bridge, device, or actuation.
- **Status:** OW2-KNOW-020 recorded; ADAPT-OW2-025 proposed; neither promoted.

## 7. Next stage

Stage 4 — adversarial review of this formal contract: construct counterexamples for target leakage, transitive group leakage, manifest/record disagreement, lossy type/unit mapping, missing dependency identity, and nondeterministic result metadata. No implementation or tests until the next stage's explicit scope and gates are reviewed.
