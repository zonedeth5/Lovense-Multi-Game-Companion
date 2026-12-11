# Bridge Capability Matrix — Overwatch 2 / Fortnite Zero Build

Status: DOCUMENTATION-BASED INVENTORY / MIXED IMPLEMENTATION STATUS / NOT A LIVE VERIFICATION

Scope: Overwatch 2 and Fortnite Battle Royale Zero Build only. Deadlock and standard Fortnite Battle Royale are excluded. This matrix separates interface direction and distinguishes documented capability from implementation and runtime verification.

## 1. Directional architecture

The current documented bridge architecture is not a symmetric game-control API:

    Game/event provider -> bridge ingress -> normalized event + policy
                                               |
                                               v
                                     Lovense Remote LAN API
                                               |
                                               v
                                         paired device(s)

    Bridge -> local Razer Chroma REST diagnostics
    Bridge -> OpenRGB SDK read-only discovery/status

The reviewed architecture defines an inbound event adapter and outbound device/diagnostic clients. It does not document a command channel from the bridge back into either game. No game input automation, memory access, packet interception, DLL injection, or anti-cheat circumvention is in scope.

## 2. Game -> bridge ingress

| Source | Overwatch 2 | Fortnite Zero Build | Bridge contract | Status |
|---|---|---|---|---|
| Overwolf GEP | documented event provider; event names include elimination/kill, death, assist, respawn, and match/round lifecycle | documented event provider; event names include kill/knockout, death, revive, assist, match lifecycle, and selected generic kill/death events | game-specific adapter -> allowlisted canonical event; discard player names, roster and message-feed data | adapter design/source exists in project history; live game session and distribution approval unverified |
| Custom Hook v1 | accepts a user-authorized local provider's allowlisted semantic event | same versioned ingress contract; game label and event allowlist remain profile-specific | loopback URL, per-launch bearer token, schema version, event ID/idempotency, source label, timestamp, bounded payload | contract documented; it does not itself detect game events |
| Manual test adapter | synthetic/manual test events only | synthetic/manual test events only | canonical event proposal for preview/audit | available as a development/test source |
| Screen-derived features | not established | not established | would require a separately implemented, permission-compliant capture and feature-extraction adapter | NOT IMPLEMENTED |
| Audio-derived features | not established | not established | would require a separately implemented audio feature adapter and source consent | NOT IMPLEMENTED |
| Offline video | explicitly supplied offline dataset only | same | offline replay/dataset adapter with timestamps and provenance | not an automatic live feed |
| Razer Chroma REST as game-event input | unsupported by reviewed public REST surface | unsupported by reviewed public REST surface | no documented generic subscription to another app's live lighting state | NOT A SUPPORTED INGRESS |

Game-specific semantics must not be collapsed into one shared event vocabulary merely because the transport contract is shared. Shared adapter scaffolding is reasonable; allowlists, aliases, event meaning, source readiness, and per-game acceptance tests remain separate.

## 3. Bridge -> Lovense Remote / paired device

| Capability | Direction | Documented contract | Guard / current status |
|---|---|---|---|
| Endpoint selection | bridge -> LAN endpoint | HTTP :20010/command; HTTPS :30010/command using documented host/domain form | local Game Mode must be enabled; configured or user-authorized endpoint only |
| Readiness verification | bridge -> Lovense | JSON POST /command with GetToys, X-platform, and JSON content | read-only; no activation; valid response and connected toy required |
| Toy inventory | Lovense -> bridge | GetToys returns toy inventory and capability names | parse/normalize response; no inference from TCP-open alone |
| Capability-aware routing | internal bridge | use reported per-toy supported functions | unsupported axis omitted; never silently translate to another axis |
| Function control | bridge -> selected toy(s) | documented Function command and action schema; explicit target and bounded duration/value | only after fresh verification and explicit Arm; exact payload contract must be pinned to official API version |
| Stop | bridge -> selected toy(s) | explicit stop/reset operation through documented command path | stop/disarm path; no automatic replay after ambiguous delivery |
| Pattern playback / InitPlay | bridge -> Lovense | deferred in architecture | NOT ENABLED; separate safety and protocol review required |
| Arbitrary raw command entry | bridge -> Lovense | not an approved capability | OUT OF SCOPE |

A successful GetToys response establishes a point-in-time API inventory result, not permanent connectivity or physical completion of later commands. A command acknowledgement is not proof of device movement or physical state.

## 4. Bridge -> local Razer Chroma diagnostics

| Capability | Direction | Contract | Status |
|---|---|---|---|
| SDK registration | bridge -> localhost Chroma REST | POST /razer/chromasdk; registration returns a per-session URI | optional diagnostics output |
| Heartbeat | bridge -> registered Chroma session | PUT {uri}/heartbeat; response includes tick | session maintenance; loss must not block Lovense stop/disarm |
| Health check | bridge -> localhost | GET local health endpoint | diagnostic status only |
| Status visualization | bridge -> Chroma | bounded visual state indication for disconnected, verified/disarmed, armed/idle, dispatching, and fault | output only; does not imply game or toy readiness |
| Subscribe to another app's live RGB frames | Chroma -> bridge | no generic inbound event subscription is documented in reviewed REST surface | UNSUPPORTED BY REVIEWED API |

The native Chroma SDK event notifications described in the architecture are for SDK/device-access/application-state events, not a stream of another application's gameplay lighting frames. Treating Chroma REST as a live game-event feed is therefore not supported by the reviewed contract.

## 5. Bridge <-> OpenRGB

| Capability | Direction | Contract | Status |
|---|---|---|---|
| SDK connection / protocol negotiation | bridge -> localhost OpenRGB | local SDK endpoint, default port 6742 | optional diagnostic path |
| Controller listing | OpenRGB -> bridge | read-only controller inventory and names | observational only |
| Lighting/effect write | bridge -> OpenRGB | not included in reviewed bridge contract | NOT ENABLED |
| Use OpenRGB presence as Lovense authorization | OpenRGB -> bridge | explicitly prohibited by architecture | NOT ALLOWED |

## 6. Shared bridge features available across both game adapters

These can be standardized where the game/provider contract allows:

1. Versioned canonical event envelope.
2. Source identity and allowlist.
3. Timestamp freshness and future-time rejection.
4. Monotonic sequence / idempotency checks.
5. Bounded payload size and ingress rate.
6. Game-specific semantic mapping into typed proposals.
7. Preview/explain plan before selection.
8. Safety gate and per-toy capability validation.
9. Deduplication, bounded queue, latest-wins dispatch.
10. Session expiry, explicit arm/disarm, emergency stop.
11. Audit correlation IDs and redacted logs.
12. Per-source health and failure reasons.

Keep separate: GEP event allowlists, aliases, game mode labels, semantic confidence, per-game thresholds, policy review, and held-out evaluation.

## 7. Feature inventory and status

| Feature | Status | Next acceptance evidence |
|---|---|---|
| Lovense endpoint config / HTTP+HTTPS | documented and present in bridge architecture | endpoint contract tests against redacted fixtures |
| GetToys read-only verification | documented and implemented in prior bridge work | valid/invalid/zero-toy response tests |
| Per-toy capability inventory | documented and implemented in prior bridge work | fixture coverage across toy capability combinations |
| Function and explicit stop | documented; prior bridge source includes client path | exact current official payload contract + fault-injection tests; no automatic retry |
| Explicit arm/disarm/session expiry | architecture and prior implementation described | full state-machine tests and runtime UI check |
| Per-game Overwolf adapters | source/design exists | separate GEP event fixtures, policy approval, live-session validation |
| Custom Hook v1 | schema/source contract exists | strict contract tests and real provider integration |
| Chroma diagnostics output | registration/heartbeat/health described | local server compatibility tests |
| OpenRGB read-only observation | protocol/client described | fake-server contract tests and optional local compatibility check |
| Live screen capture / feature extraction | not implemented | separate consented adapter and offline fixtures |
| Live audio capture / feature extraction | not implemented | separate consented adapter and offline fixtures |
| Offline video feature extraction | not implemented in this branch | provenance-preserving dataset adapter |
| Chroma inbound game-state feed | unsupported by reviewed API | do not implement absent a documented supported contract |
| Bridge -> game commands | no documented API in current scope | do not invent; ask user if a specific official game API is intended |
| Device physical-state confirmation | not established by API acknowledgement | separate hardware observation contract required |

## 8. Five-way implementation comparison rule

When an interface feature is confirmed and implemented, compare materially different approaches where feasible:

1. Direct typed adapter with strict canonicalization.
2. Event-bus / message-envelope adapter.
3. Pull/poll adapter where provider documents polling.
4. Push/callback adapter where provider documents events.
5. Replay/offline adapter for deterministic validation.

Not every interface supports all five. Do not fabricate a polling API for a push-only provider or vice versa. Mark unsupported methods as N/A with the documentation reason. Compare latency, ordering, failure recovery, resource cost, provenance, privacy, and testability; do not choose on a toy-model score alone.

## 9. Open question

The phrase "both directions between the bridge and both games" is ambiguous. The documented architecture supports game/provider -> bridge events and bridge -> Lovense/diagnostic outputs; it does not identify a bridge -> game command interface. Before designing any game-directed action, specify whether "both directions" means:
- two-way data exchange between each game adapter and the bridge; or
- game events flowing into the bridge and haptic/lighting outputs flowing from the bridge to devices.

Until clarified, only the documented one-way interfaces above are in scope.
