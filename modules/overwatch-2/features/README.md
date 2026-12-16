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
