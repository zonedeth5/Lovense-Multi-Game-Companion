# Research Work Checklist

All checklist changes are additive. Existing IDs and completed records are not rewritten. Parent completion requires every required descendant and dependency to be checked with evidence.

## RSCH-TSA-001 — Compare paired asynchronous timestamp-alignment strategies

Status: IN_PROGRESS; research-only; offline/synthetic.

- [x] RSCH-TSA-001.a — Commit frozen protocol, scenario definitions, tolerance/cap, and salt commitment before evaluation. Evidence: TIMESTAMP_ALIGNMENT_BENCHMARK_PROTOCOL_CYCLE56.md.
- [x] RSCH-TSA-001.b — Implement arrival-time-only, fixed-offset, and bounded-uncertainty-window comparators on identical fixtures. Evidence: timestamp_alignment_benchmark.py.
- [x] RSCH-TSA-001.c — Add invariant tests for paired fixtures, game separation, uncertainty cap, raw-pair reconciliation, and frozen salt/cardinality. Evidence: test_timestamp_alignment_benchmark.py.
- [x] RSCH-TSA-001.d — Execute exact predeclared 280-fixture design and verify CI on the tested commit. Evidence: GitHub Actions run 48712654666; SUCCESS; 38 unit tests passed; full-run salt/cardinality test executed.
- [x] RSCH-TSA-001.e — Preserve per-case outputs and report aggregate/adverse-tail comparisons. Evidence: local raw JSON SHA-256 45f612e3a99505b013f5151470b7410b14cb0fc6b9cbd2d27633fea37e43d482; TIMESTAMP_ALIGNMENT_COMPARISON_CYCLE56.md. Raw JSON remains a conversation-local artifact, not a Git-tracked file.
- [x] RSCH-TSA-001.f — Append bounded simulation claim without promoting it to empirical evidence. Evidence: SYN-C57-001 in SYNTHETIC_MATH_SIMULATION_CLAIMS.md.
- [x] RSCH-TSA-001.g — Append process-improvement candidate and architecture overhead audit. Evidence: PI-2026-12-11-001; ARCH-AUDIT-2026-12-11-RSCH-002.
- [x] RSCH-TSA-001.h — Update research branch state and next-step handoff. Evidence: STATE.yaml, Cycle 56 Turn 4 execution block.
- [ ] RSCH-TSA-001.i — Perform recursive checklist/artifact audit as second-to-last action. Pending until the audit action records its findings.
- [ ] RSCH-TSA-001.j — Update root YAML persistence footer and fetch back exact contents as the final action. No further tool actions after this step.
- [ ] RSCH-TSA-001 — Parent completion. Keep open until every required child is checked and final footer fetch-back is verified.

## Evidence and completion rules

- SIMULATION is not empirical game/provider evidence.
- Separate Overwatch 2 and Fortnite Zero Build strata; do not infer shared event semantics from shared synthetic code.
- Preserve false pairs, missed events, abstentions, and adverse tails.
- No real clock accuracy claim without measured source-clock calibration.
- No production merge, live game/account/network/bridge/driver/device interaction, or actuation is authorized by this checklist.

## YAML persistence state

```yaml
yaml_persistence_state_footer:
  protocol: "Offline signal-fusion research / multi-surface feature development"
  schema_version: "1.4"
  run: 1
  cycle: 57
  turn: "4"
  branch: "research/signal-fusion-pixel-mapping"
  current_step: "Paired synthetic timestamp-alignment comparison"
  status: "IN_PROGRESS; ROOT_FOOTER_FINAL_ACTION_PENDING; RESEARCH_ONLY"
  next_turn:
    step: "Evaluate bounded-window sensitivity to uncertainty miscalibration and one-to-many distractor ambiguity on an independently committed salt"
    acceptance: "Predeclared second batch; raw per-case outcomes; separate game strata; adverse tails; exact-revision CI; no real clock-accuracy claim"
```


## RSCH-TSA-002 — Reproducible uncertainty-miscalibration and one-to-many ambiguity sensitivity

Status: IN_PROGRESS; research-only; offline/synthetic.

- [x] RSCH-TSA-002.a — Predeclare independent salt commitment, factors, ambiguity transform, metrics, and falsifiers. Evidence: TIMESTAMP_ALIGNMENT_SENSITIVITY_PROTOCOL_CYCLE57.md; protocol commit 71c03b26491d9de7208a20b1542cceb1a42010c0.
- [x] RSCH-TSA-002.b — Run exploratory independent reimplementation to identify sensitivity patterns; preserve limitations and do not promote. Evidence: TIMESTAMP_ALIGNMENT_SENSITIVITY_EXPLORATORY_CYCLE57.md; exploratory only, committed runner NOT_EXECUTED, raw output NOT_PERSISTED.
- [ ] RSCH-TSA-002.c0 — Resolve protocol ambiguity before implementation: specify the exact deterministic displacement (magnitude, sign, and derivation), which B observations are duplicated, how distinct-truth distractors receive corrected-time coordinates, and transform ordering. Acceptance: protocol amendment is committed before runner code; no post hoc default is silently introduced. Status: BLOCKED on missing protocol parameters.
- [ ] RSCH-TSA-002.c — Implement the exact amended transform and factor sweep in a committed runner with raw matched-pair output. Status: BLOCKED pending RSCH-TSA-002.c0.
- [ ] RSCH-TSA-002.d — Add deterministic invariant tests for commitment, fixture cardinality, one-to-many transformation, pair reconciliation, and cap-induced abstention.
- [ ] RSCH-TSA-002.e — Execute exact-revision tests/CI; preserve raw per-case results and adverse tails.
- [ ] RSCH-TSA-002.f — Append verified synthetic claim and update research state/handoff after acceptance criteria pass.
- [ ] RSCH-TSA-002.g — Recursive checklist/artifact audit and exact final state/footer readback.
- [ ] RSCH-TSA-002 — Parent completion; keep open until all descendants pass.

