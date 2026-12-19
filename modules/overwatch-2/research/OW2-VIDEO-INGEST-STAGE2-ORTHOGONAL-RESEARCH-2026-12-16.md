# Run 7 / Global Cycle 174 — Stage 2: Event-time semantics and reliable multi-loop video work

- **Module:** Overwatch 2
- **Module cycle:** 173
- **Turn:** 1
- **Task:** TASK-OW2-VIDEO-INGEST-001
- **Pointer:** OW2-PTR-TASK-OW2-VIDEO-INGEST-001
- **Worker:** MOD-OW2 / ChatGPT Manual Integrated Coding Agent
- **Branch:** community-development
- **Synthesis revision before report:** 56b79159ee491d70b2a1b4ebdb787397546dc6c7
- **Sign-in:** SIGNIN-2026-12-16-CHATGPT-MOD-VIDEO-INGESTION-001
- **Shared Agent Knowledge:** complete current blob b63ffadb53103c01e994f091a1a98a6c5604b5be was read this turn.
- **Evidence class:** EXTERNAL FULL-TEXT RESEARCH + DEFINITION + DERIVATION + STATIC_REVIEW. No implementation or execution.

## 1. Bounded research question and result

**Question:** What reliability concept from distributed event processing can improve provenance-preserving video segmentation and parallel worker coordination without conflating video time with worker execution order?

**Result:** Use an **event-time, revision-aware, idempotent work model**:

1. A video observation's canonical time is the original media stream's presentation timestamp (PTS) interpreted in its stream time base—not the time a worker happened to process or return it.
2. Chunk work is addressable by immutable source identity and a half-open source-time interval. Worker completion may be out of order.
3. Delivery/retry is treated as at-least-once. Deterministic job identity and idempotent result acceptance make duplicate attempts safe; do not claim exactly-once execution.
4. Partial aggregates are provisional. Later or retried observations create append-only result revisions, never silent overwrites.
5. A finite source's completion state is calculated from its explicit expected chunk manifest and required worker-job set. A heuristic watermark or the arrival of the last currently visible result is not proof of complete coverage.

This is a design recommendation for the planned offline pipeline, not a verified implementation property or empirical result. The Dataflow Model paper studies unbounded distributed event streams; its time-domain distinction and revision semantics are adapted conceptually to finite VOD jobs, not imported wholesale.

## 2. Full-text research and source findings

### 2.1 Event time versus processing time — Dataflow Model

Akidau et al., “The Dataflow Model: A Practical Approach to Balancing Correctness, Latency, and Cost in Massive-Scale, Unbounded, Out-of-Order Data Processing,” *Proceedings of the VLDB Endowment* 8(12), 1792–1803 (2015). Complete paper inspected.

- The paper separates **event time** (when an event occurred) from **processing time** (when the pipeline observes/processes it). Processing delays and scheduling create skew; ordering by processing time is not a substitute for ordering by event time.
- It distinguishes where data are grouped in event time from when results are emitted in processing time.
- It warns that watermarks are generally heuristic: they can be too fast and allow late data through, or too slow and hold up the whole pipeline. The paper explicitly says not to rely on a notion of completeness for unbounded inputs.
- Accumulating/retracting results provide a way to revise prior output when late evidence changes a downstream aggregate.

**Project adaptation:** Use source PTS as event time; store ingest, worker-start, worker-finish and aggregate-commit times separately as audit/processing times. For this finite VOD workload, derive completeness from the expected source-range manifest and required job set rather than pretending a heuristic watermark proves all media was covered. A late worker result produces a new aggregate revision linked to the previous revision.

The paper's streaming watermark machinery is not required for a bounded offline batch. The useful transfer is the separation of time domains and explicit treatment of revisions/late results.

### 2.2 Adaptive observation and revisiting — VideoScout

Xu et al., “VideoScout: Learning Agentic Active Exploration with Adaptive Reasoning Pacing for Long Video Understanding,” arXiv:2609.15606 (2026-09-14). Complete arXiv text inspected; the record did not establish a peer-reviewed venue.

- The method advances through contiguous video chunks, adjusts observation pace, maintains cross-turn notes, and can rewatch a previously skimmed chunk.
- Its reported chunk-duration schedule varies with total video length (10, 15, 20, 30 or 45 seconds); its ablation reports that fixed 10-second and 30-second chunking underperformed its adaptive schedule on its evaluated benchmarks.
- The paper's rewatch action is restricted to chunks in the current fast-forward window. Its limitations section notes that this prevents revisiting an arbitrarily early chunk after the agent has advanced far beyond it.
- Its textual memory is rewritten as a complete version on update, which creates a risk of dropping or rephrasing earlier observations.
- It is a trained 7B agent, uses substantial GPU training, and accepts visual input only. These results do not establish performance or hardware requirements for this project.

**Project adaptation:** Keep a stable global chunk ID so any earlier interval can be re-examined. Preserve raw observations append-only; generate summaries as derived, replaceable views rather than allowing a worker's rolling notes to overwrite source evidence. Treat the paper's duration schedule as a benchmark candidate only—not a default. Compare chunk sizes and adaptive revisiting on synthetic/authorized data before choosing settings. Do not infer Overwatch detection accuracy from VideoScout.

### 2.3 Timestamp and segmentation behavior — FFmpeg

The official FFmpeg segment muxer documentation states that segments begin on reference-stream keyframes. A requested split may start at the next keyframe rather than the exact requested time unless keyframes are aligned; `segment_time_delta` handles a defined rounding case. `reset_timestamps=1` resets each segment to near-zero timestamps and may not work with every muxer/codec combination.

The official ffprobe documentation exposes packet/frame PTS, duration, stream index and stream information. Its `-read_intervals` seeking is explicitly not guaranteed to land exactly on the requested time.

**Project adaptation:** Default to *virtual chunks*—references into one immutable source—rather than physically cutting files at arbitrary second marks. Define each chunk with source hash, stream index, original time base, and half-open PTS range `[pts_start, pts_end)`. If a later approved experiment materializes segments, preserve the source-to-segment timestamp mapping and verify actual boundaries with ffprobe. Never assume segment-local zero equals original source time.

### 2.4 Duplicate delivery and local queue constraints

RabbitMQ's official reliability guidance says messages may be redelivered after connection or consumer failure and recommends idempotent consumers. Requeue loops can also waste CPU and network capacity; retry count and dead-letter policy are needed.

SQLite's official WAL documentation says readers and writers can proceed concurrently, but there is only one writer at a time. All participating processes must be on the same host; WAL does not work over a network filesystem.

**Project adaptation:** Treat the work contract as at-least-once even if a later queue implementation usually delivers once. A local SQLite WAL queue is a candidate only for worker processes on the same machine; it is not a shared database for remote ChatGPT loops. Remote loops should exchange immutable branch/commit artifacts under the existing GitHub change-control process. A separate broker is not selected or required by this research.

### 2.5 YouTube policy and API boundary — critical constraint

The current YouTube API Services Developer Policies state that API clients must not download, import, back up, cache or store copies of YouTube audiovisual content without YouTube's **prior written approval**. The policies also prohibit scraping, restrict aggregation of API Data across different content owners, limit storage of non-authorized API Data to 30 calendar days (after which it must be deleted or refreshed), and prohibit using API Data to create derived data or metrics. API clients also have terms-of-use, privacy-policy, branding and user-control requirements.

The current Data API references show:
- `search.list` supports `channelId`, publication-date filters and categorical `videoDuration` values (`short`, `medium`, `long`), not a direct exact 5–60 second filter.
- `videos.list` can request `contentDetails`; public video ID lookups work with an API key, and an ID request can contain up to 50 IDs. The video resource reports duration as an ISO 8601 value.
- These API capabilities do not grant media-copying rights and do not override the Developer Policies.

**Project decision candidate:** The MVP should accept a user-submitted YouTube URL/video ID as a **reference only**, open it in the ordinary YouTube application/browser for human review, and not fetch, scrape, download, cache or process audiovisual bytes. Do not create a cross-channel API-data index or derive ranking scores from YouTube API Data. An API-backed discovery adapter is HOLD pending a specific policy/compliance review; if later pursued, its data model and UI must be designed around the applicable per-content-owner, display, refresh/deletion and privacy constraints. A creator's permission alone should not be assumed to satisfy YouTube's separate prior-written-approval requirement for copying YouTube audiovisual content.

This is a platform-policy design constraint, not legal advice. Charter v0.1 is immutable; this report records the constraint but does not amend the charter.

## 3. Proposed end-to-end work model (not adopted)

| Stage | Contract / output | Gate |
|---|---|---|
| A. Reference intake | User-supplied platform, video ID, canonical URL, submitter, timestamp, purpose; no media bytes | Reference-only; no automated scraping |
| B. Rights and policy gate | Authority basis, permitted purpose, platform approval where required, retention, allowed operations, evidence reference | FAIL-CLOSED; no media job until eligible |
| C. Authorized local media intake | One immutable source object, SHA-256, byte size, local path/object ID, custody/provenance | Only approved local bytes |
| D. Probe and clock map | Stream index/type, codec, time base, start PTS, duration, frame rate mode, packet/frame PTS availability, probe version | Preserve source clock; unknown values remain unknown |
| E. Chunk manifest | Stable chunk ID; source digest; stream; `[pts_start, pts_end)`; time base; chunker version; optional overlap; manifest digest | Virtual ranges first; physical segments only by measured need |
| F. Job queue | Deterministic job key, task type, worker contract/model/config version, state, lease epoch, expiry, attempt count, retry/dead-letter reason | At-least-once and idempotent |
| G. Worker observations | Immutable per-worker output with source/chunk/job IDs, source PTS, frame evidence IDs, method/model/config version, processing times, confidence/uncertainty/unknown state | No worker overwrites another |
| H. Aggregation | Event-time ordering, cross-chunk continuity, duplicate/overlap reconciliation, disagreements, aggregate revision lineage | Partial = PROVISIONAL; complete only after required coverage |
| I. Review/evaluation | Independent annotation, adjudication, synthetic acceptance, later authorized-media metrics and resource accounting | No majority-as-truth shortcut |

### Deterministic identity proposal

- `source_object_id`: stable local identifier for an eligible immutable file; the source SHA-256 is recorded when bytes are authorized.
- `chunk_id`: hash of canonical `(source_sha256, stream_index, time_base, pts_start, pts_end, chunker_version)`.
- `job_id`: hash of `(chunk_id, task_type, worker_contract_version, model_digest, config_digest)`.
- `attempt_id`: unique per execution attempt.
- `lease_epoch`: monotonically increasing fencing value for a new claim of the same job.
- `result_revision`: append-only version of the worker output or aggregate; a retry with the same job identity must not silently replace an accepted result.

A worker may finish after its lease expires. The stale attempt can be preserved as evidence, but it cannot replace the result accepted under a newer lease epoch. Retries may execute work more than once; idempotent result acceptance is the correctness mechanism, not an exactly-once execution promise.

### Time and completeness contract

Keep these fields distinct:
- `source_event_time_pts` + rational `time_base`: when the visual/audio event occurred in the source.
- `source_time_seconds`: derived display value, not the canonical clock.
- `ingest_time_utc`: when an authorized local source was registered.
- `worker_started_at_utc`, `worker_finished_at_utc`: processing/audit times.
- `aggregate_committed_at_utc`: when a result revision was persisted.

The aggregator sorts and aligns by source event time, never worker finish order. A source is complete only when every expected chunk interval is represented and all required worker jobs are terminal under the chosen acceptance policy. Missing, unreadable or blocked intervals remain explicit gaps; they are not evidence that no event occurred. Late observations create a new aggregate revision and preserve the earlier revision.

## 4. Cross-loop coordination based on existing artifacts

The existing AI_workspace branches are preserved experiments, not active assignments or approved merges:

| Existing branch | Current artifact/evidence | Recommended role |
|---|---|---|
| `lovense-vod-public-reference-discovery-2026-11-13` @ `fc720566d0d63d2933be260424be351473767954` | Credentialless intake protocol, source register, annotation contract, second-reviewer protocol, Twitch-oriented intake script | Reference/discovery contract review; do not treat the Twitch script as a YouTube adapter |
| `lovense-companion-vod-validation-2026-11-13` @ `4a26e2181bd0f3e2b2112d616b5a0d63af202fe4` | Earlier validation snapshot | Historical comparison only |
| `lovense-backup-rights-provenance-2026-11-13` @ `e07cd22c6495d2af484ab0cef754057392a16d0d` | Scope/acceptance material; no media-rights grant | Rights/provenance gate |
| `lovense-backup-visual-readiness-2026-11-13` @ `7dd20aeed2babce0640b8f3a0977a69bb7a27a81` | Scope/acceptance material | Visual/frame evidence readiness |
| `lovense-backup-clip-feasibility-2026-11-13` @ `2fb77c428f9177548b86a693b3549978767c98a9` | Scope/acceptance material | Intake feasibility and storage accounting |
| `lovense-backup-annotation-agreement-2026-11-13` @ `6c6a641ef7b05b688d37044b67e590e11620eb36` | Agreement analyzer, method note and tests exist; no fresh execution evidence established | Independent annotation/review lane; candidate for separate test review, not merge |
| `lovense-backup-runtime-safety-2026-11-13` @ `1b00572d77a236171cda85bfa7620ea82fbddb11` | Separate runtime-safety scope | Keep separate from ingestion; no live/game runtime work |

The existing credentialless intake code is Twitch-oriented, not YouTube-ready. Its keyword candidate score must not be transferred to a YouTube API-data path as a derived ranking metric. Static inspection also found output writes using `write_text`, which can overwrite an existing output; a no-clobber acceptance test is required before reuse. The annotation-agreement code/tests were inspected but not executed. No branch was merged, no worker roster was assigned, and no vote was held.

### Proposed functional lanes (roles only; not loop IDs)

1. Reference intake and platform-policy review.
2. Rights/provenance eligibility and retention.
3. Local authorized-media intake, hash and ffprobe clock map.
4. Virtual chunk manifest and boundary verification.
5. Visual/scene worker.
6. HUD/OCR worker.
7. Temporal/event worker and cross-chunk linking.
8. Independent annotation, disagreement and adjudication.
9. Orchestration, deterministic queue identity, retries and recovery.
10. Adversarial verification, storage and performance measurement.

These are candidate responsibilities, not a frozen electorate. The registered loop roster and quorum must be recorded before any future vote. Stage 2 does not assign ownership or authorize a fork/merge.

## 5. Minimal future adversarial cases

Stage 3 should turn these into exact contracts; later test stages should include at least:
- Variable-frame-rate source; non-zero stream start time; non-unit rational time base; missing/invalid PTS.
- Keyframe not aligned to requested split; segment-local timestamp reset; seek landing differing from requested time.
- Event exactly at a chunk boundary; event spanning a boundary; overlap duplicates; reinspection of an early chunk after later work completes.
- Workers completing in reverse source-time order; duplicate delivery; worker crash after output but before acknowledgement; lease expiry followed by stale result; retry exhaustion/dead-letter.
- Partial worker coverage, missing chunk, blocked-rights interval, and late result after a provisional aggregate.
- Existing output path already present; deterministic re-run; source or config digest changed; two workers produce conflicting observations.
- YouTube reference-only source attempted to enter media queue; no platform approval; API metadata expiry; attempted cross-owner aggregation or derived ranking.

These are proposed tests, not executed tests.

## 6. Static findings, uncertainties and falsifiers

**Static findings:** FFmpeg's segment muxer is keyframe-constrained; source PTS/time base must be preserved. Distributed worker results may arrive out of order and be redelivered; idempotent acceptance is needed. SQLite WAL is a same-host coordination option only. YouTube API policy is materially narrower than a generic cross-channel metadata index or downloader.

**Unresolved:** no chunk duration, overlap, sampling cadence, queue backend, retry schedule, lease duration, worker roster, storage allocation, retention period or model selected. No actual 50 GB disk capacity or processing throughput observed.

**Falsifiers/review triggers:**
- A pinned media fixture showing that the chosen source PTS mapping cannot be preserved by the proposed virtual-range method.
- Exact-revision tests showing duplicate delivery or stale lease results can overwrite accepted observations.
- A workload demonstrating that virtual seeks cause unacceptable contention versus measured physical segments.
- A policy review confirming a specific YouTube API use case is permitted under a different, documented content-owner arrangement; any such path must still meet the current Developer Policies.
- A valid source/worker configuration where arrival-order aggregation produces a different correct event timeline, or where the proposed completeness rule falsely marks missing coverage complete.

## 7. Claims, adaptation and architecture status

- **OW2-KNOW-033:** proposed bounded engineering claim: event-time separation plus revision-aware, idempotent job handling is the appropriate correctness model for the planned out-of-order multi-loop video pipeline. Evidence: EXTERNAL + DERIVATION + STATIC_REVIEW. NOT_TESTED / UNPROMOTED.
- **ADAPT-OW2-036:** proposed event-time chunk/job identity, at-least-once idempotent acceptance, lease fencing, immutable worker observations, provisional aggregate revisions, and explicit coverage completeness. PROPOSED / FORMALIZED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- No new promoted claim.
- **Architecture:** NO_CANONICAL_CHANGE. The event-time model, virtual chunking and local queue backend remain proposals.
- **Measurements:** storage, throughput, latency, CPU/GPU/RAM, I/O, cache churn, worker contention, retries, recovery and annotation cost all NOT_MEASURED.

## 8. Stage disposition and next action

**Stage 2 outcome:** ORTHOGONAL_RESEARCH_COMPLETE_WITH_POLICY_AND_TRANSFER_LIMITS.

The strongest design principle is to separate immutable source-time provenance from out-of-order worker execution, and to make retries safe through deterministic identity and append-only result revisions. The most important platform constraint is that YouTube API metadata and audiovisual bytes cannot be treated as unrestricted, cross-channel ingest material. The default MVP route should be reference-only until a source-specific authorized local file is available.

**Next bounded action:** Stage 3 — synthesize the architecture and formalize the source, rights-gate, media-manifest, chunk, job, worker-output, aggregate-revision and storage-accounting contracts. No implementation, fork, merge or vote until later evidence gates and explicit scope authorization.
