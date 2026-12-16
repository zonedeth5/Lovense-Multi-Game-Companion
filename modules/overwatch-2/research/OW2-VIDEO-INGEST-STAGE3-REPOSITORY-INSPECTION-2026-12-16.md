# Stage 3 — Focused repository inspection: download, data yield and chopping

**Task:** TASK-OW2-VIDEO-INGEST-001  
**Run / cycle / turn:** Run 7 / Global Cycle 175 / Overwatch Module Cycle 174 / Turn 1  
**Scope:** Inspect exactly three previously identified public repositories for mechanisms that (a) accelerate authorized acquisition or video chopping, or (b) add useful structured gameplay data immediately. Do not adopt unrelated concepts.

## Executive result

**No code or dataset is approved for direct reuse from these three repositories in the current pipeline.** One narrow design pattern is worth carrying forward for independent evaluation: *metadata-first, selective file acquisition* from the Esports World Model repository. It could reduce unnecessary downloads if applied to an authorized source with a permissive license. No evidence establishes that it improves throughput, and its actual dataset is explicitly non-commercial with upstream game-content rights reserved. Therefore this is a research candidate, not an implementation or data-import authorization.

EgoCS-400K provides a strong data-yield precedent—replay-derived per-tick state and event tables alongside player-view video—but the public repository does not yet release its full processing/annotation code, and its described parallel rendering and dynamic-programming segmenting are not inspectable as runnable implementations in the reviewed files. ORA is an Overwatch-specific recognition tool, but it analyzes a selected video rather than downloading or chopping it; its parallel pool applies to analysis and is capped at 12 processes. It does not meet the user's adaptation filter.

## 1. EgoCS-400K

- Repository: https://github.com/JamesKrW/EgoCS-400K-Dataset
- Inspected README blob: `c7d09f11b8b335c8f83b531d3d65c1a337f54b02`
- Inspected construction guide blob: `377c4310841a03e57798f40e55e7ce682f1aa71d`
- Inspected parser blob: `bfb3e4d3d56dad6f5728df9302d477d434925bff`
- Inspected view exporter blob: `2f187624b644d52f3fd213f72baca6600649c084`

### Relevant findings

1. The construction guide says selected player-perspective videos are rendered **in parallel**. It then filters blank/black/missing/mismatched render outputs. The guide describes this sequence but does not provide an inspectable runnable rendering scheduler or its concurrency/throughput measurements in the reviewed repository files.
2. The public README says release-scale processing and annotation code is still being released. The repository does expose a CS2 demo parser and view exporter, but not a complete, verified acquisition-and-video-chopping implementation in the inspected paths.
3. The parser exports player/round action and event data. The exporter includes per-tick fields for player identity, position, camera angles, movement, buttons, weapon state and combat events. This could add data immediately **only when a compatible, authorized replay source and parser are available**. It is CS2-specific, not Overwatch 2-compatible.
4. The guide's dynamic-programming segmentation uses protected action chains and balances segment length, context coverage and boundary penalties. This is a segmentation-quality concept, not demonstrated as a faster video-splitting implementation. Do not adapt it under the current speed-only filter.
5. The repository describes a 10,000+ hour dataset and multi-level annotations, but the repository itself is not a direct bulk media downloader. Those scale figures are repository-reported, not independently validated here.

### Disposition

- **Do not adopt** DP segmentation or the multi-level annotation hierarchy in this speed-focused pass.
- **Do not adopt** its parallel render approach yet: no runnable implementation, concurrency settings or throughput results were inspected.
- **Retain as a future data-yield candidate** only if an authorized replay source can supply compatible structured events. No dataset or replay was downloaded.

## 2. Esports World Model Dataset

- Repository: https://github.com/sc2musa/esports-worldmodel-datasets
- Inspected README blob: `6aa7992280734df2deb5d5e05e8d64335af7d25e`
- Repository inspection found documentation and paper paths; the README directs the actual dataset to ModelScope and describes the published data layout.

### Relevant findings

1. The documented workflow is **metadata-first**: download a compact index such as `meta/views.parquet`, filter for the desired split/sample, then fetch only the referenced trajectory and video files. It explicitly advises against recursively downloading the whole repository.
2. The README demonstrates `dataset_file_download` for individual files and Parquet column projection for reading only selected trajectory fields. This is a plausible way to reduce unnecessary transfer and local I/O for an authorized dataset. The README does not demonstrate concurrent downloads, retry tuning, chunked range requests or measured speedup.
3. It provides an immediate structured-data precedent: frame-to-tick alignment, match/player/view indexes, clip/file indexes, trajectory tables and quality reports. For CS2 it describes 64 tick/s replay aligned to 16 FPS video and requires accounting for clip offsets, death truncation and incomplete player views.
4. The Dota 2 layout warns that two storage roots contain overlapping match IDs; deduplication is required before counting or splitting. This supports manifest-level deduplication before download.
5. The repository license is CC BY-NC 4.0 for its produced metadata/scripts/docs, and the README expressly restricts use to academic research/non-commercial purposes. It also says the underlying game footage, assets and replay files remain subject to Blizzard/Valve rights and upstream terms. The license does not clear the game media.

### Disposition

- **Candidate for independent design evaluation:** a small manifest/index pass followed by selective acquisition of only explicitly required, authorized files; deduplicate IDs before scheduling downloads.
- This is **not** an approved source to import from, and the current dataset is not approved for this product pipeline. The non-commercial restriction and game-content rights make direct reuse unsuitable absent separate permission.
- No evidence of concurrent download acceleration; do not claim this method is faster until benchmarked against sequential and bounded-parallel baselines on an authorized test source.

## 3. Overwatch Replay Analyzer (ORA)

- Repository: https://github.com/appcell/OverwatchDataAnalysis
- Inspected README blob: `e510c2d3ce2878d74f1db7dde817850ba2f08269`
- Inspected CLI entry blob: `7db09c6c42f3b50850cde9d762a86ddce93a5532`
- Inspected pool blob: `46f5a7a40dcddfed836200e8e94f6ad4c23628f7`
- Inspected CLI program blob: `700c94081203e0ce07ddd5dd14f8d385dca44914`
- Inspected dependencies blob: `080c3ab0e4fae92b2c55b44247252102fcc7530b`

### Relevant findings

1. ORA analyzes a user-selected video and extracts a narrow set of older Overwatch replay events. Its documented inputs include video path, output path, start/end time and analysis FPS (default 2).
2. The CLI initializes a multiprocessing pool capped at `min(cpu_count, 12)`; this is parallel analysis, not acquisition or video chopping. No evidence in inspected files establishes that this pool accelerates segment creation.
3. The documented input constraints include at least 720p, full-screen footage without watermarks, and a limited set of custom-game/OWL footage and non-Asian UI assumptions. Those constraints do not establish compatibility with current Overwatch 2 footage.
4. GPL-3.0 applies to the code. Reuse would require a separate license-compatibility review, but no relevant download/chop capability was identified anyway.

### Disposition

- **Reject for this adaptation pass.** It does not speed downloading or chopping and does not provide a suitable immediate dataset source.
- Preserve only as an Overwatch recognition reference for a separate task if needed. No code copied.

## Filtered carry-forward

| Candidate | Download speed | Chopping speed | Immediate data yield | Decision |
|---|---|---|---|---|
| EgoCS parallel rendering | Not applicable | Parallel rendering described, implementation/throughput not verified | High in principle via replay-derived tick/events; CS2-specific and not an authorized OW2 data source | Defer; no adoption |
| Esports metadata-first selective acquisition | Could reduce unnecessary transfers; speedup unmeasured | No chopping implementation inspected | High structured metadata/alignment potential, but NC license and upstream media rights constrain reuse | Candidate only; independently evaluate on authorized source |
| ORA multiprocessing | No | No | Narrow legacy OW recognition outputs; not a compatible immediate source | Reject for current filter |

**Only candidate carried forward:** independently evaluate metadata-first selective acquisition against an authorized test corpus. The evaluation must measure bytes transferred, time-to-first-usable-item, total completion time, retries, duplicate downloads and disk writes. Compare sequential versus bounded concurrency. No implementation is proposed until a source and rights basis are identified.

## Evidence and limitations

- Evidence class: EXTERNAL documentation + STATIC_REVIEW of the exact GitHub blobs listed above.
- No repository was cloned; no tests, benchmarks, compilation, video downloads, replay downloads or runtime execution were performed.
- The GitHub connector's code-search call returned no results; known file paths were fetched directly. The public tree exposed limited files for the EgoCS and Esports repositories, so this is not a claim that every file in those repositories was inspected.
- No license opinion is offered. Rights remain UNKNOWN/DEFERRED; OW2-BLK-006 remains active.
- No code, dataset, media, schema, worker, queue, chunk setting or canonical pipeline behavior was adopted or changed.

## Next bounded action

Inspect the next three repositories specifically for **download acceleration or fast clip extraction** (selective file fetch, resumable/concurrent transfer, metadata-first scheduling, stream-copy/keyframe-aware chopping). Exclude general annotation/model concepts unless they immediately produce compatible structured data. Preserve the same three-repository limit per turn.
