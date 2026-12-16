; AutoHotkey v2 - global hotkeys for the Lovense Multi-Game Companion (work while the game has focus).
; Paste your token from the Integrations tab below. Requires curl.exe (built into Windows 10/11).
#Requires AutoHotkey v2.0
TOKEN := "PASTE_TOKEN_HERE"
API   := "http://127.0.0.1:47821"

Post(path, body := "") {
    global TOKEN, API
    cmd := 'curl.exe -s -m 1 -X POST -H "X-LMGC-Token: ' TOKEN '" -H "Content-Type: application/json"'
    if (body != "")
        cmd .= " -d " . '"' . StrReplace(body, '"', '\"') . '"'
    Run(cmd " " API path, , "Hide")
}

; Global emergency stop
F12:: Post("/estop")
; Manual event triggers (pass-through so the game still sees the key? use ~ prefix)
^!k:: Post("/event", '{"type":"elimination","source":"hotkey"}')
^!a:: Post("/event", '{"type":"assist","source":"hotkey"}')
