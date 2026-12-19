# OW2 Video Ingestion Pipeline — Immutable Change-Control Charter v0.1

**Task:** TASK-OW2-VIDEO-INGEST-001  
**Module:** MOD-OW2  
**Status:** USER-DIRECTED BASELINE; DESIGN-ONLY; NO PIPELINE IMPLEMENTATION  
**Created:** 2026-12-16  
**Storage objective:** 50 GB working-set target (supersedes the earlier 15 GB planning suggestion; not yet a measured capacity limit).

## 1. Purpose and authority

This charter governs the proposed automated video discovery, authorized media intake, metadata extraction, chunking, worker scheduling, multi-loop analysis, and result aggregation pipeline for the Overwatch 2 offline research workspace.

The user directed that the pipeline's change-control process be immutable: proposed pipeline changes must be isolated in a fork/branch, supported by evidence strong enough to pass the applicable promotion gate, and adopted into the canonical pipeline only after a majority decision. This is recorded as a USER_DECISION for this pipeline. It does not amend the project constitution or grant media rights, platform permission, or live-use authorization.

## 2. Immutable baseline and change path

1. The canonical pipeline baseline is immutable by default. No loop may directly modify its accepted architecture, contracts, schemas, worker behavior, or storage rules in place.
2. Every candidate change is developed in an isolated fork or branch from a recorded baseline commit. The fork must preserve the original baseline and candidate history; no force-push or history rewrite.
3. A fork is an experimentation boundary, not permission to merge. The canonical pipeline remains unchanged while a candidate is researched, implemented, tested, benchmarked, or challenged in isolation.
4. Before a vote, the candidate must have a complete evidence dossier: exact source revisions, reproducible method, raw test/benchmark outputs where applicable, fixed baseline, acceptance criteria, uncertainty, adverse cases, counterevidence, falsifiers, rights/policy disposition, safety/privacy review, and rollback/migration plan.
5. Evidence must pass the applicable claim/adaptation promotion gate and be recorded in the appropriate prior-turn ledgers. Source claims, project adaptations, and promoted claims remain separate. Agent agreement, vote count, popularity, plausibility, and one favorable simulation are not evidence and cannot substitute for the promotion gate.
6. Only after the evidence gate passes may registered loops cast votes. Each registered loop has one vote. A strict majority of eligible registered loops is required; abstention, tie, missing quorum, or unresolved safety/policy gate means NO ADOPTION. The eligible loop roster and quorum calculation must be recorded before the first vote; they are not assumed or invented in this Stage 1 initialization.
7. A successful vote authorizes a reviewed merge proposal, not an automatic direct write. The merge must be minimal-diff, versioned, fetchback-verified, and accompanied by migration and rollback notes. The canonical baseline advances only through that recorded decision.
8. Rejected or deferred forks and their evidence remain preserved. A later proposal must identify what new evidence or changed assumptions justify reconsideration.
9. A charter amendment requires a successor version, explicit user authorization, rationale, impact analysis, compatibility/migration plan, and a preserved link to this version. This file is not to be silently edited in place.

## 3. Evidence and voting are separate gates

The order is mandatory:

candidate fork -> evidence collection -> adversarial review -> claim/adaptation certification -> promotion-gate decision -> loop majority vote -> reviewed merge -> post-merge verification

A majority vote is a governance decision, not a truth test. A promoted claim does not by itself authorize a product or live-use change. The user retains final authority over product scope and any protected-foundation or safety change.

## 4. Video-source boundary

- YouTube discovery and metadata indexing may use documented, authorized interfaces.
- Discovery, public visibility, or possession of a URL does not grant a right to download, retain, transform, train on, redistribute, or publish a video.
- Media bytes may enter the processing store only when the acquisition method and intended processing purpose are authorized and recorded. Otherwise retain only permitted metadata and a source reference.
- User-provided/local files are not automatically rights-cleared. Record source, owner/authority basis, permitted purpose, restrictions, retention, and review status.
- No scraping, circumvention, credential/session use, private endpoint, or undocumented acquisition path is part of this charter.
- All video analysis remains offline and isolated. No autonomous live-game capture, game/account/provider interaction, process inspection, bridge operation, or device actuation.

## 5. Pipeline design targets

These are initial design targets, not measured or accepted runtime settings:

- Aggregate working-set objective: **50 GB**.
- Preserve one immutable source object and use timestamp-range chunk references by default; avoid duplicating whole videos into per-worker copies.
- Any extracted frames, previews, thumbnails, audio derivatives, temporary clips, caches, and worker outputs count toward the same storage accounting unless a later approved contract explicitly separates them.
- Chunk boundaries must map back to the original source timebase. Overlap, chunk duration, frame sampling, scene-detection thresholds, and retention periods remain proposed parameters until researched and tested.
- Every chunk/job must carry source identity, source hash where bytes are authorized, original time range, pipeline/schema versions, provenance, rights disposition, and deterministic job identity.
- Workers produce separate, versioned observations. The aggregator preserves disagreements and provenance; repeated detections of the same underlying evidence are not counted as independent events.

## 6. Multi-loop processing boundary

A shared orchestrator/queue may distribute independent chunk jobs to specialized loops (for example visual, HUD/OCR, temporal/event, and verification). The exact worker roster and responsibilities are not frozen in v0.1. Each result must identify its worker/method/version, source chunk, time range, evidence references, confidence/unknown state, and processing revision. No loop may silently overwrite another loop's observations or turn model consensus into ground truth.

## 7. Stage 1 exclusions

This initialization does not:
- download or process YouTube videos;
- access private media, user accounts, credentials, or connected devices;
- create or merge a fork;
- implement a downloader, scraper, chunker, queue, worker, model, or runtime service;
- claim rights, source-owner authority, accuracy, throughput, storage sufficiency, or performance;
- change existing source/test/workflow files or any protected foundation.

## 8. Version and supersession

- v0.1 is the initial user-directed pipeline governance baseline.
- Future changes require a new version and an explicit migration record; preserve this version and its originating evidence.
- Current status: DESIGN-ONLY / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED / NO_VOTE_TAKEN.
