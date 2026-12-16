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


## Map / mode / queue context projection

`match_context.py` projects the candidate fields `map`, `game_mode`,
`game_type`, and `game_queue_type` from normalized offline envelopes.
Each field is KNOWN only when its source value is a non-empty string and a
field-level provenance mapping is present. Missing, null, malformed, or
unprovenanced fields remain UNKNOWN. Source strings are preserved verbatim;
unrecognized values are not mapped to invented enums or defaults.

The projection requires schema `0.1`, game ID `overwatch_2`, an allowed
offline source class, ready source health, and `OFFLINE_ONLY` or
`LIVE_DISABLED` disposition. This is not evidence that Overwolf currently
supplies these fields for the Overwatch 2 retail client, nor does it authorize
live use. No provider, game, bridge, or device connection is implemented.
