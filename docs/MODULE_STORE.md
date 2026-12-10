# Modular module store and parallel workspaces

## Operating rule

Treat this repository as a catalog/store of independently developed modules. Each module owns its own workspace branch, scope, evidence, tests, and status. Work may proceed in parallel.

**Overlap is acceptable.** Two modules may implement similar or competing functionality. Do not block, discard, deduplicate, or merge them solely because their capabilities overlap. Preserve alternatives until measured compatibility, quality, safety, or maintenance evidence supports a decision. Integration is optional and contract-driven, not a prerequisite for independent progress.

## Workspaces

| Module | Workspace branch | Initial scope | Status |
|---|---|---|---|
| Shared Lovense LAN/device layer | `work/shared-lovense-lan` | Read-only discovery, device-state parsing, freshness and error handling | One user-supplied successful GetToys diagnostic |
| Overwatch 2 | `work/game-overwatch2` | Supported, local-first event-source investigation and adapter proposal | Not yet tested |
| Fortnite Battle Royale — Zero Build | `work/game-fortnite-zero-build` | Mode-specific, local-first event-source investigation and adapter proposal | Not yet tested |
| Fortnite | `work/game-fortnite` | Supported, local-first event-source investigation and adapter proposal | Not yet tested |

The shared integration/tracking branch is `community-development`.

## Module contract

Every module should publish:

- Stable module ID, version, owner/workspace, and status.
- Inputs, outputs, event schema, timestamps, units, and error taxonomy.
- Dependencies and supported source/application versions.
- Data provenance and evidence classification.
- Safety and privacy boundaries.
- Unit/replay fixtures and acceptance tests.
- Known limitations and unresolved questions.

A module may expose an adapter to a common interface, but it need not adopt another module's implementation. Competing adapters can coexist.

## Data-capture protocol

1. **Declare purpose first.** Identify the exact question the capture should answer and the minimum fields required.
2. **Obtain explicit user consent.** Capture locally by default. Do not silently upload, transmit, or persist sensitive data.
3. **Record raw observations immutably.** Preserve original timestamped records separately from normalized/derived events.
4. **Attach provenance.** Include module ID/version, source/application version when known, capture time and clock basis, collection method, schema version, and whether data is observed, simulated, or manually supplied.
5. **Normalize separately.** Never overwrite raw observations. Keep transformations reproducible and versioned.
6. **Minimize and redact.** Exclude credentials, tokens, account identifiers, device IDs, and unrelated personal data. Use stable local pseudonyms only when necessary.
7. **Bound collection.** Define duration, size limits, sampling rate, stop conditions, and retention.
8. **Build replay fixtures.** Redact samples and test parsers without requiring a live game or device.
9. **Validate quality.** Check missingness, ordering, duplicate events, clock drift, malformed payloads, and stale state.
10. **Publish evidence honestly.** Separate user-supplied observations, direct measurements, simulations, assumptions, and external documentation.

## Shared event envelope (proposal)

```json
{
  "schema_version": "0.1",
  "module_id": "module.example",
  "module_version": "0.1.0",
  "event_id": "local-sequence-id",
  "observed_at": "RFC3339 timestamp",
  "clock_basis": "local_wall_clock",
  "source": "declared source",
  "event_type": "declared event",
  "payload": {},
  "provenance": {
    "classification": "observed | user_supplied | simulated | derived",
    "capture_method": "declared method"
  }
}
```

This is a proposed envelope, not an implemented runtime schema.

## Integration policy

- Integrate through versioned contracts and explicit compatibility tests.
- Keep module-local dependencies and tests isolated.
- Allow duplicate or competing implementations to remain in the catalog.
- Do not promote a module based solely on successful compilation or mock tests.
- Device-control paths require separate safety review and explicit user action; diagnostics remain read-only.
- Game adapters must not use process-memory inspection, injection, traffic interception, or anti-cheat interaction.

## Task tracking

See GitHub issues:
- [Program: module-store workstreams](../issues/1)
- [Shared Lovense LAN/device adapter](../issues/2)
- [Overwatch 2 adapter](../issues/3)
- [Fortnite adapter](../issues/5)
