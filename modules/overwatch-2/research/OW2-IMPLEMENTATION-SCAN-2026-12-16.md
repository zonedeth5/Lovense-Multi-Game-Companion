# Overwatch 2 implementation scan — offline replay and event-delivery patterns

**Run / global cycle / module cycle / turn:** Run 6 / Global Cycle 155 / Overwatch Module Cycle 154 / Turn 1  
**Stage:** 2 of 9 — orthogonal concept research  
**Branch:** `community-development`  
**Bounded task:** `OW2-EXP-001.f1b` under `TASK-OW2-POC-001`  
**Status:** `RESEARCH_COMPLETE_WITH_LIMITS; NO_FORK_CREATED; NO_CODE_CHANGED`

## 1. Objective and scope

Find reusable open-source implementations adjacent to the Overwatch module's existing synthetic event-envelope, offline replay, and future observation-to-event pipeline. Compare technical fit, revision, license, runtime requirements, dependencies, scope, and failure semantics. Select at most one candidate for a future isolated fork/review.

This was a public-repository/documentation inspection only. No repositories were cloned, forked, or copied; no source code was executed; no datasets, game videos, model weights, or private assets were downloaded. No live game, account, provider, process, network, Lovense bridge, device, or actuation was accessed.

## 2. Constitution compliance receipt

- **Section 2 — immutable core:** no bridge, device transport, safety limit, versioned core contract, or lifecycle invariant changed.
- **Section 3 — least privilege:** candidate remains an offline observation/event-delivery prototype; no device-control, arbitrary network, filesystem, or background capability is proposed.
- **Section 4 — mandatory bridge:** no module-owned device transport. Any future product mapping must still pass through the shared versioned core adapter.
- **Section 12 — isolation:** public source review only; any future fork remains isolated/offline and cannot silently transition to live operation. No process inspection, game launch, anti-cheat interaction, traffic interception, or account operation.
- **Section 14 — queue and process:** one bounded research slice, additive evidence, no protected foundation change, no promotion, and no claim of measured process/resource gain.

## 3. Candidate implementations inspected

### Candidate A — modkit-events (preferred isolated fork candidate)

- **Repository:** https://github.com/maxxab/modkit-events
- **Exact revision:** `main` commit `34b0843a43aca73f5b770421de3c1bc8cd5c2dab` (2026-12-05).
- **Inspected artifacts:** README, `pyproject.toml`, `models.py`, `dispatch.py`, `consumer.py`, `claims.py`, `codec.py`, and consumer tests.
- **License/runtime:** MIT; package v0.2.0; Python `>=3.12`; base package declares no runtime dependencies. Redis and SQLAlchemy are optional extras.
- **Reusable patterns:** immutable event envelope with recursively frozen payload/metadata; bounded JSON encoding (byte and nesting limits); duplicate-key and non-finite-number rejection; ordered asynchronous dispatch; duplicate-aware claim states (`acquired`, `inflight`, `completed`); owner-token checks for claim completion/release.
- **Fit:** closest match to the module's need for versioned local observation events, deterministic dispatch, duplicate suppression, and explicit processing outcomes. MIT is compatible in principle with the repository's Apache-2.0 licensing posture, subject to retaining required notices and a proper license review.
- **Adversarial limitations:** the inspected model's event identity/name and recursive scalar checks use `isinstance`, so string subclasses are not excluded by exact-type validation. This is directly relevant to the existing F7 comparator-domain lesson: do not import the model wholesale without hardening accepted scalar types and nested values. Its lease is not an execution lock; the tests/documentation explicitly allow overlap after lease expiry. It does not provide exactly-once side effects, and retries can repeat earlier handler side effects.
- **Disposition:** `PREFERRED_FOR_ISOLATED_REVIEW_ONLY`. Do not add Redis/SQL adapters, background workers, or any command-dispatch role. First establish the companion's Python runtime and the shared core event contract.

### Candidate B — bubus

- **Repository:** https://github.com/browser-use/bubus
- **Exact revision:** `main` commit `dc2b3b53a129cbe1037f561a68c84ba68be4a653` (2026-11-30).
- **Inspected artifacts:** README, `pyproject.toml`, and MIT license.
- **License/runtime:** MIT; version 1.5.6; Python `>=3.11`; runtime dependencies include aiofiles, anyio, portalocker, Pydantic, typing-extensions, and uuid7.
- **Reusable patterns:** typed async/sync event handlers, FIFO processing, nested event causality/parent-child tracking, forwarding between buses with loop prevention, and write-ahead-log persistence.
- **Fit:** credible alternative if the eventual companion runtime is Python 3.11+ and requires richer event causality or persistent bus behavior.
- **Tradeoff:** significantly more runtime dependencies and more framework surface than the current standard-library-only replay tools require. WAL/persistence is not currently a demonstrated module need.
- **Disposition:** `ALTERNATIVE_REFERENCE; NOT_SELECTED`.

### Candidate C — Overwatch 2 Kill Feed Analyzer

- **Repository:** https://github.com/DelicateTulip61/Overwatch-2-Kill-Feed-Analyzer
- **Exact revision:** `main` commit `8e3ddee5b9c5ffda68279611ddba4636561d5a11` (2026-06-20).
- **Inspected artifacts:** repository metadata and README.
- **License:** no repository license detected; default copyright applies.
- **Described behavior:** real-time overlay, HSV/team-color kill-feed border detection, rolling eight-second fight-advantage score, Attack/Defend/Neutral recommendation, background crop recording, replay mode, and calibration mode.
- **Fit/risk:** narrow OW2 domain relevance, but the live overlay and tactical recommendation are outside the module's current feature exclusions. The missing license also prevents treating it as a code-fork source.
- **Disposition:** `DO_NOT_FORK; DO_NOT_INTEGRATE`. Use only as a discovery lead; do not reproduce its tactical advice or live-capture path.

### Candidate D — obsWatch

- **Repository:** https://github.com/RomeroPablo/obsWatch
- **Exact revision:** `main` commit `c59f1a45f1ccc94a93f5d24efa806e37e80ad090` (2026-06-07).
- **Inspected artifacts:** repository metadata and public README.
- **License:** no repository license detected; default copyright applies.
- **Described direction:** replay telemetry and CV-based analysis; README rejects memory/DLL/debugger approaches but proposes automatic replay playback and capture.
- **Fit/risk:** useful evidence that replay-derived telemetry is a distinct approach, but the repository is very small (three commits), has no license grant, and its automated replay-playback route is not appropriate for this offline-only work.
- **Disposition:** `REFERENCE_ONLY; DO_NOT_FORK`.

### Existing reference — Overwatch Replay Analyzer (ORA)

- Already inventoried as `OW2-SRC-054`; GPL-3.0, last commit 2018-07-30, and explicitly limited to non-Asian custom-game observer videos and OWL videos.
- It provides an offline video-to-timeline precedent, but it is a legacy Overwatch project, not verified for current Overwatch 2 retail, and not a drop-in module.
- Keep its code separate unless a future license strategy explicitly permits a GPL-3.0 component. Do not copy it into the Apache-2.0 project by default.

## 4. Comparative conclusion

| Candidate | Domain fit | License/fork status | Runtime/dependency fit | Main reusable value | Decision |
|---|---|---|---|---|---|
| modkit-events | High for local event delivery; not game-specific | MIT | Python >=3.12; no base runtime deps | Immutable envelopes, bounded codec, ordered dispatch, duplicate claims | Preferred isolated review |
| bubus | Medium; general event bus | MIT | Python >=3.11; six runtime dependency families | FIFO, causal tree, loop prevention, WAL | Alternative |
| OW2 Kill Feed Analyzer | High domain similarity | No license | Python; runtime requirements not fully reviewed | HSV/kill-feed exploration only | Do not fork/integrate |
| obsWatch | Medium/high replay relevance | No license | Python/CV plan; not fully reviewed | Replay telemetry concept | Reference only |
| ORA | High historical replay relevance | GPL-3.0 | Legacy Python/OpenCV | Video-to-event timeline precedent | Separate-license review only |

A repository's stars, forks, commit count, or author-reported claims are not evidence of correctness, safety, Overwatch 2 retail compatibility, or product suitability.

## 5. Recommended adjacent feature

Create an **offline observation-event delivery adapter** as an isolated research package, using a minimal subset of the `modkit-events` design rather than importing the entire framework:

1. Versioned, immutable observation envelope compatible with the future shared core contract.
2. Strict exact-type validation for event IDs, event names, schema versions, and nested values; reject subclass-controlled values where canonical ordering or identity depends on them.
3. Bounded JSON codec with maximum byte count and nesting depth; reject duplicate object keys, non-finite numbers, malformed timestamps, and unsupported fields.
4. Deterministic FIFO dispatch for observation events only.
5. Duplicate-aware consumer states with explicit `inflight`, `completed`, retry, and ownership-loss outcomes.
6. Explicitly document at-least-once/retry behavior and the possibility of duplicate handler side effects. Do not claim exactly-once.
7. Keep command intents, bridge actions, device control, and safety decisions entirely outside this adapter.

### Preconditions before a fork or implementation

- Pin the actual companion runtime version; the root README currently says no application runtime/build system/test command is defined.
- Complete/reconcile `TASK-CORE-002` and its shared event contract before binding a new module package to it.
- Create a separate fork/branch and preserve MIT notices; do not import optional Redis/SQL transports.
- Run a clean-room license and dependency review.
- Define a matched comparison against the existing standard-library replay path before deciding whether a dependency or fork adds value.

### Proposed offline acceptance tests

- Event-envelope immutability, deep snapshot, exact scalar types, and schema-version rejection.
- Byte/depth limits; duplicate JSON keys; NaN/Infinity; invalid UTF-8; malformed and oversized records.
- FIFO order under mixed sync/async handlers.
- Exact duplicate suppression and conflicting duplicate-ID rejection.
- Handler exception, cancellation, retry, stale claim token, lease expiry, and overlapping-owner behavior.
- No command/bridge/device fields or interfaces in the package.
- Stable output under input permutation where order is defined by the declared sequence/contract.
- Raw per-case outputs and exact source revision retained.

## 6. Evidence, claims, and limitations

- **Evidence class:** EXTERNAL + STATIC_REVIEW; design implications are DERIVATION.
- **New knowledge record:** `OW2-KNOW-029`, bounded claim about reusable event-delivery patterns and their compatibility limitations.
- **Adaptation:** `ADAPT-OW2-034`, PROPOSED / NOT_IMPLEMENTED / NOT_TESTED / NOT_PROMOTED.
- **No fork created.** No third-party source copied into the project.
- **No tests, compile, CI, benchmark, runtime, or package installation executed.**
- No performance, resource, product, publisher-policy, or live-use claim is made.
- Rights for actual Overwatch media/datasets remain separate and unresolved; this source-code scan does not grant media or game-data rights.
- `OW2-BLK-006` remains an external gate for real/private data, annotation truth, rights, production, and live use. It does not block this public-source read-only scan.
- `OW2-BLK-007` remains unrelated and unchanged; no F7 source/test changes were made.

## 7. Next bounded action

After the shared core event contract and application runtime are pinned, create a separate non-production fork/evaluation branch of `modkit-events` or a clean-room minimal port. Compare it with the current standard-library replay implementation on the same synthetic cases. Do not integrate it into the bridge or device-command path.
