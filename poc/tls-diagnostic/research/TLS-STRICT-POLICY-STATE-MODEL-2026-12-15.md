# TLS strict-policy predicate and control-outcome model

**Task:** TASK-POC-TLS-001  
**Run / cycle / turn:** Run 2 / Global Cycle 98 / Turn 32  
**Stage:** 3 of 9 — Mathematical decomposition  
**Source claim:** TLS-ORTHO-001  
**Evidence class:** DERIVATION + STATIC_REVIEW  
**Status:** FORMALIZED FOR REVIEW; NOT_IMPLEMENTED; NOT_TESTED; NOT_PROMOTED

## 1. Strict certificate-policy predicate

Let (E\) be the raw `SslPolicyErrors` flags value observed by the certificate-validation callback. The approved acceptance predicate is:

`AcceptCertificate(E) := (E == None) := (E == 0)`

The callback must reject every non-zero value, including combinations of defined flags and any unknown non-zero bit pattern. Do not replace equality-to-zero with a whitelist of known flags.

Let (C\) indicate that a certificate was actually presented/observed by the callback. A positive TLS identity success requires both (C=true\) and (E=0\), plus successful completion of the handshake. Absence of callback evidence is not equivalent to (E=0\).

Defined flags documented by Microsoft:
- `RemoteCertificateNotAvailable = 1`
- `RemoteCertificateNameMismatch = 2`
- `RemoteCertificateChainErrors = 4`
- `None = 0`

Their combinations include 3, 5, 6, and 7. The equality predicate rejects all of them. For an arbitrary unknown bit (u\ne0\), (E=u\) is also rejected.

## 2. Separate observation from expectation

Record two independent dimensions:

- **Observed transport/TLS facts:** stage reached; handshake established/rejected/failed; whether certificate callback ran; certificate-present state; raw policy flags (numeric and symbolic) when observed; exact failure stage.
- **Test expectation:** PASS, FAIL, INCONCLUSIVE, or NOT_RUN for the positive or negative control.

Never infer a certificate-policy rejection from a DNS, TCP, timeout, protocol, or other failure that occurred before certificate validation.

## 3. Expected-outcome table

| Control | Observed condition | Expected classification | Meaning |
|---|---|---|---|
| Positive | Handshake established; callback observed; certificate present; (E=0\) | PASS | Strict identity validation succeeded for this attempt |
| Positive | Callback observed; (E\ne0\), including any combination/unknown bit | FAIL | Target certificate did not satisfy strict policy |
| Positive | DNS/TCP/timeout/protocol failure before callback | INCONCLUSIVE / BLOCKED | No certificate-policy conclusion |
| Positive | No certificate/callback evidence | INCONCLUSIVE / BLOCKED | No validated identity established |
| Negative hostname control | Handshake rejected; callback observed; name-mismatch bit present | PASS | Strict hostname rejection was observed as expected |
| Negative hostname control | Handshake established; callback observed; (E=0\) | FAIL | Negative hostname control was accepted unexpectedly |
| Negative hostname control | Rejected, but name-mismatch bit absent (even if another policy flag is non-zero) | FAIL | Rejection occurred, but hostname-validation behavior was not demonstrated |
| Negative hostname control | DNS/TCP/timeout/protocol failure before callback | INCONCLUSIVE / BLOCKED | No evidence that hostname validation rejected the certificate |
| Either | Not attempted | NOT_RUN | No result exists |

A negative-control PASS is not a successful TLS connection. Keep its result separate from the positive TLS result.

## 4. Boundary cases and falsifiers

1. Test every defined non-zero flag individually and in combinations; all must be rejected.
2. Test an unknown non-zero bit pattern; it must be rejected by the same equality predicate.
3. Missing certificate must never be treated as acceptance; when represented by `RemoteCertificateNotAvailable`, the policy predicate rejects it.
4. A failure before the certificate callback must not count as a hostname mismatch or a negative-control PASS.
5. A callback rejection without a captured name-mismatch flag must not count as a successful negative hostname control.
6. The positive and negative controls must not be collapsed into one aggregate “TLS succeeded” status.
7. If callback invocation or error-flag behavior differs on the target Windows/.NET runtime, preserve the raw observation and revise the model only through reviewed evidence; do not weaken the strict predicate.

## 5. Scope and limitations

This is a mathematical decomposition of the already approved design and Microsoft enum contract. It does not prove target-runtime callback behavior, certificate stability, DNS/TCP/TLS availability, or live endpoint correctness. No tests, source code, Windows execution, endpoint request, HTTP/API request, account access, game session, or device operation occurred.

## 6. Next bounded action

Stage 4 of 9 — challenge the state model with adversarial and boundary examples, including all defined flag combinations, unknown non-zero bits, callback-not-invoked paths, and distinct positive/negative expectation handling. No production code or endpoint request.
