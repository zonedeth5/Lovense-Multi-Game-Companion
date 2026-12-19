# TLS diagnostic — test-first acceptance matrix and injectable seams

**Task:** TASK-POC-TLS-001  
**Run / cycle / turn:** Run 2 / Global Cycle 98 / Turn 34  
**Stage:** 4 of 9 — Technical verification  
**Evidence:** DERIVATION + SIMULATION + STATIC_REVIEW  
**Status:** MATRIX_DEFINED; SYNTHETIC_MODEL_CHECKED; NO_PRODUCTION_TESTS; NOT_IMPLEMENTED; NOT_PROMOTED

## Governance sequencing reconciliation

The current docs/governance/ATOMIC_READ_MAP.md defines Stage 4 as Technical verification and Stage 5 as Adversarial review. Turn 33's handoff labels its adversarial challenge as Stage 4. That historical record is preserved unchanged; it is not relabelled retroactively. For conformance, this turn treats Stage 4 technical verification as still outstanding and records the Stage 4 result here. The earlier adversarial note remains useful anticipatory analysis; Stage 5 remains a distinct next step against this acceptance matrix.

## 1. Test boundary

This matrix specifies offline tests for the approved PowerShell 5.1 diagnostic. It does not authorize or claim:
- execution of PowerShell/Pester tests in this environment;
- Windows/.NET runtime verification;
- DNS, TCP, or TLS access to the Lovense endpoint;
- account, game, provider, bridge, or device access;
- production implementation.

The synthetic check below validates the logical decision table only. It is not a test of SslStream, PowerShell, certificate-chain behavior, or any production file.

## 2. Minimal injectable seams

Keep the production path narrow and default-secure. Test seams should replace dependencies, not policy:

| Seam | Production binding | Test injection | Required observation |
|---|---|---|---|
| DNS resolver | Dns.GetHostAddresses | deterministic resolver delegate | attempted/not attempted, addresses or exact failure |
| TCP connector | TcpClient to one selected address and configured port | deterministic connector delegate | attempted/not attempted, connected/refused/timed out, failure stage |
| TLS authenticator | SslStream.AuthenticateAsClient | deterministic handshake delegate | target hostname, handshake result, exact exception/failure stage |
| Certificate callback | strict callback using OS-supplied policy errors | callback driver that supplies certificate-present state and raw numeric error flags | callback invoked, certificate present, raw flags, callback Boolean |
| Result clock/metadata | system clock and returned certificate metadata | fixed clock and synthetic certificate metadata | deterministic timestamps and per-attempt metadata |

The callback seam must not permit tests to substitute a permissive production policy. The policy function remains the single strict predicate: errors == 0. Avoid global mutable hooks; pass dependencies per invocation or construct a small immutable dependency bundle. Do not add a retry, fallback, trust override, or additional network target.

## 3. Acceptance matrix — policy predicate

For every row, expected callback-policy decision is reject unless raw numeric value is exactly zero.

| Case ID | Raw value | Meaning | Expected policy decision |
|---|---:|---|---|
| POL-000 | 0 | None | ACCEPT |
| POL-001 | 1 | RemoteCertificateNotAvailable | REJECT |
| POL-002 | 2 | RemoteCertificateNameMismatch | REJECT |
| POL-004 | 4 | RemoteCertificateChainErrors | REJECT |
| POL-003 | 3 | 1 OR 2 | REJECT |
| POL-005 | 5 | 1 OR 4 | REJECT |
| POL-006 | 6 | 2 OR 4 | REJECT |
| POL-007 | 7 | 1 OR 2 OR 4 | REJECT |
| POL-008 | 8 | representative unknown non-zero bit | REJECT |
| POL-016 | 16 | second unknown non-zero bit | REJECT |
| POL-255 | 255 | unknown/mixed non-zero value | REJECT |
| POL-NEG | -1 | invalid/negative numeric representation | REJECT |

Implementation-level PowerShell tests must cover all defined values and at least one unknown non-zero value. Additional unknown/negative values are defensive input-model tests; do not assume the runtime itself will produce negative enum values.

## 4. Acceptance matrix — observation and expectation

Observation fields are independent from expected-control classifications.

Required raw observations per attempt:
- stage reached and exact failure stage;
- DNS and TCP attempted/result/error;
- handshake established, rejected, failed, or not attempted;
- callback invoked or not invoked;
- certificate present or absent when callback ran;
- raw numeric policy flags and known symbolic names, retaining unknown bits;
- callback Boolean decision;
- handshake exception/result;
- per-attempt certificate summary/identity metadata when available.

Expected classifications are recorded separately for positive and negative controls as PASS, FAIL, INCONCLUSIVE, or NOT_RUN.

| Case ID | Control | Synthetic observation | Expected classification |
|---|---|---|---|
| OBS-POS-001 | Positive | Handshake established; callback ran; certificate present; errors 0 | PASS |
| OBS-POS-002 | Positive | Callback ran; certificate present; errors non-zero | FAIL |
| OBS-POS-003 | Positive | Callback not invoked; handshake may not have reached validation | INCONCLUSIVE |
| OBS-POS-004 | Positive | Callback ran but certificate absent / NotAvailable | FAIL at policy layer; never positive PASS |
| OBS-POS-005 | Positive | Callback errors 0 but handshake later fails | FAIL; policy acceptance alone is not handshake success |
| OBS-NEG-001 | Negative | Callback ran; mismatch bit captured; strict rejection observed | PASS |
| OBS-NEG-002 | Negative | Callback ran; mismatch and chain-error bits captured; strict rejection observed | PASS for the narrow hostname-control expectation; preserve both causes |
| OBS-NEG-003 | Negative | Callback ran; chain error only; strict rejection observed | FAIL; hostname mismatch not demonstrated |
| OBS-NEG-004 | Negative | Callback ran; errors 0; handshake established | FAIL; negative control was accepted |
| OBS-NEG-005 | Negative | DNS/TCP/timeout/protocol failure before callback | INCONCLUSIVE / BLOCKED |
| OBS-NEG-006 | Negative | Callback not invoked or raw errors unavailable | INCONCLUSIVE |

A callback returning false and the subsequent handshake exception are two observations, not interchangeable fields. A negative-control PASS is not a successful TLS connection. Never aggregate the negative-control result into positive TLS success.

## 5. Test assertions and failure conditions

1. Test-CertificatePolicy(0) returns true.
2. Every non-zero defined flag, combination, and representative unknown non-zero value returns false.
3. No callback invocation is represented as missing evidence, not zero errors.
4. Callback invocation with no certificate is not accepted.
5. The positive-control PASS requires handshake established + callback observed + certificate present + raw errors zero.
6. The negative-control PASS requires callback observed + strict rejection + captured name-mismatch bit.
7. Pre-validation failure cannot satisfy the negative-control expectation.
8. Chain-only rejection cannot satisfy the hostname-control expectation.
9. Mismatch plus chain errors retains the complete raw bitset and does not claim chain validation succeeded.
10. Positive and negative control results remain separate.
11. DNS failure prevents TCP; TCP failure prevents TLS; no later stage is reported as attempted.
12. The production path has no trust-all callback, HTTP request, application data, retry, polling, file output, upload, or alternate endpoint.

## 6. Synthetic model verification performed

A small ephemeral Python truth-table check was run against the decision rules written in this document:
- Policy predicate inputs: 0 through 7, plus 8, 16, 255, and -1 — **12/12 expected decisions matched**.
- Control classification scenarios: positive success/failure, absent callback/certificate, later handshake failure, negative mismatch, mismatch+chain, chain-only, unexpected acceptance, and pre-validation failure — **11/11 expected classifications matched**.
- Mismatches: none.

This is a synthetic verification of the formal decision table only. The Python check did not execute or import repository code, did not execute PowerShell, and did not verify any Windows/.NET runtime behavior. Raw case definitions and expected outcomes are preserved in Sections 3–5; runtime test evidence remains NOT_RUN.

## 7. Remaining implementation/test gates

- Write PowerShell tests before DiagnosticCore.ps1; run the exact approved PowerShell 5.1 command and observe the expected RED result before implementation.
- Implement only the minimal result/policy functions after RED is observed.
- Add resolver/connector/handshake injection tests before implementing the bounded probe.
- Preserve exact command, runtime version, exit code, stdout/stderr, and raw per-case results.
- Keep Windows endpoint acceptance as a separate user-run gate.

## 8. Claim and architecture review

**Knowledge claim TLS-TEST-001:** A deterministic offline truth-table check can verify internal consistency of the strict policy and control-expectation model, but cannot establish PowerShell/.NET callback behavior or endpoint TLS success.  
**Class:** DERIVATION + SIMULATION.  
**Falsifier:** A counterexample in the enumerated domain where the checked model output differs from the declared decision table.  
**Status:** SUPPORTED_WITHIN_MODEL; NOT_EMPIRICAL; NOT_PROMOTED.

Claim intake reused TLS-ORTHO-001; no new external source was added. The 1% process-review pass inspected the existing Stage 3 state-model note; no distinct non-duplicate process adaptation was justified (NO_NEW_ADAPTATION). Architecture audit was static; no runtime path changed. Runtime, memory, latency, and process overhead remain NOT_MEASURED.

## 9. Next bounded action

Stage 5 of 9 — adversarially challenge this test matrix and its seams for false positives, hidden state, missing evidence, stage-order violations, and test/production divergence. No production implementation or endpoint request in that stage.
