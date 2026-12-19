# Adversarial challenge — TLS strict-policy state model

**Record:** TLS-CHALLENGE-001  
**Task:** TASK-POC-TLS-001  
**Run 2 / Global Cycle 98 / Turn 33 — Stage 4 of 9**  
**Source model:** TLS-MODEL-001; adaptation ADAPT-TLS-001  
**Disposition:** CHALLENGED; REFINEMENTS PROPOSED; NOT_IMPLEMENTED; NOT_TESTED

## Challenge objective

Attempt to falsify the Stage 3 state model using enum combinations, unknown bits, missing-certificate states, callback-not-reached failures, and contradictory handshake outcomes. This is a static adversarial review, not runtime evidence.

## Adversarial cases and disposition

| Case | Adversarial input/observation | Required disposition | Finding |
|---|---|---|---|
| A1 | E=0, certificate present, callback reached, handshake completed | Positive PASS | Consistent with the strict predicate |
| A2 | Each known non-zero flag individually | Reject | Consistent |
| A3 | All known combinations 3, 5, 6, 7 | Reject | Consistent; equality-to-zero is sufficient |
| A4 | Unknown non-zero bit, alone or combined | Reject | Consistent; do not mask unknown bits |
| A5 | Certificate absent but test double reports E=0 | Reject / INCONCLUSIVE | Model must require certificate presence independently; zero flags cannot synthesize a certificate |
| A6 | Callback not invoked; DNS/TCP/protocol/timeout failure | INCONCLUSIVE / NOT_OBSERVED | Must not map absent observation to E=0 or hostname rejection |
| A7 | Negative control has certificate present and NameMismatch bit; callback rejects; handshake aborts | Negative-control PASS | Demonstrates expected hostname rejection |
| A8 | Negative control has NameMismatch plus ChainErrors or an unknown bit; callback rejects | PASS_WITH_ADDITIONAL_POLICY_ERRORS or PASS plus warning metadata | NameMismatch is explicitly observed; preserve all additional flags. Do not silently erase them. |
| A9 | Negative control has only ChainErrors or unknown non-zero flags, no NameMismatch | INCONCLUSIVE / FAIL | Strict rejection occurred, but hostname validation was not demonstrated |
| A10 | Negative control has NameMismatch flag but certificate is absent | INCONCLUSIVE | A missing certificate prevents attribution to a valid certificate hostname comparison |
| A11 | Negative control callback accepts despite NameMismatch | FAIL | Violates strict rejection |
| A12 | Callback rejects with E=0 due to a non-policy exception | INCONCLUSIVE / TLS_FAILURE | Preserve policy observation and handshake failure separately |
| A13 | Positive callback accepts E=0, but handshake later fails | FAIL for positive TLS success | Policy acceptance is not handshake completion |
| A14 | Callback rejects with E!=0, but a mock reports handshake complete | FAIL / INCONSISTENT | Treat as contradictory evidence; do not call either control successful |
| A15 | A DNS/TCP failure is injected into the negative control | INCONCLUSIVE | No certificate callback means no hostname evidence |

## Model refinements proposed

1. Keep the strict predicate unchanged: certificate acceptance remains exactly E=0, with a separately required certificate-present observation.
2. Require certificate presence for negative-control PASS: a mismatch flag without a certificate object is not adequate evidence of hostname checking.
3. Preserve additional policy flags: if NameMismatch is present together with other flags, record the raw complete bitmask and symbolic names. The negative control may be reported as PASS_WITH_ADDITIONAL_POLICY_ERRORS (or PASS plus a warning field) only if the certificate is present, callback was reached, the strict callback rejected, and the handshake did not complete. This demonstrates that hostname mismatch was observed without hiding confounders.
4. No mismatch bit means no hostname-control PASS: chain-only, unknown-only, unavailable-only, and pre-callback failures remain inconclusive for hostname validation.
5. Keep contradictory states explicit: callback acceptance/rejection and final handshake outcome are separate observations. Impossible or inconsistent combinations become INCONSISTENT/FAIL, never normalized to success.

## Minimal discriminating truth table

| Certificate present | Callback reached | Raw flags | Callback decision | Handshake | Negative-control result |
|---|---|---:|---|---|---|
| No | Yes | 0 (injected/inconsistent) | Reject due to absence | Aborted | INCONCLUSIVE |
| Yes | Yes | 0 | Accept | Established | FAIL |
| Yes | Yes | 2 | Reject | Aborted | PASS |
| Yes | Yes | 6 | Reject | Aborted | PASS_WITH_ADDITIONAL_POLICY_ERRORS |
| Yes | Yes | 4 | Reject | Aborted | INCONCLUSIVE |
| Yes | Yes | Unknown non-zero, no bit 2 | Reject | Aborted | INCONCLUSIVE |
| Unknown | No | Not observed | Not observed | Pre-validation failure | INCONCLUSIVE |
| Yes | Yes | 2 | Reject | Established | FAIL / INCONSISTENT |

## Falsifiers

- Any non-zero policy bit is accepted.
- Missing certificate can produce positive PASS or negative-control PASS.
- Negative-control PASS occurs without a certificate and a captured NameMismatch bit.
- A failure before callback is treated as evidence of hostname checking.
- Additional raw flags are discarded or hidden in a high-level PASS.
- A contradictory accepted/rejected callback and handshake state is normalized to success.
- Positive and negative controls share one ambiguous success status.

## Evidence and limits

Evidence class: DERIVATION + STATIC_REVIEW. All cases above are adversarially specified, not executed tests. No code, tests, Windows runtime, endpoint request, HTTP/API request, account/game/provider/bridge/device access, or actuation occurred. The model still requires offline test-first implementation and subsequent Windows user-run validation. Runtime overhead NOT_MEASURED.

## Next bounded action

Stage 5 of 9 — reconcile the challenged model into a minimal, unambiguous result-model contract and exact offline test requirements. Do not implement production code or contact the endpoint in that stage.
