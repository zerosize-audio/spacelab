# SpaceLab

[![build](https://github.com/zerosize-audio/spacelab/actions/workflows/build.yml/badge.svg)](https://github.com/zerosize-audio/spacelab/actions/workflows/build.yml)

A software model of the Buchla Skylab system: a patchable modular synthesizer plugin, written in
[Blood](https://github.com/anomalyco/blood). Ten modules, 176 sockets, cables you drag between
them, four voices. CLAP first; VST3 through a wrapper. It builds for Apple Silicon Macs and for
Linux, the two targets Blood has; Blood does not build for Windows, so there is no Windows
version.

![The SpaceLab panel with a patch: the panel and knobs path traced once, the cables and their shadows ray traced by the plugin's shader](docs/editor.jpg)

**Status: pre-alpha.** It loads, plays, patches, automates and saves its state, and CI checks
that on Linux and macOS. The sound engine is partly scaffolding, the editor window exists on
macOS only, and the sound will change. The author has opened it in one host on a Mac, where
the window draws and patches; no host has been tested beyond that. Read [What works and what does not](#what-works-and-what-does-not)
before relying on it.

SpaceLab models what the modules of the Buchla Skylab system do, worked out from open
documentation only (`docs/module-specs.md` lists the sources). It is an independent project,
not affiliated with or endorsed by Buchla. Its panel artwork, module names and legends are its
own. Buchla and Skylab are trademarks of their owner.

## Modules

| Module | What it is |
|---|---|
| HELIX | Complex oscillator: principal and modulation oscillators, wave folder, FM, AM, sync |
| PRISM | Waveshaping oscillator: a sine through two shaping tables, with morph, warp and a modulation oscillator |
| FLUX | Random voltages, noise, sample and hold, slew |
| SIDEBAND | Frequency shifter and balanced modulator |
| APERTURE | Four low-pass gates with a mix output |
| ARC | Four envelope generators, with quadrature pairs |
| CADENCE | Four sixteen-stage sequencers with loops, modes and a shared clock |
| RELAY | Note buses, MIDI controller buses, 128 preset slots |
| VECTOR | Per-note expression, arpeggiator, voice count and assignment |
| DOCK | Mixer, outputs, external input with preamp and envelope follower |

Audio runs at ±5 V and control at 0 to 10 V. Pitch is 1.2 V per octave. Audio sockets and
control sockets look different, and any output can feed several inputs.

## Install

Pre-release builds are on the [releases page](https://github.com/zerosize-audio/spacelab/releases).
CI publishes the pre-release again on every push to `main`, so it is always the latest build.

- **macOS (Apple Silicon):** copy `SpaceLab.clap` to `~/Library/Audio/Plug-Ins/CLAP/`. The
  build is signed ad hoc and not notarised, so clear the quarantine flag first:
  `xattr -dr com.apple.quarantine SpaceLab.clap`.
- **Linux (x86-64):** copy `SpaceLab.clap` and the folder `SpaceLab.clap.assets` to `~/.clap/`.
  There is no editor window on Linux yet; the host's generic parameter view works.
- **VST3:** `SpaceLab.vst3` is a thin wrapper that loads the CLAP, so install the CLAP too.

## Build

Needs Blood 0.0.22, Clang 16 or newer, and Python 3 with Pillow (for the editor's image files).

    sh scripts/build.sh          # build/SpaceLab.clap
    sh scripts/build_vst3.sh     # optional: build/vst3/.../SpaceLab.vst3 (needs CMake and git)

## Test

    blood test
    clang -O1 -Ithird_party/clap-include host/host.c host/panel_points.c -o build/host -ldl -lm
    ./build/host && python3 host/check_render.py     # needs numpy

`blood test` runs the unit tests, including checks that rendering never allocates.
`host/host.c` loads the plugin the way a CLAP host does: it plays notes, edits cables, drags a
knob through the editor, round-trips the state and writes `build/render.wav`.
`host/check_render.py` measures pitch, onset, release, harmonics and aliasing in that file.
On macOS, pass the binary inside the bundle: `./build/host build/SpaceLab.clap/Contents/MacOS/SpaceLab`
(and replace `-ldl` with `-framework Cocoa`).

## What works and what does not

**Works, and is tested in CI**

- CLAP: stereo out, stereo in (to DOCK's external input), notes, MIDI, note expression, pitch
  bend, pressure, controllers, host tempo, 204 automatable controls, sample-accurate events,
  latency reporting (32 samples, from the output decimator).
- State: every control, every cable, 128 preset slots (each module's header RECALL button
  decides whether a recall touches it), CADENCE's sequences and RELAY's
  controller numbers.
- APERTURE's gates open onto the whole audio band: a fully open gate has its two poles above
  40 kHz, and a note at ordinary velocity is 3 dB down at 10 kHz. (Before 24 December 2026 the
  same note was 10 dB down there, which sounded like a low-pass at 10 kHz on everything.)
  With NOTE VEL on, velocity still sets how far a gate opens, so softer notes are darker; turn
  it off, or set a gate's MODE to its plain-gain position, for no filtering.
- From a code review of 24 December 2026, the points that held up:
  - A synced modulation oscillator (HELIX, PRISM) is led by the main oscillator's phase as it
    truly ran over its tick, the stencil's own polynomial, not by a straight line between
    where it stood. The lead is still one tick old: the main oscillator's frequency can depend
    on the modulator within the same tick. Its effect on the sound has not been measured.
  - The folded wave's corners are found in ticks where the phase turns round (through-zero
    FM), on each one-way arc. A test at full fold with the frequency swinging to three times
    the carrier either way puts what lands between the harmonics 104 dB down; it was 89 dB
    down.
  - The output limiter works before the decimator, and FLUX's filters end in a soft knee in
    place of a hard stop at 10 V. Not measured.
  Not taken up: delaying HELIX's main wave to line up with its modulator (a fixed 83 µs
  between a carrier and what modulates it is a phase offset, and it would add latency); an
  anti-derivative form of the limiter (at the output rate it costs about 1 dB at 10 kHz).
  - SIDEBAND's frequency shifter has a new all-pass pair, six sections a side, designed for
    the doubled rate. The unwanted sideband is 60 dB down from 20 Hz upward by design, and a
    test holds it under 55 dB down at 40 Hz and at 2 kHz; with the old pair at this rate it
    was 37 dB down at 40 to 85 Hz and 15 dB down below 40 Hz. Writing that test showed that
    UP and DOWN were the wrong way round: UP moved the input down. They are now as labelled,
    so a preset that used either output sounds different.
  - HELIX's and PRISM's modulation oscillators run their phase on the same cubic stencil as
    the main oscillators, in place of a straight line of frequency from tick to tick. A test
    with a folded wave under through-zero FM shows what that is worth: on the straight line
    the modulation itself is rebuilt 66 dB clean, on the stencil 104 dB.
  - The same test settled the main oscillators' move to the exact-event path: HELIX's folded
    wave was written as a shape on that path (`cbexact.folded`) and compared with the moment
    path on the same phase. Both reach 104 dB; the stencil sets the limit, not the
    projection. The move would cost time and buy nothing that test can show, so the main
    oscillators stay where they are, and the coupled solver, which needs them on that path,
    stays unused. Ticks with an effective rate above four were not compared.
  - Band-limiting what feeds SIDEBAND's multiplier turned out not to be needed, by
    arithmetic: the product is made at the doubled rate (96 kHz at a 48 kHz host), and the
    decimator removes everything from 28 kHz up. A product folds below 28 kHz only when the
    two frequencies add up to more than 68 kHz. The internal carrier stops near 20 kHz and
    nothing in the engine carries content above 40 kHz, so with it the sum stays under
    60 kHz. Only an external carrier and a signal that both hold strong content above 28 kHz
    could fold into the audio band.
- A voice stops running a second after its key is let go and it has gone silent (120 dB
  down), until its next note. Before 24 December 2026 a voice ran for ever once it had played:
  after one four-note chord the engine cost four voices from then on, sounding or not, and a
  cycling envelope patched to nothing kept the first voice running with no note at all. A
  voice is kept running while the sequencer is in use or a cycling envelope that is patched
  somewhere could play it.
- An open editor over a panel that is not changing costs nothing: each frame's inputs
  (controls, cables, lamps, meters, pointer) are folded into one number, and when it is the
  last frame's, nothing is composed and nothing is sent to the GPU. While sound is playing the
  lamps and meters move, and the whole panel is still composed and uploaded thirty times a
  second; that is the editor's main cost and it is not yet reduced.
- A hundred factory presets in 128 slots, and a preset browser: the display at the upper
  right of the case shows the slot's number and the preset's name. Its arrows step to the
  previous and the next preset; a click on the name opens the list of all 128 slots, and
  a click on a row loads that slot. RELAY's PREV and NEXT buttons step too, its PRESET knob
  picks a slot, RECALL loads it and STORE keeps the panel in it; stored slots are saved with the
  host's project. The host's own preset browser does not list them yet. Slots 1 to 25 are played from the keys (folded
  basses and leads, FM bells, wavetable pads, shifted and ring-modulated voices, layers, noise)
  and slots 26 to 50 play by themselves (sequences, two-sequencer patterns, random walks, drones,
  cycling envelopes). A preset holds the controls, the cables and CADENCE's sequences. Tests
  listen to every one.
- Patching: cables are edited through a lock-free queue, so the editor never touches the engine
  while audio runs.
- All ten modules make or shape sound. CADENCE and RELAY's controller buses follow the
  spec closely; the others are simpler than the spec in places (below).
- HELIX's principal oscillator is a Blood port of the sine and shaped-sine path of
  [CB-SPMP](https://github.com/zerosize-audio/cb-spmp): the folded wave is projected onto the
  band, and the instants at which the folder's input passes a corner of the fold curve are
  found on the phase polynomial and integrated between. At 3.5 kHz and full fold, what folds
  back between the harmonics is 146 dB below the strongest harmonic (55 dB with the corners
  ignored). Through a whole voice at 110 Hz the render check finds nothing between the
  harmonics above 106 dB down. The fold curve itself is fitted to the spectrum targets in
  `docs/module-specs.md`, within 1.7 dB RMS; the recordings behind them were not clean. In
  their audio ranges the modulation oscillators of HELIX and PRISM run on CB-SPMP's exact
  projection core.
- PRISM follows the spec: an exact-phase sine, scaled by WARP, goes through two shaping tables
  side by side and MORPH fades between them. The tables are SpaceLab's own, made from Chebyshev
  polynomials and sine folds, and the three scan banks are made from a fixed seed. The shaping
  is projected onto the band with CB-SPMP's kernel.
- APERTURE's gates filter through a Blood port of the circuit and collocation step of
  [EXCO](https://github.com/zerosize-audio/exco).
- The editor's drawing, composed in software: the rendered panel, 64-frame knob strips,
  switches, lit buttons, displays, lamps and a level meter. Knob caps come in two finishes, black
  on the small amount knobs and plain metal on the rest, and
  pulse sockets have red collars. Cables are coloured by what they
  carry (graphite for audio, teal for control voltages, red for pulses), slightly see-through,
  and the ones at the socket under the pointer stand out. A teal arc round a knob shows where
  a control voltage has moved its value.

**New and lightly tested**

- The macOS editor window (`src/gui.blood`): a view made through the Objective-C runtime. CI
  builds it on Apple Silicon and checks, without a screen, that the plugin accepts a parent
  view, adds its own view and draws on it. It has been opened in one host on a Mac.
- The traced renderer. Where Metal is available the window sits on a Metal layer, and a shader
  (`shaders/cables.metal`) ray traces the cables every frame: each cable is a chain of capsules
  hanging above the panel with a plug at each end, a ray per sample finds what is visible, and a
  second ray toward the key light gives cables and plugs soft shadows on the panel and on each
  other, four samples a pixel. The knobs are in the scene as geometry. Their pictures are the
  path-traced frames of each knob alone (`assets/knob_*_a.png`), and their shadows on the panel
  are part of the plate's picture, path traced with the knobs standing unseen in the scene: a
  knob's body does not move when it is turned. A cable's shadow falls on a knob's cap at
  the cap's height, and a knob shades a cable that passes it. The lamps that are lit, the
  buttons and the route and activity lamps, are lights in the scene: each lights the panel, the
  knobs' sides and the cables near it in its own colour, and what stands between a lamp and a
  surface shades it. The panel and the knobs themselves are not shaded in the window: they are
  shown as they were path traced once, offline (`assets/plate.png` and `knob_*_a.png`, rendered
  by `tools/render_panel.py` at three times the size the window draws and 256 samples, then
  brought down to 2232 by 1512 by `tools/assemble_lit.py`, so each pixel is the average of nine):
  brushed aluminium as real metal under a small hard sun and a large soft box, matte black
  plastics, lathe-turned satin caps with a cut chamfer on the big knobs, moulded plastic small
  knobs. Every big silver cap is one
  picture, rendered from HELIX's SHAPE knob: a smooth metal cap mirrors the lights differently
  from place to place, and one rendered mid-panel came out dark. The shader adds
  only what moves. Run on a CPU, the frame of 0.1.8 took 10.8 s this way against 17.4 s with the
  panel shaded live, so about 38% less work a frame; that has not been timed on a GPU, and
  the cables are still traced at four samples a pixel. The shader can still shade the panel
  from unlit pictures (`assets/plate_albedo.png`, `plate_shape.png`, `knob_*_g.png`,
  `knob_*_s.png`, put together by `tools/assemble_unlit.py`; those still show the earlier
  look); `SHADE_LIVE` in `src/ui.blood` turns that on, and the window does not use it.
  Legends, displays and the levers are drawn flat over the pictures. Without Metal the window
  shows the same path-traced pictures with the software cables. CI runs the
  shader's source on a CPU on Linux and checks what it draws, and on macOS asks Metal for a
  frame without a window and checks it against the software frame.
- The VST3 wrapper passes all 47 tests of Steinberg's validator on Linux and on Apple Silicon;
  CI runs the validator on every push. It has not been loaded in a DAW.

**Not done**

- The engine the spec describes. Signals are plain samples at twice the host rate. Modules run
  in the order the patch implies, so a chain of modules has no cable delay, but a cable that
  closes a loop carries the previous tick (about 10 microseconds); the spec's
  polynomial-and-events signals and delay-free feedback loops are not started.
- Of CB-SPMP (as of its commit 68793f2), the low-latency output chain, left out on purpose,
  and vector lanes across voices. Its voice bank is ported (`src/cbbank.blood`,
  `src/cbnetwork.blood`, `src/cbcores.blood`): the clock, the finder of the instants at which a
  phase passes a whole number, saw, sine, pulse and triangle with controls that move inside the
  tick, the original's own folder (five cells and a last clip), hard sync, the output stream
  with its 255-coefficient half-band, the solver for a network given as a function (iterated
  without a matrix, with Newton's method and a matrix from differences for a stiff voice,
  split finer where the solution's defect asks for it), and the analog cores of a group with
  their curved saw, comparator pulse, triangle, shaped sine and sub-octave square, the
  shaper's series, slow pitch drift and the laws of a core's reset time. The original computes
  a group with a voice in every lane of a four- or eight-lane vector and picks between lanes
  with masks. Blood's vectors have two lanes and no lane-wise comparison, so here every kernel
  is written for one voice and a group holds four side by side: the numbers are the original's
  and the speed is that of one voice at a time. Checked against the Rust crate run on the same
  cases: moments of every waveform, clock phases and output samples agree to 2e-13, network
  phases to 1e-12 after 60 ticks, core phases to 1e-12 (a core that is synced almost every
  tick to 1e-11, a chaotic network not at all, as between any two machines). One thing differs
  on purpose, as it has since the core was first ported: the reverse rate of a core falls
  short by twice the mismatch and the forward rate is exact, where the original raises one and
  lowers the other. No module uses the bank yet; the exact core in `src/cbexact.blood` stays
  as it is. EXCO is ported whole, as of its commit 866b1b9. Its steps
  are paced by the poles' speed and
  the input's slope, checked against the original's per-step error bound (`src/exco_check.blood`)
  and halved when they fail it or do not settle; cell offsets and pitch hold are in. Ported and
  tested in `src/exco.blood`, but not yet used by a module: pole kinds, per-pole frequencies,
  loop sign, direct loop, response mixes, the excitation (a cubic plus edges at their exact
  times, the tick cut at each edge), sampled input, and the way back to samples (each step's
  output as Legendre moments, projected by a 32-tick kernel), a stage behind the filter that
  shapes the output while it is still in continuous time, the saturating VCA as such a stage,
  the half-band filter of 159 coefficients (`src/exco_stage.blood`), and the quartet
  (`src/exco_quartet.blood`).
  The quartet computes four filters together. The original puts a voice in each lane of a
  four-lane vector; Blood's vectors have two lanes, so two voices share one and a quartet is
  two pairs. The lanes solve their equations in the original's eigenvector form, which the
  one-voice port does not use, and that is where the speed comes from: in an optimised build
  on x86-64, two million ticks of four voices take 22 s in lanes and 45 s one at a time, two
  voices 8 s and 18 s, one voice 5.5 s and 12 s. The original's newest change computes voices
  by themselves when only one or two are awake, because its four lanes cost the same however
  many are in use. Here that would be slower, so every voice goes in a lane by default, beside
  an idle one if need be; the original's rule can be chosen (`Quartet.rule`) and is tested.
  The voices keep the same state either way, so nothing is handed over and nothing is heard
  when a voice changes from one to the other. Lanes and single filters agree to 5e-7 with
  everything moving (1e-10 while both happen to cut a tick into the same steps). The step
  check still runs one voice at a time, which is now close to half of a lane's time.
  With the quartet came two of the original's rules that the one-voice port lacked: an output
  with fewer than two low-passes behind it takes steps half as long, and a step in which a
  saturator that is heard directly moves too far is taken again in halves.
  Likewise CB-SPMP's exact projection core (`src/cbexact.blood`): phase polynomials, events
  located on them, saw, triangle, pulse with a width and gain that move inside the tick, sine,
  and hard sync inside the tick, all as moments for the same projector. HELIX's and PRISM's
  modulation oscillators run on it in their audio ranges: exact triangle, saw, square and a
  pulse whose width moves inside the tick, synced to the main oscillator at the instant it
  wraps. The main oscillators and APERTURE still use the earlier paths. With HELIX's SHAPE off
  zero and SYNC on, the exact path costs noticeably more than the default patch the speed
  figure below is measured on.
  The softened square edge the spec measured is not modelled.
- The four voices as lanes of one, and the patch routing in lanes. SIMD (`std.simd.f64x2`:
  NEON on Apple Silicon, SSE2 on x86-64) is used inside a voice and in the output stage, two
  lanes at a time: the sine and the folder at pairs of HELIX's quadrature points and its
  gathering of moments; PRISM's sine, table shaping and scan banks at pairs of points; the
  projection of a smooth stretch of wave; the moment ring's weighted sum; the `tanh` at the
  four nodes of the gate filter's step; FLUX's two filters; SIDEBAND's two all-pass chains and
  its quadrature pair of sines; ARC's envelope moves, generators in pairs; DOCK's left and
  right pan gains; and the decimator, left and right as the lanes. Measured against the build
  before it on the same x86-64 machine, the four-voice test executes 15.5% fewer instructions
  and runs about 15% faster, and the rendered audio is the same sample for sample. The
  compiler was already turning the plain loops into vector code, and one loop (the
  oscillator's ring) went back to plain because the explicit form was slower. Where a part
  decides something for each lane (which way an envelope moves, which table entry a scan
  reads), the decision is taken a lane at a time and the arithmetic in lanes: `std.simd` has
  no lane-wise comparison and no gather. The routing is left as it is for that reason: it
  only adds one indexed value to another, cable by cable, and there is no arithmetic to put in
  lanes. The voices are not lanes of one because each takes its own branches through every
  module.
- Voices as lanes, first step: the engine's tick now runs each module across the voices, in
  the patch's order, where it used to run each voice through all its modules. A voice hears
  only itself within a tick, so the result is the same, and a module can then work two voices
  as the two lanes of one solve. APERTURE does: where two voices both have the same gate's
  filter to step, the two ladders are stepped together (`exco.step_open2`), every number of
  the solve a pair. Its result is within 1e-9 of stepping each alone. With that and the
  gates' attack and release steps worked out once instead of every tick, the four-voice test
  runs about 16% faster than before on the x86-64 build machine (3% fewer instructions; the
  gain is in divisions shared between the lanes). The other modules still take one voice at a
  time: their heavy arithmetic is already in lanes inside a voice (two quadrature points, two
  filters, two chains), and two lanes can be used once. Putting voices in those lanes instead
  would move the work, not halve it; four voices at once needs four-lane vectors, which on
  Apple Silicon are two two-lane ones.
- A knob's own look changing with what is around it. Each knob is a picture rendered alone:
  it does not darken under a cable's plug beyond the traced shadow, and the levers are drawn flat.
- The window at more than 2232 by 1512 pixels: the pictures are rendered at that size and
  are stretched beyond it.
- An editor window on Linux. There is no Windows build: Blood does not target Windows.
- **CB-SPMP's analog core, sampled input and control laws** (its update of December 2026) are
  ported and in use; its low-latency output chain is not.
  - *Analog core* (`src/cbanalog.blood`). HELIX's and PRISM's modulation oscillators run on
    it whenever they have edges or sync, with no switch: the edge is a reset of 15
    microseconds and not a step, the threshold wanders by 3 parts in 10 000 of a cycle from
    cycle to cycle, and the reverse current source is 1.6 per cent weaker than the forward
    one. The drive is trimmed so that the reset costs no pitch (upstream lets the pitch run
    flat or trims to first order; here a modulator set to a ratio of the main oscillator has
    to stay on it). Measured on PRISM's modulation saw at 1760 Hz: pitch unchanged (under
    0.01 cent), the 19 kHz harmonic 0.95 dB lower, and the jitter's noise 60 dB under the
    fundamental where the ideal core had nothing above -112 dB. With the ideal parameters
    the core gives the ideal saw's moments to 1e-9 through wraps, sync and reversal (a
    test). Ramp curvature, pitch drift and the sub-octave outputs are not ported: there is
    no jack for a sub-octave, and drift would pull a ratio off.
  - *Sampled input* (`src/cbinput.blood`; `tools/input_tables.py` makes its tables). A
    cable into an FM jack of HELIX or PRISM (main or modulation oscillator, audio ranges)
    is rebuilt between its tick values as a band-limited signal, a Kaiser-windowed sinc of
    half-width eight ticks, and reaches the oscillator as phase: the tick's phase is now one
    polynomial of degree seven, the stencil plus the input. A 15 kHz sine is rebuilt to
    1.4e-7. The jack runs eight ticks late for it (83 microseconds at 48 kHz). **Measured
    in the plugin it brings no gain**: with a sine modulator at 7 kHz, stray lines were
    already 109.5 dB down before and are after (the measurement's floor), and with a
    narrow pulse as modulator the strongest stray line is 83.6 dB down against 85.2 dB
    before. The engine already ticks at twice the sample rate and the stencil is a cubic,
    so there was little left in the input to remove; what remains is the oscillator's own
    limit under fast, deep FM.
  - *Control laws*. Audio-rate modulation on a pitch jack (HELIX MAIN CV and MOD CV, PRISM
    CV IN and MOD CV IN) is exponential FM, which pulls the pitch sharp as its depth
    rises; a centre tracker takes the pull out (2 per cent of the exact figure for a sine
    of index 2.2, a test). A pitch jack also carries pitch, so only what moves faster than
    30 Hz counts as modulation, and a small excess is passed over: a steady voltage is
    untouched and a leap of an octave pulls the pitch by under 10 cents for a moment (a
    test). `add_pm` and the closed-form gain are ported and not used by a module yet.
  - Audio with no cable in those jacks, and with the modulation oscillators as plain
    sines, is the same sample for sample as 0.1.2 in the host test. Four voices with every
    module patched run at the same speed as before to within the build machine's noise.
- **Settings page and offline bounce oversampling.** A SETTINGS button on the case strip opens
  a page; its first setting is the oversampling of an offline render: 2x, 4x, 8x or 16x,
  16x unless changed. Live, the engine ticks at twice the host's rate whatever the setting.
  When the host says it renders offline (`clap.render`), the whole engine is run at 2, 4 or 8
  times the host's rate, so its ticks are at 4, 8 or 16 times, and its output is brought down
  by a Kaiser-windowed sinc (`src/bounce.blood`) that passes to 20 kHz and stops from 28 kHz
  at 48 kHz: 110 dB down at 8x and 16x, 80 dB at 4x (a test). The filter's length keeps the
  delay at the 32 samples reported live. In the test host the same note comes out at the
  same level (0.00 dB) and starts within two samples of the live render; one voice at 16x
  takes about six times as long as live. Voices are reset when the mode changes. Settings
  are the user's, not a project's: one text file, `~/Library/Application Support/SpaceLab/settings`
  on a Mac and `~/.config/SpaceLab/settings` elsewhere, read by every instance at start and
  again at each offline render. A host that does not announce offline rendering gets the
  live rate; the VST3 wrapper is expected to pass the mode on but that has not been run in
  a host. What 16x buys in stray content has not been measured yet.
- The cable plugs are bodies of revolution in the shader: a knurled nut, a moulded barrel
  with a grip groove and a strain relief, each shading the next.
- **Presets 51 to 100** are the denser ones: fourteen drones, eleven patches driven by
  cycling envelopes and random draws, ten sequences that do not stay put, ten experiments
  (cross-modulation, feedback through the gates, noise through the shifter) and five that
  use most of the instrument at once. Each starts from one of the simpler patches and adds
  modules to it, the way a player would (`factory_dense` in `src/presets.blood`). All fifty
  play by themselves. Each has been rendered for twelve seconds and measured: none is silent
  or clips, levels sit between -27 and -17 dB RMS. None has been judged by ear.
  The slot count went from 64 to 128 for them. A saved state now holds all 128; one saved
  with 64 still loads (the test host cuts a new state back to the old form and loads it), and
  its preset selector is put on the same slot.
- A patch made by hand with no key held now sounds: plugging a cable or moving a control
  wakes the first voice, and it sleeps again a second after it falls silent (a test). Before,
  a drone patched from an empty panel stayed silent until a note or a cycling envelope
  started the voice.
- Moving a knob or a cable while the patch sounds makes no click. A knob set from the editor
  or the host now reaches its place over 6 ms; before, it jumped once a block, which put a
  small step in the wave ten or more times a second while it was turned. An input whose
  cable is plugged or pulled is held where it was for a quarter of a millisecond and then let
  go over a few milliseconds; before, the wave started or stopped mid-swing. Stepped controls
  (switches, tables, octaves) and stored presets still change at once. Two tests.
- The full display pages. RELAY's mono and poly bus pools are replaced by VECTOR's voice
  assignment, as the spec settled.
- CADENCE does not follow loops when it runs in reverse.
- Headroom is not an open point any more. The target is an M4 Mac at real time or better.
  Built and timed on the author's Mac, inside the Linux virtual machine the Claude app runs
  there (so on that Mac's own cores, with a different C compiler from CI's), four voices with
  every module patched render 3.8 times faster than real time and one voice 14 times. On CI's
  Apple M1 virtual machines (three cores) the same test gives 1.4 to 1.5. The macOS binary
  itself has not been timed on that Mac, and nothing has been measured inside a DAW.

## Layout

| Path | What |
|---|---|
| `src/plugin.blood` | Every CLAP callback: factory, lifecycle, process, ports, parameters, state, extensions |
| `src/engine.blood` | The voice engine: ten modules, cable list, four voices |
| `src/presets.blood` | The hundred factory presets |
| `src/cbspmp.blood` | Port of CB-SPMP's sine oscillator core |
| `src/exco.blood` | Scalar port of EXCO: circuit, collocation step, pole kinds and mixes, excitation with exact edges, projector |
| `src/exco_check.blood` | Scalar port of EXCO's power series and per-step error bound |
| `src/exco_stage.blood` | Port of EXCO's saturating VCA as a stage behind the filter, and of its half-band filter |
| `src/exco_quartet.blood` | Port of EXCO's quartet: four filters in two-lane vectors, solved in eigenvector form |
| `src/cbexact.blood` | Scalar port of CB-SPMP's exact projection core |
| `src/cbanalog.blood` | Port of CB-SPMP's analog VCO core: reset time, threshold jitter, thru-zero mismatch, windowed sync |
| `src/cbinput.blood` | Port of CB-SPMP's band-limited sampled input and its control laws |
| `src/cbbank.blood` | Port of CB-SPMP's voice bank: clock, events, waveforms in Legendre moments, folder, hard sync, output stream |
| `src/cbnetwork.blood` | Port of CB-SPMP's solver for oscillator networks given as a function, and its group of four |
| `src/cbcores.blood` | Port of the rest of CB-SPMP's analog layer: waveforms from a core, shaper series, drift, the cores of a group |
| `src/b259.blood` | The static circuit of the Buchla 259's principal oscillator, for HELIX's rewrite; no module uses it yet |
| `src/b259_voice.blood` | That circuit in time: its poles stepped inside the tick with a step ended at every corner and jump, and the output projected exactly; no module uses it yet |
| `src/bounce.blood` | The decimator for offline renders at 4x, 8x and 16x |
| `src/dsp.blood` | Small maths helpers |
| `src/ui.blood` | The editor model: hit testing, mouse interaction, software compositor |
| `src/gui.blood` | CLAP's GUI extension, the macOS view and the Metal renderer |
| `shaders/cables.metal` | The shader that ray traces cables and their shadows; `src/shader_gen.blood` is its source as a string |
| `src/panel_gen.blood` | Generated: indices, defaults, names and positions for 204 controls, 89 inputs, 87 outputs |
| `panel.json`, `panel_geometry.json`, `panel_roles.json` | The panel definition, the position of every part and each knob's function, exported from the design |
| `assets/` | The rendered panel, knob film strips (with their shadows for the software compositor, alone for the traced renderer) and the glyph atlas |
| `tools/render_panel.py` | The Blender script that renders the panel and the assets |
| `tools/assemble_lit.py`, `tools/assemble_unlit.py` | Put the renders together into `assets/`: the path-traced pictures the window shows, and the unlit ones for live shading |
| `tools/b259_reference.py`, `tools/real259_harmonics.json` | The reference model of the Buchla 259's principal oscillator in Python, the oracle for `src/b259_tests.blood`, and the harmonics measured from recordings of a real one |
| `tools/b259_accept.py` | Measures `src/b259_voice.blood` against the reference: harmonics, what lies between them, TIMBRE at audio rate, and what a tick costs; `--fixture` writes `src/b259_golden_tests.blood` |
| `shim/clap_tables.c` | The one C file in the plugin: constant tables CLAP needs as exported data |
| `host/` | Test host and render checks (not shipped) |
| `scripts/` | Build, packaging and code generation |
| `docs/module-specs.md` | What each module does, with sources |
| `third_party/clap-include` | CLAP headers |

## Where it is not Blood, and why

The rule is everything in Blood. These are the exceptions.

1. `shim/clap_tables.c`, compiled by `scripts/build.sh`: about 100 lines, no headers, no logic beyond one string compare and
   copying the plugin path. A host finds a CLAP plugin through the exported data symbol
   `clap_entry` and constant tables of function pointers. Blood 0.0.22 exports functions, not
   data. Every function in those tables is Blood.
2. `scripts/build.sh` links the final binary with the system linker, because Blood's own
   shared-library link exports functions only.
3. The VST3 binary is the open-source clap-wrapper and Steinberg's VST3 SDK, built unchanged.
   The instrument stays in the CLAP.
4. `shaders/cables.metal` is Metal Shading Language, the only language a Metal GPU runs. The
   plugin carries its source and the system compiles it when the window opens; everything that
   drives Metal is Blood.
5. `scripts/`, `tools/` and `host/` are development tooling in shell, Python, C and C++.

## Licence

MIT or Apache-2.0, at your option. See `LICENSE-MIT`, `LICENSE-APACHE` and `THIRD_PARTY.md`.

Module behaviour was researched from published manuals, reviews and public documentation only;
`docs/module-specs.md` lists the sources. VST is a registered trademark of Steinberg Media
Technologies GmbH.
