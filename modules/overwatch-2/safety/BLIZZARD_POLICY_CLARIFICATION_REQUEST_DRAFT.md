# Blizzard policy clarification request — draft for user submission

**Status:** DRAFT / NOT SENT  
**Prepared:** 2026-12-10  
**Purpose:** Obtain authoritative written guidance before enabling any Overwatch 2 game-derived haptic output.  
**Important:** This request is not evidence of permission. No outreach has been sent.

## Suggested routing

Submit through an official Blizzard support or legal/policy contact channel that accepts questions about the Battle.net End User License Agreement and Overwatch third-party software. If the receiving team cannot interpret third-party integrations, ask them to route the request to the team responsible for Overwatch gameplay integrity / third-party software policy. The user should confirm the current appropriate contact route before sending.

## Copy-ready request

**Subject:** Policy clarification request: Overwatch 2 + documented Overwolf Game Events Provider + user-configured haptic cues

Hello Blizzard Support / Overwatch Policy Team,

I am developing a user-controlled companion application and would like written clarification about whether a narrowly scoped integration is permitted under the current Battle.net End User License Agreement, Overwatch Code of Conduct, and any applicable Overwatch 2 third-party software policies.

The proposed source is Overwolf's documented Game Events Provider (GEP) interface for the Overwatch game profile. Overwolf's public documentation lists feature groups including game information, match information, kill, assist, death, and roster. Overwolf's public type definitions identify the profile as `Overwatch = 10844`. I have not independently confirmed that this identifier currently maps to the Overwatch 2 retail client, so that compatibility point is also part of my question.

The proposed application would, subject to your approval:

- Read only documented GEP fields/events exposed through the supported Overwolf API; it would not inspect game process memory, inject or hook code, modify game files, intercept or manipulate game traffic, interact with anti-cheat, or automate gameplay.
- Consider only basic session/match lifecycle and context information (for example, game state, mode/queue/map metadata) and the player's own ordinary kill/assist/death events, if the documented payload can reliably distinguish those events.
- Convert an explicitly user-configured event into a brief tactile/haptic cue on a user-owned Lovense device, routed through the Lovense app bridge. The companion would not send commands to the game or change game state.
- Exclude enemy position, enemy health, enemy ability use/cooldowns, ultimate readiness, hidden state, opponent tactical recommendations, and any other information that is not ordinarily available to the player through the game's normal interface.
- Avoid roster/player identifiers unless you specifically determine a limited field is permitted and necessary. The design intent is to minimize identifiers and avoid retaining raw provider payloads.
- Keep the feature disabled unless the relevant source and output use are permitted. No live feature has been enabled for this request.

The intended purpose is personal, user-configured tactile feedback. I understand that a third-party tool can still raise policy concerns even if it is passive, external to the game process, locally processed, non-commercial, or operated by the player. I am not assuming those characteristics make it permissible.

Could you please clarify the following:

1. **Provider authorization:** Is use of Overwolf's documented GEP interface for the Overwatch profile (game ID 10844) an authorized way for a third-party companion application to receive the listed event categories while Overwatch 2 is running? Does Blizzard's position distinguish Overwolf's own applications from independent third-party applications that consume the documented API?
2. **Client identity:** Does Overwolf game ID 10844 correspond to the currently supported Overwatch 2 retail client for purposes of this policy question? If not, what supported identifier or documented integration should be used?
3. **Session/context cues:** Would receiving basic game/session state and mode/queue/map metadata and translating those fields into non-tactical user-configured haptic cues be permitted?
4. **Self-event cues:** Would receiving the player's own kill, assist, or death event and translating it into a brief haptic cue be permitted? If permitted only under conditions, please identify those conditions.
5. **Competitive modes:** Does the answer differ between Competitive, Quick Play, Arcade, Practice Range, custom games, or other modes? In particular, are any of these outputs disallowed in Competitive even if the same output is allowed elsewhere?
6. **Accessibility:** Is the analysis different when tactile feedback is intended as an accessibility or sensory-substitution feature rather than a competitive aid? If so, is there an established accessibility review or approval route?
7. **Conditions and documentation:** Are there required approvals, certifications, user disclosures, API terms, technical limits, or other conditions for this integration? Please identify the controlling policy text or official documentation.
8. **Distribution:** Would your answer differ for a private personal-use build versus a publicly distributed application? If distribution requires a separate review, please identify the appropriate process.

I will keep the integration disabled pending your clarification. I would appreciate a written response that identifies which of the specific source/output combinations above are permitted, prohibited, or require separate approval.

Thank you.

[Your name]  
[Optional project/app name]  
[Optional contact information]

## Submission checklist for the user

- [ ] Confirm the current official Blizzard contact channel and submit the request yourself.
- [ ] Replace optional placeholders; do not include Battle.net credentials, account IDs, device IDs, tokens, or private captures.
- [ ] If Blizzard requests more detail, provide only sanitized architecture diagrams and synthetic example events, not raw live payloads or account data.
- [ ] Preserve the sent message, date, case/reference number, and complete written response.
- [ ] Do not enable live GEP subscriptions or haptic outputs based only on an automated acknowledgement or an ambiguous response. Ask follow-up questions if the response does not address each source/output combination.

## Scope and evidence notes

- **EXTERNAL:** Overwolf's public GEP documentation and public type definitions describe the API surface and game-profile identifier. They do not establish Blizzard authorization for this companion.
- **EXTERNAL:** Blizzard's current EULA and Overwatch third-party-software statements create relevant restrictions concerning gameplay facilitation, competitive advantage, and unauthorized collection/reading of platform information.
- **UNKNOWN:** Whether Blizzard authorizes the exact Overwolf GEP use for this companion, whether ID 10844 maps to the current Overwatch 2 retail client, and whether the proposed tactile outputs are allowed.
- **NOT SENT:** This document is a user-submittable draft only. No message has been sent and no response has been received.

## Internal disposition

Until a sufficiently specific authoritative response is retained and reviewed:

- All game-derived live haptic mappings: `LIVE_DISABLED / OFFLINE_ONLY`.
- Hidden/tactical enemy intelligence: `REJECTED_LIVE`.
- Synthetic fixtures and offline contract work: `OFFLINE_ALLOWED`.
