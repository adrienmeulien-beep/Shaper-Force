# Shaper-Force

VST2 MIDI/CC instrument for Akai Force, built with the MPC Plugin SDK and ALSA on ARM Linux.

## Features

- Five editable envelope levels and four segment times using the Force `Pitch` envelope widget.
- Large touch faders with names and values for all five levels and four segment times.
- Loop, 1-Shot and Manual modes.
- MIDI CC selection from 0 to 127.
- Manual scrubbing from 0 to 100% of the envelope.
- Tempo-synced envelope timing, with a fine Time Scale control.
- ALSA sequencer output; the plugin produces no audio.

## Build

```sh
git submodule update --init --recursive
make test
make plugin
```

`make plugin` builds native, ARMv7 and AArch64 libraries and validates the plugin folder. `make package` creates a distributable archive.

## Install on Force

1. On MPC OS 3.10.1 or later, enable **Preferences → Enhancements (Beta) → Enable Enhancements** and **External Plugin Support**.
2. Copy `plugins/Shaper/build/adrienmeulien-beep - VST - Shaper Force/` into a folder named `VST2 Plugins` on a USB drive or SD card.
3. Restart the Force and add **Shaper Force** to a plugin track.
4. Open **Preferences → MIDI** and enable **Track** for the ALSA port named **Shaper Force**.
5. Create a MIDI track with **Shaper Force** as its MIDI input and the desired USB or DIN MIDI port as its output.

The ALSA port is a MIDI source inside MPC. Route it through a MIDI track to reach external hardware.

## Modes

- **Loop**: runs while the host transport is playing and wraps at the total envelope duration.
- Envelope durations follow the project tempo: their scale is `120 / BPM`, so the same musical shape is preserved when the tempo changes. **Time Scale** remains a fine multiplier on top of that tempo sync.
- **1-Shot**: a Note On or transport start triggers one pass and holds the final value.
- **Manual**: the Manual parameter scrubs through the envelope without automatic advancement.

## Interface limitation

The stock Force VST interface does not support an arbitrary number of freely drawn breakpoints. This version uses the available `Pitch` envelope with five levels and four segments. Truly unrestricted breakpoint drawing requires a different editor or firmware support.

## SDK

The `sdk` submodule is pinned to MPC Plugin SDK 1.2 at commit `0e1866d2bb7d7527b4a1bde532aa754516bd0544`.
