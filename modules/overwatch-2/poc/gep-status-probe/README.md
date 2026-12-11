# Overwatch GEP public status probe

## Purpose

Read the public Overwolf production event-health document for canonical Overwatch GEP ID 10844 and emit a timestamped JSON record. This is a user-run diagnostic fallback because the public endpoint could not be retrieved through the current research retrieval channel.

## Run

Requires Python 3.9+ and outbound HTTPS access to `game-events-status.overwolf.com`.

Windows PowerShell:

```powershell
py -3 probe.py --output .\ow2-gep-health.json
```

macOS/Linux:

```sh
python3 probe.py --output ./ow2-gep-health.json
```

Exit code 0 means a valid response for game ID 10844 was received. Exit code 2 means retrieval or validation failed. Preserve the JSON output unchanged when reporting results.

## Health state meanings

- 0: unsupported
- 1: green
- 2: yellow / partial functionality
- 3: red / unavailable

The endpoint may lag real-time status by approximately ten minutes. A successful public status response does not prove that the user's local Overwolf Electron client detects the installed Overwatch 2 retail client or delivers events.

## Safety and privacy

- Fixed public HTTPS endpoint; no credentials, cookies, API keys, or account identifiers.
- No local process inspection, game launch, client discovery, GEP subscription, screen/audio capture, bridge call, or device actuation.
- Response size limited to 1 MB and request timeout to 8 seconds.
- The raw JSON response is preserved inside the output record.
- Do not include BattleTags, local machine identifiers, or unrelated logs when sharing results.

## Offline tests

From this directory:

```sh
python -m unittest -v
```

Tests validate payload parsing only; they do not contact the network or establish current provider health.
