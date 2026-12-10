# Scientific Claim Ledger
Entry ID: SCI-2026-12-10-005
Date: 2026-12-10
Status: SUPPORTED DESIGN HYPOTHESIS with isolated synthetic checks; not empirically validated in a live Lovense application

## Research question

What properties should a short-lived authorization grant have so that one explicit user action can authorize exactly one local command, exact target, and exact parameter set, while preventing replay across multiple validator instances?

## Papers and standards ingested

### Primary research paper

Birgisson, A., Politz, J. G., Erlingsson, Ú., Taly, A., Vrable, M., & Lentczner, M. (2014). “Macaroons: Cookies with Contextual Caveats for Decentralized Authorization in the Cloud.” Network and Distributed System Security Symposium (NDSS '14).

- Full text: https://theory.stanford.edu/~ataly/Papers/macaroons.pdf
- Publication: 2014; retrieved 2026-12-10.
- Method: chained HMAC credentials with first-party and third-party caveats; formal authorization semantics; prototype implementations; cryptographic primitive microbenchmarks; end-to-end local-network image-sharing application.
- Reported measurements: OpenSSL 1.0.1c microbenchmarks on a 2.33 GHz Intel Core2 server; prototypes in Python 2.7.2, JavaScript/Chrome 27, and Node.js 0.10.3. The end-to-end image-sharing application reported approximately 470 microseconds added request latency for authorization with four caveats.
- Exact findings relevant here: caveats can constrain permitted action/object and contextual use, including time and client context; fresh short-lived credentials and external state checks are revocation strategies; HMAC chaining protects caveat integrity under the paper's stated cryptographic assumptions.
- Limits: old runtimes/hardware and cloud image-sharing workload; no direct transfer of benchmark values to this application; Macaroons are not inherently single-use; HMAC-based verification requires the target to hold the root key; every concrete protocol still needs its own threat analysis.

### Current standards reference

Fett, D., Campbell, B., Bradley, J., Lodderstedt, T., Jones, M., & Waite, D. (2023). IETF RFC 9449, “OAuth 2.0 Demonstrating Proof of Possession (DPoP).”

- Standards text: https://www.rfc-editor.org/rfc/rfc9449.html
- Publication: September 2023; retrieved 2026-12-10.
- Method: protocol specification for sender-constrained OAuth proofs; binds a proof to HTTP method and URI, includes a unique `jti`, issuance time, optional nonce, and proof-of-possession key; recommends replay checks and limited proof validity.
- Exact claims used: unique proof identifiers support replay detection; servers should reject repeated proof identifiers within the proof's validity window; short validity windows are generally seconds or minutes. DPoP proof alone is not an access-control decision and does not integrity-protect the HTTP request body.
- Limits: OAuth/HTTP distributed trust boundary, not an in-process application grant protocol. Its wall-clock `iat` must not replace monotonic timing for this app.

## Exact project proposition

A local command authorization grant should be valid for exactly one immutable command binding and be consumed atomically at most once. Its binding should include:

1. schema version;
2. command ID and command kind;
3. exactly one toy ID plus discovery snapshot ID and generation;
4. a SHA-256 digest of canonical command parameters;
5. grant ID, action nonce, and opaque user-action ID;
6. monotonic issue and expiry instants.

The grant lifetime should be finite and checked using a monotonic clock. A replay registry must be shared by all command validators in the same application session; otherwise separate validator instances can each accept the same grant once. The registry must be bounded and fail closed at capacity. A process/session restart must not reload grants from a prior monotonic-clock domain.

## Derivation and project implementation state

- Macaroons support constrained authority and short-lived caveats; DPoP demonstrates unique proof IDs plus server-side replay tracking. Together they support the design direction of narrowly scoped, fresh, replay-checked grants.
- The project implementation uses a deterministic, domain-separated SHA-256 digest to bind grant fields. This digest is unkeyed: it detects field mismatch but is not a MAC, signature, proof of possession, or proof that a human consent event occurred.
- The current grant model uses a 5-second maximum lifetime as a conservative application policy choice. Neither source establishes 5 seconds as optimal or safe for Lovense device control.
- The replay registry has a 1,024-live-grant bound, prunes expired entries, synchronizes consumption across validators sharing the same registry, and rejects observed monotonic clock regression.
- Code paths: `src/main/java/domain/command/AuthorizationGrantValidator.java`; tests: `src/test/java/domain/command/AuthorizationGrantValidatorTest.java`.
- Local verification record: Java 21 isolated harness reported 1,088 assertions across 16 grant scenarios and 44 target assertions across 10 scenarios. The harness was reconstructed from reviewed branch implementation/test behavior because the local container had no network checkout; the exact branch checkout build was not run. This is SYNTHETIC verification, not EMPIRICAL device evidence.

## Falsifiable predictions

1. Given one valid grant and two validator instances sharing the same replay registry and monotonic clock domain, the first valid consumption succeeds and the second rejects as already consumed.
2. Given any changed command ID, command kind, target ID, snapshot ID, generation, or parameter digest, validation rejects without consuming the original grant.
3. At the exact expiry instant, validation rejects; one nanosecond before expiry, it may accept if all other gates pass.
4. Concurrent attempts against the same shared registry yield exactly one successful consumption.
5. When the replay registry is full of still-valid grants, a new grant is rejected; after entries expire, capacity is reclaimed.
6. If validators share a registry but observe a regressing monotonic clock, validation fails closed.

Reject or revise the proposition if a correctly shared registry permits more than one acceptance, a mismatched binding passes, or expiry/capacity boundaries are not deterministic.

## Counterevidence and limitations

- The implementation is not connected to a trusted UI or grant issuer. An opaque `userActionId` is metadata, not proof that a user actually authorized the action.
- Package-private construction is a code-organization boundary, not a strong security boundary against arbitrary code executing in the same JVM/package.
- The SHA-256 digest is unkeyed and can be recomputed by any party able to construct the object; do not treat it as cryptographic authenticity.
- Replay state is in-memory and session-scoped. Multi-process, persisted, or distributed execution requires a shared durable/atomic store and likely authenticated grants.
- The grant validator does not itself verify discovery freshness; it binds the target snapshot and generation. StopTargetValidator must also pass at admission.
- No command admission, scheduler, adapter dispatch, network request, device actuation, live game/account test, or physical outcome was tested.
- External Macaroons measurements are dated and workload-specific; no performance claim for this project is inferred.

## Verdict

**Supported design hypothesis; synthetically checked, not empirically proven.** Exact binding, monotonic expiry, and shared atomic replay state are appropriate defensive properties for the next admission gate. The implementation remains a policy component only until a trusted grant issuer and the typed Stop admission boundary are integrated and tested.

## Evidence classification

- Macaroons paper findings: EXTERNAL (paper-reported empirical/protocol claims).
- RFC 9449 replay and proof-binding requirements: EXTERNAL (standards text).
- Shared-registry necessity for multiple validator instances: DERIVATION from the replay threat model.
- Current Java validator behavior: SYNTHETICALLY VERIFIED in an isolated reconstructed harness; exact repository checkout build NOT_RUN.
- Physical device behavior and human-consent capture: NOT_RUN.

## Next falsification tests

1. Run the committed branch test runner from a byte-identical checkout with Java 21 and retain full raw output.
2. Add a trusted grant issuer that can only be invoked by an explicit user action; test that non-UI callers cannot mint grants through supported application APIs.
3. Integrate both target and grant validators into Stop admission and prove no invalid intent reaches the adapter.
4. Test registry lifecycle across reconnect/session-generation changes and application restart; old grants must remain unusable.
5. If the grant crosses a process boundary, reassess keyed authentication, audience/session binding, and durable replay state before enabling it.
