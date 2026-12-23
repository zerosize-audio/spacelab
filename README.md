# SpaceLab

A patchable modular synthesizer plugin (CLAP), written in [Blood](https://github.com/anomalyco/blood).

Status: **early scaffolding that plays**. The plugin loads, takes notes and parameter automation
sample-accurately, runs ten modules with cables across four voices, and saves and restores its
state. The editor exists as a model (hit testing, mouse interaction, a software compositor that
draws the panel) but is not yet shown in a window, and the sound engine is a placeholder for
the one the spec describes. See "What is and is not done".

## Build

Needs Blood 0.0.19 and Clang 16 or newer.

    sh scripts/build.sh

- macOS (Apple Silicon): produces the bundle `build/SpaceLab.clap`. Copy it to
  `~/Library/Audio/Plug-Ins/CLAP/`. **Not yet built or run on macOS**: everything so far was
  built and tested on Linux x86-64.
- Linux: produces `build/SpaceLab.clap`. Copy it to `~/.clap/`.

## Test

    python3 scripts/make_assets.py    # once: raw pixel files for the editor tests (needs Pillow)
    blood test                        # 23 unit tests, including a zero-allocation check on rendering
    sh scripts/build.sh
    clang -O1 -Ithird_party/clap-include host/host.c host/panel_points.c -o build/host -ldl -lm
    ./build/host && python3 host/check_render.py

`host/host.c` loads the plugin the way a CLAP host does, plays notes, edits cables, round-trips
state and writes `build/render.wav`. `host/check_render.py` measures pitch, onset, release,
harmonics and aliasing in that file.

## Layout

| Path | What |
|---|---|
| `src/plugin.blood` | Every CLAP callback: factory, lifecycle, process, ports, parameters, state, cable editing |
| `src/engine.blood` | The voice engine: ten modules, cable list, four voices |
| `src/dsp.blood` | Folder, time law and small helpers |
| `src/ui.blood` | The editor model: hit testing, mouse interaction, software compositor |
| `src/cbspmp.blood` | Port of CB-SPMP's sine oscillator core |
| `src/exco.blood` | Scalar port of EXCO's circuit and collocation step |
| `src/gui.blood` | CLAP's GUI extension and the macOS view (never run) |
| `assets/` | Pre-rendered panel plate and knob film strips (64 angles each) |
| `tools/render_panel.py` | The Blender script that renders the panel and the assets |
| `panel_geometry.json` | Position of every control and socket, exported from the design |
| `src/panel_gen.blood` | Generated: indices, defaults and names for 194 controls, 89 inputs, 87 outputs |
| `shim/clap_tables.c` | The one C file: constant tables CLAP needs as exported data |
| `panel.json` | The panel definition exported from the design |
| `scripts/gen_panel.py` | Regenerates `panel_gen.blood` and `host/panel_ids.h` from `panel.json` |
| `host/` | Test host and render checks (test tooling, not shipped) |
| `third_party/clap-include` | CLAP headers (MIT), used by the C tables and the test host |

## Where it is not Blood, and why

The rule is everything in Blood; these are the exceptions.

1. `shim/clap_tables.c` (about 100 lines, no headers, no logic beyond one string compare and
   copying the plugin path). CLAP finds a
   plugin through the exported **data** symbol `clap_entry` and constant tables of function
   pointers. Blood 0.0.19 exports functions, not data. Every function in those tables is Blood.
2. `scripts/build.sh` links the final binary with the system linker, because Blood's own
   shared-library link exports functions only and its manifest refuses the linker flags that
   would keep `clap_entry`.
3. `scripts/gen_panel.py` and `host/` are development tooling in Python and C.

## What is and is not done

Done and tested (Linux):
- CLAP entry, factory, lifecycle, stereo output, stereo input (to DOCK's external input), note
  input (CLAP notes, MIDI, note expression, pitch bend, pressure, controllers), host tempo, 194
  automatable controls, state save and load including cables and thirty preset slots.
- Cable editing through the `spacelab.patch/1` extension, queued so the main thread never
  touches the engine while audio runs.
- Engine: HELIX (with sync), PRISM (with sync), FLUX, SIDEBAND, APERTURE, ARC (with quadrature),
  DOCK (with preamp and envelope follower), RELAY (note buses, controller buses, presets),
  CADENCE (clock, four sequences, per-stage voltage, cents, length and pulse type, rest,
  copy, paste and clear, start, stop, reverse), VECTOR
  (expression, arpeggiator, voice count, assignment, unison spread). A limiter on the output.
- Editor model: every control and socket is found at its drawn position; knob drags, switch
  steps, button toggles and cable drags produce actions; a frame composes from the rendered
  plate, knob strips and cables.

- The editor is connected to the plugin: the `spacelab.editor/1` extension loads the images,
  takes mouse events and returns composed frames; knob and cable gestures reach the audio thread
  through the edit queue and the host is told about control changes (value, begin, end).

- The editor draws switch legends, the six displays, route and activity lamps and DOCK's
  output meter from live engine state, with a bundled font atlas (Inter SemiBold, OFL).
- HELIX's principal oscillator is CB-SPMP's sine and shaped-sine path, ported to Blood in
  `src/cbspmp.blood` (phase stencil, projection tables, quadrature, output ring). Its saw,
  triangle, pulse, sync and exact-event paths are not ported.
- APERTURE's gates filter through a scalar port of EXCO in `src/exco.blood`: the saturating
  cells, input stage, resonance amplifier and output, solved per tick by four-node
  Gauss-Legendre collocation with no delay in the loop. Exact edges, step-size control, the
  error check, high-pass poles, response mixes and the SIMD lanes are not ported. APERTURE
  uses two poles and no resonance; the resonant four-pole path is tested but not on the panel.

Written but never run:
- **The macOS editor window.** `src/gui.blood` implements CLAP's GUI extension and a layer-backed
  NSView made through the Objective-C runtime, with a 30 Hz redraw timer and mouse handling. It
  type-checks and compiles for `macos-arm64` on Linux (up to the final archive step, which needs
  Apple's `libtool`), but it has not been linked or opened in a host. Expect to debug it.

Not done:
- The displays show live values, but not yet the full pages the spec describes.
- The spec's Metal renderer is not started; the software compositor is the spec's fallback path.
- No editor window on Linux.
- **The engine is not the spec's engine.** Signals are plain samples at twice the host rate and a
  cable carries the previous sample. The polynomial-and-events model, delay-free feedback, and
  the ports of CB-SPMP and EXCO are not started.
- **HELIX's folder is a placeholder** (CB-SPMP's cell table), which measurements showed does not
  match the reference.
- Simplified: CADENCE has no dotted or triplet lengths, sequence copy, step, jump or sample modes, and its stage tables are not saved with the state; RELAY's controller buses use twelve
  fixed MIDI controller numbers; presets cover the whole instrument (no per-module RECALL).
- No VST3. The macOS build has not been attempted on a Mac.
- CPU: about 1.3x real time for four voices with every module patched on a two-core cloud
  machine. Too heavy; the engine port is where that gets fixed.
