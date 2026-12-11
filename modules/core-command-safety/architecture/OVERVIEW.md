# Core Command Safety — Architecture Overview

## Responsibility

This objective owns the domain-level command intent and policy validation boundary. It sits between application services and the shared Lovense LAN adapter.

## Dependency direction

UI / module event source → application service → typed command intent → policy/consent/target validation → bounded scheduler → shared adapter interface → Lovense LAN adapter → phone bridge.

Responses flow back as normalized transport outcomes and separately recorded physical observations, if later obtained through approved joint verification.

## Key invariants

- Domain contracts do not depend on HTTP, JSON, UI frameworks, or Lovense response formats.
- Modules cannot access the adapter directly.
- A target is a single validated toy identity tied to a fresh discovery snapshot.
- Authorization is explicit and bound to the exact command and target.
- Stop is a distinct intent with highest dispatch priority but normal consent and target gates.
- Unknown delivery state blocks ordinary actuation.
- Mocks implement the same interface as the adapter; mock success is never live evidence.

## State boundaries

Discovery state, authorization state, command queue state, transport state, and physical observation state remain separate. Do not collapse API acknowledgement into physical completion.


## Scheduler design pointer

The shared scheduler lifecycle, admission receipt, dispatch-time revalidation, bounded queue, Stop priority/pre-emption, adapter outcome normalization, and uncertain-delivery recovery are specified in [COMMAND_SCHEDULER_DESIGN.md](COMMAND_SCHEDULER_DESIGN.md). The design is not an implementation; production adapter wiring remains gated.
