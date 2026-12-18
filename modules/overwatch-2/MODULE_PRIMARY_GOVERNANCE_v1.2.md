# Module Primary Governance Template

**Template version:** 1.2 (successor; v1.1 and v1.0 preserved unchanged)  
**Template authority:** Derived from STATE_CONSTITUTION.md and docs/governance/FOUNDATIONAL_AGENT_INSTRUCTIONS.md  
**Mutable region:** Only the append-only `## Execution Checklist — Mutable Region` section may be changed by an autonomous loop.

> Create one copy per module or large programming objective. Replace template tokens only during first-time initialization. After initialization, all prose, rules, pointers, scope, and acceptance definitions are frozen. The loop may update checklist item status and append checklist records only. Any other change requires a successor version and explicit user approval.

## 1. Identity and authority

- Module/objective ID: `MOD-OW2`
- Display name: `Overwatch 2 Game Event Module`
- Parent product: `Local Multi-Game Lovense Companion`
- Source foundation version/commit: `STATE_CONSTITUTION.md v1.2; community-development; constitution blob ec238fada77fd2de36879c38f759d1ba3491a316; template v1.0 blob b6ae48967213704af754d0915bbcc7a72e97c353; foundational instructions v1.0 blob 9b8a610727a7d06e26c5d9fc8f5c141b6f76c706`
- Module-specific agent instructions: `AGENT_INSTRUCTIONS.md`
- Work checklist: `WORK_CHECKLIST.md`
- Task queue: `../../docs/governance/OUTSTANDING_TASKS.md`
- Process improvement ledger: `../../docs/governance/PROCESS_IMPROVEMENT_LEDGER.md`
- Current state footer: `../../YAML_PERSISTENCE_STATE_FOOTER.yaml`

The project constitution, this module governance document, and the module's declared interface/safety contracts are protected. The process-improvement loop has no authority to change product goals, feature requirements, safety invariants, module permissions, or design tradeoffs.

## 2. Scope and completion boundary

**Goal:** Provide an isolated Overwatch 2 profile that can transform supported, policy-reviewed Overwatch event observations into versioned normalized events and, only through the shared Lovense bridge contract, user-authorized companion intents.

**Scope:** Overwatch 2 only. Overwolf Game Events Provider (GEP) is an investigated candidate source, not a guaranteed or exclusive source. The currently inspected Overwolf page is titled "Overwatch"; exact Overwatch 2 identity, game ID, production/development availability, feature uptime, and publisher permission for this product's precise use remain unverified. Keep these as explicit gates.

**Inputs:** Officially documented/provider-approved event and info payloads; user-directed events; authorized offline recordings; synthetic fixtures. No process memory, code injection, game-file modification, traffic interception, anti-cheat interaction, private endpoints, or unsupported bypasses.

**Outputs:** Raw observation records kept separate from normalized event envelopes; source status/health; diagnostics with data minimization; typed intents submitted only to the shared bridge boundary. The module owns no device transport and cannot independently actuate devices.

**Feature candidates:** match/game state; game mode/type/queue; map and match identifiers/outcomes; kill, assist, death, roster. These are candidates for offline schema work, not enabled gameplay features. Avoid deriving enemy location, health, ability state, ultimate readiness, or other competitive intelligence.

**Dependencies:** Shared core bridge adapter and command authorization contracts; source-specific policy assessment; exact source availability and current status; user-controlled activation.

**Acceptance:** Complete source/policy dossier; versioned raw/normalized schemas; deterministic offline fixtures; lifecycle/reconnect/error/ordering/deduplication contract tests; no direct device transport; no unsafe data enrichment; exact repository readback. Live use and device behavior remain deferred to a separate joint user-approved verification gate.

## 3. Atomic read map

Every turn reads only the required atomic instruction set, not every source document in full:

| Read tier | Pointer | When required |
|---|---|---|
| R0 — compact compliance | `docs/governance/ATOMIC_READ_MAP.md#turn-open` | Every turn; first |
| R1 — immutable invariants | `STATE_CONSTITUTION.md#2-4`, `#12`, `#14` | Every turn; fetch current version, inspect named sections |
| R2 — this module's binding rules | This file: Sections 1–8; module `AGENT_INSTRUCTIONS.md` | Every turn; read once, then section-level retrieval on subsequent turns |
| R3 — current work state | Module `WORK_CHECKLIST.md`, `TASK_HANDOFF.md`, relevant queue item | Every turn |
| R4 — process learning | `PROCESS_IMPROVEMENT_LEDGER.md` index and only entries matching the current task/category | Every turn; do not reread unrelated entries |
| R5 — technical references | Exact API, architecture, source, and test docs referenced by the current checklist item | Only when needed for that item |
| R6 — complete source refresh | All applicable foundations and source docs | First-time run, foundation version change, suspected contradiction, or explicit audit |

Atomic pointers must resolve to a stable file plus heading/anchor. If an anchor is missing, report it and use the smallest containing section; do not silently guess. Cache no content across a foundation version change.

## 4. Agent skill routing

The module-specific `AGENT_INSTRUCTIONS.md` selects the task-specific skill sequence. Use installed skills through `skills__read` when their trigger applies; do not copy entire skill bodies into every automation prompt.

Core skill pointers:
- `skills://plugins/superpowers/using-superpowers/skill.md` — skill discovery and invocation discipline.
- `skills://plugins/superpowers/brainstorming/skill.md` — scope/approach clarification before novel feature design.
- `skills://plugins/superpowers/writing-plans/skill.md` — multi-step implementation plans after design approval.
- `skills://plugins/superpowers/test-driven-development/skill.md` — implementation with tests.
- `skills://plugins/superpowers/systematic-debugging/skill.md` — unexpected failures.
- `skills://plugins/superpowers/verification-before-completion/skill.md` — before claiming completion.
- `skills://plugins/superpowers/writing-skills/skill.md` — creating or changing reusable skills.

Load only the applicable skill and supporting reference files. Record skill URI/version or retrieval date and the task that triggered it in the module handoff. If a required skill is unavailable, record the blocker and use only an explicitly approved fallback.

## 5. First-time initialization — mandatory checklist

The first run for each new module/objective must complete or explicitly defer every item below before ordinary implementation tasks are claimed:

1. Read and record source constitution, primary governance, module template, relevant safety and bridge contracts, and process-ledger index.
2. Assign stable module/objective ID and create the module workspace from `MODULE_WORKSPACE_TEMPLATE.md`.
3. Copy this primary governance template and replace identity tokens; record source revision and hashes.
4. Create module-specific `AGENT_INSTRUCTIONS.md` with scope, feature taxonomy, source hierarchy, implementation approach, applicable skill routing, acceptance criteria, and exact read pointers.
5. Create `MODULE_BRIEF.md`, `WORK_CHECKLIST.md`, `TASK_HANDOFF.md`, `SOURCE_REGISTER.md`, architecture overview/contracts, safety/policy assessment, and test plan.
6. Enumerate all known features and decompose the objective into three or more tiers as needed; create stable unchecked child items for unfinished work.
7. Record data/event source options, technical feasibility, licensing, privacy, and per-platform policy disposition separately.
8. Define local/offline mocks, deterministic fixtures, acceptance tests, baseline metrics, and raw-result locations.
9. Map reusable process-ledger entries to this module; record adopted, rejected, deferred, and not-applicable entries with reasons.
10. Add all module tasks and dependencies to the shared outstanding queue.
11. Verify exact file paths, template token replacement, internal pointers, checklist coverage, and repository readback.
12. Append first-run initialization evidence and exactly one next bounded action to the handoff and state footer.

## 6. YAML state-persistence footer contract

Every user-visible project turn and scheduled run ends with one complete YAML footer conforming to the current root `YAML_PERSISTENCE_STATE_FOOTER.yaml` schema. The footer is the machine-readable state pointer, not a narrative summary.

### Required formatting
- Emit one fenced YAML block at the end of the report; valid YAML 1.2.
- Use two-space indentation, lowercase snake_case keys, quoted strings for identifiers/status text, and native numbers/booleans/null where appropriate.
- Exactly one top-level key: `yaml_persistence_state_footer`.
- Preserve every required schema field. Optional fields may be added only through a successor schema version.
- Use `UNKNOWN` for unknown counters/identities, `NOT_RUN` for unexecuted work, and `NOT_COMPUTED` for uncomputed hashes/metrics. Never invent values.
- Current step describes the action actually completed. `next_turn` contains exactly one next bounded action.
- Record evidence class and evidence status separately. Simulation never means empirical verification.
- Keep artifact paths and commit/readback identities exact. Never state local PC writes unless confirmed by an actual local-computer action.
- The footer is updated additively in the root state file after each completed repository run; never silently drop existing fields. A schema migration requires an explicit successor version and mapping.

### Required semantic fields
At minimum: protocol/schema version; project/module identity; run/cycle/turn/step; status; branch and exact commit when known; immutable foundation versions; current task ID; checklist delta; process/planning/housekeeping allocation; assumptions; evidence and claim classes; artifact paths/readback; blockers; safety/live-test status; and one next action.

### Compact reference shape
```yaml
yaml_persistence_state_footer:
  protocol: "<project>/<loop>"
  schema_version: "1.0"
  project: "<project-id>"
  module: "<module-id>"
  run: 1
  cycle: 1
  turn: "UNKNOWN"
  current_step: "<completed bounded action>"
  status: "<controlled status>"
  branch: "<branch>"
  commit: "<exact SHA or UNKNOWN>"
  foundations:
    constitution: "<path@version>"
    module_governance: "<path@version>"
    module_instructions: "<path@version>"
    protected: true
  task:
    id: "<stable task ID>"
    checklist_completed: []
    checklist_remaining: []
    process_improvement_delta: []
  allocation:
    product_execution_percent: 87.5
    planning_percent: 2.0
    process_improvement_percent: 9.5
    housekeeping_percent: 0.5
    measurement: "PLANNED_ALLOCATION_NOT_RUNTIME_TELEMETRY"
  assumptions: []
  evidence:
    status: "NOT_RUN"
    class: "DEFINITION"
    tests: "NOT_RUN"
    live_verification: "DEFERRED_TO_JOINT_VERIFICATION"
  artifacts:
    changed_paths: []
    readback: "NOT_RUN"
  blockers: []
  next_turn:
    step: "<one next bounded action>"
    scope: "<precise boundary>"
```

The example is a schema illustration, not reusable project telemetry. Copy the current root footer values for actual state.

## 7. Change control and only mutable region

Autonomous loops may edit only checkbox state and append dated execution rows inside the section titled `Execution Checklist — Mutable Region`. They may not change this document's prose, scope, acceptance criteria, pointers, YAML contract, or skill routing. Corrections are proposed in a separate change request. User approval creates a successor version; preserve the old file and add a migration map.

## Execution Checklist — Mutable Region

This is the sole autonomous edit surface. Preserve all prior rows and append new rows. Do not rewrite completed history.

- [x] G01 — First-time initialization completed; synthetic fixture creation/execution remains a queued implementation task.
- [x] G02 — Module workspace cloned and source manifest recorded.
- [x] G03 — Module-specific agent instructions created and read back.
- [x] G04 — Required module documents created and pointers validated.
- [x] G05 — Three-tier feature/work checklist populated.
- [x] G06 — Sources, risks, and policy dispositions registered.
- [ ] G07 — Test fixtures, baselines, and acceptance plan defined.
- [x] G08 — Applicable process improvements mapped.
- [x] G09 — Queue dependencies and task IDs registered.
- [x] G10 — YAML footer schema and current state validated.
- [x] G11 — First-run readback and handoff completed.

### Append-only execution records

| Date | Run/turn | Checklist ID | Result/evidence | Artifact/readback | Next |
|---|---|---|---|---|---|
| 2026-12-10 | Run 1 / Cycle 42 / Turn 1 | G02-G06,G08-G11,G01 | Bootstrap complete; G07 fixture artifacts/execution explicitly deferred to TASK-OW2-TEST-001; root footer updated and all module paths fetched back | modules/overwatch-2/; community-development | TASK-OW2-SRC-001 |


## Claim ownership and per-turn architecture audit — 2026-12-11

This module is a product-module builder. It ingests complete full-text external papers relevant to Overwatch 2, records source claims and separately derived adaptations, and submits only gate-qualified claims to the shared promoted-claims ledger. It does not own the research branch's synthetic/math/simulation claim ledger; that responsibility belongs to Governance Queue Steward. ArXiv hosting does not establish peer review or publication. Full provenance, version, methods, assumptions, limitations, counterevidence, falsifiers, and project-specific acceptance evidence are required. Every turn also records a lightweight end-to-end architecture-overhead audit in the shared audit ledger, distinguishing measured values from static inference.


## Successor amendment v1.1 — video research, processing, telemetry, and annotation variable registry

**Amendment authority:** Explicit user instruction on 2026-12-18 to incorporate the GitHub Overwatch video catalog and all tracked processing/labeling variables into governance and the root YAML footer. The v1.0 source is preserved unchanged. This successor adds a research/annotation governance layer; it does not relax the original product, safety, provider, or actuation constraints.

### A. Source catalog authority and selection

- Canonical catalog: `modules/overwatch-2/research/OVERWATCH_VIDEO_INGESTION_CANDIDATES_2026-12-18.md`.
- Catalog blob at amendment preparation: `e246e4aea8e3b41ba9741242b45ac0f674df992e`.
- Catalog entries are discovery candidates, not evidence of rights clearance, complete playback review, or training eligibility.
- Preserve each candidate's stable catalog ID, canonical video ID/URL, title, creator/channel, publication date, duration, view/like counts when available, description, language, game/version/patch, role, hero, map, mode, category, chapters, discovery query, observed/inferred status, rights/acquisition status, duplicate key, last-checked timestamp, ingestion state, and error/retry history.
- Apply the active research selection rule: 2026 uploads only; healer/support examples overrepresented; Moira and Kiriko prioritized. Older candidates remain historical references and must not silently enter the selected training/backtest cohort.
- Deduplicate by canonical YouTube video ID. Preserve source collections separately from individual video records.
- Catalog accounting currently contains inconsistent checkpoint statements (including 103 unique URL records, 22 verified in a later research-note status, and an earlier “not yet 100 verified” header). Do not collapse these into one count. Reconcile by counting individual records and verification states directly before reporting catalog completion.

### B. Ingestion and processing variables

**Source identity and eligibility**
- `source_id`, `source_revision_id`, `source_url`, `canonical_video_id`, `catalog_record_id`, `title`, `creator_id`, `creator_name`, `publication_date`, `upload_year`, `duration_seconds`, `view_count`, `like_count`, `description`, `language`, `game`, `game_version`, `patch_id`, `role`, `hero`, `map`, `mode`, `category`, `chapter_timestamps`, `discovery_query`, `metadata_observed_at`, `metadata_completeness`, `duplicate_key`, `last_checked_at`, `eligibility_state`, `rights_state`, `acquisition_authorization`, `ingestion_state`, `retry_count`, `last_error`, `error_history`.

**Stream and media inspection**
- `container_format`, `video_stream_count`, `audio_stream_count`, `video_codec`, `audio_codec`, `pixel_format`, `width`, `height`, `nominal_frame_rate`, `average_frame_rate`, `variable_frame_rate_indicator`, `duration`, `frame_count`, `stream_timebase`, `audio_sample_rate`, `channel_layout`, `keyframe_index`, `stream_metadata`, `probe_tool_version`, `probe_status`.

**Timestamp, frame, and chunk lineage**
- `timestamp_map_revision_id`, `frame_index`, `source_pts`, `source_dts`, `timebase_num`, `timebase_den`, `presentation_timestamp_seconds`, `decode_timestamp_seconds`, `timestamp_uncertainty_lower`, `timestamp_uncertainty_upper`, `timestamp_monotonicity`, `equal_pts_group_id`, `segment_id`, `chunk_id`, `chunk_start_ordinal`, `chunk_end_ordinal`, `chunk_start_pts`, `chunk_end_pts`, `decode_start_keyframe`, `primary_owner_id`, `context_overlap_refs`, `boundary_kind`, `chunk_plan_revision`, `decode_status`, `quarantined_frame_state`.

**Worker and resource telemetry**
- `worker_id`, `worker_revision`, `decoder_name`, `decoder_version`, `encoder_name`, `encoder_version`, `hardware_acceleration_mode`, `device_id`, `job_id`, `attempt_id`, `lease_state`, `retry_reason`, `queue_wait_seconds`, `decode_seconds`, `transfer_seconds`, `processing_seconds`, `wall_clock_seconds`, `frames_decoded`, `frames_emitted`, `frames_dropped`, `duplicate_frames_processed`, `throughput_fps`, `video_minutes_per_wall_minute`, `peak_memory_bytes`, `cpu_time_seconds`, `gpu_utilization`, `gpu_memory_bytes`, `input_bytes`, `output_bytes`, `allocated_storage_bytes`, `cache_bytes`, `quota_bytes`, `free_space_bytes`, `resource_sample_interval`, `resource_measurement_status`.

**Processing quality and sampling**
- `sampling_tier`, `sampling_rate_fps`, `sampling_interval_seconds`, `native_frame_rate`, `coarse_candidate_interval`, `focused_interval`, `dense_refinement_interval`, `scene_change_score`, `audio_change_score`, `ocr_candidate_score`, `visual_candidate_score`, `event_candidate_recall`, `frame_timestamp_error_seconds`, `mean_timestamp_error_seconds`, `max_timestamp_error_seconds`, `timestamp_agreement_status`, `decode_completeness`, `processing_status`.

### C. Gameplay telemetry and annotation variables

**Immutable lineage references**
- `source_revision_id`, `timestamp_map_revision_id`, `frame_index`, `source_pts`, `timebase`, `chunk_id`, `evidence_frame_refs`, `evidence_audio_refs`.

**Event identity and context**
- `match_id`, `engagement_id`, `event_id`, `event_type`, `event_family`, `actor`, `actor_hero`, `target`, `target_hero`, `team`, `role`, `map`, `mode`, `composition`, `patch_id`, `match_phase`, `fight_context`, `event_start_time`, `event_end_time`, `start_time_interval`, `end_time_interval`.

**Player, ally, enemy, and game state**
- `player_state`, `player_health`, `player_alive_state`, `player_position`, `ally_state`, `ally_health`, `ally_damage_exposure`, `ally_proximity`, `enemy_state`, `enemy_identity`, `enemy_proximity`, `threat_level`, `line_of_sight_state`, `cover_state`, `position_ready_state`, `exit_route_state`, `objective_state`, `round_state`.

**Ability and response state**
- `ability_name`, `ability_state`, `ability_ready_state`, `ability_used_state`, `cooldown_state`, `ultimate_available_state`, `ultimate_used_state`, `support_response_type`, `healing_action`, `damage_action`, `defensive_action`, `reposition_action`, `escape_action`, `response_target`, `response_relevance`.

**Outcome and annotation quality**
- `outcome`, `target_survival`, `elimination_state`, `engagement_outcome`, `space_change`, `advantage_conversion`, `annotation_state`, `event_confidence`, `actor_identity_confidence`, `target_identity_confidence`, `timestamp_uncertainty`, `model_revision`, `review_state`, `reviewer_decision`, `adjudication_state`, `abstention_reason`.

Use annotation states `OBSERVED`, `INFERRED`, `AMBIGUOUS`, `MISSING`, `UNDEFINED`, and `ORDER_UNRESOLVED`. Event confidence, identity confidence, and timestamp uncertainty are distinct quantities. Model agreement is not ground truth.

### D. Temporal-envelope and engagement timing variables

Preserve the catalog's existing timing variables:
- `t_position_ready`: earliest observed usable position/angle with cover and exit route.
- `t_tank_commit`: first observable tank commitment to engage or contest space.
- `t_support_response`: first relevant support utility/healing/damage response.
- `t_enemy_response`: first observable opposing resource or pressure response.
- `t_space_change`: first observable gain, loss, or abandonment of relevant space.
- `t_conversion`: first observable advantage conversion, disengage, or lost-fight state.

Derived quantities:
- `delta_t_position_commit = t_tank_commit - t_position_ready`.
- `delta_t_support = t_support_response - t_tank_commit`.
- `delta_t_enemy = t_enemy_response - t_tank_commit`.
- `delta_t_space = t_space_change - t_tank_commit`.
- `delta_t_conversion = t_conversion - t_tank_commit`.

Represent each event as `E_i = (t_i, [l_i,u_i], q_i, s_i, b_i)`, retaining nominal time, uncertainty bounds, annotation quality, source, and clock/timebase. For events A and B on a validated common clock, `Delta(A→B) = [l_B-u_A, u_B-l_A]`. Preserve negative intervals. If the interval straddles zero, mark `ORDER_UNRESOLVED`. An interval is `UNDEFINED` when an endpoint is absent, event identity is ambiguous, clocks cannot be reconciled, uncertainty is unbounded, or event definitions are incompatible. For anchor (t_0) and declared event set S, `Env(S|t0) = [min_i(l_i-u0), max_i(u_i-l0)]`. This is an observed spread, not an optimal window, causal window, or performance score.

Additional context variables: `engagement_anchor_id`, `engagement_anchor_time`, `event_set_id`, `clock_mapping_revision`, `clock_mapping_uncertainty`, `clip_left_censored`, `clip_right_censored`, `fight_boundary_state`, `interval_defined_state`, `interval_order_state`, `sample_size`, `missingness_rate`, `annotation_agreement`.

Never subtract timestamps from incompatible clocks; never impute missing times as zero; never merge separate fights under one anchor; retain clip censoring and uncertainty bounds.

### E. Event taxonomy and first relationship target

Initial event families: `THREAT`, `DIVE_INITIATION`, `SUPPORT_RESPONSE`, `DEFENSIVE_ACTION`, `OFFENSIVE_ACTION`, `ELIMINATION`, `SPACE_CHANGE`, `OUTCOME`.

First relationship target: `THREAT → SUPPORT_RESPONSE`, with Moira and Kiriko prioritized. Next candidate relationships, not current acceptance targets: `DIVE_INITIATION → TARGET_SURVIVAL`; `COOLDOWN_OR_ULTIMATE_USE → ENGAGEMENT_OUTCOME`.

### F. Evaluation, backtest, and model variables

- `creator_group_id`, `video_group_id`, `match_group_id`, `train_split`, `validation_split`, `test_split`, `chronological_holdout`, `hero_stratum`, `role_stratum`, `map_stratum`, `mode_stratum`, `patch_stratum`, `composition_stratum`, `event_precision`, `event_recall`, `event_f1`, `boundary_onset_error`, `boundary_offset_error`, `temporal_iou`, `interval_coverage`, `timing_error`, `relationship_accuracy`, `outcome_calibration`, `brier_score`, `abstention_rate`, `abstention_quality`, `false_events_per_minute`, `duplicate_event_rate`, `review_time_per_video_minute`, `held_out_creator_performance`, `held_out_match_performance`, `rank_stratum_performance`, `hero_stratum_performance`, `confidence_calibration_error`, `baseline_revision`, `evaluation_protocol_revision`.

Split by creator/video/match groups, not random frames. Report metrics by hero, role, map, mode, patch, composition, and rank when available. Keep event recognition, temporal relationship reasoning, and outcome prediction as separate evaluation targets.

### G. Data-state and evidence semantics

- Unknown or unmeasured values must remain explicitly unavailable with a reason; zero is a measured value, not a missing-value substitute.
- Distinguish `DECLARED`, `OBSERVED`, `DERIVED`, `SIMULATED`, `EXTERNAL`, and `EMPIRICAL` evidence.
- Simulation and synthetic fixtures validate mechanics and contracts only; they do not establish real-video accuracy or empirical transfer.
- Every label must retain source/frame/timestamp lineage and model/annotation revision.
- Human review corrections are append-only revisions; preserve original model proposals and disagreement.
- Rights and acquisition authorization are independent from technical accessibility and metadata discovery.
- No model training, real-media annotation, external media acquisition, production use, or live-game testing without the applicable separate authorization and evidence gates.

### H. Processing and labeling acceptance measures

Track independently: event candidate recall, event precision, boundary error, actor/target identification accuracy, relationship accuracy, abstention rate and quality, review time per video minute, throughput, peak memory, CPU/GPU utilization, transfer/decode time, storage expansion, duplicate processing, dropped frames, timestamp error, and decode completeness. No threshold is approved until it is pre-registered and validated against independently reviewed eligible examples.

### I. Change control and migration

This v1.1 successor preserves v1.0 as the immutable baseline. The extension governs research catalog, offline processing, gameplay annotation, temporal analysis, and evaluation variables only. It does not alter the product feature scope, source authorization, competitive-integrity restrictions, shared bridge contracts, device authorization, or live-test gate. Root YAML footer schema remains version 1.2; this is an additive state payload, not a breaking schema migration.


## Successor amendment v1.2 — mandatory turn-open governance, process memory, two-claim intake, and complete footer

**Authority:** Explicit user direction on 2026-12-18. This successor supplements v1.1 and preserves all prior scope, product, safety, source, and evidence restrictions.

### 1. Mandatory governance read at the beginning of every project turn
- At the beginning of every MOD-OW2 project turn, before substantive research, design, analysis, or implementation, fetch and read the complete current Overwatch module primary governance document.
- Verify its exact branch, version, path, and blob SHA. Do not rely on cached conversation text or a prior-turn read.
- Then complete the Atomic Read Map turn-open requirements, including the complete Shared Agent Knowledge read, current constitution/foundational invariants, task/issue preflight, queue, checklist, handoff, process-ledger index, root YAML footer, and applicable safety gates.
- If the current governance document or any mandatory turn-open source cannot be read, stop affected substantive work and record the precise blocker. A partial excerpt is not a substitute for the required full governance read.
- Record the governance and process-memory blob SHAs in the sign-in/read receipt.

### 2. Process-memory maintenance
- Treat `docs/governance/SHARED_AGENT_KNOWLEDGE.md` as the canonical cross-loop process-memory register. Read its complete current contents at turn opening.
- After work, append durable user decisions, changed invariants, verified repository facts, reusable methods, or material corrections with provenance, evidence class, status, limitations, and falsifier/review trigger.
- Do not append transient narration. If no durable memory change is warranted, record `NO_NEW_MEMORY_CHANGE` in the turn receipt.
- Preserve append-only history. Corrections must supersede prior entries rather than rewrite them.
- ChatGPT saved memory may also be updated when the user directs a durable preference or workflow change; it does not replace repository process memory.

### 3. Two-claim per-turn intake target
- For every MOD-OW2 research/project turn, target **two new high-signal, source-backed claims per turn**, with a hard maximum of two new claims.
- Prefer complete full-text primary sources, peer-reviewed papers, technical reports, official documentation, or reproducible pinned artifacts appropriate to the claim. For literature claims, inspect the full text and record publication/peer-review status; an abstract or search snippet alone is insufficient.
- Route records to the correct source/intake, adaptation, or research-branch claim ledger according to the ownership rules. Keep source claims, project adaptations, and promoted claims distinct.
- Each claim must include a stable ID; exact bounded statement; source and revision/date; author/organization; retrieval date; method; scope; assumptions; limitations; uncertainty/confounders; alternative explanations; counterevidence; falsifier/review trigger; evidence class; verification state; and project implication/adaptation status.
- Do not fabricate or lower the evidence threshold to meet the count. If fewer than two defensible new claims are available, record the actual search scope, why the remaining slot(s) failed the quality gate, and `NO_NEW_CLAIM` for each unfilled slot.
- This two-claim target supersedes the one-claim-per-turn wording in earlier process guidance for MOD-OW2 only. It does not authorize multiple task objectives, skipped stages, broader implementation scope, or promotion without the existing gates.

### 4. Complete YAML footer on every project response
- Every user-visible MOD-OW2 project response must end with one complete, valid YAML persistence footer reflecting the current root schema and all required semantic fields. Never omit it or substitute an abbreviated status paragraph.
- Preserve the single top-level key `yaml_persistence_state_footer`, required fields, exact known identifiers/revisions, and explicit `UNKNOWN`, `NOT_RUN`, `NOT_CHECKED`, or `NOT_COMPUTED` states where appropriate.
- After repository work, update the canonical root `YAML_PERSISTENCE_STATE_FOOTER.yaml` additively, fetch it back, and verify exact content/blob identity before claiming persistence.
- Keep counters unchanged until the latest repository state establishes the next valid run/cycle/turn. Do not infer counters from conversational turn count.
- The footer must state the current stage and position, current task/workstream, evidence/claim status, changed artifacts and readback, blockers, safety gates, and exactly one next bounded action.

### 5. Unchanged constraints
This amendment does not change the nine-stage sequence, one-bounded-objective rule, task ownership, source rights or acquisition authorization, synthetic/offline restrictions, leakage-safe evaluation requirements, pipeline fork/vote gate, Lovense bridge boundary, device safety controls, or live-use approval requirements.
