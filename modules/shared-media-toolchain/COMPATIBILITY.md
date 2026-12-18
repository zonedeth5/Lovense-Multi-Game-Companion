# Compatibility

| Component | Initial target | Status |
|---|---|---|
| Windows PowerShell | 5.1 | Targeted; local parser test NOT_RUN |
| FFmpeg CLI | WinGet package Gyan.FFmpeg | Package ID externally checked; install NOT_RUN |
| FFprobe / FFplay | Distributed with selected FFmpeg package | Post-install check NOT_RUN |
| Python | User-supplied or PATH-resolved python.exe | No interpreter version mandated |
| PyAV | Python distribution av | Optional; wheel compatibility varies |
| ImageIO | Python distribution imageio | Optional |
| imageio-ffmpeg | Python distribution imageio-ffmpeg | Optional |
| OpenCV | opencv-python-headless | Optional |
| Decord | decord | Explicit opt-in; wheel compatibility varies |

## Compatibility rules

- Use the same Python executable for installation and workflow execution.
- Do not assume a package is compatible merely because pip can resolve it.
- After Python/package changes, rerun import and workload-specific smoke tests.
- FFmpeg encoder names do not prove compatible drivers/devices are available.
- FFmpeg builds differ in codec and library configuration.
