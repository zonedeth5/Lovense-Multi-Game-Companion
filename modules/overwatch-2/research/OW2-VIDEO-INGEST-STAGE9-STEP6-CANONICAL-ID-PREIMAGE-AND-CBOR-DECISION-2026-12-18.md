
# Overwatch Video Ingestion — Stage 9 Step 6: Canonical ID Preimage Grammar and Deterministic Serialization Decision

**Execution:** Run 7 / Global Cycle 190 / Overwatch Module Cycle 189 / Turn 1  
**Task:** TASK-OW2-VIDEO-INGEST-001  
**Pointer:** OW2-PTR-TASK-OW2-VIDEO-INGEST-001  
**Branch:** community-development  
**Opening HEAD:** 762f24ed95a214b08611ab6224e0a59250fde964  
**Disposition:** DESIGN DECISION RECORDED; IMPLEMENTATION AND CONFORMANCE NOT RUN

## 1. Bounded objective

Define the canonical ID preimage grammar and choose a deterministic serialization basis. This turn does not implement the encoder, emit production IDs, select a storage/publication platform, change chunking/decoder policy, access media bytes, or close P0-04.

## 2. Turn-open governance and preflight

- Constitution v1.3: blob 30997c74d967e44928452b6bff6d5010cd786617; full text read.
- Atomic Read Map: blob 8280562c112a334d11b6c8851144dc39125581b1; full text read.
- MOD-OW2 governance v1.2: blob 3984cc159aaea8a3ab611ddd9430af71b95c8cf2; full text read.
- Shared Agent Knowledge: blob c8aba16a6d7df6a696fcc8570f11f5d168a7f192; full text read.
- Agent Instructions: blob dfc6b294fc65bcae9cca7a5becc33f7a066d4172; current 143-line document read.
- Queue: blob bac8fdb04828790464f8a04f913d9aac2f8e50dc.
- Checklist: blob e635a887c806afa0e387523902990bb933e1cea1.
- Formal Definitions Register: blob f78a6f009e1d38bc5cf3a0a1b5686c866f96236f; 519 lines inspected.
- Candidate catalog: blob e246e4aea8e3b41ba9741242b45ac0f674df992e.
- Blocker register: blob 09aca0f4fff1e8bf757bdbbcc3bb1b4706a249f5.
- Pointer registry: blob 7ca19b75f6baf1c14d9d508316f4be522213b125.
- Opening branch HEAD before sign-in: 5145e69f0c70e4a865deb72cc1787caed09b6c0f.
- Sign-in append commit: 762f24ed95a214b08611ab6224e0a59250fde964; register fetchback PASS.

**Issue preflight:** PROCEED_WITH_LIMITS for repository-only static design and full-text literature intake. OW2-BLK-006 remains ACTIVE and continues to block rights-dependent media acquisition, annotation truth, real-data training/transfer, production and live use. No blocker status changed.

## 3. Canonical ID decision

### 3.1 Selected profile

Select **OW2-CID-CBOR-1**, based on RFC 8949 Section 4.2.1 Core Deterministic Encoding Requirements.

The exact ID text form is:

    sha256:<64 lowercase hexadecimal characters>

The digest is the full SHA-256 output; no truncation is allowed.

The preimage envelope is a typed map containing exactly:

    domain = org.lovense.ow2.video-ingest.id
    id_profile = OW2-CID-CBOR-1
    entity_type = closed entity-type value
    schema_version = positive integer
    identity = entity-specific identity map

The ID function is:

    ID = "sha256:" || lowercase_hex(SHA-256(CBOR_core_deterministic(preimage)))

This is a design selection, not an implementation or conformance result.

### 3.2 Deterministic CBOR profile subset

Use RFC 8949 §4.2.1, not the older length-first ordering described in §4.2.3.

- Map keys are text strings only; duplicate keys are invalid.
- Sort map keys by bytewise lexicographic order of their deterministic encoded key bytes.
- Use definite-length maps, arrays, byte strings and text strings.
- Use preferred shortest integer and length encodings.
- Restrict identity integers to signed 64-bit values.
- Encode rational values as [numerator, denominator], denominator positive and fraction reduced by gcd.
- Allowed values: maps, arrays, byte strings, valid UTF-8 ASCII text, and signed 64-bit integers.
- Reject floats, NaN, infinities, null, undefined, tags, indefinite-length items, duplicate keys, mixed-type map keys and out-of-range integers.
- Ordered arrays retain order. Set-like arrays sort by deterministic encoded item bytes and reject duplicates.
- Every required identity field must be present. No null, empty-string, zero or placeholder substitution for unknown values.

### 3.3 Why CBOR rather than JCS

RFC 8785 JCS is a valid canonical JSON option, but JSON numeric inputs must fit IEEE-754 binary64 or be represented as strings. Our source PTS, ordinals and rational components should retain exact integer semantics without a second string-number convention. JCS also preserves Unicode strings as-is rather than normalizing them. The proposed CBOR subset provides native integer and byte-string types.

This is a type-safety/interoperability choice, not a measured speed or storage advantage. RFC 8949 requires an application profile to resolve deterministic encoding details, which this amendment now specifies.

### 3.4 Entity identity projections

- **source_reference:** platform namespace, artifact type, canonicalization profile and canonical source identity. For YouTube use the canonical video ID; for replay pages use host namespace and canonical page identity; replay codes require host plus sufficient source context. Do not hash arbitrary URL spelling, title, uploader name or creator reputation.
- **media_content:** SHA-256 of exact authorized bytes. This identifies bytes, not rights or source authority.
- **timestamp_map_revision:** source reference ID, media content digest, stream selector, decoder/toolchain fingerprint, presentation-order policy, normalized rational timebase, ordered frame-table digest, eligibility/quarantine policy version.
- **chunk_plan_revision:** timestamp-map revision ID, chunk algorithm ID/version, exact parameters, primary ownership policy, equal-PTS policy and ordered planned-range digest.
- **chunk_ownership:** chunk-plan revision ID, segment identity, start ordinal and exclusive end ordinal. Context reads do not create ownership.
- **job:** chunk ownership ID, operation, processor build fingerprint, config digest and expected output schema version. The idempotency key is stable across retries.
- **attempt:** job ID, execution ID and monotonically increasing attempt ordinal. Each retry is a separate immutable attempt.
- **result_revision:** attempt ID, output digests, validator revision and result state.
- **annotation_sidecar_revision:** source reference ID, timestamp-map revision ID, annotation schema version, adjudication revision and evidence references.

Child revision IDs bind their exact parent revisions. A changed parent or transform produces a new downstream revision, not a mutation of the old record.

### 3.5 Exclusions and fail-closed rules

The record's own ID is never in its preimage. Stable source identity excludes titles, descriptions, uploader/creator display names, view counts, retrieval time, local paths, worker IDs, run/cycle, host fingerprints and resource metrics. Those belong to metadata or execution records.

If a required identity field is unknown, ambiguous or unsupported by its source adapter, the ID is NOT_COMPUTED. Hashing cannot convert uncertainty into identity.

A digest is not a digital signature, source-authenticity proof, media license, authorization record, or guarantee against collision. On a same-ID/different-preimage conflict, fail closed, preserve both byte sequences, quarantine the conflict and never overwrite.

### 3.6 Reference vector

One local reference-encoding calculation produced:

- CBOR byte length: 187.
- SHA-256: b44f0161e99c24bb57b7fa5952c2f1de120a8aed57aedd29ca9b1c8ca845f07c.
- ID text: sha256:b44f0161e99c24bb57b7fa5952c2f1de120a8aed57aedd29ca9b1c8ca845f07c.

The full byte string is preserved in Amendment A5 of the formal definitions register. This is a review fixture only; it has not been independently reproduced in a second language.

## 4. Adversarial challenge

1. **URL normalization:** generic URL canonicalization can collapse distinct source artifacts or retain tracking variants. The selected design uses platform-specific canonical identity adapters; unsupported identities remain NOT_COMPUTED.
2. **Metadata drift:** title/uploader/date changes must not create a new source artifact identity. Metadata snapshots need separate revision records.
3. **Decoder drift:** changing decoder version, stream selection, presentation-order policy or frame-table digest must change timestamp-map revision identity.
4. **Chunk-policy drift:** changing target duration, equal-PTS grouping, boundary policy or planned ranges must change the chunk-plan revision.
5. **Context overlap:** context reads cannot enter primary ownership preimages or produce duplicate owners.
6. **Unknown fields:** null/default substitution could create false identity collisions; profile rejects null and requires all identity fields.
7. **Integer portability:** all identity integers are bounded to signed 64-bit; values outside that range are rejected pending a versioned successor profile.
8. **Cross-language implementation drift:** different CBOR libraries may implement a different map ordering or accept non-conforming encodings. Golden vectors and malformed-input tests remain mandatory.
9. **Hash collision:** SHA-256 is collision-resistant, not mathematically collision-free. Full digest and preimage readback are required; collision conflicts quarantine rather than overwrite.
10. **Rights conflation:** source ID or content hash never proves acquisition permission.

## 5. Two new full-text arXiv research claims

### OW2-SRC-100 / OW2-KNOW-047 — LoHi

**Paper:** Sixun Dong, Wei Li, Andong Deng, Qi Qian, Victor Zhu, Zhengping Ji and Chen Chen, *Rethinking Long-Video Efficiency: A Joint Allocation Perspective on Frames, Pixels, and Front-End Latency*, arXiv:2610.04318v1, submitted 2026-10-03.  
**Full text:** https://arxiv.org/pdf/2610.04318v1  
**Publication status:** Author project page lists NeurIPS 2026; official proceedings/acceptance independently NOT_CHECKED.

**Research question:** How should frame count, resolution and front-end decoding be jointly budgeted for long-video VLM understanding?

**Method:** Dense low-resolution temporal stream plus sparse high-resolution image stream; selected high-resolution frames are drawn from already decoded low-resolution frame indices. The token constraint is N·τ(r_l) + K·τ(r_h) ≤ B, with N_dec = N in the proposed decomposition. The paper models GOP-dependent decode latency as T_dec ≈ G·t_I + (Σd_k)·t_P.

**Reported result/context:** On Qwen3-VL-4B, LoHi-SemDiv reports 66.81/74.38/45.90 on VideoMME/MLVU/LVBench, +10.60 percentage points average over the native-resolution 16-frame baseline and +5.23 over the strongest prior method at matched token cost. The reported inference table shows decode latency 5.4 s to 3.3 s. A separate 10/30/60-minute decode profile reports a gap up to 7.4× for dense 1-FPS decoding versus a fixed 256-frame candidate pool on 60-minute videos.

**Assumptions/limitations:** Codec/GOP, hardware, frame policy and model determine actual decode cost. Full timestamp-map/ownership construction may need more work than a downstream VLM sampler. Paper benchmarks are not Overwatch and do not establish event recall.

**Alternative explanation:** Gains may derive from the candidate-pool cap and resolution trade-off rather than the full LoHi method.

**Adaptation:** ADAPT-OW2-041 proposes a downstream-only comparison of uniform native-resolution sampling, dense low-resolution sampling and dense-low-resolution plus sparse-high-resolution sampling. Preserve complete timestamp maps and ownership.

**Required telemetry:** candidate frames, GOPs touched, decode wall time, selection/resize/inference wall time, peak memory, required-event interval coverage, frames per interval, OCR/HUD recall and event recall.

**Synthetic/empirical test:** Future authorized, independently adjudicated OW2 corpus; matched model token/frame budgets, decoder, hardware and source revisions. No project test run.

**Falsifier:** Reduced evidence sampling lowers required-event coverage or HUD/OCR recall, or fails to improve event quality at matched resource cost.

**Evidence:** EXTERNAL; full-text inspected; NOT_REPLICATED; transfer NOT_TESTED; UNPROMOTED.

### OW2-SRC-101 / OW2-KNOW-048 — EFS

**Paper:** Wang Chen, Yongdong Luo, Yuhui Zeng, Luojun Lin, Tianyu Xie, Fei Chao, Rongrong Ji and Xiawu Zheng, *Event-Anchored Frame Selection for Effective Long-Video Understanding*, arXiv:2603.00983v1, submitted 2026-03-01.  
**Full text:** https://arxiv.org/pdf/2603.00983v1  
**Publication status:** arXiv preprint; peer-reviewed venue/DOI NOT_VERIFIED.

**Research question:** Can long-video QA select a more representative fixed-budget frame set by using event structure rather than flat temporal sampling?

**Method:** Sample candidates at 1 FPS; use DINOv2 feature similarity to partition visually homogeneous segments; use BLIP2-ITM query relevance to choose an anchor per segment; globally refine anchors with adaptive maximal marginal relevance:
argmax over candidate I_i of [λ·sim(I_i,Q) − (1−λ)·max(sim(I_i,I_j)) over selected I_j].

**Reported result/context:** For LLaVA-Video-7B at 8 input frames, reports +4.7/+4.9/+8.8 points on VideoMME/LongVideoBench/MLVU; at 64 frames, +1.0/+3.3/+2.8. In a separate 16-frame VideoMME setup, overall accuracy improves +3.44 points, with 51.3 s average preprocessing versus 2.97 s LVLM inference on one A800.

**Assumptions/limitations:** Visually homogeneous segments are proxies for semantic events, not human-adjudicated event boundaries. Preprocessing depends on DINOv2 and BLIP2-ITM and can dominate inference cost. Event count and adaptive MMR parameters may not transfer.

**Alternative explanation:** Gains may come from query relevance and redundancy reduction, not correct semantic boundary recovery.

**Adaptation:** ADAPT-OW2-042 proposes EFS-style selection as a downstream review aid only. It cannot define gameplay events, semantic intervals, or primary chunks.

**Required telemetry:** selected frames per reference interval, required interval recall, event-class recall, boundary support width, redundancy, preprocessing latency, peak memory and reviewer time.

**Synthetic/empirical test:** Compare uniform, random and EFS-style selection at matched candidate pool and final frame budget against independently adjudicated OW2 intervals. No project test run.

**Falsifier:** EFS-style selection misses brief support actions or underperforms uniform/random event coverage, or preprocessing cost exceeds verified review/model benefit.

**Evidence:** EXTERNAL; full-text inspected; NOT_REPLICATED; transfer NOT_TESTED; UNPROMOTED.

## 6. Video discovery sidecar

One new Kiriko candidate surfaced in a targeted 2026 YouTube search:

- URL: https://www.youtube.com/watch?v=TItIIdehWh4
- Title: “DAFRAN KIRIKO COMPETITIVE GAMEPLAY - OVERWATCH SEASON 2”
- Uploader: Overwatch DAILY.
- Published: 2026-05-25.
- Hero: Kiriko (title/description claim).
- Featured player: Dafran (uploader description; not independently verified).
- Map: Lijiang Tower (uploader description; not independently verified).
- Match format/rank/duration/outcome: UNKNOWN.
- Playback/annotation: NOT_CHECKED.
- Acquisition authority: UNKNOWN. Uploader's statement about Blizzard footage permission does not establish rights to the creator's Twitch footage or authorize download.
- Quality score: 76/100 (hero 20, event usefulness 15, metadata 9, rank coverage 3, traceability 9, continuity 7, novelty 9, annotation usefulness 4).
- Candidate ID: UNASSIGNED. Catalog currently ends at OWV-114; OWV-115 is the next available sequence if accepted in a later catalog-specific turn. No catalog change made in this Stage 9 Step 6 turn.

A Moira search result, “8 Years of Moira Experience in Overwatch... This is how I rank up to Champion,” video ID yPAL2JPDplw, is already cataloged as OWV-093. It is a duplicate, not a new candidate.

The prior turn's proposed OWV-115–OWV-117 were not persisted in the catalog and therefore do not consume candidate IDs.

## 7. Coverage and corpus status

Latest inspected catalog blob e246e4aea8e3b41ba9741242b45ac0f674df992e contains 112 records, maximum ID OWV-114. Previously audited representation: Moira 20; Kiriko 27; both 6; explicit 6v6 5; explicit 5v5 0; 2026 upload year 54; unknown year 17. These are metadata counts, not playback-verified coverage. The new Kiriko link is not included because it is not yet cataloged.

## 8. PTS readiness

NO_NEW_PTS_EXPERIMENT. Current local PTS model identity, dataset revision, deterministic answer checker and compute budget are not established. No hosted-model PTS execution is claimed.

## 9. Mathematical and architectural implications

- Source identity, content identity, timestamp-map identity, chunk-plan identity, chunk ownership, job idempotency, attempts and result revisions must remain distinct typed identities.
- Primary ownership remains a half-open interval over eligible frame ordinals; a content hash cannot change ownership.
- Semantic intervals remain independent of visual segment proposals and may overlap.
- LoHi/EFS frame selection is downstream-only and cannot reduce authoritative timestamp-map or ownership coverage.
- No decoder or pipeline candidate was selected or replaced. Decord remains the frame-reader benchmark candidate; PyAV remains timestamp-correctness reference; DALI remains conditional.
- No new runtime worker, queue, service, storage system, or media copy is proposed. Serialization CPU, manifest bytes, cross-reference lookup, and hash computation cost are NOT_MEASURED.

## 10. Verification and evidence ledger

| Item | Result |
|---|---|
| Governance and formal definitions read | PASS |
| Branch/sign-in readback | PASS |
| Current task and blocker preflight | PASS |
| Canonical ID grammar | DESIGN DRAFTED |
| Deterministic serialization decision | RFC 8949 §4.2.1 subset selected |
| One reference vector | DERIVED; cross-language validation NOT_RUN |
| Full-text arXiv papers | 2 inspected |
| Video search | 1 new candidate; 1 duplicate |
| Catalog mutation | NONE |
| Encoder implementation | NOT_RUN |
| Cross-language golden vectors | NOT_RUN |
| Duplicate-key/adversarial parser tests | NOT_RUN |
| Synthetic tests/compile/CI | NOT_RUN |
| Media bytes/playback/annotation | NOT_RUN |
| Acquisition authority | UNKNOWN |
| Real-corpus benchmark/training | NOT_RUN |
| Repository canonical pipeline change | NONE |

## 11. Next handoff

**Next bounded objective:** inspect the authoritative Stage 9 roadmap and task queue for the exact Step 7 assignment, then register that single next step without assuming that P0-04 platform durability or cross-language ID conformance is already assigned. Candidate OWV-115 may be considered in a later catalog-focused turn; it is not part of Step 6.

Completion criteria:
1. Locate the current Stage 9 step sequence from a committed authoritative source.
2. Confirm dependency order and current open P0/P1 items.
3. Record one exact next objective and its acceptance criteria.
4. Keep OW2-BLK-006 and all source-specific acquisition gates unchanged.
