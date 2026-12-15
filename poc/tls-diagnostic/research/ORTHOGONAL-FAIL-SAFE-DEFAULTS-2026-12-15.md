# Orthogonal concept research — fail-safe defaults for TLS diagnostic result semantics

**Task:** TASK-POC-TLS-001  
**Run / cycle / turn:** Run 2 / Global Cycle 98 / Turn 30  
**Stage:** 2 of 9 — Orthogonal concept research  
**Claim ID:** TLS-ORTHO-001  
**Evidence class:** EXTERNAL literature + DERIVED project mapping  
**Status:** RESEARCHED; proposed adaptation only; not implemented or tested

## 1. Source intake

**Saltzer, Jerome H.; Schroeder, Michael D. (1975).** “The Protection of Information in Computer Systems.” *Proceedings of the IEEE*, 63(9), 1278–1308. DOI: [10.1109/PROC.1975.9939](https://doi.org/10.1109/PROC.1975.9939).

- Full text inspected: https://www.cs.virginia.edu/~evans/cs551/saltzer/
- Alternate full-text PDF: https://cgi.cse.unsw.edu.au/~cs9242/current/papers/Saltzer_Schroeder_75.pdf
- Publisher metadata: https://ieeexplore.ieee.org/abstract/document/1451869/authors
- Publication status: journal article in *Proceedings of the IEEE* (September 1975); not an arXiv preprint.
- Scope/method: tutorial and architectural analysis of computer information-protection mechanisms, including access-control models and eight design principles. It is not a TLS study and supplies no direct experimental result about .NET TLS.
- Relevant principle: **fail-safe defaults** — access is absent by default and is granted only when explicit permission conditions are met. The authors explain that permission-based defaults tend to fail by refusing access, while exclusion-based defaults can fail open.
- Relevant qualification: the authors explicitly describe the principles as design warnings rather than absolute rules (full text, Section I.A.3).

## 2. Orthogonal mapping

The source domain is computer access-control architecture. The target domain is a TLS identity diagnostic. The transferable structure is the decision rule, not the underlying protocol.

| Access-control concept | TLS diagnostic analogue | Status |
|---|---|---|
| Default is no access | Default certificate decision is reject | Direct structural analogy |
| Explicit authorization condition | Accept only when `SslPolicyErrors == None` | Already fixed in approved design |
| Any unrecognized/unsatisfied condition does not grant access | Any non-zero policy-error bit pattern is rejected | DERIVED from equality-to-zero predicate |
| Explain why permission was granted | Preserve certificate and policy-error evidence for display | Proposed observability aid |
| Denial is not necessarily a system malfunction | Negative-control rejection is the expected test outcome | Derived test-reporting distinction |

Microsoft documents `SslPolicyErrors` as a flags enum: `None = 0`, `RemoteCertificateNotAvailable = 1`, `RemoteCertificateNameMismatch = 2`, and `RemoteCertificateChainErrors = 4`. Combinations are possible. Source: https://learn.microsoft.com/en-us/dotnet/api/system.net.security.sslpolicyerrors?view=net-11.0

## 3. Testable project adaptation candidate

Keep the existing strict callback invariant unchanged:

```powershell
return ($Errors -eq [System.Net.Security.SslPolicyErrors]::None)
```

Separate two questions in the result model:

1. **What actually happened?** Preserve the raw handshake outcome, certificate-presence state, and exact `SslPolicyErrors` flags.
2. **Did that outcome satisfy this test's expectation?** Classify the positive and negative controls independently.

For the negative hostname control, a successful test must mean that the TLS attempt was rejected **and** the captured policy errors include `RemoteCertificateNameMismatch`. A generic socket failure, timeout, protocol error, missing certificate, or rejection without a recorded name-mismatch flag must not be reported as a successful hostname-validation control. This prevents a false PASS caused by an unrelated failure.

Proposed conceptual result fields (not an approved interface change):
- `ObservedOutcome`: e.g. HandshakeAccepted / HandshakeRejected / TransportFailed / NotRun.
- `PolicyErrors`: raw flags value and symbolic names, when callback evidence exists.
- `ExpectationOutcome`: Pass / Fail / NotRun / Inconclusive.
- `Details`: certificate metadata and diagnostic reason, without secrets or file output.

Do not convert an expected negative-control rejection into a global diagnostic failure, and do not label it as a successful TLS connection. Keep the positive TLS result and negative-control test result separate.

## 4. Limits and risks

- The source principle concerns authorization/access control, not TLS protocol correctness; transfer is conceptual.
- A strict callback returning false is necessary for fail-closed behavior but does not by itself prove the callback is invoked for every relevant condition on the target Windows/.NET runtime.
- The negative-control endpoint may present a different certificate between handshakes; record the actual certificate identity/metadata for both attempts and avoid assuming the certificate is stable.
- If the negative attempt fails before certificate validation (DNS/TCP/timeout/protocol failure), it provides no evidence that hostname validation rejected the certificate.
- The .NET enum is flags-based; tests must include individual defined flags, combinations, and any non-zero unknown bit pattern the runtime permits. Do not rely on a whitelist of known errors.
- No live endpoint, account, game, or device operation is needed for this adaptation.

## 5. Falsifiers and acceptance questions

The proposed mapping is weakened or rejected if:
1. Offline tests show a non-zero `SslPolicyErrors` value can be accepted by the predicate.
2. The negative-control result reports PASS without a captured `RemoteCertificateNameMismatch` condition.
3. A transport failure before certificate validation is incorrectly counted as a hostname-validation rejection.
4. The UI conflates negative-control PASS with positive TLS success.
5. The proposed extra result dimensions create ambiguity or duplicate information without improving classification; in that case retain the simpler result model and encode the expected-rejection semantics in the stage status/message.

## 6. Disposition

**PROPOSED_ADAPTATION — NOT_IMPLEMENTED; NOT_TESTED; NOT_PROMOTED.**

The strict `SslPolicyErrors.None` rule is already approved and must not be weakened. The only candidate improvement is orthogonal reporting of raw observations versus whether the observed outcome met the positive/negative test expectation. Stage 3 should formalize the state table and boundary cases before any interface change is considered.

## References

1. Saltzer, J. H. & Schroeder, M. D. (1975), *The Protection of Information in Computer Systems*, Proceedings of the IEEE 63(9), 1278–1308, DOI 10.1109/PROC.1975.9939.
2. Microsoft Learn, `SslPolicyErrors Enum`, https://learn.microsoft.com/en-us/dotnet/api/system.net.security.sslpolicyerrors?view=net-11.0
