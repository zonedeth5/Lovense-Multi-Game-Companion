# OW2-SRC-005 Remediation — Stage 4 F7 CI Verification and Closeout

- Date: 2026-12-16.
- Run 5 / Global Cycle 147 / Overwatch Module Cycle 146 / Turn 1.
- Branch: `community-development`.
- Scope: F7 deterministic ordering precondition in the synthetic v2 eligibility envelope only.
- Disposition: **STAGE4_VERIFIED_WITH_LIMITS; F7 RESOLVED_FOR_SYNTHETIC_V2_SCOPE; parent remediation OPEN**.

## 1. Defect and minimal repair

The shared `_required_text` validator previously accepted `str` subclasses via `isinstance(value, str)`. A subclass may override comparison methods such as `__lt__`; because accepted strings enter the tuple sort key, this meant the mathematical total-order premise was not enforced at the input boundary.

The final implementation now requires `type(value) is str` and raises `ValueError` with a message identifying the required built-in string contract. This is a single shared-boundary change; no sorting algorithm, service, dependency, or runtime layer was added.

## 2. Test-first evidence

The regression is `test_component_id_rejects_str_subclasses_with_custom_ordering` in `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope_v2.py`. It constructs a `str` subclass whose `__lt__` always returns True and verifies that `ComponentInput` rejects it at construction with `ValueError` mentioning `built-in str`.

The test-first sequence is verified from GitHub Actions:

1. Test-only commit `7bcbf6be74ad6300e65e4b7545ed1a65fca0f737`, workflow run [49768834796](https://github.com/zonedeth5/Lovense-Multi-Game-Companion/actions/runs/49768834796): v1 compatibility tests passed; the v2 regression failed. The log identifies the regression and reports `AssertionError: ValueError not raised`.
2. Constructor-boundary test correction, commit `95a24d2b031ce8c532751dedb4eb8614e41696d7`, workflow run [49769002084](https://github.com/zonedeth5/Lovense-Multi-Game-Companion/actions/runs/49769002084): v1 compatibility tests again passed; the corrected v2 regression failed for the same expected reason, `ValueError not raised`.
3. Minimal implementation commit `643cc9472ff1a166d92aeb66b2477becbd393b9c`: exact built-in-string validation applied after the observed RED state.

## 3. Green verification

The successful workflow run [49769116346](https://github.com/zonedeth5/Lovense-Multi-Game-Companion/actions/runs/49769116346) completed against implementation commit `643cc9472ff1a166d92aeb66b2477becbd393b9c`:

- v1 primitive and typed-envelope compatibility suite: **40 tests passed**.
- v2 synthetic contract suite: **38 tests passed**, including the custom-subclass regression and existing canonical-ordering contract.
- v1/v2 source and test `py_compile` step: **passed**.
- Job `153323034941`: **SUCCESS**.

Independent targeted workflow [49769116338](https://github.com/zonedeth5/Lovense-Multi-Game-Companion/actions/runs/49769116338) also completed successfully; its combined v1/v2 test step and module compilation step both passed (job `153323034540`).

The current branch files were fetched after those runs. Their exact blobs match the versions tested by the successful implementation commit:

- v2 source `modules/overwatch-2/research/eligibility-oracle/eligibility_envelope_v2.py`: `c71dc36ed431f707ed11b880d68f2739fe856cc7`.
- v2 test `modules/overwatch-2/research/eligibility-oracle/test_eligibility_envelope_v2.py`: `57ebf72a5976c37596e9888ceb4dcac2519be377`.

The intervening and subsequent branch commits inspected for this reconciliation modify governance records; the source and test blobs above remain identical to those present at the successful CI commit.

## 4. F7 disposition and limits

**F7 disposition: RESOLVED_FOR_SYNTHETIC_V2_SCOPE_WITH_LIMITS.**

The tested shared validator now limits all required text fields used in the ordering key to exact built-in strings. Under that enforced input domain, the ordering key's string fields use Python's built-in lexicographic string comparison and the earlier key-uniqueness/permutation-invariance derivation applies. The regression and existing v2 contract suite pass.

This does not establish:
- runtime performance, memory or latency suitability; no benchmark was run;
- external caller compatibility for undocumented `str` subclasses;
- policy, inventory, evidence truth, subject binding, rights, or authorization;
- production, real-asset, live-game, provider, bridge, device, or actuation safety.

No v1 source or test was changed. No unrelated blocker was closed. F8/F9 and other parent-task findings remain outside this F7-only turn. The parent `TASK-OW2-SRC-005-REMEDIATION-001` remains OPEN until its remaining findings and acceptance criteria are reviewed. `OW2-KNOW-026` remains limited to the isolated comparator counterexample; this report is a verification record, not a new scientific claim or promotion.

## 5. Changed scope and audit

- Production source: one shared validator boundary change.
- Test source: focused regression remains present.
- CI workflows: unchanged.
- Checklist: no checkbox toggled; existing structural audit remains PASS_WITH_OPEN_WORK (75 rows, 23 checked, 52 open, no missing/duplicate/orphan IDs).
- No benchmark, private asset, live-game, provider/account/network, bridge, device, or actuation operation was performed.

## 6. Next bounded action

**Stage 5 of 9 — adversarial review of the current F7 implementation and regression sufficiency, with F8/F9 explicitly kept separate.** Re-read the exact current source/tests and inspect whether every ordering-key text field reaches the shared validator; challenge the boundary with counterexamples and record any residual gaps. Do not broaden scope or alter unrelated findings.
