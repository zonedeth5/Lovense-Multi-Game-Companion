# Security Policy

## Scope

Security reports are welcome for this repository's code and documented design. The project is not yet a released or validated application.

## Reporting a vulnerability

Please do not publish exploitable details, credentials, private device information, or sensitive logs in a public issue. Use GitHub's private vulnerability reporting feature if it is enabled for this repository. Otherwise, contact the repository owner through the private contact method listed on their GitHub profile and ask for a secure reporting channel.

Include affected commit or version, impact, reproduction steps, and any mitigations you know. Avoid sending real credentials or personal data.

## Response expectations

There is no guaranteed response or remediation SLA at this stage. Reports will be reviewed as capacity permits. Do not assume a report has been received until you get an acknowledgement.

## Security design constraints

- LAN-only Lovense Remote integration; no cloud command routing.
- Strict TLS certificate verification; never disable verification to make a connection work.
- No broad LAN scanning or remotely exposed command server.
- No plaintext secrets.
- Fail closed on stale connections, invalid configuration, or uncertain command outcomes.
- Emergency Stop takes priority over ordinary commands.
