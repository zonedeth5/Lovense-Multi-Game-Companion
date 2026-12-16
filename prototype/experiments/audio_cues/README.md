# Experiment H3: Windows WASAPI Loopback Audio Cue Detector

Targets Overwatch 2's **self-attribution** problem:
- The visual killfeed shows *every* player's eliminations.
- The high-frequency Overwatch elimination chime (~2.2–4.8 kHz tonal transient) plays **only for your own** eliminations/assists, and is immune to visual occlusion/flashbangs.
- Pure-NumPy STFT + tonality + onset gating rejects white noise, explosion rumble, speech comms, and steady tones.
- Offline WAV mode needs only NumPy + Python stdlib; live Windows loopback uses `pyaudiowpatch`.
