# Module Brief — Core Command Safety

**ID:** CORE-CMD-SAFETY  
**Status:** INITIALIZED / IMPLEMENTATION NOT STARTED  
**Parent:** Local Multi-Game Lovense Companion  
**Primary objective:** Provide a shared, typed, fail-closed command-intent and policy boundary between modules/application services and the single Lovense LAN adapter.

## User outcome

A user can explicitly request a bounded command for one selected, currently validated toy. Every command is checked for authorization, target freshness, allowed parameters, queue/cooldown/deduplication rules, and connection state before transport dispatch. Emergency Stop is prioritized but remains explicitly targeted and authorized. Uncertain delivery is visible and blocks ordinary commands until user intervention.

## Feature inventory

- Typed command kind and versioned intent.
- Explicit single-toy identity plus discovery generation/timestamp/expiry.
- User action/authorization reference.
- Validation result with deterministic rejection reasons.
- Activation parameter constraints and Stop-only sentinel.
- Queue, priority, deduplication, cooldown, and cancellation semantics.
- Adapter request mapping and response normalization.
- Uncertain-delivery latch and manual recovery.
- Redacted audit/event records.
- Mock transport and offline contract/regression suite.

## Non-goals

No direct BLE/device connection, cloud API, alternate transport, broad LAN scanning, game process inspection, injection, traffic interception, anti-cheat bypass, autonomous actuation, or live-game/account testing.

## Dependencies

- docs/ARCHITECTURE.md
- docs/SAFETY.md
- docs/LOVENSE_INTEGRATION.md
- docs/CORE-001-STOP-CONTRACT-REVIEW.md
- src/main/java/adapters/lovense_lan/LovenseLanClient.java (inspect only within a scoped implementation task)
- Lovense Remote phone LAN bridge (operating assumption for development; not reverified here)

## Acceptance

Local acceptance requires a typed contract, policy validator, deterministic offline tests, raw results, and no route around the adapter. Joint verification is separately required for actual endpoint/TLS behavior, device response, and Stop semantics. Current implementation and runtime state: NOT_RUN.
