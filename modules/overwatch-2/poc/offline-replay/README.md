# Overwatch 2 Offline Fixture Replay

A standard-library-only tool for validating and replaying **synthetic** Overwatch 2 session/context event fixtures. It emits deterministic local envelopes for downstream offline development.

## Run

```powershell
python replay.py example_fixture.json
python -m unittest -v
```

## Fixture contract

- `fixture_version` must be `1.0`; `game_profile` must be `overwatch_2`.
- Events require a unique non-empty ID, supported event type, strictly increasing non-negative sequence, timezone-aware ISO-8601 observation timestamp, and typed payload.
- Exact repeated event IDs are idempotently suppressed; conflicting duplicates and sequence regressions are rejected.
- Only `session.state_changed` and `match.context_updated` are accepted. Payload fields are allowlisted; player identifiers and combat/tactical data are not supported.
- Output marks every event `LOCAL_SIMULATION`, `source_health=UNKNOWN`, and `live_use_disposition=OFFLINE_ONLY`. It cannot be used as a live provider or bridge input.

No game, provider, network, account, bridge, or device is accessed.

## Session lifecycle reduction

`lifecycle.py` exposes `reduce_lifecycle(envelopes)`, a deterministic state-only reducer for the replay output.

```powershell
python -m unittest -v test_replay test_lifecycle
```

The reducer recognizes these synthetic source states:

| Source state | Reduced session status |
|---|---|
| `MATCH_STARTED` | `ACTIVE` |
| `MATCH_PAUSED` | `PAUSED` |
| `MATCH_RESUMED` | `ACTIVE` |
| `MATCH_ENDED` | `ENDED` |
| `LOBBY`, `MENU` | `NOT_IN_MATCH` |

It tracks map/mode/queue context without inferring session state from context alone. Unknown states, unsupported events, invalid transitions, conflicting duplicate IDs, and sequence regressions produce `DEGRADED` with diagnostic codes. Exact duplicate IDs are suppressed. A later explicit known state anchor may restore `HEALTHY`.

Only `LOCAL_SIMULATION` / `OFFLINE_ONLY` Overwatch envelopes are accepted. The result is `SESSION_STATE_ONLY`; it exposes no command, bridge-intent, or device-control interface.

## Deterministic replay comparison

`compare_replays.py` compares two JSON arrays produced by the offline replay utility. It matches records by `event_id` and reports unchanged IDs plus complete added, removed, and changed envelope records. Each changed record also includes `changed_fields`, a sorted list of top-level envelope fields whose canonical JSON values differ. Each changed event includes `payload_changes` with separate `added`, `removed`, and `changed` entries. Paths use escaped JSON-Pointer-style tokens and recurse through nested objects; arrays and scalar values are compared atomically at their containing path. Object-key order alone does not count as a change. The top-level `changed_field_counts` map aggregates how many changed events differ in each field. Object-key order alone does not count as a change. Output ordering is stable regardless of input-array order. The optional `--fail-on-change` flag returns exit status 1 when any event is added, removed, or changed; without the flag, the CLI retains its default exit status 0 for valid comparisons.

```powershell
python compare_replays.py baseline.json candidate.json
python compare_replays.py baseline.json candidate.json --fail-on-change
python -m unittest -v test_compare_replays
```

The comparator rejects duplicate IDs, unsupported envelope fields/types, non-Overwatch records, and anything not marked `LOCAL_SIMULATION` / `OFFLINE_ONLY`. It does not compare live data, infer event meaning, or produce bridge/device commands.
