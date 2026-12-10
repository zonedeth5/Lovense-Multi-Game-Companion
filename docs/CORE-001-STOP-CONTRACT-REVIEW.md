# TASK-CORE-001 — Stop command contract review

**Review date:** 2026-12-10  
**Branch:** community-development  
**Task:** TASK-CORE-001  
**Review scope:** Official Lovense local Standard API Stop semantics and current repository command surface.  
**Evidence status:** External documentation reviewed; repository source inspected. No implementation or runtime test performed.

## Decision

The initial adapter contract must reject any Stop request that does not carry an explicit, validated target toy ID. It must never rely on Lovense's implicit all-toys behavior.

## Official API findings

Source: Lovense Developer, https://developer.lovense.com/docs/standard-solutions/standard-api, retrieved 2026-12-10.

The local Standard API documents:

- Function with action "Stop" as the command to stop a toy's response.
- timeSec is required. The documentation's Stop example uses timeSec: 0; elsewhere, 0 means indefinite duration. Therefore 0 is a Stop-specific protocol sentinel, not an acceptable activation duration.
- apiVer: 1 is required.
- toy is optional in the API schema. The documentation explicitly says that omitting toy applies the command to all connected toys.
- The separate PatternV2 operation type "Stop" stops a predefined pattern. It is not interchangeable with the general Function Stop command.

## Project safety interpretation

1. For the initial implementation, use only the documented Function Stop operation for the general emergency-stop intent.
2. Require one explicit, non-empty toy ID obtained from the current validated discovery state. Reject omitted, blank, unknown, stale, or wildcard/all-toy targets.
3. Do not generate an unscoped Stop payload, even though the external API accepts it.
4. Treat timeSec: 0 as a protocol-required Stop sentinel only. Reject timeSec: 0 for every activation command; retain the project's finite 2–3 second activation rule.
5. Preserve explicit user action/authorization and highest-priority dispatch. Priority does not waive target validation or consent.
6. An HTTP/API acknowledgement is not evidence that the physical toy stopped. On timeout, disconnect, malformed response, or uncertain delivery, mark the result uncertain, block new ordinary actuation, and require user intervention.
7. Do not claim that a Stop request can interrupt every in-flight operation until behavior is tested under the separately approved joint verification process.

## Repository inspection

Inspected on branch community-development:

- src/main/java/adapters/lovense_lan/LovenseLanClient.java — exposes a generic postCommand(String jsonBody) transport method. Its documentation assigns policy/consent/target validation to the application layer. It has no Stop-specific method or target validator.
- docs/LOVENSE_INTEGRATION.md — already states that every actuation and Stop request must include an explicit target, and that the API's optional target must not be omitted.
- docs/SAFETY.md — defines Stop priority and fail-closed requirements.
- docs/ARCHITECTURE.md — places target validation in the policy engine before the adapter.

No typed command model, policy engine, or Stop-specific call site was found in the inspected scaffold. This is a bounded source inspection, not proof that no other path exists anywhere in the repository.

## Result and next gate

**Contract review: COMPLETE.**  
**Implementation acceptance: NOT MET.** The repository does not yet contain a typed policy boundary that can enforce the contract before the generic transport is called.

Next bounded work item: define a typed Stop intent and policy validation that requires an explicit current toy ID, then add offline tests for missing, blank, unknown, stale, and valid targets. Keep physical Stop behavior and live integration NOT_RUN pending joint user-approved verification.

## Evidence classification

- Lovense request schema and Stop semantics: EXTERNAL (official documentation).
- Repository file contents: OBSERVATION (source inspection).
- Project target requirement: DEFINITION (existing project safety contract).
- No simulation, build, test, or physical-device test was performed.
