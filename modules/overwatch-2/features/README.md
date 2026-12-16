# Overwatch 2 Offline Features

## Match lifecycle projection

`session_lifecycle.py` is a pure reducer for normalized Overwatch event
envelopes. Version 0.1 supports only `match.started` and `match.ended`.
It returns an immutable lifecycle state and a transition disposition
(`APPLIED`, `DUPLICATE_IGNORED`, or `ABSTAINED`).

The reducer does not invent match IDs or event times, and follows input
arrival order only. Conflicting or orphan events produce `UNKNOWN` rather
than a guessed state. Recent exact event IDs are retained for idempotency,
bounded to 512 entries; older replays are not guaranteed to be recognized.

## Safety and integration boundary

All components in this package are offline-only pure functions. They do not
subscribe to Overwolf, inspect a game process, access an account, use network
traffic, call the Lovense bridge, or actuate a device. They are not integrated
with a provider adapter or shared application UI. Live use remains disabled
and requires separate source, policy, core-contract, and user-approval gates.

## Tests

From `modules/overwatch-2`:

```powershell
$env:PYTHONPATH = "features"
python -m unittest discover -s features/tests -v
```

The feature branch CI runs this suite with the existing dataset-audit and
provider-status parser regressions, then compiles the offline Python modules.

## Match context projection

`context_projection.py` projects normalized `map`, `game_mode`,
`game_type`, and `game_queue_type`. Missing/blank values remain UNKNOWN;
non-strings become UNKNOWN with INVALID_VALUE provenance; non-empty strings
remain PRESENT_UNVALIDATED. Source adapter/version/evidence lineage is
preserved. No catalog validation, aliases, defaults, or inference are applied.

## Context snapshot/update reducer

`context_snapshot_reducer.py` applies successive context projections without
inferring timestamps, ordering, or missing values. It distinguishes value
changes from provenance changes. An abstained projection is a no-op.

## Context quality / eligibility classification

`context_quality.py` distinguishes COMPLETE_UNVALIDATED, PARTIAL, and
UNUSABLE without supplying missing values or interpreting vocabulary.
Structural completeness does not certify recognized map/mode/queue values.

## Combat event candidate policy gate

`combat_event_policy.py` classifies already-normalized `combat.kill`,
`combat.assist`, and `combat.death` candidates. Only explicit
SELF_CONFIRMED scope can become OFFLINE_CANDIDATE; OTHER is EXCLUDED and
UNKNOWN abstains. Every result remains LIVE_DISABLED. It does not establish
event truth, publisher permission, or output/actuation authorization.

## Roster summary and identifier minimization

`roster_minimization.py` projects only the aggregate integer
`payload.player_count` from a normalized `roster.snapshot` event.

- Missing/null count remains UNKNOWN; zero is a valid count.
- Booleans, negative values, floats, strings, and other non-integers abstain;
  no coercion or inferred count is applied.
- The projector reads no roster-member collection and emits no names,
  BattleTags, account/player IDs, team assignments, event IDs, timestamps,
  or raw payload fields.
- Minimal source adapter, source version (or UNKNOWN), and evidence reference
  are retained for provenance.
- Every result remains `LIVE_DISABLED`; this is a synthetic/offline schema
  contract, not authorization to collect or expose roster data.

The aggregate count is not validated against any live provider or retail
client schema. No individual roster information is needed for this slice.
