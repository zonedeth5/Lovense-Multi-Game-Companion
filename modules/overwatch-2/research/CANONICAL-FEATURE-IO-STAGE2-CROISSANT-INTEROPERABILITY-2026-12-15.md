# CANONICAL-FEATURE-IO-001 — Stage 2 Orthogonal Research

**Run:** 2 / Global Cycle 102 / Overwatch Module Cycle 101 / Turn 3  
**Stage:** 2 of 9 — Orthogonal concept research  
**Status:** RESEARCH_COMPLETE; DESIGN_DERIVATION_ONLY; NO_IMPLEMENTATION; NO_TESTS; NO_PROMOTION

## 1. Source inspected

### Full-text research paper
- **Title:** “Croissant: A Metadata Format for ML-Ready Datasets”
- **Authors:** Mubashara Akhtar, Omar Benjelloun, Costanza Conforti, Luca Foschini, Pieter Gijsbers, Joan Giner-Miguelez, Sujata Goswami, Nitisha Jain, Michalis Karamousadakis, Satyapriya Krishna, Michael Kuchnik, Sylvain Lesage, Quentin Lhoest, Pierre Marcenac, Manil Maskey, Peter Mattson, Luis Oala, Hamidah Oderinwale, Pierre Ruyssen, Tim Santos, Rajat Shinde, Elena Simperl, Arjun Suresh, Goeffry Thomas, Slava Tykhonov, Joaquin Vanschoren, Susheel Varma, Jos van der Velde, Steffen Vogler, Carole-Jean Wu, and Luyao Zhang.
- **Version/provenance:** arXiv:2403.19546, submitted 2024-03-28; published in *Advances in Neural Information Processing Systems 37 (NeurIPS 2024), Datasets and Benchmarks Track*.
- **Full text:** https://papers.neurips.cc/paper_files/paper/2024/file/9547b09b722f2948ff3ddb5d86002bc0-Paper-Datasets_and_Benchmarks_Track.pdf
- **DOI:** 10.52202/079017-2610
- **Method/evaluation:** Introduces a shared dataset metadata vocabulary and describes its layers, integrations, and a preliminary practitioner usability study. The study involved 10 datasets across language, vision, audio, and multimodal categories; nine volunteers; and 30 metadata annotations. It evaluates metadata consistency, completeness, conciseness, readability, and understandability.
- **Publication status:** NeurIPS 2024 Datasets and Benchmarks Track publication, not merely an arXiv-only claim.

### Current standard inspected
- **Croissant Format Specification 1.1**, published 2026-01-29: https://docs.mlcommons.org/croissant/docs/croissant-spec-1.1.html
- The 1.1 specification identifies a versioned conformance URI and defines dataset metadata, resources, RecordSets, Fields, data types, references, splits, labels, and provenance.
- MLCommons' 2026-02-12 overview describes Croissant 1.1 additions including W3C PROV-O lineage, external vocabulary linking, DUO/ODRL usage-policy descriptions, and expanded data modeling: https://mlcommons.org/2026/02/croissant-1-1-standard/

## 2. Findings supported by the source

1. **Interoperability is achieved by separating resource description from record structure and semantics.** The paper describes dataset metadata, resource, structure, and semantic layers. RecordSets and Fields provide a common description over heterogeneous underlying formats without requiring the source data to be rewritten.
2. **Field-level structure is explicit.** The specification supports typed Fields, nested subfields, references between Fields/RecordSets, source extraction and transformations, and array shape/type declarations. This provides a useful vocabulary for describing mappings, but does not define this project's algorithm-specific tensor or inference API.
3. **Labels and splits are representable as ML semantics.** Croissant defines `cr:Label` and `cr:Split`. Those declarations describe label and split meaning; they do not by themselves prove label truth, enforce group-disjoint splitting, or prevent a training target from entering an inference input.
4. **Provenance can be machine-actionable.** Croissant 1.1 adopts PROV-O relationships such as `prov:wasDerivedFrom`, `prov:wasGeneratedBy`, and `prov:wasAttributedTo`, with provenance attachable at dataset, resource, RecordSet, and Field levels.
5. **Usage constraints can be described separately from technical schema.** The 1.1 ecosystem links usage conditions to standards such as DUO and ODRL. A metadata declaration is not, by itself, proof that a particular use is authorized; the consuming workflow still needs a policy decision.

## 3. Project-specific derivation

**Primary result:** Treat Croissant 1.1 as an optional *outer dataset-manifest/interchange layer*, not as a replacement for the project's *inner canonical feature record* or *canonical algorithm-result record*.

Recommended separation:

- **Dataset manifest:** Croissant 1.1 describes dataset identity/version, source resources, checksums, RecordSets, typed Fields, split vocabulary, semantic annotations, provenance, and usage-policy references.
- **Canonical feature instance:** the project-owned, versioned record carries one feature observation and its stable identity, normalized values, units, source evidence, transform history, uncertainty/quality state, group lineage, and a distinct target/label section.
- **Algorithm input projection:** a versioned, explicit allowlist maps only approved canonical input fields into one algorithm's tensors/arrays/tokens/typed objects. It must not serialize the entire canonical record by default.
- **Canonical result:** the algorithm adapter emits a separate versioned result record linked to the input record digest and recording algorithm/adapter/config identity, output values, units, uncertainty/confidence, and PREDICTED/ABSTAINED/FAILED/NOT_RUN status.

This layered design avoids two opposite errors: inventing a new dataset-catalog vocabulary when a maintained standard exists, and forcing dataset metadata to act as a model's runtime input/result contract.

### Required constraints derived for this project

- Dataset-level conformance and feature-record schema versions must be explicit and independently versioned.
- Croissant Field IDs and semantic types must map through a declared adapter table; no field may be guessed from a similar name.
- Source evidence and original values remain available independently of normalized values.
- Targets/labels remain a distinct channel. A target-only change must not change the inference-input projection. Training code may consume targets only through a separately declared training interface.
- Split labels and dependency-group IDs remain separate. A group/session/recording/source family must not cross train/validation/test splits when it is a leakage dependency.
- PROV-O lineage and project transform history must retain the source entity, transformation activity/version, and responsible agent where known.
- Units, coordinate systems, timestamps, array shape/dtype, and conversions must be explicit. Unsupported or mixed units/coordinates produce structured rejection or abstention, not silent coercion.
- Unknown fields may be preserved as opaque source evidence or ignored by an allowlist; they must never be silently promoted to canonical semantics.
- The algorithm adapter must be deterministic for a fixed input, adapter version, algorithm/configuration, and seed where determinism is expected.
- Canonical results must reference the exact canonical input record/version and algorithm/adapter identity.

## 4. Testable requirements for later stages

These are design requirements only; no tests were created or executed in this research stage.

1. Validate a minimal Croissant 1.1 dataset manifest and reject an unsupported `conformsTo` version explicitly.
2. Resolve every mapped Field ID and reference; dangling or ambiguous mappings fail closed.
3. Map one synthetic source record into one canonical feature record with stable IDs and preserved source evidence.
4. Verify that changing a target/label does not change the inference-input projection.
5. Verify that the training projection exposes targets only through its separately declared channel.
6. Verify that source/session/group IDs remain attached and no declared leakage group crosses splits.
7. Verify that unit/time/coordinate conversion occurs only through a named, versioned transform; unsupported conversions abstain.
8. Verify that unknown source fields are not guessed into canonical fields.
9. Verify that repeated adapter execution under a fixed configuration produces the same canonical input projection and deterministic result fields where promised.
10. Verify that the canonical result links to the input digest, adapter version, algorithm version, configuration, and declared runtime.
11. Verify that multidimensional feature values retain dtype, shape, and semantic type.
12. Verify that missing, ambiguous, or rejected targets remain explicit and are not converted into negative labels.

## 5. Limitations, alternatives, and falsifiers

- Croissant is a dataset metadata/structure/semantics standard. It does not define this project's complete per-record feature schema, training/inference API boundary, algorithm result schema, model quality, or Overwatch event semantics.
- The paper's evaluation is a preliminary metadata usability study on 10 datasets with nine volunteers. It is not a controlled benchmark of model accuracy, target leakage prevention, all framework integrations, or this project's adapter behavior.
- Croissant 1.1's provenance and usage-policy capabilities improve machine readability; they do not authenticate the truth of supplied metadata or grant permission to use a dataset.
- A generic canonical record may still over-generalize. A typed feature-specific extension or direct offline adapter may be preferable if a representative feature cannot be mapped without loss or meaningless null fields.
- **Falsifiers:** the proposed outer-manifest/inner-record separation duplicates or contradicts authoritative metadata; the chosen representative feature cannot be mapped without loss; target and inference projections cannot be separated; group/split lineage cannot be preserved; or the adapter requires an unnecessary runtime hop with measurable cost and no compensating benefit.

## 6. Evidence classification and disposition

- **Evidence class:** EXTERNAL + DERIVATION; static research review.
- **Verified:** Full NeurIPS paper text and current Croissant 1.1 specification/overview inspected.
- **Not verified:** Any project schema, adapter, Croissant parser, Colab runtime, GPU, dataset ingestion, training, model performance, or empirical Overwatch transfer.
- **No implementation/tests/CI/benchmark:** NOT_RUN.
- **Colab:** BLOCKED_NO_CONNECTED_CONTROLLER; no connected PC/browser/Colab context, runtime, GPU query, Drive write, or notebook execution.
- **Rights/policy:** No dataset or media acquired; no use permission inferred.
- **Knowledge:** OW2-KNOW-019; UNPROMOTED.
- **Adaptation:** ADAPT-OW2-024; PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- **Next:** Stage 3 — formally decompose the two-level dataset-manifest / canonical-record / algorithm-projection / result contract, including target noninterference and group-split invariants. No implementation in Stage 3.
