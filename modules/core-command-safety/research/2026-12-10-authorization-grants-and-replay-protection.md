# Research Note — Authorization Grants and Replay Protection

**Ingested:** 2026-12-10  
**Module:** CORE-CMD-SAFETY  
**Task relevance:** TASK-CORE-001-C  
**Evidence class:** EXTERNAL  
**Disposition:** Research input only; no external result is promoted to project-specific empirical evidence.

## 1. Sources

### SRC-CORE-006 — Macaroons: Cookies with Contextual Caveats for Decentralized Authorization in the Cloud

- Authors: Arnar Birgisson, Joe Gibbs Politz, Úlfar Erlingsson, Ankur Taly, Michael Vrable, Mark Lentczner.
- Organization/venue: Chalmers University of Technology, Brown University, Google; Network and Distributed System Security Symposium (NDSS '14), 23–26 February 2014.
- URL: https://theory.stanford.edu/~ataly/Papers/macaroons.pdf
- Retrieval date: 2026-12-10.
- Method: define bearer authorization credentials with chained HMAC integrity and first-/third-party caveats. Caveats express predicates over action, object, time, identity, and observable context. The paper gives formal authorization semantics, a prototype implementation, primitive microbenchmarks, and a local-network end-to-end image-sharing application.
- Reported measurements: primitive operations measured with OpenSSL 1.0.1c on a 2.33 GHz Intel Core2 server; prototypes measured in Python 2.7.2, JavaScript/Chrome 27, and Node.js 0.10.3. The paper reports an average 470 microsecond added request-processing latency for its local-network image-sharing application, verifying a macaroon with four caveats.
- Exact claims used: caveats can constrain which actions/objects and when/where credentials are usable; very short-lived credentials and external state/epoch checks are revocation strategies; chained HMACs provide integrity under the paper's cryptographic assumptions.
- Limitations/counterevidence: 2014-era hardware, runtimes, crypto libraries, and a cloud image-sharing workload are not representative benchmarks for this Windows/JVM companion. Macaroons are bearer/delegation credentials; they do not by themselves establish one-use semantics. HMAC-based verification requires the target to know the root key. The paper explicitly says each concrete protocol still requires its own security analysis.
- Falsifier for project applicability: if the grant remains an in-process object within one trusted application boundary and no delegation is needed, a full macaroon implementation adds key management and protocol complexity without demonstrated benefit.

### SRC-CORE-007 — RFC 9449: OAuth 2.0 Demonstrating Proof of Possession (DPoP)

- Authors: D. Fett, B. Campbell, J. Bradley, T. Lodderstedt, M. Jones, D. Waite.
- Organization: Internet Engineering Task Force; Standards Track RFC 9449, September 2023.
- URL: https://www.rfc-editor.org/rfc/rfc9449.html
- Retrieval date: 2026-12-10.
- Method: protocol specification for sender-constrained OAuth proofs, including a unique proof identifier (`jti`), HTTP method and target URI binding, issuance time, optional nonce, signature/key binding, and server-side replay checks.
- Exact claims used: each request requires a unique proof; servers should accept proofs only for a limited time (preferably seconds or minutes); storing and rejecting repeated `jti` values prevents reuse within the validity window. DPoP proof alone is not an access-control decision and does not ensure request-body integrity; HTTPS remains required.
- Limitations/counterevidence: DPoP is designed for OAuth and HTTP distributed trust boundaries, not this application's in-process authorization gate. Its wall-clock `iat` and server nonce design must not be copied as a replacement for the contract's monotonic clock. DPoP's proof-of-possession mechanism is not required by the current local grant model.
- Falsifier for project applicability: if grants cross a process/device/network trust boundary, the current in-memory object and replay registry are insufficient; a cryptographically authenticated, channel-/audience-bound proof would need separate threat-model review.

## 2. Project-specific translation

The useful common pattern is least authority plus freshness plus replay state:

1. Bind a grant to one command ID, one command kind, one exact target (including discovery snapshot ID and generation), and a digest of canonical command parameters.
2. Include opaque grant, action-nonce, and user-action identifiers. These are identifiers, not proof that a human actually acted; a future trusted UI/service must be the only issuer.
3. Use a centrally configured finite monotonic lifetime. A 5-second default is selected for the current local implementation as a conservative application policy, informed by the general short-lived-credential pattern; neither source establishes 5 seconds as optimal or safe for this product.
4. Consume the grant atomically exactly once. Keep consumed identifiers only while their grants could still be valid, prune expired records, and fail closed at a bounded replay-cache capacity.
5. Revalidate authorization immediately before dispatch in the later admission/scheduler integration task. Reconnect or process-generation change invalidates outstanding grants.

No Macaroon, DPoP, bearer token, signature, or HMAC protocol is being implemented in TASK-CORE-001-C. The local SHA-256 digest is a deterministic binding checksum, not a keyed authenticator and not proof of user consent. A future UI/service issuer and admission integration remain separate work.

## 3. Offline evaluation plan

- Test exact command ID, schema version, kind, target ID, snapshot ID, generation, and parameter-digest binding independently.
- Test absent/malformed grant identifiers and digest tampering.
- Test monotonic expiry immediately before and exactly at the exclusive boundary; reject future issue times and lifetimes exceeding policy.
- Test sequential replay and concurrent races; exactly one concurrent consumer may succeed.
- Test replay-cache exhaustion and expired-entry pruning; exhaustion must reject, never bypass.
- Retain raw test outputs and independently calculated digest fixtures.
- Project-specific metrics not yet measured: grant validation latency (p50/p95), replay-cache size under realistic user-action rates, and race-test repeatability. No benchmark result is claimed from the external sources.

## 4. Evidence and status

- External paper/spec claims: EXTERNAL.
- Application translation: PROPOSED design rationale.
- 5-second grant lifetime: application policy default; NOT empirically validated.
- Human-consent capture, cryptographic issuer authenticity, UI integration, adapter dispatch, and physical behavior: NOT_RUN.
