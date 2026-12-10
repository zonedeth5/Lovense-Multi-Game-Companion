# Overwatch 2 Policy Assessment

**Date:** 2026-12-10  
**Status:** Preliminary; not legal advice and not a publisher authorization.

## Exact proposed behavior under review
A companion app receives game-related events from an external provider or user-directed input, maps selected events to user-configured Lovense outputs through the separate shared bridge, and may operate while Overwatch 2 is running. The exact source, output, timing, and competitive effect must be assessed per feature.

## Evidence
- Blizzard EULA restricts unauthorized cheats, bots, hacks, software that changes/facilitates gameplay, data mining, and unauthorized connections. Source: https://www.blizzard.com/en-us/legal/08b946df-660a-40e4-a072-1fbde65173b1/blizzard-end-user-license-agreement
- Blizzard Overwatch forum statement (2018) says third-party software providing enemy position, health, ability use, or ultimate readiness undermines competitive integrity and is not permitted. Source: https://us.forums.blizzard.com/en/overwatch/en/overwatch/t/unauthorized-third-party-software/213220
- Blizzard Defense Matrix article for Overwatch 2 discusses unapproved peripherals/software and third-party software that reads/processes game information to provide automation or exploitive information for advantage. Source: https://overwatch.blizzard.com/en-us/news/24173281/

## Preliminary classification
- Technical source: DIRECT_DOCUMENTED only if exact GEP support and provider contract are confirmed; otherwise UNKNOWN / USER_DIRECTED / OFFLINE_ARTIFACT_ANALYSIS as applicable.
- ToS risk: R2 REVIEW_REQUIRED for any live game-derived haptic feedback until exact source and output behavior are clarified. Escalate to R3 if it exposes tactical/competitive information or automates gameplay.
- Disposition: OFFLINE_ONLY for current implementation/testing; LIVE_DISABLED.
- Clearly exclude: enemy position, health, ability state, ultimate readiness, hidden/tactical intelligence, automated gameplay, anti-cheat interaction, process memory, injection, traffic interception, unsupported endpoints, and bypasses.
- Do not interpret user ownership of the device, external capture, or passive operation as publisher permission.

## Required before any live-use proposal
1. Exact source and game identity documented.
2. Current policy clauses and any publisher/provider permission mapped to exact event/output behavior.
3. Competitive-integrity review for each mapping.
4. Privacy, data minimization, retention, and logging review.
5. Explicit user approval for a specific bounded joint test, including purpose, expected behavior, risks, stop/rollback procedure.
6. Keep all live validation NOT_RUN / BLOCKED until that gate passes.

This is a conservative engineering classification, not a legal conclusion.
