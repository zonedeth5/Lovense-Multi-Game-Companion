# Compatibility and Integration

- Parent architecture: docs/ARCHITECTURE.md.
- Sole transport: shared Lovense phone LAN adapter.
- Contract boundary: transport-independent typed intent and policy validation.
- Module consumers must not access device transport directly.
- Versioned command/event schema compatibility is not implemented; define it in TASK-CORE-001-A and later shared-contract work.
- Lovense API semantics must be rechecked against official documentation before implementation.
- Live/device compatibility remains NOT_RUN.
