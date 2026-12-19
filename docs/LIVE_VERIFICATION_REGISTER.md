# Live Verification Register

## LV-001 — Mobile LAN endpoint and GetToys
- Status: PENDING_USER_LIVE_TEST
- User action: enable Lovense Remote Game Mode/LAN; copy exact LAN IP/hostname and HTTPS port; launch `poc/LAN-GUI/Launch-POC.vbs`; click Get Toys.
- Expected: valid HTTPS response with documented toy inventory.
- Failure: timeout, refused connection, TLS validation error, HTTP error, malformed response.
- Evidence: app version, endpoint type (IP or hostname), sanitized GUI log. Redact toy IDs before sharing.
- Safety: GetToys only; no actuation.

## LV-002 — Explicit Stop physical verification
- Status: PENDING_USER_LIVE_TEST
- Prerequisite: LV-001 succeeds and toy is connected.
- User action: click Emergency Stop and confirm only when intentionally required.
- Expected: toy ceases output. Observe directly.
- Note: documented Stop example omits toy ID and may apply broadly to connected toys.
- Evidence: response plus direct observation. HTTP success alone is insufficient.

## LV-003 — TLS hostname/IP validation
- Status: PENDING_USER_LIVE_TEST
- User action: perform LV-001 with default certificate validation.
- Expected: certificate chain and hostname/IP validate.
- Failure: TLS validation error. No certificate bypass permitted.

## LV-004 — Controlled diagnostic handoff
- Status: PENDING_DESIGN
- Goal: user-selected report export/import; no unrestricted remote access, reverse shell, or remote command server.
