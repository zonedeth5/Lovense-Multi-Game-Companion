# Stage 1 Research Claim — Targeted Lovense Function Stop Semantics

**Record ID:** SCI-2026-12-10-003  
**Date:** 2026-12-10  
**Stage:** 1 — research / claim intake  
**Project objective:** Resolve the documented safety defect F-VER-001 without changing product code in this stage.  
**Repository branch requested:** `community-development`

## Exact proposition

For Lovense's local Standard API, a `Function` request with `action: "Stop"` supports a toy-scoped request by including the `toy` identifier; the field is optional in the API schema, and omission explicitly applies the request to all connected toys. Therefore, the current POC's Stop payload—which omits `toy`—is broad rather than explicitly targeted. Supplying a validated selected toy ID is consistent with the documented request schema, but the documentation alone does not establish physical stopping behavior or compatibility across every Lovense Remote version/device.

## Primary source and provenance

- **Source:** Lovense Developer — Standard API, local application / Function Request.
- **URL:** https://developer.lovense.com/docs/standard-solutions/standard-api
- **Source type:** Official primary API documentation.
- **Access date:** 2026-12-10 (live web retrieval; page indexed/crawled today).
- **Relevant documented details:** local command endpoint is HTTPS POST; Function actions include Stop; `timeSec` is required; `toy` is optional; the page explicitly says omission applies to all toys; its Stop example omits `toy` and is labelled “Stop all toys.” The page also says `apiVer` is always 1.
- **Current repository comparison:** `poc/LAN-GUI/Lovense-LAN-POC.ps1` sends `{command='Function';action='Stop';timeSec=0;apiVer=1}` without a toy identifier and provides no target selector. The static source was read from the repository branch path during this run.

## Evidence classification and status

- **Evidence class:** EXTERNAL (official primary documentation).
- **Claim status:** SUPPORTED, narrowly limited to the API schema's target semantics.
- **Evidence state:** Official documentation directly supports the optional-field/all-toys behavior. Repository source inspection directly supports that the POC omits the field.
- **Not established:** A targeted Stop has not been sent; no toy has been observed stopping; no Lovense Remote version-specific physical behavior has been verified. This is not EMPIRICAL device evidence.

## Relevance to engineering

This resolves the protocol-schema portion of F-VER-001: the API provides a documented way to name the target, and omitting it is explicitly broad. It does not by itself justify enabling the existing Stop button. The POC still lacks a target selector and validation, and the app/version/device behavior remains untested. The current POC should remain disabled for Stop or fail closed until the next bounded implementation step supplies an explicit selected ID and tests that no Stop payload can omit it.

## Assumptions

1. The official Standard API page retrieved on 2026-12-10 describes the local Function endpoint intended by the project.
2. The POC's `toy` field, if supplied, is populated only from a fresh, user-visible GetToys result and is validated against the current connected-toy inventory.
3. The project continues to require one explicit target per actuation, including Stop; it does not adopt the API's all-toys default.

## Uncertainty and competing explanations

- The API page does not document all firmware/app-version-specific edge cases for Function Stop.
- A syntactically accepted targeted request may still fail because a toy is disconnected, unsupported, or the local service is unavailable.
- The documented all-toys Stop example may reflect an intended emergency use case, but it does not override this project's stricter single-target safety contract.
- A successful HTTP/API response is not evidence that the physical device stopped.

## Counterevidence

No contrary official statement was found in the inspected primary API page. The same page's example omits the target intentionally and labels the behavior “Stop all toys,” which reinforces rather than contradicts the proposition that omission is broad. No independent implementation or device test was performed.

## Falsifier

The proposition would be falsified or require qualification if current official Lovense documentation or written Lovense confirmation establishes that:
1. the local Function Stop endpoint ignores or rejects a supplied `toy` identifier; or
2. supplying `toy` does not scope Function Stop to that identifier under the supported Remote version; or
3. the current API contract has changed and the retrieved page is no longer applicable.

A runtime test returning success would not alone falsify or confirm physical stop behavior; that requires direct observation under a controlled, user-authorized test.

## Raw retrieval notes

- Retrieved page: Lovense Standard API, https://developer.lovense.com/docs/standard-solutions/standard-api
- Observed schema wording: `toy` is optional; omission applies the command to all toys.
- Observed Function Stop example: `command=Function`, `action=Stop`, `timeSec=0`, `apiVer=1`, no toy field; example caption identifies it as stopping all toys.
- No device/network request was made by this research run.
- No product code, safety contract, or prior ledger entry was changed.

## Handoff — next adversarial questions

1. Does the installed Lovense Remote version honor `toy` for Function Stop exactly as the current schema implies?
2. Can a stale or recycled toy ID accidentally target a different device after reconnect/re-pairing?
3. What must the UI do when zero, multiple, or stale targets are present?
4. Can the Stop action be made highest priority without replaying queued commands or violating the bridge boundary?
5. Does the app distinguish transport acknowledgement from observed physical stopping?

## Exactly one next bounded engineering objective

**Resolve F-VER-001 in the POC only:** add an explicit user-selected target sourced from the current GetToys inventory and fail-closed validation that rejects missing, stale, or non-member toy IDs before constructing a Function Stop payload; alternatively keep the Stop control disabled if the POC cannot prove a fresh target. Add focused tests/fixtures asserting every generated Stop payload contains exactly one validated target. Do not send a device command, alter the core contract, or begin game-module work in that step.
