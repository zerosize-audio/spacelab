# SpaceLab

[![build](https://github.com/zerosize-audio/spacelab/actions/workflows/build.yml/badge.svg)](https://github.com/zerosize-audio/spacelab/actions/workflows/build.yml)

A software model of the Buchla Skylab system: a patchable modular synthesizer plugin, written in
[Blood](https://github.com/anomalyco/blood). Ten modules, 176 sockets, cables you drag between
them, four voices. CLAP first; VST3 through a wrapper. It builds for Apple Silicon Macs and for
Linux, the two targets Blood has; Blood does not build for Windows, so there is no Windows
version.

![The SpaceLab panel with a patch: drawn by the plugin's own shader from path-traced parts, with lit displays, ray-traced cables and a ring of light round each plug that follows its signal](docs/editor.jpg)

| A socket under the pointer shows its signal | A knob says its value while it turns |
|---|---|
| ![A small scope beside HELIX's MAIN WAVE socket, with the wave and its size](docs/scope.jpg) | ![A tag over HELIX's SYMMETRY knob that reads 6.2](docs/knob.jpg) |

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
| HELIX | Complex oscillator: a circuit model of the Buchla 259's principal oscillator (folder, harmonics path, linear FM, AM) and a modulation oscillator with sync |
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
The host sets `SPACELAB_STEADY`, which turns off the small pitch movement HELIX has in the plugin
(`src/wander.blood`), because these checks compare with exact pitches.
It also sets `SPACELAB_FLAT`, which turns off the tone match, so the checks measure the engine alone.
On macOS, pass the binary inside the bundle: `./build/host build/SpaceLab.clap/Contents/MacOS/SpaceLab`
(and replace `-ldl` with `-framework Cocoa`).

## Tone match

When a patch has stood still for a third of a second, the plugin renders three seconds of it on
a copy of the engine, away from the output, and measures how its sound is spread over 26
third-octave bands. A patch that is silent by itself is played with the same twelve notes over
four octaves, so the result depends on the patch (modules, cables, control settings) and not on
what is played. The measurement is compared with the same one averaged over recordings of a
Buchla 200e, and the difference, up to 12 dB a band, is applied at the output as 26 peaking
filters, followed by a soft ceiling set from the patch's own peak and a gain that keeps the
loudness. Bands in which the patch has almost nothing are left alone. An offline render does
this before its first sample. TONE MATCH on the settings page sets how much: off, half or full
(`tone=` in the settings file, 0 to 100). The code is `src/tone.blood`.

## HELIX's INDEX knob

One knob sets how far HELIX's modulation oscillator reaches the pitch, the amplitude and the
timbre, through a pair of vactrols. Their resistance follows the curve published for the vactrol
of the 292 gate (Parker and D'Angelo, DAFx-13), with the LED current in step with the knob. One
setting of a real 259 was measured from a recording: the pitch swung by 0.92 to 0.96 of itself
with the amplitude just reaching its null, at 18 to 20 kilohms. On that curve it falls 0.28 of
the way round, where builders report full amplitude modulation on many units. Past it the
amplitude modulation turns into ring modulation and the pitch stops for part of each cycle, as
the circuit does. HELIX INDEX on the settings page chooses AS BUILT or TRIMMED, a unit adjusted
so that the knob ends at full modulation (`index=` in the settings file, 0 or 1). The measured
numbers are in `tools/real_modulation.json`; `tools/b259_index_fit.py` holds the model to them.
That the pitch's depth follows the vactrols past the measured setting is an assumption.

## What works and what does not

**Works, and is tested in CI**

- CLAP: stereo out, stereo in (to DOCK's external input), notes, MIDI, note expression, pitch
  bend, pressure, controllers, host tempo, 204 automatable controls, sample-accurate events,
  latency reporting (32 samples, from the output decimator).
- State: every control, every cable, 128 preset slots (each module's header RECALL button
  decides whether a recall touches it), CADENCE's sequences and RELAY's
  controller numbers.
- APERTURE's gates open onto the whole audio band: a fully open gate has its poles above
  40 kHz, and a note at ordinary velocity is 1.5 dB down at 10 kHz. In the combined mode the
  filter has one pole, as the published 292C circuit has within the audio band; in the
  low-pass mode it has two. (Before 24 December 2026 the
  same note was 10 dB down there, which sounded like a low-pass at 10 kHz on everything.)
  With NOTE VEL on, velocity still sets how far a gate opens, so softer notes are darker; turn
  it off, or set a gate's MODE to its plain-gain position, for no filtering.
- From a code review of 24 December 2026, the points that held up:
  - A synced modulation oscillator (HELIX, PRISM) is led by the main oscillator's phase as it
    truly ran over its tick, not by a straight line between where it stood: PRISM's by the
    stencil's own polynomial, HELIX's (since 28 December 2026) by the cubic through the
    phase and its speed at the tick's two ends. The lead is still one tick old: the main
    oscillator's frequency can depend on the modulator within the same tick. Its effect on
    the sound has not been measured.
  - The folded wave's corners were found in ticks where the phase turns round (through-zero
    FM), on each one-way arc: 104 dB down between the harmonics, from 89 dB. That oscillator
    and its test went on 28 December 2026 with HELIX's rewrite; the new one ends a step at
    every corner whatever the phase does.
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
    with a folded wave under through-zero FM showed what that is worth: on the straight line
    the modulation itself is rebuilt 66 dB clean, on the stencil 104 dB.
  - The same test settled, at the time, the main oscillators' move to the exact-event path:
    HELIX's folded wave was written as a shape on that path (`cbexact.folded`) and compared
    with the moment path on the same phase. Both reached 104 dB; the stencil set the limit,
    not the projection. That shape and its test were removed on 28 December 2026 with the
    fold curve they were built on; PRISM's main oscillator stays where it is, and the coupled
    solver stays unused.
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
  lamps, meters and the lights in the cables move, and the GPU draws the panel again, up to sixty times a second, from a
  list of about a megabyte at most; no pictures are composed or sent for it.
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
- RANDOM, on the case strip: a new patch at a press, controls, cables and CADENCE's sequences
  (`src/random.blood`). The figures beside it choose how far it goes, and ANY leaves that to
  chance too:

  | Level | What it makes | Cables | Plays by itself |
  |---|---|---|---|
  | 1 simple | one oscillator, one gate, one envelope | 3 to 5 | never |
  | 2 layered | a second oscillator, FM, an LFO or a sequence | 4 to 14 | 1 in 4 |
  | 3 woven | two or three layers, filters, ring modulation or frequency shifting | 10 to 23 | 1 in 2 |
  | 4 tangled | three or four layers, modules that modulate themselves and what feeds them | 20 to 35 | 4 in 5 |
  | 5 extreme | all ten modules, FM both ways between the oscillators, feedback, up to four sequencers | 39 to 54 | always |

  - The display beside BACK names the level and says PLAY A NOTE or PLAYS ITSELF. BACK brings
    back what the panel held before, and a second press the random patch. One step is kept,
    and it is not saved with the project; STORE a patch to keep it.
  - A patch sounds because of how it is built: an oscillator through gate A into DOCK comes
    first, and nothing added later may close that way. Measured over 200 patches, 40 of each level:
    all sounded, the median level of each is within 2 dB of the others', and none that plays by
    itself was silent for more than 1.25 s in its first 12. Tests check the way through on 1500 patches and listen
    to some of each level.
  - A module whose header RECALL button is out keeps its controls, as with a preset. RELAY's
    controls, VECTOR's bend range and smoothing, and DOCK's monitor and input gain always stay.
  - Level 5 costs the most: one voice with its loops solved ran at 0.8 to 3.0 times real time on
    a build machine where the four-voice figure under "Not done" is 1.7 times, so expect about
    twice that on an M4. That is an estimate; it has not been measured there.
  - As with a preset, the host is not told of each control a roll moves.
- Turning a knob: drag it, or use the wheel or two fingers over it (the host gets one gesture,
  which ends nine tenths of a second after the last move); shift makes either ten times finer, and a double
  click puts it back to where it starts. Its value stands on a tag over it, and its name and
  value in the display at the top, in the unit its module works in (hertz, semitones,
  milliseconds, decibels), or from 0 to 10 where there is none (`src/readout.blood`).
- Seeing the signal: with the pointer on a socket a small scope opens beside it
  (`src/scope.blood`). Audio stands still, two and a half periods wide, with its size there and its
  pitch in the top display; control voltages and pulses roll by, two seconds of them, with the
  voltage now. It shows the voice played last. An output with nothing patched to it can be looked at too: its
  module runs while it is. The engine keeps the samples in a buffer of its own
  (`src/tap.blood`), and a test holds the sound with somebody looking to within 140 dB of the
  sound without.
- Patching: cables are edited through a lock-free queue, so the editor never touches the engine
  while audio runs.
- All ten modules make or shape sound. CADENCE and RELAY's controller buses follow the
  spec closely; the others are simpler than the spec in places (below).
- HELIX's principal oscillator is a circuit model of the Buchla 259's (since 28 December
  2026; before that it was CB-SPMP's sine through a fold curve fitted to recordings of a
  261e, which is a different module). `src/b259.blood` is the circuit with no time in it and
  `src/b259_voice.blood` steps its poles inside the tick.
  - **Where it comes from.** Buchla's drawings B2590-1 to -4 of 1977-78
    (<https://synthfool.com/docs/Buchla/Buchla_200/259A/>; linked, not copied here); the
    folder's equations and output filter from Esqueda, Pöntynen, Parker and Bilbao, "Virtual
    analog Buchla 259 wavefolder", DAFx-17
    (<https://www.dafx17.eca.ed.ac.uk/papers/DAFx17_paper_82.pdf>); and harmonics measured
    from recordings of one real 259 (REwire, 2007,
    <https://www.matrixsynth.com/2007/11/259-vs-261e-audio-comparisons.html>). The recordings
    state no licence: no audio is in this repository, only the measured numbers
    (`tools/real259_harmonics.json`). `tools/b259_reference.py` is the same model in Python,
    slow and offline, and the oracle for the tests.
  - **What is in it.** The five-cell folder, piecewise linear, its weights from the paper's
    resistors; the amplifier before it with a JFET whose conductance TIMBRE sets, clipping at
    its ±5.9 V rails; an offset through the same JFET from SYMMETRY; the folder's 1.33 kHz
    filter with the treble that passes round it; the 10 µF coupling and the ±5.1 V limiter;
    the harmonics path (the triangle through a dead zone into a saw an octave up, mirrored
    into an M wave by SYMMETRY, faded in from the sine by TIMBRE through a vactrol); HIGH
    ORDER as two vactrols mixing the folder and the harmonics path; a balanced modulator for
    AM; the output stage's 10.26 kHz pole. The core leans (its triangle rises faster than it
    falls at low pitches) and the sine carries about 5% of second harmonic, as that unit's
    did. FM is linear and stops at zero, as a 259's does: `HELIX_STOPS_AT_ZERO` in
    `src/b259_voice.blood` is the one constant that would let it run through zero.
  - **How it is solved.** Four Runge-Kutta steps of order four a tick. A step ends early
    wherever the right-hand side has a corner or a jump (the core turns round, the folder's
    input passes a corner or a rail, the limiter, the frequency reaches zero, the modulation
    wave jumps), found on the cubic through the step's ends, and the next begins on the other
    side. Each step's output is kept as that cubic and integrated exactly against the Legendre
    polynomials for the projector, which is the only place the signal is sampled. There is no
    level compensation and no table of means: the level moves with TIMBRE as the circuit's
    does, and the offset that shifts with it is heard under audio-rate modulation.
  - **Where each number comes from.** In the source every constant carries a tag: [D] read or
    derived from the drawings, [P] published, [M] measured on the real unit, [C] still a
    guess. The [M] and [C] ones are named constants in two blocks at the top of
    `src/b259.blood` and nowhere else. Measured: the lean, the sine's second harmonic, the
    7.8 V the amplifier is asked for at full TIMBRE, its 5.9 V rail, the distortion of a
    half-open JFET, the 0.53 of the treble that passes round the folder, the fifth of the sine
    left at full TIMBRE, and the harmonics path's sign. Guessed: where TIMBRE starts to open
    the JFET (0.10), the dead zone's diodes, the vactrols' law and their 3 ms up and 35 ms
    down, the index vactrols' 8 mA, the FM depth at full INDEX (5 times the pitch) and the
    20 Hz of the FM's coupling.
  - **Measured against the reference** (`python3 tools/b259_accept.py`): over its 24
    settings at 110 Hz every harmonic within 40 dB of the strongest is within 0.045 dB and
    within 50 dB within 0.097 dB (the reference keeps the folder's slopes to six digits; with
    its slopes the two agree to 0.006 dB). Between the harmonics below 20 kHz, full fold, saw
    and M wave are 158, 148 and 148 dB down at 1.3 kHz and 145, 136 and 135 dB at 3.5 kHz.
    With TIMBRE swung by 0.35 at 82, 440 and 1760 Hz the voice stays 57, 56 and 56 dB within
    the reference. Through a whole voice at 440 Hz the render check finds nothing between the
    harmonics above 115 dB down (106 dB before).
  - **What is still open.** The recordings cover one unit, in 320 kbps MP3, through another
    maker's gate and a recorder that saturates; that chain was measured on a plain sine from
    the same session and taken out. Settled by them: the folder, its drive, rail, offset and
    filter, the saw and M waves, the fades and the polarity. Not settled: FM depth, INDEX and
    the vactrols' speed (the one FM recording is played too freely to measure); the knob laws
    (nobody noted knob positions); high notes (at 600 Hz the model misses by 3 to 6 dB a
    harmonic); the level between the folder and harmonics paths (within about 2 dB). At
    TIMBRE 0 the recorded sine leans less than the model's. The lean, the second harmonic and
    the 7.8 V belong to that unit. Three resistor readings from the hand-written scans have
    not been checked against the drawings here (R201A as 200k, R120 as 20k, R125 and R126 as
    2.49k and 10.1k).
  - **TO AMP is loud.** As the reference has it, the balanced modulator comes in beside the
    straight path with a gain of 5.25: with INDEX up, MAIN WAVE is 5 to 8 dB louder than with
    TO AMP off (4.4 against 2.5 V rms at TIMBRE 0, 6.4 against 3.7 at full, modulator a
    triangle in its audio range), and a preset that held it rose by 13 to 15 dB against the
    old HELIX, where TO AMP made it quieter. It is wired as the reference gives it and has
    not been checked against the drawings.
  - **In the engine.** MAIN WAVE is the circuit's FINAL in volts: 2.5 V rms at TIMBRE 0.
    MAIN SINE is its 2.5 V sine doubled to SpaceLab's 5 V. Both are sixteen ticks late (they
    were eight). MAIN FM reaches the oscillator as a straight line across each tick and no
    longer through the band-limited sampled input, so it is no longer eight ticks late.
    TIMBRE and SYMMETRY reach the circuit within the tick; HIGH ORDER and INDEX go through
    vactrols. The modulation oscillator's SHAPE is a triangle at 0, a square at a half and a
    saw at 1, fading between (it was sine, square, narrow pulse), and the wave it chooses,
    0 to 5 V, is what bends the pitch, the timbre and the amplitude: with its corners and
    jumps at their true instants inside the tick, not as one value a tick. At the WAVE jack
    the triangle measures 4.04 V with its third harmonic 19.6 dB down and its second 43 dB,
    the square 6.37 V with the third 9.5 dB down, the saw 3.19 V with the second 6.0 and the
    third 9.5 dB down.
  - **Presets.** Every preset with HELIX in it sounds different: the fold has other
    harmonics, FM is now a share of the pitch and stops at zero where it was proportional to
    the modulator's frequency and ran through zero, and SHAPE gives other waves. Thirty-seven
    presets whose loudness moved by more than a decibel have DOCK's levels turned to bring
    them back (`HELIX_TRIM_DB` in `src/presets.blood`; `python3 tools/b259_accept.py
    --presets` measures all hundred against `tools/helix_levels_before.json`). All are within
    1.5 dB of what they were except GROWL (slot 6), 2.2 dB quieter with its level at
    full. Their voicing has not been gone over by ear.
  - **Two voices in lanes.** A step waits on the one before it, so two voices one after the
    other take twice as long as one and two side by side hardly longer. The engine therefore
    steps HELIX's principal oscillators in pairs, voices 1 and 2 and voices 3 and 4, each pair
    in the two lanes of a vector (`src/b259_pair.blood`, behind `HELIX_IN_LANES` in
    `src/engine.blood`); a voice whose partner is asleep runs on the scalar oscillator, which
    stays the reference. For the lanes to share their stages the two voices share their
    steps: a step of the pair ends where either voice has a corner or a jump. A step in which
    neither can meet one is worked wholly in lanes; one that may is taken apart, searched and
    crossed voice by voice as the scalar oscillator does it. The pair is the same solution
    with other steps, so it is not the same number for number: against the two voices alone
    it is 136 to 150 dB under the signal (different pitches and settings, TIMBRE at audio
    rate, the modulator into all three, FM that stops the phase; tests hold 120 dB), and two
    identical voices come out identical to rounding. Through the lanes the reference's 24
    settings are met to the same 0.045 and 0.097 dB, and between the harmonics the pair is
    136 to 155 dB down at 1.3 kHz and 134 to 143 dB at 3.5 kHz (each voice now also stops at
    the other's corners, which costs up to 12 dB of that margin and leaves it 20 dB above
    the target).
  - **What it costs.** On the build machine (an Intel Xeon at 2.3 GHz; its timings wander by
    a fifth from run to run), a voice of the new oscillator costs 1.2 to 1.5 microseconds a
    tick alone and 0.72 to 1.13 in a pair (0.62 to 0.77 of alone: least gain where corners
    are many or TIMBRE moves every tick, since those parts stay scalar). HELIX's part of a
    tick was 0.32 microseconds a voice before the rewrite and is 0.74 in a pair and 1.2
    alone; four voices of the starting patch take 40% of real time (23% before the
    rewrite, 59 to 64% with every voice on the scalar oscillator).
    `python3 tools/b259_accept.py --cost` measures all of it. On Apple Silicon (an M4 Max,
    in a Linux virtual machine, best of three) a voice and tick cost, alone and in a pair:
    780 and 545 ns at 220 Hz with FINAL only, 887 and 713 with the sine too, 976 and 826 at
    1760 Hz and full fold, 971 and 811 with the modulator into all three; HELIX's part of a
    tick 794 and 600 ns (152 ns for the old oscillator); and four voices of the starting
    patch take 30% of real time (44% before the lanes). The speed figures under "Not done"
    below are still those of the old oscillator.
  - **Loops.** Cables that form a ring are found and solved inside the tick, as wires
    (`src/island.blood`, `src/island_units.blood`, `src/island_solve.blood`).
    - *What a loop is.* A table says which inputs each output depends on. Outputs, cables
      and inputs make a graph; its strongly connected components are the *islands*, and a
      cable with both ends in one is an *inner* cable. The modulation oscillator's sine into
      MAIN FM is no loop; MAIN WAVE into MAIN FM is; MAIN SINE into TIMBRE CV is not, since
      the sine does not depend on TIMBRE. Planning runs when a cable changes, in fixed
      storage.
    - *What is solved.* Nine units a voice: HELIX's principal oscillator (through MAIN FM,
      TIMBRE CV and SYM CV), PRISM's oscillator (FM, MORPH, WARP), each of APERTURE's four
      gates (IN, CV, VEL), each of FLUX's two filters (IN, MOD, FRQ CV, WID CV, DEP CV) and
      SIDEBAND's balanced modulator (MOD, CAR, BLEND CV, CAR CV, CAR FM). Each is written as
      `outputs(state)` and `slopes(state, jacks)`. The states of all units in islands are one
      vector; at each stage of each Runge-Kutta step the outputs *now* come from the
      states, the inner cables are summed into the jacks beside what arrives from outside
      (a straight line across the tick), and all slopes follow. Steps end at HELIX's corners,
      at its modulation wave's jumps and where a gate's level turns from attack to release.
    - *What keeps the cable that waits a tick.* A ring through anything else: a modulation
      oscillator of HELIX or PRISM, a pitch CV jack, HELIX's ORDER and INDEX CV (vactrols),
      PRISM's MOD FM jack as a scan position, FLUX's noise and random voltages, SIDEBAND's
      shifter, APERTURE's MIX, ARC, CADENCE, RELAY, VECTOR and DOCK. A cable from one island
      to another is not inner and carries the heard value.
    - *The 40 kHz stage.* An output that follows an input with no state between would
      leave a ring with no single solution: PRISM from MORPH and WARP, a gate in plain-gain
      mode, a filter from what moves its width or level, RING and BLEND, and HELIX's FINAL
      through its AM path with TO AMP on. Such an output gets one pole at 40 kHz while a
      cable of an island arrives at that input (the gate in plain-gain mode, RING, BLEND
      and HELIX's AM path whenever they are in an island). Outside an island nothing has it.
    - *What is heard.* Every output of a unit in an island reaches the rest of the patch as
      HELIX's always did: moments of the tick through the projector, sixteen ticks late.
      Outside an island a gate and a filter have no such delay and PRISM has eight ticks.
      Knobs of a unit in an island move once a tick.
    - *Safety.* If a state is not finite or passes 100 V, the island is put back where the
      tick began, the tick is heard standing still, and it is counted
      (`Engine.island_holds`). A tick that began past the bound, or 64 held in a row, starts
      the island again from rest. A ring with real gain above one does this: RING into its
      own MOD with an outside carrier above 5 V, or a filter with AM into its own input.
    - *Measured* (`python3 tools/b259_loops.py`): MAIN WAVE into its own TIMBRE CV, into
      its own MAIN FM, the same through a gate, and HELIX and PRISM into each other's FM,
      at 55 to 1760 Hz: four steps against thirty-two within 0.00002 cents and 0.003 dB in
      harmonics 1 to 20, and two steps against four differ about fifteen times more than
      four against eight. The engine as it was differs from the solved loop by 4 to 59 dB
      in single harmonics, and in pitch by up to 10.6 cents (MAIN WAVE into MAIN FM at
      1760 Hz). Presets 86 and 87 are chaotic at five of their ten pitches (two runs that
      start 1e-9 apart separate a hundredfold or more in three seconds); there the
      long-term spectra of four and thirty-two steps agree within 0.6 dB. Two rows miss
      their target: preset 86 at 1760 Hz differs by 2.6 dB in harmonics 56 dB and more
      below the strongest (0.05 dB among those within 40 dB), and preset 87 at 110 Hz shows
      no convergence because all its differences are below 0.001 dB.
      Plugging or pulling the closing cable makes no step larger than the wave's own.
    - *Cost.* A patch without a loop costs what it did (four voices of the starting patch,
      ten seconds: 4.30 s before, 4.19 s after, on the build machine). A voice with an
      island runs HELIX on the scalar path and costs, on that machine, 3.2 microseconds a
      tick with HELIX alone in it (1.4 with the loop not solved), 3.8 with a gate (1.7),
      4.4 with PRISM (1.6) and 6.1 for preset 87 (2.3): 31% to 58% of a core a voice, about
      two and a half times the same patch unsolved. That is far above the prototype's
      figure and has not been brought down yet; rerun `python3 tools/b259_loops.py --cost`.
    - *The switch.* `Isles.solve = 0` gives the engine as it was: every loop waits a tick.
  In their audio ranges the modulation oscillators of HELIX and PRISM run on CB-SPMP's exact
  projection core.
- PRISM follows the spec: an exact-phase sine, scaled by WARP, goes through two shaping tables
  side by side and MORPH fades between them. The tables are SpaceLab's own, made from Chebyshev
  polynomials and sine folds, and the three scan banks are made from a fixed seed. The shaping
  is projected onto the band with CB-SPMP's kernel.
- APERTURE's gates filter through a Blood port of the circuit and collocation step of
  [EXCO](https://github.com/zerosize-audio/exco).
- The editor's plainer drawing, composed in software (`src/ui.blood`), for where there is no Metal:
  the panel and its parts as path-traced pictures, with cables, lamps, displays and a meter drawn
  over them. Cables are coloured by what they carry (black for audio, and two colours of the
  chosen scheme for control voltages and for pulses). They are solid; with the pointer on a socket, the ones at that
  socket stay so and the others fade back. An arc round a knob shows where a control
  voltage has moved its value.

**New and lightly tested**

- The macOS editor window (`src/gui.blood`): a view made through the Objective-C runtime. CI
  builds it on Apple Silicon and checks, without a screen, that the plugin accepts a parent
  view, adds its own view and draws on it. It has been opened in one host on a Mac.
- The window's renderer (`shaders/panel.metal`), where Metal is available. The plugin hands it a
  short list of what is on the panel (`src/scene.blood`): controls, lamps, displays, meters, legends
  and the points of each cable. The shader draws the whole window from it, at the window's own number of
  pixels, up to 4464 by 3024.
  - *Light.* The panel and its parts are path traced once, offline, under each group of lights by
    itself (`tools/render_panel.py`, `tools/bake.sh`, `tools/assemble.py`). The shader adds those layers
    up in linear light and rolls the highlights off as film does. The reflections of the three
    soft boxes are balanced anew as the pointer moves, and tall parts lean over the panel a
    little, as they would if you moved your head.
  - *Controls.* A knob's markings are drawn from its value, so it turns smoothly and the light on
    it stays where the lamp is. Levers are pictures of nine positions, blended, with a
    shadow that follows them. Buttons are smoked caps with a lamp inside that go down when
    pressed. A recalled preset turns the knobs and throws the levers to their new settings.
  - *Lights.* Displays are dot matrices behind glass, unlit dots included. Lamps and lit buttons
    light the panel, the knobs' sides and the cables near them, and what stands between a lamp
    and a surface shades it. The meters hold their peaks. A ring round each plug follows the
    signal in its cable: in the displays' colour for audio and control voltages, in the accent colour for pulses.
    Lights run along each cable from the output to the input, as bright as its signal, and stand
    still and dark where there is none. When the window opens, the lamps and displays come on from
    left to right in about a second; the controls work from the first frame.
  - *Reflections.* The turned caps of the big knobs mirror the room in streaks that swing round as
    the pointer moves, and two broad bands of light cross the brushed panel and the displays' glass.
  - *Colours.* COLOURS on the settings page chooses among six schemes (`src/palette.blood`):
    COBALT, the default, AMBER, GRAPHITE, ORANGE, YELLOW and VIOLET (`colours=` in the settings
    file, 0 to 5). A scheme sets the displays, the lit buttons and lamps, the arcs, the pulse
    sockets, the meter and the control and pulse cables. The metal, its light and the audio
    cables stay as they are. The pulse sockets are rendered in red once, and the shader takes
    that red out and puts the scheme's colour in, on the collar and in its glow on the metal.
  - *Cables.* Each is a chain of fifteen points with weight and a length of its own. It swings
    when it is moved, falls when it is pulled out and comes to rest. The shader ray traces
    them, four rays a pixel, with soft shadows on the panel, the knobs and each other.
  - *Cost.* The panel is divided into cells of 32 units, and a pixel looks only at what its cell
    lists. A frame is drawn up to sixty times a second while something moves, and not at all
    while nothing does.
  - *Checks.* CI runs the shader's source on a CPU on Linux and checks what it draws, and on
    macOS asks Metal for a frame without a window and compares it with the software one. Its
    speed has not been measured on a GPU.
- The VST3 wrapper passes all 47 tests of Steinberg's validator on Linux and on Apple Silicon;
  CI runs the validator on every push. It has not been loaded in a DAW.

**Not done**

- The engine the spec describes. Signals are plain samples at twice the host rate. Modules run
  in the order the patch implies, so a chain of modules has no cable delay. A ring of cables
  through the oscillators, the gates, FLUX's filters or the balanced modulator is solved
  inside the tick (see "Loops" above); a ring through anything else still carries the
  previous tick on the cable that closes it (about 10 microseconds). The spec's
  polynomial-and-events signals between all modules are not started.
- Loops: the cost of an island (two and a half times the unsolved voice) has not been brought
  down; pitch CV jacks, ORDER CV and INDEX CV are not solved inside an island; a knob of a
  unit in an island moves in steps of a tick; SYNC to the main oscillator is not counted as a
  dependence.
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
  modulation oscillators run on it in their audio ranges: exact triangle, saw and square,
  synced to the main oscillator at the instant it wraps. PRISM's main oscillator and APERTURE
  still use the earlier paths. HELIX's wave is projected for its WAVE and CV jacks only while
  a cable is in one of them, and with INDEX at zero and no such cable only its phase is kept
  running.
  The softened square edge the spec measured is not modelled.
- The four voices as lanes of one, and the patch routing in lanes. SIMD (`std.simd.f64x2`:
  NEON on Apple Silicon, SSE2 on x86-64) is used inside a voice and in the output stage, two
  lanes at a time: PRISM's sine, table shaping and scan banks at pairs of points; the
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
    cable into an FM jack of PRISM (main or modulation oscillator) or of HELIX's modulation
    oscillator, in the audio ranges, is rebuilt between its tick values as a band-limited signal, a Kaiser-windowed sinc of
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
| `src/random.blood` | RANDOM: a patch made from a level and a seed, and the way back |
| `src/cbspmp.blood` | Port of CB-SPMP's sine oscillator core: the phase stencil, the moment projection and the saw |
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
| `src/b259.blood` | HELIX's principal oscillator, the static circuit of the Buchla 259's: folder, drive, harmonics path, mix, AM, with every measured or guessed value named |
| `src/b259_voice.blood` | That circuit in time: its poles stepped inside the tick with a step ended at every corner and jump, and the output projected exactly |
| `src/b259_pair.blood` | Two such voices in the two lanes of a vector, sharing their steps |
| `src/bounce.blood` | The decimator for offline renders at 4x, 8x and 16x |
| `src/dsp.blood` | Small maths helpers |
| `src/ui.blood` | The editor model: hit testing, mouse interaction, software compositor |
| `src/tap.blood`, `src/scope.blood` | The signal at the socket under the pointer and the level on every cable, kept by the engine; and the scope's trace made of it |
| `src/readout.blood` | What a knob and a socket say in the displays, and the units |
| `src/gui.blood` | CLAP's GUI extension, the macOS view and the Metal renderer |
| `src/palette.blood` | The editor's colour schemes, for both renderers |
| `src/scene.blood` | What is on the panel at this moment, as the list the shader reads: animation, hanging cables, cells |
| `shaders/panel.metal` | The shader that draws the window; `src/shader_gen.blood` is its source as a string |
| `src/panel_gen.blood` | Generated: indices, defaults, names and positions for 204 controls, 89 inputs, 87 outputs |
| `panel.json`, `panel_geometry.json`, `panel_roles.json` | The panel definition, the position of every part and each knob's function, exported from the design |
| `assets/` | The rendered panel, knob film strips (with their shadows for the software compositor, alone for the traced renderer) and the glyph atlas |
| `tools/render_panel.py` | The Blender script that renders the panel and the assets |
| `tools/bake.sh`, `tools/assemble.py` | Render the panel's light layers with it, and put them together into `assets/` |
| `tools/b259_reference.py`, `tools/real259_harmonics.json` | The reference model of the Buchla 259's principal oscillator in Python, the oracle for `src/b259_tests.blood`, and the harmonics measured from recordings of a real one |
| `tools/b259_accept.py` | Measures `src/b259_voice.blood` against the reference: harmonics, what lies between them, TIMBRE at audio rate, and what a tick costs; `--presets` weighs the factory presets against `tools/helix_levels_before.json`, `--am` HELIX's level with TO AMP on, `--fixture` writes `src/b259_golden_tests.blood` |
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
4. `shaders/panel.metal` is Metal Shading Language, the only language a Metal GPU runs. The
   plugin carries its source and the system compiles it when the window opens; everything that
   drives Metal is Blood.
5. `scripts/`, `tools/` and `host/` are development tooling in shell, Python, C and C++.

## Licence

MIT or Apache-2.0, at your option. See `LICENSE-MIT`, `LICENSE-APACHE` and `THIRD_PARTY.md`.

Module behaviour was researched from published manuals, reviews and public documentation only;
`docs/module-specs.md` lists the sources. VST is a registered trademark of Steinberg Media
Technologies GmbH.
