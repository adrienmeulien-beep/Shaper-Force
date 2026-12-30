# Shaper-Force

VST2 MIDI/CC instrument for Akai Force, built with the MPC Plugin SDK and ALSA on ARM Linux.

## Features

- Five editable envelope levels and four segment times using the Force `Pitch` envelope widget.
- Large touch faders with names and values for all five levels and four segment times.
- Three mode buttons: Loop, 1-Shot and Manual.
- Numeric MIDI CC entry from 0 to 127 through a dialog.
- Manual scrubbing from 0 to 100% of the envelope.
- Time Scale knob with note divisions from 1/1 to 1/64, synchronized with the project tempo.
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
- **Time Scale** sets the total envelope duration to the selected note value: **1/1** = whole note, **1/2** = half note, **1/4** = quarter note, and so on. The four segments keep their proportions, and the project BPM determines the actual duration in milliseconds.
- The previous fine time multiplier is retained as **Fine Scale** for compatibility with existing projects.
- Double-tap the CC fader or press Enter to open the numeric CC dialog.
- **1-Shot**: a Note On or transport start triggers one pass and holds the final value.
- **Manual**: the Manual parameter scrubs through the envelope without automatic advancement.

## Interface limitation

The stock Force VST interface does not support an arbitrary number of freely drawn breakpoints. This version uses the available `Pitch` envelope with five levels and four segments. Truly unrestricted breakpoint drawing requires a different editor or firmware support.

## SDK

The `sdk` submodule is pinned to MPC Plugin SDK 1.2 at commit `0e1866d2bb7d7527b4a1bde532aa754516bd0544`.
