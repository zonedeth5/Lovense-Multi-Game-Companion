# Core Command Safety — Source Register

| ID | Source | Revision/retrieval | Exact claim used | Evidence class | Limits / counterevidence |
|---|---|---|---|---|---|
| SRC-CORE-001 | Lovense Standard API — https://developer.lovense.com/docs/standard-solutions/standard-api | Retrieved 2026-12-10; recheck before implementation | Function Stop uses action Stop, timeSec 0, apiVer 1; toy optional; omission applies to all connected toys. PatternV2 Stop is distinct. | EXTERNAL | API schema does not prove physical behavior, all in-flight interruption, or installed app version behavior. |
| SRC-CORE-002 | Project Stop review — docs/CORE-001-STOP-CONTRACT-REVIEW.md | Repository artifact; review date 2026-12-10 | Explicit validated target is mandatory; generic adapter transport currently has no Stop-specific typed boundary in inspected scaffold. | OBSERVATION / DEFINITION | Source inspection was bounded; not a proof of whole-repository absence. |
| SRC-CORE-003 | Project safety — docs/SAFETY.md | Branch community-development | Intensity, duration, cooldown, queue, consent, fail-closed and live verification requirements. | DEFINITION | Requirements are not evidence that implementation exists. |
| SRC-CORE-004 | Project architecture — docs/ARCHITECTURE.md | Branch community-development | Domain policy and typed command model precede the single adapter. | DEFINITION | Architecture document does not prove implementation. |
| SRC-CORE-005 | Project integration — docs/LOVENSE_INTEGRATION.md | Branch community-development | HTTPS-only configured phone LAN endpoint, normal TLS validation, explicit target, no alternate transport. | DEFINITION / EXTERNAL | Endpoint acquisition, TLS behavior, and pairing remain unresolved empirically. |

## Research protocol

For every new source, record title, organization/author, URL, publication/revision date if available, retrieval date, exact claim, evidence class, scope, assumptions, limitations, counterevidence, and falsifier. Official sources govern API syntax; they do not establish product policy or empirical behavior.
