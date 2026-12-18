# Deferred Candidates

- Package version pinning/lockfile support: defer until a reproducible environment matrix is defined.
- Hardware-specific CUDA/NVENC/QSV/AMF dependencies: defer until target hardware and codec requirements are known.
- Scoop/Chocolatey fallbacks: defer; multiple package managers complicate source trust and conflict handling.
- Automatic Python installation: explicitly excluded.
- FFmpeg GPL/LGPL build selector: defer pending a concrete licensing/distribution requirement.
- Decord in the default profile: rejected; keep opt-in due wheel compatibility uncertainty.
