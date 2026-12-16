# Overwatch 2 Offline Features

## Match lifecycle projection

`session_lifecycle.py` is a pure reducer for normalized Overwatch event
envelopes. Version 0.1 supports only:

- `match.started`
- `match.ended`

It returns a new immutable `MatchLifecycleState` and a transition
disposition (`APPLIED`, `DUPLICATE_IGNORED`, or `ABSTAINED`).

Example:

```python
from features import MatchLifecycleState, reduce_match_lifecycle

state = MatchLifecycleState()
transition = reduce_match_lifecycle(state, normalized_event)
state = transition.state
```

The envelope must use schema version `0.1`, game ID `overwatch_2`, an
offline source class (`LOCAL_SIMULATION` or
`OFFLINE_ARTIFACT_ANALYSIS`), a ready source health state, and a live-use
disposition of `OFFLINE_ONLY` or `LIVE_DISABLED`.

The reducer does not invent match IDs or event times. It does not infer event
ordering from the optional source sequence; state transitions follow input
arrival order only. If a match ID is absent, one initial start/end pair can be
represented, but the reducer abstains from identifying a subsequent match
after an ID-less match has ended. Conflicting or orphan events produce
`UNKNOWN` rather than a guessed state.

Recent exact event IDs are retained for idempotency, bounded to 512 entries.
A replay older than that retention window is not guaranteed to be recognized.

## Safety and integration boundary

This feature is offline-only. It does not subscribe to Overwolf, inspect a
game process, access an account, use network traffic, call the Lovense bridge,
or actuate a device. It is not yet integrated with a provider adapter or
shared application UI. Live use remains disabled and requires separate
source, policy, core-contract, and user-approval gates.

## Tests

From `modules/overwatch-2`:

```powershell
$env:PYTHONPATH = "features"
python -m unittest discover -s features/tests -v
```

The feature branch CI runs this suite together with the existing dataset-audit and provider-status parser regressions, then compiles the offline Python modules.

## Match context projection

`context_projection.py` projects the normalized `map`, `game_mode`,
`game_type`, and `game_queue_type` fields from an offline envelope.

- Missing or blank values remain `UNKNOWN`; non-string values become
  `UNKNOWN` with `INVALID_VALUE` provenance.
- Non-empty strings are preserved as `PRESENT_UNVALIDATED`. No catalog
  validation, aliases, defaults, or inference are applied.
- Every field carries its source adapter, source version (or `UNKNOWN`),
  and evidence reference.
- Wrong game, unsupported schema/source, unhealthy source, or non-offline
  disposition abstains without emitting context.

The field names are candidate normalized keys only. This component does not
establish current Overwatch 2 retail GEP compatibility or live-use permission.

## Context snapshot/update reducer

`context_snapshot_reducer.py` applies successive `ContextProjection` results
without inferring timestamps, ordering, or missing values. Each field reports
`INITIALIZED`, `CHANGED`, `UNCHANGED`, `BECAME_KNOWN`, `BECAME_UNKNOWN`,
or `UNKNOWN`. Value equality is separate from provenance changes; when values
are unchanged, the newest accepted snapshot's provenance is retained. An
abstained projection is a no-op and preserves the previous state object.

## Context quality / eligibility classification

`context_quality.py` classifies a `ContextProjection` without supplying
missing values or interpreting map/mode/queue vocabulary.

- `COMPLETE_UNVALIDATED`: all four fields are nonblank strings, each has
  `PRESENT_UNVALIDATED` provenance, and each has nonblank adapter, version,
  and evidence-reference lineage. This is structural completeness only; it
  does not certify that values belong to a recognized catalog.
- `PARTIAL`: at least one field is structurally usable, but one or more fields
  are missing or invalid.
- `UNUSABLE`: the projection abstained/is malformed or no field is usable.
- The result separately lists usable, missing, and invalid fields. Explicit
  `UNKNOWN`, `INVALID_VALUE`, and `PRESENT_UNVALIDATED` distinctions are
  preserved; no defaults, aliases, or inference are applied.

This classifier is an offline eligibility signal only. It does not establish
provider compatibility, live-use permission, or production readiness.

## Combat event candidate policy gate

`combat_event_policy.py` classifies already-normalized `combat.kill`,
`combat.assist`, and `combat.death` candidates. Only an explicitly
`SELF_CONFIRMED` recipient scope can be labelled `OFFLINE_CANDIDATE`;
`OTHER` is `EXCLUDED`, and `UNKNOWN` abstains. Unsupported event types,
non-offline sources, unhealthy sources, and policy dispositions that do not
explicitly remain offline also abstain.

Every result carries `policy_status="LIVE_DISABLED"`. The classifier emits
no player identity fields, does not parse provider payloads, does not establish
that an event is true, and does not authorize haptic mapping, collection, or
actuation. Exact source field mapping and publisher permission remain
unresolved; this is a normalized synthetic contract only.


## Roster privacy projection

`roster_privacy.py` accepts only an already-normalized `roster.updated` envelope from an offline source. It emits aggregate counts only: valid participant records, malformed records, recognized identifier fields removed, and unrecognized fields discarded. It never returns participant records, identifier values, unknown field values, or nested payloads.

- Only schema `0.1`, game `overwatch_2`, offline source classes, healthy/degraded source state, and `OFFLINE_ONLY` / `LIVE_DISABLED` dispositions are accepted.
- Live provider sources and non-offline dispositions abstain.
- Roster and participant-record sizes are bounded.
- The output is permanently marked `LIVE_DISABLED`; no player-level output, mapping, bridge call, or device actuation is provided.
- This is an offline privacy-minimization utility, not a provider integration or authorization to collect roster data.

Test: `python -m unittest discover -s features/tests -p "test_*.py" -v`.

## Aggregate-only offline roster fixture replay

`offline_roster_replay.py` connects the roster privacy projector to a finite synthetic fixture stream. It returns fixture-level totals only: events seen/applied/abstained, participants counted, malformed entries, identifier fields removed, and unrecognized fields discarded. It does not retain raw events or return per-event metadata, participant records, or identity values. Input fixtures are not mutated; iterable inputs are consumed once; processing is bounded to 10,000 events. Every result remains `LIVE_DISABLED`.

This is an offline fixture adapter only. It is not connected to a live event bus, provider, application UI, persistence layer, Lovense bridge, or device. Test with `python -m unittest discover -s features/tests -p "test_*.py" -v`.

## Round lifecycle reducer

`round_lifecycle.py` reduces the normalized synthetic event types
`round.started` and `round.ended`. Both `match_id` and `round_id` are
required; missing identity is rejected rather than inferred. Conflicting
starts, orphan ends, and mismatched end identities abstain without replacing
the accepted state. Exact event IDs and semantic duplicate starts are handled
idempotently, with recent event-ID retention bounded to 512 entries.

This is a normalized offline contract only. It does not establish that the
current Overwatch 2 provider emits these event names or identity fields, and
it does not infer round ordering from timestamps or sequence numbers. All
results remain offline-only; no provider, game, bridge, UI, or device is used.


## Unified offline match/round session timeline

`session_timeline.py` combines the match and round lifecycle reducers into a
single bounded replay. Each event must carry a unique, non-negative integer
`timeline_order` supplied by the offline fixture/replay caller. The timeline
sorts only by this explicit contract; it does not infer order from timestamps
or provider sequence fields. Missing, invalid, or duplicate order values
reject the entire batch before any reducer runs.

Round events are accepted only while the corresponding match is active and
the round's match identity agrees with the active match. Round state resets at
a successfully applied match boundary. Reducer-level ambiguity is preserved
as an abstained timeline entry. The output contains only event identifiers,
event types, dispositions, reasons, and lifecycle statuses; raw payloads are
not retained. Processing is bounded to 10,000 events, and every result remains
`LIVE_DISABLED`.

This is an offline replay utility, not evidence that a live provider exposes
a trustworthy ordering field. Test with
`python -m unittest discover -s features/tests -p "test_*.py" -v`.


## Offline combat-event correlation

`combat_event_correlation.py` correlates already-normalized combat candidates
to the final active match/round snapshot from `session_timeline.py`. It
requires an explicitly ordered combat batch whose events all follow the
snapshot's last lifecycle order, plus matching match and round identifiers.
The existing combat policy gate must classify the event as explicitly
`SELF_CONFIRMED`; `OTHER` remains excluded and `UNKNOWN` abstains.

This is intentionally a snapshot correlation boundary, not a historical
interleaved event join: it does not infer lifecycle state at arbitrary earlier
orders. Candidate events cannot modify match or round state. Output includes
only event ID/type/order and disposition/reason; raw payloads and player
identity fields are not retained. Processing is bounded to 10,000 events.
Every result remains `LIVE_DISABLED`; no haptic mapping, Lovense bridge,
provider subscription, or device actuation is implemented.


## Offline abstract haptic intent mapping

`haptic_intent_mapping.py` maps only `CORRELATED_OFFLINE` combat results to
fixed abstract profile tokens:

| Event | Abstract profile | Intensity class | Duration |
|---|---|---|---:|
| `combat.kill` | `OW2_KILL_CONFIRM` | MEDIUM | 180 ms |
| `combat.assist` | `OW2_ASSIST_CONFIRM` | LOW | 120 ms |
| `combat.death` | `OW2_DEATH_NOTICE` | LOW | 240 ms |

These values are proposed offline fixture defaults, not calibrated device
settings or recommendations for any specific Lovense model. The output has
no device identifier, recipient address, transport command, scheduling
instruction, or bridge call. The original event is matched against the
correlation result by ID, type, and explicit order, and the self-scope policy
is revalidated before an intent is emitted. Excluded and abstained events
produce no intent.

Every batch and intent remains `LIVE_DISABLED` / `PROPOSED_OFFLINE_ONLY`.
This component does not connect to Lovense, send commands, or actuate hardware.
It is an abstract mapping layer only; live output remains out of scope.


## Deterministic offline intent queue simulator

`intent_queue_simulator.py` simulates FIFO admission and abstract intent
execution on logical ticks. Input intents must already be ordered by strictly
increasing `timeline_order`. Repeated event IDs with identical semantic
intent fields are ignored after their first accepted occurrence; conflicting
reuse rejects the batch. Pending queue capacity is configurable and bounded
(1–1,000). A configurable non-negative cooldown separates simulated execution
ticks; zero permits multiple intents at one logical tick.

The trace records `SIMULATED_EXECUTION`, `DUPLICATE_IGNORED`, and
`QUEUE_OVERFLOW` outcomes, with logical ticks only. It does not sleep, use
wall-clock scheduling, or invoke any bridge, network transport, or device.
Only `APPLIED` batches marked `LIVE_DISABLED` and intents marked
`PROPOSED_OFFLINE_ONLY` are accepted. This is a deterministic test harness,
not a hardware scheduler or an authorization for live output.

Test with `python -m unittest discover -s features/tests -p "test_*.py" -v`.


## End-to-end aggregate-only offline haptic replay

`offline_haptic_replay.py` composes the session timeline, combat correlation,
abstract haptic mapping, and logical queue simulator into one bounded offline
fixture pipeline. Supply lifecycle events and combat candidates as separate
iterables. Both are consumed once and copied; the combined event count is
limited to 10,000.

The lifecycle batch must build successfully and end with an active match and
round. The existing correlation component compares combat candidates only
against that final active snapshot. Therefore every combat candidate must
carry an explicit `timeline_order` greater than the maximum lifecycle order.
This pipeline does not support historical interleaving of lifecycle and combat
events or infer state at earlier points.

The report contains stage statuses/reasons and aggregate counts only. It does
not expose event IDs, raw payloads, participant identity, or individual trace
entries. Per-event `OTHER` and `UNKNOWN` recipient outcomes are counted as
excluded/abstained and do not create intents. Queue overflow and duplicate
suppression are reported as aggregate counts.

All stages remain `LIVE_DISABLED`. The queue uses logical simulation ticks
only. This pipeline has no provider subscription, UI integration, persistence,
network, Lovense bridge, hardware scheduler, or device actuation. It is a
synthetic offline integration test harness, not a live feature.

Test with `python -m unittest discover -s features/tests -p "test_*.py" -v`.
