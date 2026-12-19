# Adversarial challenge of strict TLS policy and control outcome states

**Task:** TASK-POC-TLS-001  
**Run / cycle / turn:** Run 2 / Global Cycle 98 / Turn 33  
**Stage:** 4 of 9 — Adversarial challenge  
**Claim lineage:** TLS-ORTHO-001 → ADAPT-TLS-001  
**Evidence class:** DERIVATION + STATIC_REVIEW  
**Status:** CHALLENGE_COMPLETE; NO_NEW_ADAPTATION; NOT_IMPLEMENTED; NOT_TESTED; NOT_PROMOTED

## 1. Challenge method

Challenge the Stage 3 decision table using adversarial input classes and failure timing. This is a reasoned state-model review, not executable testing and not evidence of actual Windows/.NET callback behavior.

## 2. Policy predicate adversarial cases

The invariant remains `AcceptCertificate(E) := (E == SslPolicyErrors.None)`.

| Input | Adversarial concern | Required result | Review |
|---|---|---|---|
| None (0) | Valid-looking zero flags | Accept at callback-policy layer only | Consistent; handshake success and certificate presence still required for positive PASS |
| NotAvailable (1) | No remote certificate | Reject | Consistent |
| NameMismatch (2) | Hostname does not match | Reject | Consistent |
| ChainErrors (4) | Untrusted/invalid chain | Reject | Consistent |
| 1 | 2 (3) | Missing certificate plus mismatch | Reject | Consistent |
| 1 | 4 (5) | Missing certificate plus chain error | Reject | Consistent |
| 2 | 4 (6) | Mismatch plus chain error | Reject | Consistent |
| 1 | 2 | 4 (7) | All defined non-zero flags | Reject | Consistent |
| Unknown non-zero bit | Future/undefined condition | Reject by zero-equality predicate | Consistent; must not mask or whitelist |
| Negative numeric / cast enum | Unexpected caller representation | Reject unless exactly enum zero | Predicate-level expectation; runtime representation still requires tests |
| Callback never invoked | No policy observation exists | No acceptance inference; stage is inconclusive/blocked | Consistent |

The truth table follows directly from equality to zero. It does not depend on enumerating known flags.

## 3. Control-classification attacks

| Adversarial scenario | Naive false conclusion | Correct classification |
|---|---|---|
| Negative hostname target DNS fails | “Hostname validation worked” | INCONCLUSIVE/BLOCKED: no callback evidence |
| TCP connection refused | “TLS rejected wrong hostname” | INCONCLUSIVE/BLOCKED |
| Timeout before certificate callback | “Negative control passed” | INCONCLUSIVE/BLOCKED |
| TLS protocol alert before callback | “Certificate rejected” | INCONCLUSIVE/BLOCKED unless callback evidence proves policy decision |
| Callback runs; only chain error recorded | “Hostname control passed” | FAIL: hostname mismatch not demonstrated |
| Callback runs; mismatch plus chain error | “Exact cause uncertain; count pass” | PASS for negative hostname rejection only if strict rejection is observed and mismatch flag is captured; preserve all flags |
| Callback returns false but handshake API reports a generic exception | “No evidence, therefore fail” | Observation: handshake rejected; negative-control expectation PASS only if callback mismatch evidence was retained |
| Positive endpoint handshake succeeds but callback record missing | “TLS passed” | INCONCLUSIVE: no auditable policy evidence |
| Positive endpoint callback reports zero, but handshake later fails | “Positive TLS passed” | FAIL or INCONCLUSIVE at handshake layer; policy acceptance alone is not handshake success |
| Negative control succeeds with zero flags | “TLS generally works” | Negative-control FAIL; possible hostname-validation defect |
| Positive and negative attempts see different certificates | “Same certificate was validated” | No such inference; preserve per-attempt certificate metadata |

## 4. Potential ambiguity and resolution

**Ambiguity A — callback rejection versus handshake exception.**  
The callback's Boolean decision and the enclosing handshake result are separate observations. Retain both. A callback returning false is evidence of a policy rejection; the handshake exception is a separate transport/TLS outcome. The negative control is not a successful TLS connection.

**Ambiguity B — missing certificate versus missing callback.**  
A callback invoked with `RemoteCertificateNotAvailable` is a policy observation and must reject. A callback never invoked provides no policy observation. Do not normalize both cases to the same raw state.

**Ambiguity C — unknown flag representation.**  
The equality-to-zero predicate rejects any non-zero value. Preserve the raw numeric representation as well as symbolic known flags so future values are not silently discarded.

**Ambiguity D — multiple causes.**  
If mismatch and chain errors are both present, preserve the full bitset. The negative hostname control can satisfy its narrow expectation because mismatch is explicitly present, but the result must not claim mismatch was the only cause or that chain validation succeeded.

**Ambiguity E — positive and negative result aggregation.**  
Keep two control outcomes. A negative-control PASS does not compensate for positive-control failure. Overall diagnostic summary must not say “TLS successful” unless the positive control itself passes.

## 5. Residual uncertainties / falsifiers

1. Does the target PowerShell 5.1/.NET SslStream callback receive the expected flag combinations for a wrong-hostname certificate?
2. Is the callback invoked in all relevant certificate-failure paths on the supported Windows runtime?
3. Can the implementation reliably retain callback evidence when AuthenticateAsClient throws?
4. Are certificate metadata and raw policy flags retained separately for both attempts?
5. Does any UI summary accidentally aggregate negative-control PASS into positive TLS success?

These require offline test seams and later target-runtime verification. This stage does not resolve them empirically.

## 6. Process-review allocation and adaptation screening

Reviewed the Stage 3 state-model artifact as the bounded one-file process-review pass. No distinct, non-duplicate process adaptation was justified: the adversarial review reinforces ADAPT-TLS-001 and supplies test cases for its existing acceptance gate. Record **NO_NEW_ADAPTATION** rather than duplicating the ledger entry. The 1% allocation is a target only; actual compute/time is NOT_MEASURED.

## 7. Claim intake and architecture audit

- Claim intake: reused TLS-ORTHO-001 and its existing external/derived lineage; **NO_NEW_EXTERNAL_CLAIM**.
- New empirical claim: none.
- Architecture: static review only; no runtime path, call, copy, polling, synchronization, or permission boundary changed.
- Runtime overhead: NOT_MEASURED.

## 8. Disposition and next action

**Stage 4 complete.** The state model survives this logical challenge with the distinctions above. This is not test validation or empirical proof.

Next: **Stage 5 of 9 — convert the challenged state model into a test-first acceptance matrix and define injectable test seams.** No production code, live endpoint request, account, game, bridge, or device operation.
