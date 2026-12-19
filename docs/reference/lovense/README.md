# Lovense API reference materials

This directory preserves upstream Lovense documentation as source material and separates it from project-specific implementation decisions.

## Upstream snapshots

- [Standard API reference](official/standard-api.md)
- [Standard Solutions overview](official/standard-solutions-overview.md)

Source repository: https://github.com/lovense/lovense-developer
Source commit: `57df62d5e553825aaa79e2a1489ae4e3301fd802`
Upstream paths:
- `docs/docs/standard-solutions/standard-api.md`
- `docs/docs/standard-solutions.md`

These files are copied verbatim from the upstream Markdown at the source commit above. They include multiple integration paths, including cloud/server and socket material. Their presence does **not** authorize those paths in this project.

## Project scope

The project constitution and `docs/LOVENSE_INTEGRATION.md` remain authoritative for implementation. The selected design target is the phone's local LAN interface only. Do not implement the cloud/server API, Standard Socket API, or PC Remote as a fallback.

## Evidence reconciliation required

The upstream Standard API page documents the local-application request as HTTPS to `https://{domain}:{httpsPort}/command`, with mobile `domain` and `httpsPort` described as callback-provided. Its Game Mode section separately instructs the user to enter the Remote app's local IP address and says the same command list applies.

The project contains a user-supplied diagnostic record reporting a successful **HTTP** `POST /command` `GetToys` request to `192.168.1.39:20010`. Per the user's implementation instruction, the Java client now assumes the same configured phone LAN address and port are reachable over **HTTPS**. This HTTPS transport is an implementation assumption, not an empirical result; the historical HTTP observation remains unchanged in its diagnostic record.

The Java client uses the `https://` scheme, normal JVM certificate-chain and hostname validation, and no HTTP fallback or trust-all TLS behavior. HTTPS handshake and `GetToys` success at this endpoint remain to be tested.

## Implementation constraints

- Keep all device traffic behind the single Lovense LAN adapter.
- Discovery/read-only operations and actuation permissions remain separate.
- Require explicit target IDs for every actuation and Stop request.
- Enforce the project safety policy at the policy boundary.
- No indefinite actions, broad LAN scans, cloud routing, server listeners, or silent fallback.
- HTTP 200 / API success is transport acknowledgement, not proof of physical actuation.
