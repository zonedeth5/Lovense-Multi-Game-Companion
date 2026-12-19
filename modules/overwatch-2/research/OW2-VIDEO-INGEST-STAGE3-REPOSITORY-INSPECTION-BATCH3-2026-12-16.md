# OW2 Video Ingestion — Stage 3 Repository Inspection Batch 3

**Run:** 7  
**Global cycle / module cycle / turn:** 177 / 176 / 1  
**Task:** TASK-OW2-VIDEO-INGEST-001  
**Stage:** 3 — focused repository inspection, batch 3 of 3  
**Filter:** inspect only concrete video decode, chunk/frame extraction throughput, timestamp fidelity, or immediate structured-data yield. No unrelated model or annotation concepts.

## 1. Turn-open compliance and preflight

- Constitution v1.3, protected foundation, Atomic Read Map and complete Shared Agent Knowledge reviewed. Shared knowledge blob: `ebe5e3cb53119488ef46a4e0bac601f41dc95e01`; Atomic Read Map: `396e6f9b7ff7964eac54d8db387843f285ed03ca`.
- Module governance v1.0, module instructions, queue, checklist, handoff, source register, blocker register, pointer registry, charter v0.1 and root footer consulted.
- Sign-in: `SIGNIN-2026-12-16-CHATGPT-MOD-VIDEO-INGESTION-STAGE3-REPO-SCAN-003`; sign-in commit `1dbc07dc51b2936c964d77d72213c46639f99e68`.
- Current blocker snapshot: OW2-BLK-001 RESOLVED (unrelated); BLK-002 USER_DECISION_PENDING (unrelated); BLK-003 RESOLVED (unrelated); BLK-004 EVIDENCE_PENDING (unrelated); BLK-005 NOT_RUN_OR_NOT_RECORDED (unrelated); BLK-006 EXTERNAL_EVIDENCE_GATE (CONSTRAINS media-byte acquisition, rights, real-data truth, training, empirical transfer, production and live use); BLK-007 RESOLVED for its exact unrelated F7 scope.
- Decision: **PROCEED_WITH_LIMITS** for static public-repository inspection only. No media/API data acquisition, no downloads, no runtime, no private data, no live game/provider/account/network/process/bridge/device access or actuation.
- Acceptance: OW2-VIDEO-INGEST-001.a–.h remain open. No checklist item closed.
- Applicable skill: NOT_APPLICABLE; this was a bounded source-repository inspection, not implementation or product design.

## 2. dmlc/decord — efficient frame access and batching

Repository: https://github.com/dmlc/decord

Inspected exact files:
- README, blob `376305a2ddb47c67ee0c3834d01c82551e90ee85`.
- `python/decord/video_reader.py`, blob `a836b64076274e4fe6badcf13fb6dc37341008d8`.
- `src/video/video_reader.cc`, blob `af4858d245b18510a0f24128d1f497788a8bf6ed`.
- `src/video/ffmpeg/threaded_decoder.cc`, blob `774afa800e5da31bf2e9c66c3283026f700ce675`.
- `src/video/video_loader.cc`, blob `db74ff6995698fa7c9d59862cf1cf5388f51e93c`.

### Verified repository capabilities

- VideoReader exposes indexed frame access, batched frame retrieval, frame timestamps, keyframe indices, fast seek and accurate seek.
- get_batch is explicitly optimized to handle seeking and repeated frame indices; duplicate requested indices can reuse an already decoded frame rather than decode it again.
- VideoReader accepts a configurable decoder-thread count and exposes a fault-tolerance threshold to prevent excessive corrupted-frame recovery from silently passing.
- VideoLoader batches frames across multiple videos and exposes prefetch and shuffle controls; its C++ implementation maintains reader and array-buffer structures.
- README describes FFmpeg/LibAV decoding and optional NVIDIA NVDEC acceleration. The README says current PyPI wheels are CPU-only; GPU acceleration requires a source build with the relevant CUDA/NVDEC configuration.
- The reader exposes playback timestamps and keyframe indices, but its documentation warns that FFmpeg may report an inaccurate frame count. Accurate seek is documented as slower than fast seek.

### Disposition

**RETAIN as a frame-sampling and batched-reader benchmark candidate — NOT ADOPTED.**

This could be useful after a source has been lawfully acquired and indexed: workers can request batches of frames at selected timestamps without each loop implementing its own decoder. It is not a downloader, scene detector, physical clip cutter, job queue, or event annotator. Its preliminary README benchmark graphic is not a reproducible comparison against this project's workload. No speedup is claimed.

## 3. NVIDIA/DALI — GPU batch decoding and preprocessing

Repository: https://github.com/NVIDIA/DALI

Inspected exact files:
- README.rst, blob `7c2a1ff566f9ee5f72b07b0c1112b0ac7ba3cde8`.
- `dali/operators/video/frames_decoder_base.h`, blob `cf4baea9977d6e0e130f75700dae8953b7779a4b`.
- `dali/operators/video/frames_decoder_gpu.cc`, blob `e124c9dd46ab823df34a659bdd13773d761efcac`.
- `dali/operators/video/decoder/video_decoder_base.h`, blob `580068cfb517238fc8f3afbcaa771f5a8f24d2b0`.
- `dali/operators/video/input/video_input_mixed.cc`, blob `39fdfb531e289df87a6f698c6a1be329d7886930`.

### Verified repository capabilities

- DALI is a GPU-accelerated data-loading and preprocessing framework; its README describes prefetch, parallel execution and batch processing.
- Its video decoder contract supports frame lists or frame sequences described by start frame, stride, sequence length and/or end frame. The decoder can build a frame index.
- The inspected frame index stores PTS, keyframe state, decoding-order and seek-position metadata, and a stream time base. The implementation explicitly handles cases where packet decode order and displayed-picture order differ.
- The GPU decoder uses NVDEC and checks codec/chroma/bit-depth/resolution support. It caches decoder capabilities and reusable decoder instances by device and stream format.

### Disposition

**RETAIN as a conditional GPU-batch benchmark candidate — NOT ADOPTED.**

DALI may be worth testing only if the actual processing host has a compatible NVIDIA GPU/driver/CUDA stack and the workload is dominated by batch decoding/preprocessing. It is a larger training-oriented dependency and does not provide source discovery, download, chunk scheduling, rights checks, cross-loop job ownership or event aggregation. GPU availability and codec compatibility are currently UNKNOWN. No speedup or hardware suitability is claimed.

## 4. PyAV — precise FFmpeg container, packet, frame and timestamp access

Repository: https://github.com/PyAV-Org/PyAV

Inspected exact files:
- README, blob `02177db5551240d698363aa619c8b9542c9d5944`.
- `av/container/input.nim`, blob `94086e08a0253f59f7b6b22fcb66d2cc56af6d28`.
- `av/container/input.pyi`, blob `8dba550b9e4affdb17996f454be099bd524df39f`.
- `docs/api/container.rst`, blob `18104ac8609356e325394ff58829cd13c48fc4c2`.
- `tests/test_seek.py`, blob `1ba0bfa1275ee8bd39cfbede24d1c26b1de9a382`.

### Verified repository capabilities

- PyAV exposes FFmpeg containers, streams, packets, codecs and frames through a Python API, including metadata, demux, decode and seek.
- The inspected input-container implementation sets each codec context's packet time base from its stream time base.
- Its API exposes backward seek and stream-specific seek controls. The inspected seek tests show a seek to a middle timestamp followed by decode-forward from a preceding keyframe, then count frames to the target.
- The implementation notes that some timing/size values may be unavailable; seek semantics require correct interpretation of stream time bases and keyframe behavior.

### Disposition

**RETAIN as a timestamp/seek correctness-reference candidate — NOT a throughput winner.**

PyAV is a plausible probe and independent reference path for validating the PTS/time-base mapping used by a chunk manifest. The inspected code does not establish that it is faster than FFmpeg CLI, Decord or DALI. No throughput or decode-quality comparison was run.

## 5. Cross-repository synthesis and candidate pipeline shape

The three repositories offer different, non-interchangeable capabilities:

| Layer | Candidate | Proposed experimental role | Current decision |
|---|---|---|---|
| Metadata/timebase inspection | FFprobe plus PyAV | Extract stream metadata, PTS/time base, duration, keyframe and seek facts; validate timestamp mapping | Candidate; not selected |
| Physical clip materialization | FFmpeg segment muxer + stream copy (Stage 3 batch 2) | One-pass extraction where keyframe alignment and container compatibility permit | Candidate; not selected |
| Virtual chunk frame sampling | Decord | Batch frame requests for selected PTS/frame indices; avoid repeated decode of duplicate indices | Candidate; not selected |
| GPU batch decode/preprocessing | NVIDIA DALI | Conditional high-throughput worker backend if compatible hardware exists and benchmark supports it | Conditional candidate; not selected |
| Source discovery | YouTube Data API/reference registry | Reference and permitted metadata only under current policy boundary | No audiovisual acquisition |
| Worker coordination | Existing design: deterministic jobs, leases, retries and append-only results | Separate work ownership from decode backend | No queue implementation |

### Practical direction for Stage 4

1. Keep YouTube references and permitted metadata separate from media bytes. The Stage 2 policy review remains controlling: a public URL does not authorize audiovisual copying. API-backed multi-owner discovery/aggregation remains on HOLD pending a specific policy review. The MVP can register user-submitted URLs/IDs as references, but cannot silently download or cache their audiovisual content.
2. Only source-specific authorized local files enter the media-byte store. Store one immutable source object and a source manifest; do not copy whole videos into each worker.
3. Generate a timestamp map first. Preserve original stream index, integer PTS and rational time base; use presentation/event time separately from worker processing time.
4. Default to virtual half-open PTS-range chunks. Keep FFmpeg physical segmentation as a measured alternative because keyframe-aligned cuts may drift. PyAV is a candidate independent timestamp/seek reference.
5. Treat Decord as the leading frame-batch reader candidate; test DALI only if the actual host has compatible GPU hardware. Neither becomes canonical based on repository claims or benchmark graphics.
6. Let local worker processes share a local queue only if the chosen queue contract and same-host constraints are satisfied. Remote ChatGPT loops do not share a local SQLite WAL or filesystem; they exchange immutable, versioned artifacts through the GitHub workflow. Each loop writes separate observation records, and aggregation preserves disagreement and revisions.
7. Count source bytes, physical segments, extracted frames, previews, audio derivatives, caches, temporary files, model files and worker outputs against the **50 GB planning budget**. Do not treat virtual chunks as zero-cost: seeks and repeated decode can still increase I/O and CPU/GPU work.

### Proposed next benchmark matrix — not executed

Use the same authorized local fixture set, fixed source revisions and identical frame/event requests to compare:
- PyAV/FFprobe metadata and timestamp map against FFprobe-only map.
- FFmpeg virtual range seeking versus one-pass stream-copy segmentation.
- Decord batched frame retrieval versus a simple FFmpeg/PyAV reference extractor.
- DALI GPU batch decode only on a verified compatible NVIDIA host.
- Sequential and bounded-parallel workers under the same 50 GB cap.

Capture raw results for throughput (source minutes processed per wall-clock minute), time-to-first-usable-chunk, p50/p95 job latency, CPU/GPU/RAM, disk reads/writes, temporary storage peak, frame/PTS coverage, boundary error, duplicate-frame work, failure/retry recovery and output reproducibility. Use synthetic fixtures for correctness first; real media requires the separate source authority and rights gate.

## 6. Stage 3 cumulative disposition

Across the three Stage 3 batches:
- Batch 1 (EgoCS-400K, Esports World Model Dataset, ORA): no reusable downloader/chunker or immediate Overwatch data source; metadata-first selective acquisition retained for authorized-corpus evaluation only.
- Batch 2 (aria2, FFmpeg, PySceneDetect): aria2 resumable/concurrent transfer and FFmpeg segment/stream-copy retained as benchmark candidates; PySceneDetect rejected for this speed/data-yield pass.
- Batch 3 (Decord, NVIDIA DALI, PyAV): Decord frame batching, conditional DALI GPU decoding and PyAV timestamp/seek inspection retained as distinct candidates.

No candidate has been benchmarked on the project workload. No external dataset was approved, no code or data was copied, and no runtime component was selected. The Stage 3 repository-inspection pass is complete; Stage 4 should synthesize the end-to-end contracts and pre-register the benchmark protocol without changing the canonical pipeline.

## 7. Evidence and execution limits

- Evidence class: EXTERNAL + STATIC_REVIEW; design synthesis is DERIVATION.
- Exactly three additional public repositories inspected in this batch.
- No media/API data, datasets, credentials or private assets accessed.
- No code, dependency, schema, queue, worker, chunk configuration, workflow, test, source contract or canonical architecture changed.
- Tests, compilation, CI, benchmark, inference, media acquisition and runtime execution: NOT_RUN.
- No fork, merge, loop vote, claim promotion or canonical adoption.
- 50 GB remains a planning target; storage availability, throughput, latency, CPU/GPU/RAM, I/O, storage amplification and data quality are NOT_MEASURED.
- Rights remain UNKNOWN / DEFERRED; OW2-BLK-006 remains active; live-use authorization NOT_EVALUATED.

## 8. Next bounded action

**Run 7 / Global Cycle 178 / Overwatch Module Cycle 177 / Turn 1 — Stage 4 end-to-end architecture synthesis and formal contract decomposition.** Define the versioned source, media object, timebase map, virtual/physical chunk, storage ledger, worker job, attempt/lease, observation, aggregate revision and review contracts; keep every candidate unselected until an authorized reproducible benchmark and the immutable change-control gates are satisfied.
