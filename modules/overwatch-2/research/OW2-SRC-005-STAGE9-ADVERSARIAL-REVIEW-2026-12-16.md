# OW2-SRC-005 — Stage 9: Canonical typed-envelope adversarial review and acceptance audit

**Run:** 2  
**Global cycle:** 115  
**Overwatch module cycle:** 114  
**Turn:** 1  
**Stage:** 9 of 9 — Persistence and recursive audit  
**Status:** REVIEW COMPLETE; ACCEPTANCE NOT PASSED; REMEDIATION REQUIRED  
**Task:** TASK-OW2-SRC-005 / OW2-SRC-005  
**Pointer:** OW2-PTR-TASK-OW2-SRC-005-STAGE9  
**Evidence class:** OBSERVATION + DERIVATION; static adversarial review  
**Branch:** community-development

## 1. Scope and canonical artifacts

Reviewed only the canonical Stage 8 implementation and its reported tests:

- `research/eligibility-oracle/eligibility_envelope.py` — blob `b916448ad3eb6b409b99588e39701a8c5cdbc6ef`.
- `research/eligibility-oracle/test_eligibility_envelope.py` — blob `790b9d552148a99ad403da54843bb58df3e2385c`.
- `research/OW2-SRC-005-STAGE8-TYPED-ENVELOPE-2026-12-16.md` — blob `0cf94a1331d2631896a96d8ca604fc22f63e9337`.
- Stage 3 decomposition — blob `010715b92aa4bfb5dc3dee1e0d73295b717988b5`.
- Stage 5 adversarial review — blob `7930871fff63fe6524e6656e89e34cd3c532e9fe`.
- Stage 6 dialectic synthesis — blob `b20ca14cd9c53ff67a532123a98f2e6d37dc6045`.
- Stage 7 primitive hardening — blob `31cccb622f42dc7d4e0bf7d260c115a315d4d6ec`; current primitive/test blobs `10ec495200a62c0a2fb7357b008810ecfceb5ed3` / `bb00d58a22de9966c27b2c98e14bf3401fc25165`.
- Supplemental Stage 7 claim-certification artifact — `research/OW2-SRC-005-STAGE7-CLAIM-CERTIFICATION-2026-12-16.md`, blob `2c93b65d58a4e1166310891233bedd742815f755`.

The Stage 8 report records 27/27 isolated tests and py_compile passing. This Stage 9 turn did not rerun the Stage 8 suite or CI; findings below are static code/test inspection. No claim of independent Stage 8 execution is made.

## 2. Adversarial findings

### F1 — Required global predicates are absent from the envelope schema (CRITICAL)

Stage 3 defines seven dimensions: exact asset identity/provenance; per-component license; per-component grantor authority; platform access; privacy/publicity; retention; and purpose scope. The Stage 8 adapter applies `policy.required_predicate_names` separately to each component. Its canonical test fixture supplies only `license` and `authority` per component. It does not require global `asset_identity`, `platform_access`, `privacy_publicity`, `retention`, or `purpose_scope` predicates.

**Counterexample:** a policy requires only `license` and `authority`; each listed component supplies T for both. The adapter can return T even though no platform-access, privacy, retention, purpose-scope, or asset-identity evidence was supplied.

**Disposition:** The current result is not a complete Stage 3 eligibility evaluation. Stage 8's structural acceptance is partial; full asset/purpose eligibility acceptance fails.

### F2 — Result omits atomic predicate states and predicate-to-evidence mapping (CRITICAL)

`EligibilityEnvelopeResult` returns the aggregate state, component IDs, evidence IDs, and evidence-reference objects, but not the atomic predicate states or which evidence reference supports each predicate. The result therefore cannot independently reproduce the aggregate or establish which evidence supported a specific license, authority, or applicability state.

This fails Stage 3 invariant I6: every aggregate result must be reproducible from its atomic predicate values and exact source references.

**Disposition:** Preserve an ordered, immutable per-predicate result containing predicate name, state, applicability, reason where relevant, and exact evidence references. Aggregate evidence lists alone are insufficient.

### F3 — Policy substitution and component-inventory completeness are not established (HIGH)

The policy object is caller-supplied and is validated only for non-empty sets and matching version strings. A caller can construct a weaker policy using the same `policy_version` string but a reduced purpose/predicate/component set. The adapter has no policy identity, digest, trusted registry reference, signature, or authority check.

The component check is only `required_component_ids.issubset(component_ids)`. It proves that the caller supplied the policy's required subset, not that the policy or component inventory is complete for the exact asset revision. Because the policy itself is caller-supplied, omitted components can be omitted from both policy and request.

**Disposition:** Treat policy authenticity and authoritative component inventory as unresolved external inputs. A follow-up must bind a stable policy identity/digest and an independently defined inventory source/revision. Do not claim these values are trusted merely because they are immutable dataclasses.

### F4 — Naive timestamps are accepted (MEDIUM)

The timestamp helper calls `datetime.fromisoformat` but does not require `tzinfo` or a UTC offset. A timestamp such as `2026-12-16T00:00:00` is accepted for both evidence observation and envelope evaluation, leaving its time zone ambiguous.

**Disposition:** Require timezone-aware ISO-8601 timestamps and test both naive rejection and explicit-offset acceptance.

### F5 — Malformed evidence reference is not validated for UNKNOWN applicability (MEDIUM)

In `PredicateRecord.__post_init__`, the `UNKNOWN` branch checks that state is U and that no NOT_APPLICABLE reason is supplied, but it does not validate `evidence_ref` as either None or an `EvidenceReference`. A malformed value can pass construction and later cause `evaluate_envelope` to dereference a missing `evidence_id`, raising an incidental AttributeError.

**Disposition:** Validate evidence_ref type in every applicability branch; reject malformed values with the documented ValueError contract. Preserve U when evidence is genuinely unknown.

### F6 — One adversarial test is not testing its named behavior (MEDIUM)

`test_result_changes_when_revision_purpose_or_component_set_changes` evaluates one fixture and compares its fields to unrelated literal values. It does not construct changed requests or compare the resulting bindings. It therefore does not test the behavior in its name.

The separate revision test confirms that a changed revision is echoed into the result; it does not prove policy-authorized revision identity or evidence binding.

**Disposition:** Replace the weak test with independent changed-revision, changed-purpose, changed-component, and changed-evidence fixtures, asserting exact result bindings and predicate/evidence traceability.

## 3. Controls that passed static review

- Frozen dataclasses and tuple/frozenset normalization provide shallow immutability for the declared records.
- Duplicate component IDs reject.
- Missing policy-required component IDs reject.
- Per-component duplicate or missing/extra predicate names reject relative to the caller-supplied policy.
- T/F predicates require an EvidenceReference.
- Conflicting evidence references reusing one evidence ID reject; identical references can be reused.
- NOT_APPLICABLE requires a non-empty reason, an EvidenceReference, and state T.
- UNKNOWN applicability requires state U; the aggregate preserves U.
- Schema and policy version string mismatches reject.
- Result explicitly returns `authorization="NOT_EVALUATED"`.
- The canonical adapter remains isolated from the game runtime, event path, asset acquisition, training, bridge, and device operations.

These controls do not cure F1–F6.

## 4. Deferred by design, not silently treated as passed

Evidence freshness and revocation are not implemented. Stage 6 explicitly deferred them until a separately versioned policy and authoritative evidence state exist. No arbitrary expiry interval or caller-invented STALE/REVOKED semantics should be added. The duplicate candidate files remain NOT_CANONICAL / NOT_INTEGRATED and must not be used as a substitute.

## 5. Acceptance matrix

| Acceptance condition | Result | Reason |
|---|---|---|
| Separate pure T/F/U primitive | PASS | Stage 7 exact-blob test evidence; 12/12 reported and independently rerun in Stage 7 certification |
| Immutable typed records and exact revision/purpose/version fields | PARTIAL | Fields are returned, but policy authority and complete inventory are unbound |
| Required global and per-component predicates | FAIL | F1: global predicate dimensions are absent |
| Complete component inventory | FAIL | F3: caller policy subset is not an authoritative complete inventory |
| Evidence for T/F states | PARTIAL | Per-record check exists; UNKNOWN branch accepts malformed evidence_ref |
| NOT_APPLICABLE reason/evidence and UNKNOWN preservation | PARTIAL PASS | Core mapping is present; malformed UNKNOWN evidence-ref path remains |
| Predicate-level reproducibility | FAIL | F2: result omits states and predicate-to-evidence links |
| Timezone-aware evidence/evaluation timestamps | FAIL | F4 |
| Adversarial test quality | FAIL | F6 and uncovered F1–F5 paths |
| Authorization separation | PASS | Result says NOT_EVALUATED; no operational action is connected |
| Real-data / empirical / production acceptance | NOT_RUN / BLOCKED | BLK-006 and explicit scope limits |

**Overall:** Stage 8 implementation is complete for its narrower declared structure and local suite, but the broader Stage 3 asset/purpose eligibility contract is **NOT_ACCEPTED**. TASK-OW2-SRC-005 remains OPEN. OW2-KNOW-025 remains UNPROMOTED; ADAPT-OW2-030 is NOT_PROMOTED.

## 6. Persistence and sequence reconciliation

- The controlling Atomic Read Map defines Stage 7 as claim certification and Stage 8 as architecture adaptation. The earlier Stage 7 primitive-hardening record is preserved as an implementation supplement. A separate Stage 7 claim-certification note was added; it certifies only the synthetic logic scope and does not promote OW2-KNOW-025.
- The active checklist was reconciled to the canonical Stage 7 and Stage 8 artifacts. Stage 8 is checked as implementation/synthetic-verification complete, not as full task acceptance.
- The duplicate Stage 8 candidate remains NOT_CANONICAL / NOT_INTEGRATED.
- Stage 8's queue and handoff already record completion and Stage 9 next; no competing implementation was overwritten.
- This report and all governance updates are additive. No prior history, branch, or canonical source file was rewritten.
- Stage 9 structural checklist audit and complete root-footer update are recorded separately in the current handoff/footer.

## 7. Safety and next bounded action

No real/private assets, images, weights, annotations, accounts, or game processes were accessed. No inference, training, Colab/GPU, live game/provider/network, bridge, device, or actuation occurred. No rights or permission is inferred.

**Next bounded action:** Begin a new run for a narrowly scoped adapter-remediation task. First write a Stage 1 acceptance plan and tests-first scope for F1–F6: global predicate schema, authoritative policy/inventory binding, predicate-to-evidence result traceability, timezone-aware timestamps, UNKNOWN evidence_ref validation, and non-vacuous substitution tests. Do not modify the canonical adapter until that plan and preflight are recorded.

## 8. Persistence and recursive checklist audit

- Stage 7 claim-certification supplement: `OW2-SRC-005-STAGE7-CLAIM-CERTIFICATION-2026-12-16.md`, blob `2c93b65d58a4e1166310891233bedd742815f755`; claim remains UNPROMOTED.
- Stage 9 pointer/preflight: `OW2-PTR-TASK-OW2-SRC-005-STAGE9`; PROCEED_WITH_LIMITS for static review only.
- Canonical Stage 8 adapter/tests/report were fetched from the active branch at blobs `b916448ad3eb6b409b99588e39701a8c5cdbc6ef`, `790b9d552148a99ad403da54843bb58df3e2385c`, and `0cf94a1331d2631896a96d8ca604fc22f63e9337`.
- Stage 8 duplicate-candidate reconciliation remains recorded at blob `486505e5a132b0682829341e62a0357a8bb492f9`; duplicate files remain NOT_CANONICAL / NOT_INTEGRATED.
- Queue, handoff, knowledge ledger, adaptation ledger, architecture audit, pointer registry, and checklist were updated additively. No canonical source file or historical record was overwritten.
- **Recursive checklist structural scan:** 75 active rows; 23 checked; 52 open; duplicate IDs 0; orphan child IDs 0; checked parents with open descendants 0. Result PASS_WITH_OPEN_WORK. This is structural integrity only, not feature acceptance.
- The final audit receipt is appended to the checklist as the second-to-last repository action. The complete root YAML footer update and exact fetchback are reserved as the final repository action.

## 9. Final disposition

Stage 9 review and structural audit are complete. Full adapter acceptance remains NOT_PASSED because F1–F6 are unresolved. TASK-OW2-SRC-005 remains OPEN; OW2-KNOW-025 remains UNPROMOTED; ADAPT-OW2-030 remains PARTIALLY_IMPLEMENTED / NOT_PROMOTED. No product integration or asset use is authorized.
