# Source Register — Shared Media Toolchain

| ID | Source | Claim used | Evidence class | Scope / limitation |
|---|---|---|---|---|
| MT-SRC-001 | https://www.gyan.dev/ffmpeg/builds/ | Gyan lists FFmpeg builds and WinGet distribution. | EXTERNAL | Does not prove local installation or codec/hardware support. |
| MT-SRC-002 | https://github.com/microsoft/winget-pkgs/blob/master/manifests/g/Gyan/FFmpeg/8.1.2/Gyan.FFmpeg.installer.yaml | Microsoft WinGet manifest identifies package Gyan.FFmpeg and its ffmpeg/ffprobe/ffplay aliases. | EXTERNAL | Manifest snapshot; package installation and later versions require verification. |
| MT-SRC-003 | https://ffmpeg.org/ffmpeg.html | FFmpeg CLI reference. | EXTERNAL | Does not validate local invocation. |
| MT-SRC-004 | https://ffmpeg.org/ffprobe.html | FFprobe CLI reference. | EXTERNAL | Does not validate local metadata output. |
| MT-SRC-005 | https://pyav.org/docs/stable/ | PyAV documentation. | EXTERNAL | Platform/interpreter compatibility must be tested. |
| MT-SRC-006 | https://github.com/dmlc/decord | Decord source repository. | EXTERNAL | Optional candidate; compatible wheel not assumed. |
| MT-SRC-007 | https://pypi.org/project/imageio/ | ImageIO distribution metadata. | EXTERNAL | No package installed in this turn. |
| MT-SRC-008 | https://pypi.org/project/imageio-ffmpeg/ | imageio-ffmpeg distribution metadata. | EXTERNAL | May bundle a separate FFmpeg binary; keep distinct from shared CLI. |
| MT-SRC-009 | https://pypi.org/project/opencv-python-headless/ | OpenCV headless distribution metadata. | EXTERNAL | Not a replacement for FFmpeg's encoder inventory. |
| MT-SRC-010 | https://learn.microsoft.com/windows/package-manager/winget/ | WinGet command-line/package source documentation. | EXTERNAL | WinGet availability depends on the OS/package-manager installation. |

Retrieved 2026-12-18. No package was installed and no local toolchain state was observed.
