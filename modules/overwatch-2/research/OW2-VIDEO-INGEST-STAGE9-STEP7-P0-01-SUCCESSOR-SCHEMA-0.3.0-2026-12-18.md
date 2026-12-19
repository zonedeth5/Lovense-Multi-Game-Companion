# OW2 Video Ingestion — Stage 9 Step 7 P0-01 Successor Draft 0.3.0

**Task:** TASK-OW2-VIDEO-INGEST-001  
**Run/counters:** Run 7 / Global Cycle 190 / Overwatch Module Cycle 189; preserve root counters and manual continuation sequence.  
**Disposition:** DRAFT / NOT_CANONICAL / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.  
**Scope:** Reconcile preserved Candidate A and Candidate B into a versioned successor schema, metric registry and conformance packet. Static repository work only.

## 1. Exact inputs preserved

| Input | Path | Blob |
|---|---|---|
| Candidate A schema 0.2.0 | `modules/overwatch-2/video-ingestion/OW2_VIDEO_INGEST_MANIFEST_SCHEMA_DRAFT_0.2.0.schema.json` | `e7c1b61705f60ffdcb3a3aa52e114cdbb46f8fe5` |
| Candidate A vectors | `modules/overwatch-2/video-ingestion/OW2_P0_01_CONFORMANCE_VECTORS_0.2.0.json` | `8e31a4d38de6ea2148ccb36bb2b404239c2123d3` |
| Candidate B schema v0.2 | `modules/overwatch-2/video-ingestion/OW2-VIDEO-INGEST-SCHEMA-v0.2.json` | `bda214f60636f81d4b7c193ab1007d55677ace4a` |
| Candidate B vectors v0.2 | `modules/overwatch-2/video-ingestion/OW2-VIDEO-INGEST-P01-CONFORMANCE-VECTORS-v0.2.json` | `ef80f5755bb782d716e8b20739570acdcbebbf64` |
| Candidate reconciliation | `modules/overwatch-2/video-ingestion/OW2-VIDEO-INGEST-P0-01-PARALLEL-CANDIDATE-RECONCILIATION-2026-12-18.md` | `e953d18a499a5a98e0a4de2fdee8a57d9a68741c` |

Neither original candidate was overwritten, deleted, merged in place, or promoted.

## 2. Successor artifacts

| Artifact | Path | Status |
|---|---|---|
| Reconciled schema 0.3.0 | `modules/overwatch-2/video-ingestion/OW2_VIDEO_INGEST_MANIFEST_SCHEMA_DRAFT_0.3.0.schema.json` | DRAFT; blob `7cd561692356e630d0e6c8ac2abfa0049124a735`; JSON parse PASS |
| Metric registry v1.0.0 | `modules/overwatch-2/video-ingestion/OW2_VIDEO_METRIC_REGISTRY_v1.0.0.json` | DRAFT; blob `36ace79207674f2161db775785b70068cc798e14`; 25 named metrics; JSON parse PASS |
| Conformance packet 0.3.0 | `modules/overwatch-2/video-ingestion/OW2_P0_01_CONFORMANCE_VECTORS_0.3.0.json` | DRAFT; blob `f228eced3680887ca715f88234c5d8697ce1f9d2`; 36 original IDs preserved exactly once; JSON parse PASS |

Version convention: semantic string `0.3.0` for the manifest schema; the Candidate B integer `2` is retained only in the preserved source candidate. Metric registry revision is `OW2-VIDEO-METRIC-REGISTRY-v1.0.0`.

## 3. Candidate A/B adversarial crosswalk

| Finding | Successor treatment | Residual responsibility |
|---|---|---|
| A-01 parent lineage and creation time | Required envelope parent-reference array and `created_at_utc`; SourceReference is the only zero-parent root | Parent cardinality, role/type compatibility and exact revision resolution remain semantic |
| A-02 opaque parent strings | Typed reference object with relation, record type and identity state | Resolve computed/NOT_COMPUTED references against immutable records; provisional identities defer |
| A-03 missing lifecycle records | All 11 types retained, including MediaObjectRevision and WorkerObservation | Authorized acquisition remains a separate hard gate; no media bytes used |
| A-04 missing Job idempotency | Required `idempotency_key` retained from Candidate B | Conflict detection across equivalent job inputs is semantic |
| A-05 incomplete frame conditionals | Dedicated closed frame-row schema; typed PTS/DTS and packet-index state; keyframe and segment/tie ordinals; ELIGIBLE/QUARANTINED conditionals | Uniqueness, ordering, contiguous ordinals, segment boundaries and equal-PTS group integrity are semantic |
| A-06 open nested objects | Closed frame, metric uncertainty, authority, interval, annotation, evidence-span and validation-error structures; metric names restricted to registry | Parser duplicate-key detection must happen before ordinary object materialization |
| A-07 estimate uncertainty | ESTIMATED requires estimator revision and typed uncertainty; non-estimated origins reject estimate-only fields | Metric-specific ranges, unit compatibility and dependency propagation are semantic |
| A-08 incomplete annotation | Event type/family, typed nominal/uncertainty intervals, clock, evidence spans, confidence, review/adjudication, method/reviewer and abstention state | Cross-chunk event identity, evidence sufficiency and state-promotion rules are semantic |
| A-09 merged P01-26 cases | P01-26 retained; subcases P01-26a unknown schema version and P01-26b duplicate serialized key have separate codes | Duplicate-key detection is parser-boundary behavior, not JSON Schema behavior |
| A-10 decoder self-oracle | P01-01 and P01-02 now carry independent expected frame-order/PTS/packet-index oracle specifications | Oracle fixture generation and independent decoder comparison are NOT_RUN |

Candidate A's richer non-binary outcomes are preserved at check level: `ACCEPT_AS_UNDEFINED`, `ACCEPT_AS_ORDER_UNRESOLVED`, `DEFER_PUBLICATION`, `ACCEPT_AS_UNAVAILABLE`, and `ACCEPT_DEDUPLICATED`. Overall ValidationResult remains PASS/FAIL/DEFERRED/NOT_RUN; a deferred check cannot be counted as pass.

## 4. Typed metric registry

The registry contains 25 names covering source duration, frame eligibility/quarantine, PTS groups/discontinuities, chunk counts/duration/overrun, decode/processing time and throughput, memory/queue/idle/load balance, required-event coverage, frames per interval, annotation yield, and timestamp/semantic uncertainty.

Each entry specifies unit, value kind, domain and definition. All use the closed P0-03 unavailable-reason vocabulary. Derived dependencies are explicitly named for throughput, media/wall ratio, load imbalance, event coverage and annotation yield. Zero denominator maps to UNAVAILABLE/ZERO_DENOMINATOR; unavailable dependencies propagate as UNAVAILABLE/DEPENDENCY_UNAVAILABLE. No epsilon substitution.

## 5. Branch reconciliation snapshot

Fresh compare calls used `community-development` as the base for candidate branches. Counts are directional and must be recomputed before any adoption:

| Candidate branch | Candidate ahead of community | Candidate behind community | Scope/disposition |
|---|---:|---:|---|
| `main` | 7 | 2,835 | Divergent stable baseline; no merge |
| `feature/shared-media-toolchain` | 27 | 155 | PowerShell dependency manager candidate A; no install/selection |
| `feature/encoding-dependency-manager` | 5 | 155 | Competing dependency manager candidate B; no install/selection |
| `work/ow2-offline-replay-event-id-boundary` | 5 | 613 | Offline replay comparator/tests; downstream candidate only |
| `research/signal-fusion-pixel-mapping` | 71 | 2,513 | Synthetic/math claim ownership remains separate |
| `ow2-src-005-stage9-review-2026-12-16` | 0 | 1,208 | Stale relative to current community base |

The main/community comparison direction corrects the prior stale count: with main as base and community as head, community is 2,851 ahead and main 7 ahead. No branch merge or cherry-pick occurred. These branch deltas do not establish code/test acceptance.

## 6. Remaining semantic-validator requirements

1. Enforce parent relation/type compatibility and exact immutable parent resolution.
2. Enforce decoder-output index uniqueness/order, frame-table digest/count reconciliation and independent oracle equality.
3. Enforce PTS segment rules, eligible ordinal contiguity and segment-scoped equal-PTS grouping.
4. Enforce exact disjoint ownership union only for complete maps; context references never own.
5. Enforce rational reduction, int64 bounds, metric-specific ranges/units, estimate dependencies and zero-denominator missingness.
6. Enforce observed/inferred annotation evidence, clock mapping, interval ordering/uncertainty, cross-chunk event identity and append-only adjudication.
7. Enforce immutable attempts, retry ancestry and Job idempotency conflicts.
8. Enforce publication visibility only after a selected P0-04 durability profile and verified commit protocol. P0-04 remains OPEN.

## 7. Verification and evidence boundary

- Exact GitHub fetchback: PASS for all three successor artifacts.
- JSON syntax parsing: PASS on exact fetched-back contents; this is not JSON Schema validation.
- JSON Schema engine: NOT_RUN.
- Semantic validator: NOT_IMPLEMENTED / NOT_RUN.
- 36 conformance vectors: NOT_EXECUTED.
- Independent oracle fixtures: specified only; NOT_GENERATED / NOT_RUN.
- Cross-language OW2-CID-CBOR-1 conformance: NOT_RUN; computed IDs remain gated.
- Tests, compile, CI, benchmark, simulation, media acquisition, media-byte access, playback, annotation adjudication, training and empirical validation: NOT_RUN.
- P0-04 publication durability: OPEN.
- OW2-BLK-006: ACTIVE; rights UNKNOWN/DEFERRED.

**Evidence class:** STATIC_REPOSITORY_REVIEW + DERIVATION + DEFINITION.  
**New scientific claims:** NO_NEW_CLAIM / NO_NEW_CLAIM. No external literature search or experiment was conducted in this bounded schema task.  
**Process memory:** NO_NEW_MEMORY_CHANGE.  
**Architecture:** no runtime worker, service, queue, decoder, storage system, media copy or pipeline hop added; runtime overhead NOT_MEASURED.

**Next bounded action:** perform a second adversarial static pass over schema 0.3.0, metric registry v1.0.0 and all 36 vector descriptors, focusing on JSON Schema Draft 2020-12 correctness and schema/semantic-validator responsibility boundaries. Do not implement a validator or access media in that pass.
