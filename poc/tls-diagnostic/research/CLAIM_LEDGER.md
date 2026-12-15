# TLS diagnostic knowledge ledger

Scope: TASK-POC-TLS-001 only. Preserve source claims, project derivations, synthetic checks, and empirical/runtime observations as separate records. This ledger does not authorize implementation or live testing.

## TLS-TEST-001 — Model consistency is not runtime validation

- **Origin:** Run 2 / Global Cycle 98 / Turn 34; Stage 4 technical verification.
- **Statement:** A deterministic offline truth-table check can verify internal consistency of the strict certificate-policy and positive/negative control-expectation model, but it cannot establish PowerShell/.NET callback behavior, certificate-chain behavior, or endpoint TLS success.
- **Derivation:** The checked model takes explicit integer policy values and explicit synthetic observation fields as inputs. It does not invoke SslStream, the Windows certificate-validation callback, DNS, TCP, or any endpoint.
- **Evidence:** DERIVATION + SIMULATION. 12/12 policy inputs and 11/11 control-classification scenarios matched the declared expected outcomes in an ephemeral Python check.
- **Scope:** Logical consistency of the model cases only; no claim about implementation correctness or actual runtime.
- **Falsifier:** A reproducible counterexample within the declared test domain where the model result differs from the documented expected classification.
- **Uncertainty / limitation:** The check is not a test of repository source or PowerShell. Callback invocation and flag behavior on the target Windows/.NET runtime remain NOT_RUN.
- **Status:** SUPPORTED_WITHIN_MODEL; NOT_EMPIRICAL; NOT_PROMOTED.
- **Next evidence:** Test-first PowerShell 5.1 execution against the actual implementation, followed separately by user-run Windows endpoint acceptance.
