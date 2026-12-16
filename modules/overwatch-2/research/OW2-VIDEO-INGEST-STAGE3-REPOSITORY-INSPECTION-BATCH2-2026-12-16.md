# OW2 Video Ingestion — Stage 3 Repository Inspection Batch 2

**Run:** 7  
**Global cycle / module cycle / turn:** 176 / 175 / 1  
**Task:** TASK-OW2-VIDEO-INGEST-001  
**Stage:** 3 — focused repository inspection  
**Filter:** retain only concrete download acceleration, faster clip extraction/chopping, or structured data available immediately at intake. No unrelated model or annotation concepts.

## Turn-open compliance receipt

- Constitution v1.3 and community-development branch confirmed; no foundation change.
- Shared Agent Knowledge read in full (blob ebe5e3cb53119488ef46a4e0bac601f41dc95e01); Atomic Read Map blob 396e6f9b7ff7964eac54d8db387843f285ed03ca.
- Module governance unchanged (blob 3644d8a5780838f58139512e09662043c1ee7ff8); module instructions, task handoff, checklist, queue, blocker register, pointer registry, charter v0.1 and root footer consulted.
- Task and acceptance criteria resolved; no checklist acceptance item closed.
- Issue-scoped preflight: PROCEED_WITH_LIMITS for public repository documentation/static source inspection only. OW2-BLK-006 remains active and blocks unauthorized media bytes, real-data claims, rights/annotation truth, training, empirical transfer, production and live use.
- Applicable skill: NOT_APPLICABLE; this is repository source inspection, not product implementation.
- One bounded action: inspect exactly three repositories for direct transfer or extraction improvements.

## 1. aria2 — resumable and multi-connection file transfer

Repository: https://github.com/aria2/aria2  
Inspected: doc/manual-src/en/aria2c.rst, blob 6d54f361e25aea4b2bfd8c5d12992d7e97db6c0d.

### Verified from official repository documentation

- --max-concurrent-downloads controls the number of separate downloads running in parallel (documented default 5).
- --split and --max-connection-per-server control per-file parallel connections; --min-split-size sets the minimum range size for splitting.
- --continue resumes partial HTTP(S)/FTP downloads where the source supports the required behavior.
- --auto-save-interval writes per-download control files; --save-session preserves unfinished/error downloads for restart.
- Metalink chunk checksums and HTTP checksum options can validate downloaded content. The documentation also describes connection and server limits; concurrency is not unlimited or universally beneficial.

### Disposition

**RETAIN AS A DOWNLOAD-ACCELERATION CANDIDATE — NOT ADOPTED.** This is a concrete transfer feature set, unlike a generic concurrency proposal. It is worth benchmarking against a sequential downloader on an authorized HTTP test source. Measure effective throughput, time-to-first-complete-file, retries, server errors, duplicate bytes, disk writes and restart recovery. Confirm HTTP range support and respect source rate limits. Do not use it to retrieve YouTube audiovisual content or bypass platform restrictions.

## 2. FFmpeg — one-pass segment muxing and packet stream copy

Repository: https://github.com/FFmpeg/FFmpeg  
Inspected:
- doc/muxers.texi, blob 9ef72848f244435faef585a3ff3a7145bda4a969.
- doc/ffmpeg.texi, blob a3b8e616029ee8f6680593e6f5632f2fc9ce14d4.
- libavformat/segment.c, blob ce93512a28aeb07ae8520a6d61aa870213405a1a.
- README blob 969e9ae2ae0a7bb31dfe22914989c8ec7c1de052.

### Verified from official repository documentation/source

- The segment muxer writes a stream into multiple files and can emit a CSV/ffconcat segment list with segment start/end times.
- The segment muxer cuts on keyframes of its reference stream. Requested times can therefore move to the next suitable keyframe; accurate boundaries require keyframes at the intended cut points. The docs say it works best with a single constant-frame-rate video.
- The implementation tests packet keyframe flags at the reference stream and tracks packet timestamps. reset_timestamps can offset each segment's timestamps; the default is not to reset.
- FFmpeg documents a stream-copy path in which encoded packets go directly from demuxer to muxer, avoiding the transcoding path. For compatible input/container combinations, -c copy is therefore a plausible way to avoid per-clip re-encoding.

### Disposition

**RETAIN AS A CLIP-EXTRACTION CANDIDATE — NOT ADOPTED.** Benchmark a single-pass segment-muxer/stream-copy route against the current/alternative per-clip extraction route using authorized local fixtures. This may reduce repeated decode/encode work and produce a segment manifest in the same pass, but exact cut placement is keyframe-limited and container/codec compatibility must be checked. Preserve source PTS/time base and verify source-to-segment time mapping with ffprobe. No runtime test or performance result is claimed.

## 3. PySceneDetect — scene detection and splitting

Repository: https://github.com/Breakthrough/PySceneDetect  
Inspected:
- README blob 496afba8e5fa8113e688030742e825bd711b13b1.
- scenedetect/_cli/commands.py, blob 1576b4cd700245c3e70c711cfab62a74b8b13a85.
- scenedetect/output/video.py, blob 1fb2e7d86cfbf5f1246908fa0c49b2e7b223c770.

### Verified from official repository source

- The tool detects scene cuts and can emit scene lists/CSV and split-video outputs.
- The inspected splitter invokes FFmpeg once per detected scene in a loop, passing a seek/start and duration for each clip.
- Its default FFmpeg arguments encode video with libx264 (veryfast, CRF 22) and audio with AAC. Custom arguments are possible, but switching to stream copy would inherit keyframe-boundary/accuracy limitations.
- README requires FFmpeg or mkvmerge for splitting and lists the BSD 3-Clause license for PySceneDetect code.

### Disposition

**REJECT FOR THIS ADAPTATION PASS.** It adds scene-boundary metadata, not Overwatch gameplay events, and its default split path re-encodes each scene with one FFmpeg invocation per scene. No evidence shows faster chopping than the single-pass FFmpeg candidate. Retain only as a possible future scene-indexing utility if the project later needs automatic visual-cut boundaries; it is not an immediate data-yield win for the current filter.

## Filtered result

| Repository | Concrete capability | Direct target | Disposition |
|---|---|---|---|
| aria2 | Multi-connection and concurrent transfers; resume/control/session recovery | Downloading | Candidate for authorized-source benchmark |
| FFmpeg | Single-pass segment muxer; stream-copy path; CSV/ffconcat segment manifest | Chopping | Candidate for authorized-local-fixture benchmark |
| PySceneDetect | Automatic scene boundaries; per-scene FFmpeg splitting, default re-encode | Scene segmentation | Reject for speed/data-yield filter |

### Carry-forward

1. Existing metadata-first selective acquisition remains a candidate from batch 1; it can reduce unnecessary transfers but has no measured speedup.
2. aria2 is a concrete candidate for bounded parallel/resumable transfer on a compliant source.
3. FFmpeg segment muxer + stream copy is a concrete candidate for fast physical clip creation where keyframes and container constraints permit.
4. No candidate is approved for implementation or canonical adoption. The pipeline charter requires an isolated branch/fork, reproducible benchmark evidence, adversarial review, promotion gates, and a strict majority of a pre-pinned registered-loop roster before any canonical adoption. No loop roster or vote is asserted here.

## Evidence limitations and execution record

- Evidence: EXTERNAL documentation + STATIC_REVIEW of exact public repository blobs.
- Exactly three repositories inspected in this batch.
- No repository clone, code copied, dependency added, media downloaded, replay downloaded, test, compilation, CI, benchmark or runtime execution occurred.
- No pipeline source, schema, worker, queue, chunk configuration or canonical behavior changed.
- Throughput, time-to-first-usable-item, extraction speed, storage amplification and data quality remain NOT_MEASURED.
- Rights remain UNKNOWN / DEFERRED; OW2-BLK-006 remains active. Public repository availability does not authorize source-media use.

## Next bounded action

Continue Stage 3 with the next three repositories, keeping the same strict filter. Prefer direct evidence of resumable/selective acquisition, a faster single-pass clip/chunk extraction implementation, or immediately available compatible structured gameplay data. Do not broaden into general annotation/model research.
