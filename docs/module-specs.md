# SpaceLab module specifications

Each module was researched separately from publicly published documentation and reviews, then designed as an original SpaceLab panel. Descriptions are written in SpaceLab's own words. Every panel is one unit wide (440 design units, 4.25 inches at hardware scale) and has a RECALL button in its header. Where this file and the technical spec differ, the technical spec's "Final panel and modules" and "Settled on 23 December 2026" sections decide. Updated 23 December 2026.

## HELIX

Dual oscillator with internal FM and wavefolding

Reference for function: 261e. Reference for the principal oscillator's sound: the 259, as a circuit model (see "The principal oscillator" below). Panel width: one unit.

### Controls, inputs and outputs

| Label | Function | Range |
| --- | --- | --- |
| MOD PITCH | Coarse frequency of the modulation oscillator. In TRACK it sets the interval away from the main oscillator instead of an absolute pitch. | LOW about 0.25-64 Hz; HIGH about 27-7040 Hz; in TRACK the offset is zero at the 440 Hz setting (knob centre) |
| SHAPE | Base waveform of the modulation oscillator's shaped output, moving continuously from triangle through square to saw. | 0 = triangle, middle = square, 1 = saw; a straight fade between neighbours |
| INDEX | Depth of the internal modulation from the modulation oscillator. One amount is shared by every selected destination. | 0 to full; units not published |
| MOD FINE | Small tuning adjustment for the modulation oscillator. | Suggested +/-2 semitones, taken from a licensed emulation of the sibling 259e, not from 261e data |
| MOD FM AMT | Level of the external signal at MOD FM. One-directional attenuator. | 0 to full |
| MOD CV AMT | Amount and direction of pitch control from MOD CV. | Bipolar, centre = none; end stops = +/- one octave per octave |
| MOD TRIM | Fine correction of the MOD CV scale, so that octaves can be deliberately stretched or compressed. Corresponds to a screwdriver trim on the reference. | Centre = exact octaves; span undocumented |
| SHAPE AMT | Amount and direction of SHAPE CV. | Bipolar, centre = none |
| INDEX AMT | Amount and direction of INDEX CV. | Bipolar, centre = none |
| RANGE | Chooses slow range, audio range, or following the main oscillator's pitch. | LOW / HIGH / TRACK |
| SYNC | Turns synchronisation of the modulation oscillator off, or selects phase-locked (SOFT) or cycle-restart (HARD) behaviour. | OFF / SOFT / HARD |
| SYNC TO | Chooses what the modulation oscillator synchronises to: the main oscillator, including subdivisions of it, or incoming note-on events. | MAIN / NOTE |
| MOD FM | Audio-rate frequency modulation input for the modulation oscillator. | Scaled by MOD FM AMT |
| MOD CV | Pitch control input for the modulation oscillator. | Scaled by MOD CV AMT |
| SHAPE CV | Control input added to SHAPE. | Scaled by SHAPE AMT |
| INDEX CV | Control input added to INDEX. | Scaled by INDEX AMT |
| MOD SINE | Unshaped sine output of the modulation oscillator. | Audio |
| MOD WAVE | Modulation oscillator output after the waveshaper. | Audio |
| MOD CV OUT | Modulation oscillator signal intended for use as a control source, for example as an LFO in LOW. | DC coupled; polarity and level not published for the 261e |
| TO PITCH | Sends the modulation oscillator's wave, as SHAPE sets it, to the main oscillator's frequency as linear FM. The frequency stops at zero and does not reverse. | On/off, combines freely with the other two |
| TO AMP | Sends the modulation oscillator's wave to a balanced modulator beside the main oscillator's straight path. The modulator's gain passes through zero near 4 V of the wave. | On/off, combinable |
| TO TIMBRE | Sends the modulation oscillator's wave to the timbre node. INDEX fades control of the fold from the TIMBRE knob to the wave; it does not add the two. | On/off, combinable |
| MAIN PITCH | Coarse frequency of the main sine oscillator. | About 27-7040 Hz (8 octaves), continuous |
| TIMBRE | Drive into the folder, and how far the harmonics path has faded from the sine to its own wave. | 0 = a sine; the folder starts near 0.1 |
| SYMMETRY | The offset into the folder, largest at 0 and nearly gone at 1, and the shape of the harmonics path's wave. | 0 = saw an octave up and the full offset ("even"), 1 = M wave ("odd") |
| HIGH ORDER | Mixes from the folder's path to the harmonics path. | 0 = the folder, 1 = the harmonics path (saw or M wave at full TIMBRE) |
| MAIN FINE | Small tuning adjustment for the main oscillator. | Suggested +/-1.5 semitones, from a licensed emulation of the sibling 259e |
| MAIN FM AMT | Level of the external signal at MAIN FM. One-directional attenuator. | 0 to full |
| MAIN CV AMT | Amount and direction of pitch control from MAIN CV. | Bipolar, centre = none; end stops = +/- one octave per octave |
| MAIN TRIM | Fine correction of the MAIN CV scale for stretched octaves; a screwdriver trim on the reference. | Centre = exact octaves; span undocumented |
| TIMBRE AMT | Amount and direction of TIMBRE CV. | Bipolar, centre = none |
| NOTES | Lets MIDI notes set pitch. While on, the note replaces the MAIN PITCH setting. | On/off; per-bus fine tune on the reference is about +/-49 cents |
| MAIN FM | Audio-rate frequency modulation input for the main oscillator. | Scaled by MAIN FM AMT |
| MAIN CV | Pitch control input for the main oscillator. | Scaled by MAIN CV AMT |
| TIMBRE CV | Control input added to TIMBRE. | Scaled by TIMBRE AMT |
| SYM CV | Control input added to SYMMETRY. | Fixed scale; no amount control is documented |
| ORDER CV | Control input added to HIGH ORDER. | Fixed scale; no amount control is documented |
| MAIN SINE | Main oscillator sine taken before the timbre stage. It carries about 5% of second harmonic, as the measured unit's did. | Audio, 5 V peak |
| MAIN WAVE | Main oscillator output after timbre, symmetry and high-order processing; the usual listening output. | Audio, 2.5 V rms at TIMBRE 0; the level moves with TIMBRE |
| BUS | Chooses which note bus (A to D) NOTES follows. Steps through the buses on each press. | A / B / C / D; default A |

### The principal oscillator (settled 2026-12-28)

HELIX's principal oscillator is a circuit model of the Buchla 259's principal oscillator. The notes under "Behaviour notes for DSP" that describe a CB-SPMP folder, a level held within 1.5 dB across TIMBRE, and a fold fitted to recordings of a 261e are superseded by this section; they are kept, marked, for the record.

The 259 and the 261e are different modules. The 259's folder misses the spectrum measured from the 261e recordings (full fold at 54-57 Hz, below) by about 6 dB. The test that held HELIX's fold to those targets, "the fitted fold meets the spec's targets at full timbre", is retired with the fold it tested.

Sources:

| What | Where |
| --- | --- |
| Buchla drawings B2590-1 to -4 (1977-78): modulation oscillator, principal oscillator, symmetry and timbre, order and modulator | https://synthfool.com/docs/Buchla/Buchla_200/259A/ (linked; not in this repository) |
| Folder equations and output filter, checked against SPICE (Esqueda, Pöntynen, Parker, Bilbao, DAFx-17) | https://www.dafx17.eca.ed.ac.uk/papers/DAFx17_paper_82.pdf |
| Recordings of a real 259 (REwire, 2007, 320 kbps MP3; no licence stated, so no audio is kept, shipped or trained on) | https://www.matrixsynth.com/2007/11/259-vs-261e-audio-comparisons.html |
| Harmonics measured from them, with the knob settings that match | `tools/real259_harmonics.json` |
| The model in Python, the oracle for the tests | `tools/b259_reference.py` |

With only its three knobs free the model matches 23 spots of those recordings to 1.2 dB a harmonic (median; worst 3.0), as its author measured; that figure has not been measured again here. The Blood voice is tested against the Python model, not against the recordings.

Signal path, volts: the triangle core -> sine shaper (2.5 V) -> 68k/3.3k divider (0.1157 V) -> amplifier whose gain a JFET sets from the effective timbre, clipping at its rails -> five-cell folder -> 1.326 kHz filter, with part of the treble passing round the folder -> 10 uF coupling (1.45 Hz) -> limiter at 5.1 V -> HIGH ORDER mix with the harmonics path -> output stage (10.26 kHz) with the balanced modulator beside it -> FINAL, scaled by 1.92 to 2.5 V rms at TIMBRE 0. The harmonics path: triangle (2.27 V) -> dead zone of two diodes -> gains of +1.47 rising and -1.424 falling (a saw an octave up) -> in the triangle's negative half, times the mirror gain SYMMETRY sets (+1 saw, -0.875 M wave) -> faded in from the sine by TIMBRE.

Status of the constants. [D] read or derived from the drawings, [P] published, [M] measured on the real unit, [C] still a guess:

| Constant | Value | Status |
| --- | --- | --- |
| Folder corners | 0.6, 1.8, 2.994, 4.08, 5.46 V | [D][P] |
| Folder weights past each corner | -10, +10.13514, -10.46602, +9.72132, -6.06183 (from the paper's resistors, at full precision); straight path 5 | [D][P] |
| Sine at the folder's amplifier | 0.115708 V; gain 3.2 with the JFET shut (0.370 V, under the first corner) | [D] |
| Offset from SYMMETRY | 6.964 - 5.786 S volts through the JFET and 269.6k | [D] |
| Timbre node | 12 V through 39k, 33k to ground, the index vactrol from the modulator; 5.5 V shuts the JFET | [D] |
| Poles | 10.26 kHz (amplifier, output), 1.326 kHz (folder), 1.45 Hz (coupling) | [D], the folder's also [P] |
| Limiter | 5.1 V | [D] |
| FM jack | 2.46 times the pitch for 5 V at full amount; linear, stops at zero | [D] |
| ORDER vactrols | 6 mA at their end of the knob | [D] |
| Lean of the core | 0.13 exp(-f / 230 Hz) of the cycle | [M] |
| Second harmonic of the sine | 5% | [M] |
| Drive asked for at full TIMBRE | 7.8 V | [M] |
| Amplifier's rail | 5.9 V | [M] |
| Half-open JFET | adds 2.6% second and 6% third harmonic, over 1.9 V below full drive | [M] |
| Treble passing round the folder | 0.53 (1 as the drawing reads) | [M] |
| Sine left in the harmonics path at full TIMBRE | a fifth | [M] |
| Sign of the harmonics path | opposite to the folder's | [M] |
| Where TIMBRE starts to open the JFET | 0.10 | [C] |
| Dead zone's diodes | n Vt 0.0453 V, Is 2.52 nA | [C] |
| Vactrol law | 700 ohms at 1 mA, slope 0.9; LED 3 ms up and 35 ms down | [C] |
| Index vactrols | 8 mA at full INDEX | [C] |
| FM depth at full INDEX | 5 times the pitch; coupled near 20 Hz in HIGH and TRACK, DC passes in LOW | [C] |
| FM jack's coupling | 20 Hz (the drawings were not consulted for it) | [C] |

Three resistor readings from the hand-written scans are taken from the model's author and have not been checked against the drawings: R201A (200k), R120 (20k; it looks like 30k, but the 0.714 V noted beside it needs 20k), R125 and R126 (2.49k and 10.1k).

How it is solved: four Runge-Kutta steps of order four in each tick of twice the host rate; a step ends at every corner or jump of the right-hand side and the next starts on its other side; each step's output is kept as a cubic and integrated exactly against the Legendre polynomials for the projector. Nothing is oversampled and no filter hides a mismatch. Two voices are stepped side by side in the two lanes of a vector, sharing their steps (a step of the pair ends where either voice has a corner); a voice without a partner, and the tests' reference, is the same oscillator one voice at a time. The pair agrees with the two voices alone to 136 dB under the signal or better.

Measured (`python3 tools/b259_accept.py`): the reference's 24 settings to 0.045 dB (harmonics within 40 dB of the strongest) and 0.097 dB (40 to 50 dB under it); between the harmonics below 20 kHz, 148 to 158 dB down at 1.3 kHz and 135 to 145 dB at 3.5 kHz for full fold, saw and M wave; TIMBRE swung by 0.35 at 82, 440 and 1760 Hz within 56 to 57 dB of the reference.

In the engine: TIMBRE = knob + CV x amount reaches the circuit unclamped and within the tick (the circuit clamps at the JFET); SYMMETRY within the tick; HIGH ORDER and INDEX through vactrols. MAIN FM = amount x volts, as a straight line across the tick, DC removed inside the circuit. There is no level compensation: MAIN WAVE's level moves with TIMBRE, SYMMETRY and TO AMP. With INDEX up, TO AMP makes MAIN WAVE 5 to 8 dB louder than with it off; this is how the reference has it and it has not been checked against the drawings.

Still open (the recordings cover one unit, in MP3, through another maker's gate and a recorder that saturates):

- FM depth, INDEX and the vactrols' speed: the one FM recording is played too freely to measure.
- Knob laws: nobody noted knob positions, so where each sound sits on a knob is a guess.
- High notes: at 600 Hz the model misses by 3 to 6 dB a harmonic.
- The level between the folder and harmonics paths: within about 2 dB.
- At TIMBRE 0 the recorded sine leans less than the model's.
- One of the 23 spots (21.7 s of the "Tweaking" file) matches no knob setting well.
- The lean, the second harmonic and the 7.8 V belong to that unit; another 259 will differ. `MEASURED = False` in the reference gives a perfectly trimmed one; the Blood voice has no such switch.
- If a 259 turns up: record sine and FINAL as two channels, straight into a DC-coupled interface at 24-bit, with marked positions of every knob at three pitches, steps into ORDER and INDEX, and a slow FM sweep; with the owner's written permission.
- SETTLED 2026-12-28 - Feedback patches through MAIN FM, TIMBRE CV and SYM CV are solved inside the tick: see "Loops between modules" at the end of this document. A ring through MAIN CV, ORDER CV, INDEX CV or the modulation oscillator still waits a tick.

### Behaviour notes for DSP

- Signal flow: modulation oscillator -> INDEX (shared depth) -> any of main pitch, main amplitude, main fold amount. Main sine -> timbre stage -> MAIN WAVE. MAIN SINE bypasses the timbre stage.
- Defaults are deliberately plain: with TIMBRE at zero, MAIN WAVE is a sine whatever SYMMETRY is, and so it is at any HIGH ORDER (the harmonics path is the sine until TIMBRE fades its wave in).
- Effective value of each voltage-controlled parameter = knob offset + CV x amount, then clamp. Amounts are bipolar for TIMBRE, SHAPE, INDEX and both pitch CVs; both FM inputs are plain attenuators. SYM CV and ORDER CV have no amount control. INDEX CV being invertible comes from an owner's forum post.
- SUPERSEDED 2026-12-28 (the wave SHAPE chooses drives all three destinations, and the frequency stops at zero; `HELIX_STOPS_AT_ZERO` in the source is the one constant that would let it run through) - TO PITCH is linear FM and always uses the modulation sine, independent of SHAPE. An owner describes the reference as linear and not thru-zero. CB-SPMP can go thru-zero: use it as the native SpaceLab behaviour, and treat a non-thru-zero mode as an optional authenticity setting.
- Whether SHAPE affects the TO AMP and TO TIMBRE paths is only implied (the docs single out pitch as sine-only). Proposed: those two use the shaped wave.
- SUPERSEDED 2026-12-28 (a balanced modulator beside the straight path, as on the 259) - TO AMP: design proposal, crossfade from unmodulated through AM to balanced (ring) modulation as INDEX rises. Sources report a null point but not where it falls on the knob.
- RANGE TRACK: mod frequency = main frequency x ratio, ratio = knob frequency / 440 Hz, so knob centre is unison. MOD CV then shifts the interval; with no MOD CV the ratio is constant. The reference shows zero offset by a two-colour light going dark; give MOD PITCH a ring or pointer light that does the same.
- SYNC HARD restarts the modulation waveform; SOFT is a phase-locked loop that settles to a simple division of the main frequency. SYNC TO NOTE uses note-on events as the reference: restart phase on each note-on. SOFT with NOTE is undefined in the docs; proposed: treat it as HARD.
- NOTES: a note overrides the MAIN PITCH knob. On the reference, enabling MIDI fine tuning additionally disables that oscillator's pitch knob, FM input and CV input; SpaceLab should not copy that restriction unless wanted.
- SUPERSEDED 2026-12-28 (SHAPE is triangle, square, saw on the exact core; the principal oscillator is the 259's circuit) - CB-SPMP mapping: sine for both cores; the sine-to-square-to-pulse sweep of SHAPE is a crossfade from sine into the pulse shape followed by width reduction; hard sync and FM are native. New work needed: the SOFT phase-locked loop and HIGH ORDER.
- SUPERSEDED 2026-12-28 - Timbre stage: reuse the CB-SPMP folder. TIMBRE = drive into the folder, SYMMETRY = DC bias before the folder (block DC after it). HIGH ORDER = crossfade from the folded wave toward a band-limited spike locked to the main phase, normalised for loudness. It is not a high-pass filter, though it can sound like one. This is our own algorithm, not a circuit copy.
- Modulated fold drive and bias at audio rate create wide spectra, so the folder needs the same alias suppression under modulation as the oscillator. The reference does its timbre processing in analog, hence without wavetable aliasing.
- MOD CV OUT is DC coupled and should carry the shaped waveform, so LOW range works as an LFO; keep the audio outputs DC-free.
- Pitch CV standard should follow the SpaceLab-wide volts-per-octave choice; TRIM multiplies that scale (suggest about +/-5 percent).
- SUPERSEDED 2026-12-28 AS A TARGET (measured from the 261e; the 259's level moves with TIMBRE and nothing compensates it) - MEASURED FROM A PUBLIC RECORDING - timbre sweep: output level stays within 2.2 dB (-7.2 to -5.0 dBFS RMS) from no fold to full fold. Version 1 target: HELIX level within +/-1.5 dB across TIMBRE.
- SUPERSEDED 2026-12-28 AS A TARGET (measured from the 261e; the 259's folder misses it by about 6 dB, and the test that held HELIX to it is retired) - MEASURED FROM A PUBLIC RECORDING - full fold at 54-57 Hz, the same spectrum on four passes: fundamental -15 to -16 dB; harmonics 2-8 at -7 to -12 dB; harmonics 9-20 at -16 to -25 dB. Version 1 target for the CB-SPMP folder at TIMBRE = 1: fundamental at least 13 dB below the total, harmonics 2-8 within 6 dB of each other, energy still within 25 dB at harmonic 20.
- SUPERSEDED 2026-12-28 AS A TARGET (measured from the 261e; SHAPE is now triangle, square, saw) - MEASURED FROM A PUBLIC RECORDING - modulation oscillator shape: one end is near sine (harmonic 3 at -25 dB); the middle is an odd-harmonic square with even harmonics below -45 dB and odd harmonics falling as about 1/n^1.17 (h3 -11, h5 -16, h7 -20, h9 -23, h11 -25 dB; an ideal square gives -9.5, -14, -17, -19, -21); past that, even harmonics rise to -6 dB, which is a narrowing rectangle. Confirms SHAPE = sine -> square -> narrow pulse. Version 1 default: the square's edges are softened to match the 1/n^1.17 slope (constant HELIX_SHAPE_EDGE).
- MEASURED FROM A PUBLIC RECORDING, PROVENANCE UNCERTAIN - the plain sine carries a third harmonic at -19 to -26 dB and a second at -34 to -50 dB at every pitch from 48 to 886 Hz. The recording chain included a vactrol gate, which may be the cause. Version 1: HELIX's sine stays pure; a constant HELIX_SINE_H3 (default 0) is reserved. (2026-12-28: the sine now carries the 259 unit's measured 5% of second harmonic, `SINE_H2` in `src/b259.blood`, and no third.)
- OBSERVED - the timbre-sweep clip never returns to a pure sine: at its lowest point the second harmonic sits at -9 dB, so symmetry or order was probably not at zero. The fold-versus-knob law therefore cannot be fitted from this clip.
- SETTLED 2026-12-23 - HELIX follows any of note buses A to D through its BUS button, A by default, as PRISM does. A lamp beside MOD PITCH goes dark at zero offset in TRACK.

### Open questions

- The official guide does not list jacks. The four audio outputs (sine and processed per oscillator) come from an owner's forum post, and the control output from a dealer listing.
- Order of the symmetry, fold and high-order stages is not documented in the sources used.
- No SYM CV or ORDER CV amount control was found; the guide credits all three shapers with magnitude and direction in one sentence but gives symmetry and order only an offset in another. Verify on the public product photo.
- Fine-tune spans, TRIM span, index units, CV sensitivity and output levels are unpublished for this module.
- Which division ratios soft sync locks to, and what soft means with note-on sync, are not stated.
- No document found describes a sync or phase-lock input jack, so none is included.
- Whether MIDI notes drive both oscillators or only the main one (with the modulation oscillator following in TRACK) is unclear.
- Left out on purpose: preset storage and remote-enable button, bus-ID switches, bus display and the pot-calibration procedure. The two-colour tracking light has no element type in this layout format and must be added by the renderer.

### Sources

- {'title': "Buchla 200e User's Guide v2.2 (261e section)", 'url': 'https://buchla.com/guides/200e_Users_Guide_2.2.pdf', 'used_for': 'Primary: ranges, tracking, sync types, waveshape, targets, timbre CVs, stretch tuning, MIDI. Read through WebFetch summaries'}
- {'title': "Buchla 200e User's Guide v1.2 (261e section)", 'url': 'https://buchla.com/guides/200e_Users_Guide_v1.2.pdf', 'used_for': 'Cross-check of v2.2'}
- {'title': 'Buchla 261e product page', 'url': 'https://buchla.com/product/261e/', 'used_for': 'Voltage-controlled pitch, amplitude, timbre; analog timbre processing; sync and tracking'}
- {'title': 'SchneidersLaden 261e listing', 'url': 'https://schneidersladen.de/en/buchla-u.s.a.-261e-complex-waveform-generator', 'used_for': 'LOW/HIGH/TRACK switch, attenuator types, index CV, mod CV and audio outputs'}
- {'title': 'electro-music forum: 261e topic', 'url': 'https://electro-music.org/forum/topic-20126.html', 'used_for': 'Owner reports: fine knobs, sine and processed outputs, shared index, amplitude null, linear FM'}
- {'title': 'electro-music forum: 261e post', 'url': 'https://electro-music.org/forum/post-314252.html', 'used_for': 'FM always uses the sine; trims usable for stretch tuning'}
- {'title': 'djjondent 261e notes', 'url': 'https://djjondent.blogspot.com/2019/08/buchla-261e-notes.html', 'used_for': 'Effect of timbre, symmetry, high order; sine at zero settings'}
- {'title': 'VCV community: 261e components', 'url': 'https://community.vcvrack.com/t/buchla-261e-whence-components-vco-shaper-folder-consists-off/22445', 'used_for': 'Functional description of the three timbre parameters'}
- {'title': 'synth.market 261e listing', 'url': 'https://synth.market/en/catalogue/buchla/261e_complex_waveform_generator/', 'used_for': 'Cross-check of targets and depth CV'}
- {'title': 'Matrixsynth: 259 and 261e', 'url': 'https://www.matrixsynth.com/2007/05/buchla-259-and-261e.html', 'used_for': 'Character of the modulation waveshape sweep'}
- {'title': 'Softube Buchla 259e manual', 'url': 'https://cdn.softube.com/user-manuals/Buchla-259e', 'used_for': 'Proxy only: fine-tune spans and sync-mode cycle of the sibling module'}
- {'title': 'Sound On Sound 200e review, part 2', 'url': 'https://www.soundonsound.com/reviews/buchla-200e-part-2', 'used_for': 'Checked; covers only the sibling 259e'}
- http://www.rewiremusic.com/Audio/Demos/Buchla/ (REwire, 2007; five 261e clips, 320 kbps MP3, recorded through a third-party vactrol gate; measured 2026-12-23 by FFT of 16384-sample frames, levels in dB relative to the summed harmonics)

## PRISM

Dual oscillator with twin morphing waveshapers

Reference for function: 259e. Panel width: one unit.

### Controls, inputs and outputs

| Label | Function | Range |
| --- | --- | --- |
| MOD PITCH | Coarse tuning of the modulator; under TRACK it becomes an interval offset against the main oscillator | LOW about 0.25-64 Hz; HIGH about 27.5-7040 Hz |
| MOD DEPTH | Base strength of the internal modulation sent to every enabled target | 0 to full |
| MOD FINE | Small tuning trim for the modulator | about +/-2 semitones |
| MOD FM | Level of the signal at MOD FM IN; reused as scan position when table A is a scan bank | 0 to full |
| MOD CV | Scales and optionally inverts pitch control from MOD CV IN | bipolar, -1 to +1 octave per volt, zero at centre |
| DEPTH CV | Scales and optionally inverts DEPTH IN before it is added to MOD DEPTH | bipolar, -1x to +1x, zero at centre |
| RANGE | Chooses slow, audio-rate or pitch-following operation of the modulator | LOW / HIGH / TRACK |
| SHAPE | Chooses the modulator's waveform | SAW / SQUARE / TRI |
| SOFT SYNC | Phase-locked loop pulls the modulator toward a ratio of the main oscillator; exclusive with the other sync buttons | on / off |
| HARD SYNC | Main oscillator cycles restart the modulator's waveform; exclusive with the other sync buttons | on / off |
| NOTE SYNC | Incoming notes restart the modulator; exclusive with the other sync buttons and needs NOTES on | on / off |
| TO PITCH | Routes the modulator to main oscillator pitch | on / off, combines freely |
| TO MORPH | Routes the modulator to the table crossfade | on / off, combines freely |
| TO WARP | Routes the modulator to the shaper drive | on / off, combines freely |
| PITCH | Coarse tuning of the main oscillator; with NOTES on it offsets the played note | about 27.5-7040 Hz |
| MORPH | Crossfade position between table A and table B | fully left = A only, centre = equal, fully right = B only |
| WARP | Drive level of the sine into both shaping tables; sets scan window width when a scan bank is in use | 0 to full |
| FINE | Small tuning trim for the main oscillator | about +/-1.5 semitones |
| FM | Level of the signal at FM IN; reused as scan position when table B is a scan bank | 0 to full |
| CV | Scales and optionally inverts pitch control from CV IN | bipolar, -1 to +1 octave per volt, zero at centre |
| MORPH CV | Scales and optionally inverts MORPH IN | bipolar, -1x to +1x, zero at centre |
| WARP CV | Scales and optionally inverts WARP IN | bipolar, -1x to +1x, zero at centre |
| TABLE A | Steps the first shaping path through its eight choices, shown in the display | 1-5 shaping tables, 6-8 scan banks |
| TABLE B | Steps the second shaping path through its eight choices, shown in the display | 1-5 shaping tables, 6-8 scan banks |
| NOTES | Lets incoming notes and pitch bend set the main oscillator's pitch | on / off; bend about +/-1 octave in the software version |
| BUS | Steps through the internal note bus the module listens to, shown in the display | A / B / C / D |
| MOD FM IN | Audio-rate frequency modulation of the modulator; moves table A's scan position in scan mode | AC-coupled for FM, DC-coupled for scanning (about 0-5.9 V in the software version) |
| MOD CV IN | Pitch control for the modulator, through MOD CV | 1 V/octave at full setting |
| DEPTH IN | External control of internal modulation strength, through DEPTH CV | not documented in volts |
| FM IN | Audio-rate frequency modulation of the main oscillator; moves table B's scan position in scan mode | AC-coupled for FM, DC-coupled for scanning (about 0-5.9 V in the software version) |
| CV IN | Pitch control for the main oscillator, through CV | 1 V/octave at full setting |
| MORPH IN | External control of the table crossfade, through MORPH CV | not documented in volts |
| WARP IN | External control of shaper drive, through WARP CV | not documented in volts |
| MOD OUT | Modulator waveform as an audio-level signal | AC-coupled |
| MOD CV OUT | Modulator waveform as a DC-coupled control signal | about 0-8.6 V in the software version |
| OUT 1 | Main oscillator after shaping and crossfade | AC-coupled audio |
| OUT 2 | Second copy of the signal on OUT 1 | AC-coupled audio |

### Behaviour notes for DSP

- Signal flow: exact-phase sine -> warp gain -> table A shaper and table B shaper in parallel -> morph crossfade -> DC blocker -> OUT 1 and OUT 2 (identical).
- Tables are transfer functions: the sine value, scaled by warp, is the lookup index. They are not single-cycle waves read by phase, so warp changes brightness and fold count continuously.
- Table 1 on both sides is linear, so warp does not change its harmonic content. Tables 2-5 differ between A and B and grow more complex. Generate them as SpaceLab originals, e.g. Chebyshev sums, sine folds and smooth folds; the wave folding the user recalls in CB-SPMP could serve here if confirmed in that crate.
- Choices 6-8 are scan banks: noisy, discontinuous material with silent stretches. Fill them from a seeded SpaceLab generator and never from program memory or reference data. Store the seed with the patch; a new seed gives the reference's boot-to-boot variation.
- In scan mode the FM knob and FM input of one oscillator stop acting as FM: MOD FM and MOD FM IN position table A's window, FM and FM IN position table B's window, and warp sets window width. The display should flag this.
- morph = clamp(MORPH + MORPH_IN*MORPH_CV + [TO MORPH]*depth*mod, 0, 1); warp uses the same form. depth = clamp(MOD_DEPTH + DEPTH_IN*DEPTH_CV, 0, 1). The clamps and summing order are SpaceLab choices.
- Any subset of the three targets may be active, including none; all share one depth.
- Main pitch sums coarse, fine, note, CV and enabled modulator pitch in octaves; FM IN is a separate path. Linear thru-zero FM is a SpaceLab choice, as the documents do not name the FM law.
- TRACK: the modulator follows main oscillator pitch, with MOD PITCH as an offset that is zero at its centre (440 Hz) mark. Show flat, in-tune or sharp by the knob; in LOW show the cycle's polarity there.
- Sync acts on the modulator, with the main oscillator or notes as master. SOFT is a PLL that settles on a frequency ratio; HARD resets phase and needs band-limited discontinuity correction. All three buttons off means free running.
- Reviewers describe audible aliasing on bright settings as part of the character. Default to anti-aliased shaping, such as antiderivative anti-aliasing or oversampling.
- Patching outputs back to the module's own inputs is expected. SETTLED 2026-12-28: a ring through FM, MORPH or WARP has no delay ("Loops between modules"); through any other input it waits one tick.
- SETTLED 2026-12-23 - Per voice. Alias-free by design; a published review notes the reference's complex waves alias audibly at high pitch, and SpaceLab does not reproduce that.

### Open questions

- Preset storage, remote enable, rear bus switches and the calibration routine are left out as hardware plumbing; NOTES and BUS cover the musical part.
- The jack list and exact CV scaling rest mainly on the software version's manual, which states that its levels were adapted for its host. Hardware voltages for DEPTH, MORPH and WARP inputs were not found.
- Sources disagree on note sync: the guide describes note-on messages, while the magazine review says MIDI clock. This design uses note-on.
- One documentation page places the strongest morph and warp effect fully left; the software manual gives left = first table, right = second. This design follows the latter, with warp rising clockwise.
- Early hardware revisions had ordinary tables in positions 6-8 instead of memory banks. This design follows the later behaviour.
- The FM law, the soft-sync ratios and capture range, and the table curves are not published in the pages read.

### Sources

- {'title': "200e User's Guide v1.2", 'url': 'https://buchla.com/guides/200e_Users_Guide_v1.2.pdf', 'used_for': 'Ranges, sync types, table selection, scan banks, note bus, revision notes'}
- {'title': '259e documentation page', 'url': 'https://buchlausa.github.io/buchla_doc/docs/200e/259e', 'used_for': 'Sync behaviour, bus options, tracking reference point'}
- {'title': '259e control description page', 'url': 'https://buchlausa.github.io/buchla_doc/docs/200e/259e-md', 'used_for': 'Control inventory, range and shape options'}
- {'title': 'Softube Buchla 259e manual', 'url': 'https://cdn.softube.com/user-manuals/Buchla-259e', 'used_for': 'Knob and jack detail, CV scaling, coupling, output levels'}
- {'title': 'Sound On Sound, Buchla 200e Part 2', 'url': 'https://www.soundonsound.com/reviews/buchla-200e-part-2', 'used_for': 'Independent check on structure, outputs and sound character'}
- {'title': '259e product page', 'url': 'https://buchla.com/product/259e/', 'used_for': 'Feature overview'}

## FLUX

Noise, dual random voltage, dual band-pass filter

Reference for function: 267e. Panel width: one unit.

### Controls, inputs and outputs

| Label | Function | Range |
| --- | --- | --- |
| LOW | Noise weighted towards low frequencies (integrated white). | about -3 dB/oct |
| FLAT | Noise with the same energy in every octave; also the default signal for the filters. | 0 dB/oct, measured per octave |
| HIGH | White noise, which sounds weighted towards high frequencies. | about +3 dB/oct, measured per octave |
| RATE A | How quickly random voltage A tends to wander (its bandwidth). | about 0.05 to 50 Hz |
| RANDOM A | Balance between the voltage at CV IN A (minimum) and the internal random voltage (maximum). | 0 to 1; minimum leaves the external voltage unaltered |
| RATE CV A | Voltage control of RATE A. | scaling not documented |
| CV IN A | External voltage to pass through or randomize by the amount set with RANDOM A. | not documented |
| SAMPLE A | A pulse here captures a new value for HOLD A. | pulse; threshold not documented |
| MIX A | Continuous result of blending CV IN A with random voltage A. | not documented |
| HOLD A | Last captured value, constant until the next pulse. | not documented |
| RATE B | How quickly random voltage B tends to wander (its bandwidth). | about 0.05 to 50 Hz |
| RANDOM B | Balance between the voltage at CV IN B (minimum) and the internal random voltage (maximum). | 0 to 1; minimum leaves the external voltage unaltered |
| RATE CV B | Voltage control of RATE B. | scaling not documented |
| CV IN B | External voltage to pass through or randomize by the amount set with RANDOM B. | not documented |
| SAMPLE B | A pulse here captures a new value for HOLD B. | pulse; threshold not documented |
| MIX B | Continuous result of blending CV IN B with random voltage B. | not documented |
| HOLD B | Last captured value, constant until the next pulse. | not documented |
| FREQ A | Centre frequency of band-pass filter A. | 31 Hz to 4 kHz |
| WIDTH A | Passband width of filter A. Clockwise is narrower, as on the reference. | one semitone to a few octaves |
| DEPTH A | How strongly the MOD A signal acts on the selected destinations. | 0 to 1 |
| AM A | Toggle: MOD A acts on the level of filter A. | on / off, combinable |
| FM A | Toggle: MOD A acts on the centre frequency of filter A. | on / off, combinable |
| BWM A | Toggle: MOD A acts on the bandwidth of filter A. | on / off, combinable |
| IN A | Signal input of filter A; receives FLAT noise when unpatched. | audio or DC |
| FRQ CV A | Voltage control of FREQ A. | scaling not documented |
| WID CV A | Voltage control of WIDTH A. | scaling not documented |
| DEP CV A | Voltage control of DEPTH A. | scaling not documented |
| MOD A | Modulating signal for filter A, up to audio rate. | not documented |
| OUT A | Output of filter A. The two filters are not summed internally. | not documented |
| FREQ B | Centre frequency of band-pass filter B. | 31 Hz to 4 kHz |
| WIDTH B | Passband width of filter B. Clockwise is narrower, as on the reference. | one semitone to a few octaves |
| DEPTH B | How strongly the MOD B signal acts on the selected destinations. | 0 to 1 |
| AM B | Toggle: MOD B acts on the level of filter B. | on / off, combinable |
| FM B | Toggle: MOD B acts on the centre frequency of filter B. | on / off, combinable |
| BWM B | Toggle: MOD B acts on the bandwidth of filter B. | on / off, combinable |
| IN B | Signal input of filter B; when unpatched follows filter A's input, so it is FLAT noise if both are unpatched. | audio or DC |
| FRQ CV B | Voltage control of FREQ B. | scaling not documented |
| WID CV B | Voltage control of WIDTH B. | scaling not documented |
| DEP CV B | Voltage control of DEPTH B. | scaling not documented |
| MOD B | Modulating signal for filter B, up to audio rate. | not documented |
| OUT B | Output of filter B. The two filters are not summed internally. | not documented |

### Behaviour notes for DSP

- Documented structure: a noise source, two independent random channels, two independent band-pass filters. Items marked CHOICE are SpaceLab proposals, not documented facts.
- Noise: generate white; FLAT = pink filter (-3 dB/oct power density); LOW = brown (-6 dB/oct power density). The documented -3/0/+3 dB figures are energy per octave, not power density. CHOICE: match the three RMS levels and block DC on LOW.
- Random: band-limited random voltage, bandwidth exponential from 0.05 to 50 Hz (three decades), RATE CV summed in the exponential domain. CHOICE: low-pass filtered noise with level compensated for bandwidth, soft-limited to the control-voltage range, independent seeds per channel.
- MIX = (1 - RANDOM) * CV IN + RANDOM * random. CHOICE: linear crossfade; an unpatched CV IN reads as zero.
- HOLD captures on the rising edge at SAMPLE. CHOICE: capture the MIX signal, so RANDOM at minimum makes a plain sample-and-hold of CV IN and RANDOM at maximum gives stored random values.
- Correlation needs no separate control: RATE slow against the pulse interval gives neighbouring values that resemble each other; RATE fast gives unrelated values. RATE CV therefore also voltage-controls correlation of HOLD.
- Filter FREQ: exponential, 31 Hz to 4 kHz (about 7 octaves). f = 31 * 2^(7*knob + cv + fm). CHOICE: clamp modulated frequency to about 16 Hz to 0.45 of the internal sample rate, not to the knob range.
- Filter WIDTH: map to octaves of -3 dB bandwidth BW, exponential from 1/12 to 3 (3 is a CHOICE for 'a few'). Q = 1 / (2^(BW/2) - 2^(-BW/2)): about 17.3 at a semitone and 0.40 at 3 octaves.
- EXCO mapping (from the brief; its API was not inspected): use the band-pass mix, cutoff = FREQ, resonance solved from Q and pole count. Calibrate by measuring the -3 dB width, since the relation differs between 2 and 4 poles. Compensate cutoff if the band-pass peak shifts with resonance, and compensate gain so narrow settings neither vanish nor jump. Keep maximum resonance below self-oscillation. CHOICE: start with the 2-pole band-pass; Q below 0.5 has real poles, so check that EXCO's resonance range reaches it or cascade high-pass and low-pass mixes.
- Modulation: m = MOD * clamp(DEPTH + DEP CV, 0, 1). AM multiplies filter output by (1 + m); FM adds m in octaves to FREQ; BWM adds m to the width in its exponential domain. All enabled destinations receive m together; with none lit MOD has no effect. Laws and maximum excursions are CHOICES. Run all three at audio rate.
- Input defaults: IN A unpatched = FLAT noise; IN B unpatched = whatever feeds filter A. This gives noise in both when nothing is patched and one source through two bands when only IN A is patched.
- Outputs may be patched to several inputs, so the reference's doubled flat-noise and filter outputs are single jacks here.
- The 266e's skew, degree, chaos and quantized-state functions are documented for the 266e only and are not part of this module. RANDOM is the nearest equivalent of the 266e's degree.
- SETTLED 2026-12-23 - WIDTH narrows clockwise. The doubled outputs of the reference are single jacks here, because SpaceLab plugs stack.

### Open questions

- Whether HOLD captures the raw random voltage or the blended MIX signal: MIX was chosen.
- The guide describes both filter inputs as defaulting to flat noise; the public product photo suggests input B follows input A. The latter was chosen; it agrees with the guide when nothing is patched.
- The guide allows any combination of modulation types, while a retailer describes one of three. Three independent toggles cover both.
- The guide describes the passband as varying inversely with the bandwidth setting, so the reference appears to narrow as the control rises. SpaceLab uses clockwise = wider to match the WIDTH label; flip it if strict familiarity matters.
- Not published: voltage scaling of the CV inputs, output levels, pulse threshold, filter slope, resonance limit, modulation laws, random distribution.
- Duplicate flat-noise and filter output jacks were merged on the assumption that a SpaceLab output accepts several cables; add second jacks if not.
- Preset-manager storage and the remote-enable control are left out; the plugin host's presets replace them.

### Sources

- {'title': "200e User's Guide v1.2 (manufacturer)", 'url': 'https://buchla.com/guides/200e_Users_Guide_v1.2.pdf', 'used_for': '267e functions, ranges, input default, modulation routing; 266e comparison'}
- {'title': "200e User's Guide v2.2 (manufacturer)", 'url': 'https://buchla.com/guides/200e_Users_Guide_2.2.pdf', 'used_for': 'cross-check of the 267e and 266e text'}
- {'title': '267e product page (manufacturer)', 'url': 'https://buchla.com/?p=497', 'used_for': 'three dedicated noise outputs, random bandwidth, voltage-controlled filter parameters'}
- {'title': '266e product page (manufacturer)', 'url': 'https://buchla.com/product/266e/', 'used_for': 'which functions belong to the 266e only'}
- {'title': 'KMR Audio 267e retail page', 'url': 'https://kmraudio.com/products/buchla-267e-uncertainty-source', 'used_for': 'independent description, and the public product photo for the inventory of jacks and controls (function only, no layout taken)'}
- {'title': 'ModularGrid 267e entry', 'url': 'https://www.modulargrid.net/u/modules/view/622', 'used_for': 'cross-check: no summing or morphing between filters'}
- {'title': 'JonDent 266e notes', 'url': 'https://djjondent.blogspot.com/2019/06/r3.html', 'used_for': '266e only: independent account of rate range and sample-and-hold use'}

## SIDEBAND

Frequency shifter and balanced modulator

Reference for function: 285e. Panel width: one unit.

### Controls, inputs and outputs

| Label | Function | Range |
| --- | --- | --- |
| SHIFT | Shifter: frequency of the internal reference, which is the number of Hz every partial is moved by. Inactive when REF SOURCE is EXT. | 1 Hz to 1 kHz (logarithmic taper is our choice) |
| CV AMT | Shifter: attenuverter for the SHIFT CV jack; centre is off, left inverts. | -1 to +1, zero at 0.5 |
| FM AMT | Shifter: depth of audio-rate modulation of the internal reference by the FM IN jack. | zero to maximum; maximum deviation not documented |
| REF SOURCE | Shifter: chooses the built-in sine or the REF IN jack as the reference. | INT / EXT |
| SIG IN | Shifter: programme signal to be shifted. | audio |
| REF IN | Shifter: external reference, heard only in EXT; may be a sine or any complex signal. | audio |
| SHIFT CV | Shifter: control voltage for the internal reference frequency, scaled by CV AMT. | scaling not documented |
| FM IN | Shifter: modulating signal for the internal reference, scaled by FM AMT. | audio |
| DOWN 1 | Shifter: lower sideband (signal minus reference). | audio |
| DOWN 2 | Shifter: second copy of the lower sideband output. | identical to DOWN 1 |
| UP 1 | Shifter: upper sideband (signal plus reference), available at the same time as DOWN. | audio |
| UP 2 | Shifter: second copy of the upper sideband output. | identical to UP 1 |
| CARRIER | Modulator: frequency of its own internal reference sine, separate from the shifter's. Inactive when CAR SOURCE is EXT. | 1 Hz to 1 kHz (logarithmic taper is our choice) |
| BLEND | Modulator: depth sweep heard at the BLEND outputs, from untouched input through amplitude modulation to full ring modulation. | 0 = dry, 1 = same as RING |
| CAR CV AMT | Modulator: attenuverter for the CAR CV jack. | -1 to +1, zero at 0.5 |
| CAR FM AMT | Modulator: depth of modulation of the internal reference by the CAR FM jack. | zero to maximum; maximum deviation not documented |
| BLEND AMT | Modulator: attenuverter for the BLEND CV jack. | -1 to +1, zero at 0.5 |
| CAR SOURCE | Modulator: chooses its internal sine or the CAR IN jack as the reference. | INT / EXT |
| MOD IN | Modulator: signal input; also the dry side of BLEND. | audio |
| CAR IN | Modulator: external reference, heard only in EXT; any waveform. | audio |
| CAR CV | Modulator: control voltage for the internal reference frequency, scaled by CAR CV AMT. | scaling not documented |
| CAR FM | Modulator: modulating signal for the internal reference, scaled by CAR FM AMT. | audio |
| BLEND CV | Modulator: control voltage added to the BLEND position, scaled by BLEND AMT. | scaling not documented |
| RING 1 | Modulator: fixed full ring modulation, unaffected by BLEND. | audio |
| RING 2 | Modulator: second copy of the ring output. | identical to RING 1 |
| BLEND 1 | Modulator: output that follows BLEND and its CV. | audio |
| BLEND 2 | Modulator: second copy of the blend output. | identical to BLEND 1 |

### Behaviour notes for DSP

- DOCUMENTED: two independent processors, each with its own signal input, internal sine reference, FM input, frequency CV and INT/EXT choice. They share no control.
- DOCUMENTED: both internal references cover about 1 Hz to 1 kHz. In EXT the internal oscillator, its frequency knob, CV and FM have no effect on the outputs.
- DOCUMENTED: UP and DOWN are simultaneous. A shift adds a constant number of Hz to each partial, so harmonic ratios are not preserved (this is not pitch transposition).
- MATHS, INT: let x be SIG IN, xh its Hilbert transform (cos becomes sin), phi the reference phase with dphi/dt = 2*pi*f(t). UP = x*cos(phi) - xh*sin(phi). DOWN = x*cos(phi) + xh*sin(phi). For x = cos(wt) these give cos(wt+phi) and cos(wt-phi).
- MATHS, EXT: with reference r and its Hilbert transform rh, UP = x*r - xh*rh and DOWN = x*r + xh*rh. Every pair of partials then yields only its sum in UP and only its difference in DOWN. Output level follows the level of r.
- CHECK: UP + DOWN = 2*x*r, so half their sum must equal ring modulation of the same phase-network-filtered signals; useful as a unit test.
- THROUGH ZERO: when the shift exceeds a partial's frequency, that partial passes 0 Hz in DOWN and rises again with inverted phase (500 Hz shifted down by 700 Hz is heard at 200 Hz). Do not clamp.
- MATHS, modulator: RING = x*r. BLEND output = x*((1-b) + b*r) with b = clamp(BLEND + a*cv, 0, 1), a the bipolar BLEND AMT. b=0 is dry, b=0.5 is full-depth AM at half level, b=1 equals RING. The endpoints and the AM region are documented; this exact linear law is our choice.
- SUGGESTED frequency law: f = 1 Hz * 1000^knob, with CV added in the exponent and FM added linearly in Hz, allowed to go negative (through-zero). At negative f, UP and DOWN exchange roles.
- SUGGESTED continuous-time shifter: approximate the Hilbert pair with two parallel chains of first-order all-pass sections, 90 degrees apart over roughly 20 Hz to 20 kHz. Each section is a linear ODE, so its state can be advanced exactly for a polynomial input segment (polynomial plus exponential terms), then refitted to the tick polynomial. In EXT run the reference through an identical pair, so both have matching phase treatment. In INT take sin and cos directly from the phase.
- EVENTS: an ideal Hilbert transform has a logarithmic singularity at a step, but an all-pass chain passes a step as a finite step. Input jump events therefore stay at their exact time in UP and DOWN, with size dx*(cx*cos(phi) -/+ sx*sin(phi)) at the event time, where cx and sx are the high-frequency gains (+1 or -1) of the two chains. In the modulator the RING jump is r*dx + x*dr + dx*dr. Derivative jumps follow the product rule.
- PRODUCTS: multiplying degree m and n polynomials gives degree m+n, so refit after each product or carry the higher degree. Sum frequencies can exceed the audible band; band-limit when converting to samples.
- DC: the phase network cannot separate sidebands at or near DC, so DC on SIG IN would leak the reference to UP and DOWN. Suggest removing DC inside the shifter only. Keep the modulator DC-coupled, so a steady voltage on CAR IN acts as a gain control for MOD IN.
- An ideal multiplier is silent when either input is silent. No carrier-leak emulation or squelch is documented, so none is specified.
- The two copies of each output carry the same signal; compute once. A shift of a few Hz with DOWN and UP sent to opposite sides gives a wide, moving stereo image.
- SETTLED 2026-12-23 - Per voice.

### Open questions

- Frequency CV scaling and maximum FM deviation are not published; choose to match other SpaceLab oscillators.
- Whether the 285e internal references run through zero under FM is not stated. A review says so of the older 285; we suggest through-zero.
- The exact BLEND curve and level compensation are not published; a linear law is proposed.
- Sideband rejection, usable input bandwidth, carrier leakage and DC coupling are not published.
- The guide gives the internal range as 1 Hz to 1 kHz; the related 285t manual gives 0 to 1 kHz. We follow the guide.
- One retailer implies both sections share an internal generator; the guide, another retailer and the panel photograph indicate two independent ones. We use two.
- Behaviour of an unpatched EXT reference (silence or a normalled source) is not documented; silence assumed.
- Left out: remote enable, its indicator, preset storage and firmware-selection functions.

### Sources

- {'title': "200e User's Guide v1.2 (manufacturer)", 'url': 'https://buchla.com/guides/200e_Users_Guide_v1.2.pdf', 'used_for': 'Two processors, reference ranges, FM, external reference, voltage-controlled panning output'}
- {'title': '285e product page (manufacturer)', 'url': 'https://buchla.com/product/285e/', 'used_for': 'Simultaneous up/down outputs, INT/EXT reference, separate ring output, independence of sections'}
- {'title': 'KMR Audio 285e retail page', 'url': 'https://www.kmraudio.com/products/buchla-285e-frequency-shifter', 'used_for': 'Published product photograph, read only as an inventory of controls, jacks and switches; no layout reproduced'}
- {'title': '285t manual (Tiptop Audio, licensed Eurorack version)', 'url': 'https://analoguehaven.com/tiptop-audio/285t/manual.pdf', 'used_for': 'Sweep from dry through AM to ring, attenuverters, paired outputs, CV and FM acting on INT only. Related module, not the 285e itself'}
- {'title': 'SchneidersLaden 285e page', 'url': 'https://schneidersladen.de/en/buchla-u.s.a.-285e-frequency-shifter-balanced-modulator', 'used_for': 'Independent confirmation of separate internal oscillators, CV/FM and the depth sweep'}
- {'title': 'Perfect Circuit: Frequency Shifters', 'url': 'https://www.perfectcircuit.com/signal/frequency-shifters', 'used_for': 'Single-sideband principle, through-zero behaviour, original 285 having a through-zero reference'}

## APERTURE

Four gates for loudness, tone, or both

Reference for function: 292e. Panel width: one unit.

### Controls, inputs and outputs

| Label | Function | Range |
| --- | --- | --- |
| IN A | Signal to be shaped by gate A. | not documented |
| IN B | Signal to be shaped by gate B. | not documented |
| IN C | Signal to be shaped by gate C. | not documented |
| IN D | Signal to be shaped by gate D. | not documented |
| CV A | Opens and closes gate A; normally fed by an envelope. Works together with LEVEL A. | gain -120 dB to +3 dB; input voltage span for that range is not stated |
| CV B | Opens and closes gate B; normally fed by an envelope. Works together with LEVEL B. | gain -120 dB to +3 dB; input voltage span for that range is not stated |
| CV C | Opens and closes gate C; normally fed by an envelope. Works together with LEVEL C. | gain -120 dB to +3 dB; input voltage span for that range is not stated |
| CV D | Opens and closes gate D; normally fed by an envelope. Works together with LEVEL D. | gain -120 dB to +3 dB; input voltage span for that range is not stated |
| VEL A | Second gain control for gate A, meant for a playing-force voltage. Has no influence while nothing is plugged in. | not documented |
| VEL B | Second gain control for gate B, meant for a playing-force voltage. Has no influence while nothing is plugged in. | not documented |
| VEL C | Second gain control for gate C, meant for a playing-force voltage. Has no influence while nothing is plugged in. | not documented |
| VEL D | Second gain control for gate D, meant for a playing-force voltage. Has no influence while nothing is plugged in. | not documented |
| NOTE VEL | Feeds incoming note velocity to the four gates without cables: note buses A-D drive gates A-D. Stands in for the reference's internal-bus link, which there is tied to its remote-enable and module-ID settings. | on / off |
| LEVEL A | Standing opening of gate A: sets how far it is open before any CV arrives. Fully down leaves the gate to CV alone. | closed to fully open; knob taper not documented |
| LEVEL B | Standing opening of gate B: sets how far it is open before any CV arrives. Fully down leaves the gate to CV alone. | closed to fully open; knob taper not documented |
| LEVEL C | Standing opening of gate C: sets how far it is open before any CV arrives. Fully down leaves the gate to CV alone. | closed to fully open; knob taper not documented |
| LEVEL D | Standing opening of gate D: sets how far it is open before any CV arrives. Fully down leaves the gate to CV alone. | closed to fully open; knob taper not documented |
| MODE A | Chooses what gate A changes: loudness only (AMP), brightness only (LPF), or loudness and brightness together (BOTH). | AMP / BOTH / LPF |
| MODE B | Chooses what gate B changes: loudness only (AMP), brightness only (LPF), or loudness and brightness together (BOTH). | AMP / BOTH / LPF |
| MODE C | Chooses what gate C changes: loudness only (AMP), brightness only (LPF), or loudness and brightness together (BOTH). | AMP / BOTH / LPF |
| MODE D | Chooses what gate D changes: loudness only (AMP), brightness only (LPF), or loudness and brightness together (BOTH). | AMP / BOTH / LPF |
| OUT A | Result of gate A alone. | not documented |
| OUT B | Result of gate B alone. | not documented |
| OUT C | Result of gate C alone. | not documented |
| OUT D | Result of gate D alone. | not documented |
| MIX | Sum of the four gate results on one jack. | summing gain not documented |

### Behaviour notes for DSP

- DOCUMENTED: four independent channels, each IN -> gate -> OUT, plus a MIX of the four outputs. Per channel: signal in, CV in, offset/initial-gain knob, velocity in, signal out.
- DOCUMENTED: CV moves channel gain between -120 dB and +3 dB, so a fully open gate has slight boost. The guide gives neither the curve nor the voltage that reaches full gain.
- DOCUMENTED: three modes: amplifier, low-pass filter, or combined, where the spectrum darkens as gain falls. There are no cutoff or resonance knobs; the same control signal drives cutoff.
- DOCUMENTED: velocity gives extra control over gain and is neutral when unpatched. The combining arithmetic is not published.
- DOCUMENTED: in the reference system the internal bus can deliver MIDI note-on velocity to channels A-D from buses A-D.
- OBSERVED: a Sound On Sound test of an envelope through the gate in amplifier mode fell to near zero in about 15 ms, then took roughly 140 ms more to settle; the reviewer attributed the tail to the gate. The maker's page for the two-channel equivalent (292h) calls its gates vactrol-based.
- PROPOSED control law: with CV, LEVEL and VEL normalised to 0..1, target = clamp(LEVEL + CV * v, 0, 1). v = 1 when neither VEL nor NOTE VEL is active; otherwise v = the velocity value. A patched VEL jack overrides NOTE VEL on that channel. Scaling rather than adding stops a held velocity voltage from keeping the gate open between notes. LEVEL is not scaled by velocity. Clamp negative CV at zero.
- PROPOSED response stage: one per channel, after the sum and before any mapping, identical in all modes. Rise about 5 ms; fall in two parts, a fast drop near 15 ms followed by a low-level tail near 140 ms. The fall figures come from the single review measurement; the rise figure is a design choice. Audio-rate CV is accepted but smoothed by this stage.
- PROPOSED gain map: linear amplitude, g = 1.4125 * c (c = response-stage output; 1.4125 = +3 dB), with a floor of 1e-6 (-120 dB). Unity falls near c = 0.71. Tune the taper by ear.
- PROPOSED cutoff map: exponential, about 20 Hz at c = 0 to 20 kHz at c = 1, resonance at zero. Start with two EXCO low-pass poles and compare one to four; the reference slope is not published.
- PROPOSED mode routing on EXCO: AMP = filter bypassed or tapped at its input, VCA follows g. LPF = cutoff follows c, VCA held at fixed gain, so some lows may leak when closed. BOTH = cutoff and VCA both follow c.
- EXCO: its README describes one to four poles whose types are fixed when a voice is built, and a saturating Vca stage after the filter with a ramped target level. Change modes by altering tap, cutoff and VCA targets, or crossfade about 10 ms; do not rebuild the voice while sounding. Its published cutoff tests span 20 Hz to 20 kHz.
- PROPOSED mix: always the sum of all four post-gate signals, whether or not individual outputs are patched, scaled by 0.5 for headroom.
- Any jack accepts audio or DC. In LPF mode DC passes the filter; keep the path DC-coupled in every mode.
- Panel columns run A, B, C, D from left to right on every four-item row. Default LEVEL 0 keeps an unpatched module silent.
- MEASURED IN A PUBLISHED REVIEW (Sound On Sound, 200e part 2) - the gate opens fast and closes with a slow tail: after the driving contour reached zero in about 15 ms, the audio took about 140 ms more to settle. Version 1 default: attack time constant 1 ms; release time constant 30 ms (about 140 ms to settle within 1%), applied to gain in AMP, to gain and cutoff together in BOTH, and to cutoff in LPF. Named constants APERTURE_ATTACK_TC and APERTURE_RELEASE_TC.
- PROPOSED 2026-12-30 - BOTH steps one pole, LPF two. The maker says the 292e works as the original 292. In the 292C circuit (Parker and D'Angelo, DAFx-13: C1 1 nF, C2 220 pF, C3 4.7 nF in the low-pass mode only) BOTH has two poles a factor of twenty apart, 75.2e6 / R and 1.53e9 / R hertz, so within the audio band it falls by 6 dB an octave. The upper pole and the low-pass mode's small resonance are not modelled.
- SETTLED 2026-12-23 - Per voice. Teal lamps at the four outputs show gate opening. One output jack per channel, because plugs stack.

### Open questions

- How velocity combines with CV and the knob (sum, product or separate gain stage) is unspecified; the product rule here is our decision.
- The official guide mentions the mode switch without saying whether it is one per channel. The 292h page, KMR and the 292t material all indicate one per channel, which is what we use.
- Not published: gain curve, CV voltage for full gain, cutoff range, filter slope, attack and release times.
- Whether patching an individual output removes that channel from the mix is not stated, nor is the mix gain.
- KMR reports two parallel outputs per channel. We show one, assuming a SpaceLab output can feed several cables; if not, add a second OUT row (+50 px, still within budget).
- NOTE VEL needs a system-wide note bus A-D. If SpaceLab has none, drop the button and patch VEL from the note-input module.
- Left out as hardware plumbing: remote-enable switch and LED, module ID, preset-card storage. Plugin state saves every knob and switch.

### Sources

- {'title': "200e User's Guide v1.2", 'url': 'https://buchla.com/guides/200e_Users_Guide_v1.2.pdf', 'used_for': 'Channel structure, gain range, modes, velocity input, mix output, storage and bus behaviour'}
- {'title': '292e product page', 'url': 'https://buchla.com/product/292e/', 'used_for': 'Cross-check of channel structure, modes and gain range'}
- {'title': '292h product page', 'url': 'https://buchla.com/292h-dual-lowpass-gate', 'used_for': 'Mode choice per channel and vactrol basis, via the two-channel equivalent'}
- {'title': '225e online documentation', 'url': 'https://buchlausa.github.io/buchla_doc/docs/200e/225e', 'used_for': 'Velocity over internal buses A-D and its patched alternative'}
- {'title': 'Sound On Sound: Buchla 200e, part 2', 'url': 'https://www.soundonsound.com/reviews/buchla-200e-part-2', 'used_for': 'Initial-gain knob, absence of cutoff/resonance controls, release observation'}
- {'title': 'KMR Audio 292e listing', 'url': 'https://www.kmraudio.com/buchla-292e-quad-dynamics-manager-module.php', 'used_for': 'Mode per channel, duplicate channel outputs, summed output'}
- {'title': 'Tiptop 292t manual (related licensed module)', 'url': 'https://analoguehaven.com/tiptop-audio/292t/manual.pdf', 'used_for': 'Secondary: linear amplifier mode, knob as volume/offset, summed output'}
- {'title': 'Perfect Circuit 292t listing (related licensed module)', 'url': 'https://www.perfectcircuit.com/tiptop-buchla-292t.html', 'used_for': 'Secondary: independent mode per channel'}
- {'title': 'EXCO README', 'url': 'https://github.com/zerosize-audio/exco', 'used_for': 'Filter and VCA capabilities'}
- https://www.soundonsound.com/reviews/buchla-200e-part-2

## RELAY

Host notes, controllers, clock and presets

Reference for function: 225e. Panel width: one unit.

### Controls, inputs and outputs

| Label | Function | Range |
| --- | --- | --- |
| DISPLAY: NOTE BUSES | Readout of the note bus being edited, plus a temporary value readout for whichever NOTE BUSES or CONTROLLERS knob was touched last. | text |
| NOTE BUS | Chooses which of the eight note buses the other knobs in this section edit. It does not change routing; the chosen bus's three jacks are highlighted. | A-H, 8 steps |
| NOTE CHAN | MIDI channel the selected bus listens to. Several buses may listen to the same channel. OFF silences the bus. | OFF, 1-16 |
| MONO/POLY | Two-position stepped knob, set per bus. MONO: a new note replaces the held one. POLY: the bus joins the voice pool of its group (A-D or E-H) with other POLY buses on the same channel. | MONO, POLY; up to 4 voices per group; default MONO |
| XPOSE | Shifts the selected bus's incoming notes in semitones. | -24 to +24 semitones |
| FINE | Raises the selected bus's pitch in cents; 0 is A = 440 Hz. The last step (OSC) hands fine tuning to the oscillator's own knob. The reference applies this to buses A-D only; RELAY applies it to all eight. | 0-99 cents, OSC |
| VEL CURVE | Shape applied to velocity on the selected bus; falling shapes allow crossfades between two buses. The set of shapes is our own because the public guide does not name them. | LINEAR (default), SOFT, HARD, FIXED, REV LINEAR, REV SOFT, REV HARD |
| BEND RANGE | Semitones added at full pitch bend. A SpaceLab addition: the reference folds bend into pitch for its internal buses but documents no range control. | 0-48 semitones, default 2 |
| PITCH A | Pitch voltage, bus A. | 1.2 V/oct, 0-10 V |
| VEL A | Velocity voltage, bus A, after its curve. | 0-10 V |
| GATE A | Note pulse and hold, bus A. | 10 V spike, 5 V hold |
| PITCH B | Pitch voltage, bus B. | 1.2 V/oct, 0-10 V |
| VEL B | Velocity voltage, bus B, after its curve. | 0-10 V |
| GATE B | Note pulse and hold, bus B. | 10 V spike, 5 V hold |
| PITCH C | Pitch voltage, bus C. | 1.2 V/oct, 0-10 V |
| VEL C | Velocity voltage, bus C, after its curve. | 0-10 V |
| GATE C | Note pulse and hold, bus C. | 10 V spike, 5 V hold |
| PITCH D | Pitch voltage, bus D. | 1.2 V/oct, 0-10 V |
| VEL D | Velocity voltage, bus D, after its curve. | 0-10 V |
| GATE D | Note pulse and hold, bus D. | 10 V spike, 5 V hold |
| PITCH E | Pitch voltage, bus E. | 1.2 V/oct, 0-10 V |
| VEL E | Velocity voltage, bus E, after its curve. | 0-10 V |
| GATE E | Note pulse and hold, bus E. | 10 V spike, 5 V hold |
| PITCH F | Pitch voltage, bus F. | 1.2 V/oct, 0-10 V |
| VEL F | Velocity voltage, bus F, after its curve. | 0-10 V |
| GATE F | Note pulse and hold, bus F. | 10 V spike, 5 V hold |
| PITCH G | Pitch voltage, bus G. | 1.2 V/oct, 0-10 V |
| VEL G | Velocity voltage, bus G, after its curve. | 0-10 V |
| GATE G | Note pulse and hold, bus G. | 10 V spike, 5 V hold |
| PITCH H | Pitch voltage, bus H. | 1.2 V/oct, 0-10 V |
| VEL H | Velocity voltage, bus H, after its curve. | 0-10 V |
| GATE H | Note pulse and hold, bus H. | 10 V spike, 5 V hold |
| CTRL BUS | Chooses which of the six controller buses the other knobs in this section edit. | 1-6 (reference J, K, L, M, N, P) |
| CTRL CHAN | Channel the selected controller bus listens to. The step after 16 turns the bus into a clock divider. | OFF, 1-16, CLOCK |
| SOURCE A | What output A of the selected controller bus follows. Ignored while the bus is in CLOCK. START, STOP and RUN are SpaceLab additions that expose host transport on a jack. | BEND, AFTERTOUCH, CC 0-125, START, STOP, RUN |
| SOURCE B | What output B of the selected controller bus follows. Ignored while the bus is in CLOCK. START, STOP and RUN are SpaceLab additions that expose host transport on a jack. | BEND, AFTERTOUCH, CC 0-125, START, STOP, RUN |
| COUNT | Clock only: how many note lengths pass between pulses. | 1-8 |
| LENGTH | Clock only: the note length being counted. | 1, 2, 3 (half trip.), 4, 6 (quarter trip.), 8, 12 (eighth trip.), 16, 24 (sixteenth trip.), 32 |
| 1A | Controller or clock, bus 1 output A. | 0-10 V; 10 V pulses |
| 1B | Controller or clock, bus 1 output B. | 0-10 V; 10 V pulses |
| 2A | Controller or clock, bus 2 output A. | 0-10 V; 10 V pulses |
| 2B | Controller or clock, bus 2 output B. | 0-10 V; 10 V pulses |
| 3A | Controller or clock, bus 3 output A. | 0-10 V; 10 V pulses |
| 3B | Controller or clock, bus 3 output B. | 0-10 V; 10 V pulses |
| 4A | Controller or clock, bus 4 output A. | 0-10 V; 10 V pulses |
| 4B | Controller or clock, bus 4 output B. | 0-10 V; 10 V pulses |
| 5A | Controller or clock, bus 5 output A. | 0-10 V; 10 V pulses |
| 5B | Controller or clock, bus 5 output B. | 0-10 V; 10 V pulses |
| 6A | Controller or clock, bus 6 output A. | 0-10 V; 10 V pulses |
| 6B | Always the divided clock, even when bus 6 listens to a channel. | 10 V pulses |
| DISPLAY: PRESETS | Left: number and name of the preset last recalled. Right: slot targeted by the PRESET knob and its name or EMPTY. Clicking the name edits it by typing, which replaces the reference's name mode. | text; slots 1-30 |
| PRESET | Picks the target slot for STORE and RECALL. Turning it does not load anything. | 1-30 |
| PROG CHAN | Channel whose program changes recall presets; OFF ignores them. | OFF, 1-16 |
| FROM | First slot of the source range for COPY or SWAP. | 1-30 |
| TO | First slot of the destination range for COPY or SWAP. | 1-30 |
| SPAN | Number of slots in the range. | 1-30, limited so both ranges fit |
| STORE | Writes the settings of all REMOTE-enabled modules to the target slot. Lit while the current settings differ from the recalled preset. | momentary |
| RECALL | Loads the target slot into all REMOTE-enabled modules. | momentary |
| PREV | Recalls the slot below the current one at once. | momentary |
| NEXT | Recalls the slot above the current one at once. | momentary |
| COPY | Copies the FROM range onto the TO range. Asks for confirmation if slots would be overwritten. | momentary |
| SWAP | Exchanges the FROM and TO ranges. | momentary; ranges may not overlap |
| REMOTE | Includes RELAY's own bus settings in store and recall. Off: presets leave them alone. | on/off, lit = on |
| REM ALL | Turns preset participation on or off for every module at once. Lit when all are on. | on/off |
| RESET | Panic: ends all notes, clears controllers and returns RELAY's output voltages to rest. | momentary |
| PREV IN | A rising pulse does what the PREV button does. | pulse |
| NEXT IN | A rising pulse does what the NEXT button does. | pulse |
| PICK CV | Voltage that addresses a slot directly; read only when PICK TRIG fires. | 0-10 V spread over slots 1-30 (our mapping) |
| PICK TRIG | A rising pulse samples PICK CV and recalls that slot. Reference: a mode of the left pulse input; here it has its own jacks, so stepping and random access work together with no mode setting. | pulse |

### Behaviour notes for DSP

- Signal flow: host events -> per-bus channel filter -> voice allocation (MONO or POLY) -> transpose, fine tune, bend -> PITCH; velocity -> curve -> VEL; note state + sustain -> GATE. Controller buses run in parallel on the same event stream.
- Notes: CLAP_EVENT_NOTE_ON/OFF/CHOKE. CLAP channels are 0-15, so NOTE CHAN 1 = channel 0. Velocity is a double 0..1; scale to full CV. NOTE_ON with velocity 0 is a real note, not a note-off. OFF and CHOKE may carry -1 wildcards for key, channel and note_id: match every held note that fits. Send NOTE_END when a voice is finished.
- MONO: the newest note takes the bus and fires a new gate spike. Returning to an older held key on release is undocumented; proposal: return to it without a new spike.
- POLY: buses in one group (A-D or E-H) that are POLY and share a channel form one pool, so two POLY buses give two voices and four give four. The groups never share a pool, so A-D and E-H can layer. Allocation and stealing order are undocumented; proposal: round-robin over free buses, then steal the oldest.
- GATE has two levels: 10 V attack spike, then 5 V while held, 0 V at rest. Spike length is not documented; proposal 2 ms. Any SpaceLab gate input must read the 5 V level as held and the step up to 10 V as a retrigger. CC 64 keeps the 5 V level up after note-off.
- Pitch: the reference standard is 1.2 V per octave (0.1 V per semitone) in a 0-10 V span. If SpaceLab uses another internal pitch scale, convert here once. Bend arrives as raw MIDI bend scaled by BEND RANGE, plus CLAP TUNING note expression (-120 to +120 semitones), which is already in semitones and must not be scaled.
- MPE: declare CLAP, MIDI and MIDI_MPE note dialects. Under MPE each note has its own member channel, so the plain channel filter would break it. When the port is in MPE, match a bus on the zone's master channel, pool member-channel notes into that bus group, and add member-channel bend per voice. The reference has no MPE; this is an extension.
- Aftertouch: channel pressure drives AFTERTOUCH sources. For CLAP PRESSURE expression or MPE pressure, follow the newest held note on that channel.
- CC, channel pressure, bend and program change reach the plugin only as raw CLAP_EVENT_MIDI (or MIDI2). CLAP has no program-change event. Hosts that send only the CLAP dialect will leave controller buses and PROG CHAN inactive, so also expose PRESET recall as an automatable parameter.
- Controller CVs: 7-bit values scale to 0-10 V; bend maps its centre to half scale on a unipolar output (our reading). Smooth over about 5 ms to hide 7-bit steps. BEND on a controller bus is independent of bend already added to PITCH, so patching both doubles it.
- Clock: derive from host transport (tempo, song position in beats, IS_PLAYING), not MIDI clock ticks. Pulse period in quarter notes = COUNT x 4 / LENGTH. LENGTH 3, 6, 12 and 24 are the triplet values, and the formula covers them. Examples: 1/4 = every quarter, 3/8 = every third eighth. Compute phase from song position so loops and locates stay aligned, and place pulses sample-accurately.
- In CLOCK both outputs of a bus give the same divided pulse. Bus 6 output B always gives clock, which honours the documented dedicated clock output while buses 1-5 can still be switched to CLOCK. COUNT and LENGTH stay active for bus 6 at all times.
- Transport: the reference sends start and stop to sequencers over its internal buses only. RELAY exposes them as SOURCE choices: START = pulse when IS_PLAYING turns on, STOP = pulse when it turns off, RUN = high while playing. Sequencer modules can also read the same host flag directly.
- Default routing: the reference's A-D buses are internal and reach voice modules without cables (pitch to oscillators, gates to envelopes, velocity to the level/gate module's four channels). RELAY also gives them jacks. SpaceLab can do the internal routing as normalled connections broken by any patched cable: bus A to section 1, B to 2, C to 3, D to 4.
- Presets: 30 slots kept inside plugin state (CLAP state save/load), so they travel with the project. Each slot holds a name plus a settings block per module with that module's REMOTE flag respected on both store and recall. The reference does not store cables; suggested SpaceLab default is the same, with cables as an optional extra.
- Unlike a hardware recall, plugin knobs can jump to the stored position, so the reference's knob catch-up behaviour is unnecessary for on-screen controls. Offer pickup only for mapped hardware controllers.
- Recall must be real-time safe: decode slots to plain parameter blocks on the main thread, swap by index on the audio thread, ramp continuous values over about 5 ms, and report changed parameter values to the host. PREV/NEXT/PICK can arrive at audio rate; allow at most one recall per block and keep the latest request.
- Program change N (0-based) recalls slot N+1 for 0-29; higher numbers are ignored (our mapping). PREV and NEXT wrap at 1 and 30 (our choice).
- PICK mapping (our choice): slot = 1 + min(29, floor(V / 10 x 30)). An unpatched PICK CV reads 0 V and selects slot 1.
- RESET sends all-notes-off and all-controllers-off internally on every channel, drops all gates, centres bend, and leaves the user's knob settings untouched. The reference is said to return internal parameters to nominal too; we limit it to performance state.
- NOTE BUS and CTRL BUS are editor selectors: store all 14 bus settings as separate parameters, and do not expose the selectors for automation. When a selector moves, the other knobs jump to that bus's values.
- Backup, restore and format of the memory card become export, import and clear-bank commands in the plugin menu.
- SETTLED 2026-12-23 - Single-width panel. The bus A to D jacks and the per-bus settings are off the panel: A to D reach modules through internal routes, and settings are edited through the displays. NOTE BUS (or CTRL BUS) picks the bus, SETTING steps through its settings, VALUE edits the selected one. Clicking a display opens the full list as an overlay.
- SETTLED 2026-12-23 - 30 preset slots, matching the count a published review gives for the reference. SpaceLab presets also store cables. The REMOTE switch is replaced by the RECALL button every module has in its header; the all-modules toggle, copy, swap and program-change channel are in the PRESETS display list.
- SETTLED 2026-12-23 - Signal standard: 1.2 V per octave, control range 0 to 10 V, gates 10 V at the attack falling to 5 V while held, audio full scale +/-5 V.

### Open questions

- Public sources differ on clock: the guide lets any controller bus become a clock, while the product page describes a dedicated clock on the last bus's second output. RELAY supports both.
- Whether both outputs of a bus in clock mode carry the same division, or can differ, is not stated. RELAY uses one division per bus.
- Velocity curve shapes are shown only as small graphics in the guide; their number and formulas are unknown. Our set is original.
- Voice allocation, stealing, mono note priority and gate spike length are not documented.
- The voltage-to-slot mapping for sampled preset selection, and program number to slot mapping, are not documented.
- No bend range, and no scaling or polarity for the bend CV output, is documented.
- Which SpaceLab modules take the default routing from buses A-D is a system-level decision for the coordinator.
- Left out as hardware-only: memory card slot, LCD contrast, MIDI/USB connectors, module ID and firmware display and update, internal bus wiring. MIDI out is documented as not implemented on the reference.
- SpaceLab's internal pitch and gate voltage standard should be fixed once for all modules; the reference values are noted here.

### Sources

- {'title': "200e User's Guide v1.2", 'url': 'https://buchla.com/guides/200e_Users_Guide_v1.2.pdf', 'used_for': 'Bus fields, clock division, pulse and pitch voltages, preset operation, start/stop routing'}
- {'title': '225e documentation page', 'url': 'https://buchlausa.github.io/buchla_doc/docs/200e/225e', 'used_for': 'Bus groups, field ranges, controller sources, clock divisions, reset, remote enable'}
- {'title': 'Preset manager documentation page', 'url': 'https://buchlausa.github.io/buchla_doc/docs/200e/presetmanager-dbjd', 'used_for': 'Preset modes, pulse input modes, program change channel, copy/exchange, unsaved indicator'}
- {'title': '225e product page', 'url': 'https://buchla.com/product/225e/', 'used_for': 'Bus counts, two controllers per bus, dedicated clock on the last output'}
- {'title': '225e MIDI/USB decoder user guide, April 2016 (university course copy)', 'url': 'https://web.uvic.ca/~aschloss/course_mat/MU307/MU307%20Labs/Lab3_BUCHLA/MIDI-USB%20DECODER_225e_April7_2016_UserGuide.pdf', 'used_for': 'Cross-check of ranges and preset functions'}
- {'title': 'Evergreen State College wiki: 200e MIDI functionality', 'url': 'https://helpwiki.evergreen.edu/wiki/index.php/Buchla_200e_MIDI_Functionality', 'used_for': 'Independent cross-check of buses, outputs and preset storage'}
- {'title': 'Sound on Sound: Buchla 200e part 2', 'url': 'https://www.soundonsound.com/reviews/buchla-200e-part-2', 'used_for': 'Independent review: 30 named presets, pulse stepping, cables not stored'}
- {'title': 'SchneidersLaden 225e page', 'url': 'https://schneidersladen.de/en/buchla-u.s.a.-225e-midi-decoder-preset-manager', 'used_for': 'Cross-check of note, controller and clock bus roles'}
- {'title': 'CLAP events.h', 'url': 'https://raw.githubusercontent.com/free-audio/clap/main/include/clap/events.h', 'used_for': 'Host event types, velocity range, wildcards, transport fields'}
- {'title': 'CLAP note-ports.h', 'url': 'https://raw.githubusercontent.com/free-audio/clap/main/include/clap/ext/note-ports.h', 'used_for': 'Note dialects, including MPE'}

## CADENCE

Four looping sequencers with per-stage timing

Reference for function: 251e. Panel width: one unit.

### Controls, inputs and outputs

| Label | Function | Range |
| --- | --- | --- |
| RUN A | Starts or stops sequencer A by hand, equivalent to a pulse at its start or stop input; lit while running. | toggle |
| EDIT A | Points the SEQUENCE and STAGE sections at sequencer A. Pressing it again while active gives a read-only view that follows playback (lamp blinks). | edit / follow |
| START A | Start pulse for sequencer A. Meaning depends on the mode buttons; also releases an endless loop. | pulse, rising edge (edge choice is SpaceLab's) |
| STOP A | Stop pulse for sequencer A; in SAMPLE and DIRECT it is read as a stage-address voltage instead. | pulse, or CV (0 to 10 V assumed) |
| PULSE A | Pulse output of sequencer A, one per sounding stage, length set by the pulse-length buttons. | 10 V attack, 5 V sustain (system convention) |
| CV A | Voltage output of sequencer A: current stage's VOLTAGE plus CENTS. | 0 to 10 V |
| RUN B | Starts or stops sequencer B by hand, equivalent to a pulse at its start or stop input; lit while running. | toggle |
| EDIT B | Points the SEQUENCE and STAGE sections at sequencer B. Pressing it again while active gives a read-only view that follows playback (lamp blinks). | edit / follow |
| START B | Start pulse for sequencer B. Meaning depends on the mode buttons; also releases an endless loop. | pulse, rising edge (edge choice is SpaceLab's) |
| STOP B | Stop pulse for sequencer B; in SAMPLE and DIRECT it is read as a stage-address voltage instead. | pulse, or CV (0 to 10 V assumed) |
| PULSE B | Pulse output of sequencer B, one per sounding stage, length set by the pulse-length buttons. | 10 V attack, 5 V sustain (system convention) |
| CV B | Voltage output of sequencer B: current stage's VOLTAGE plus CENTS. | 0 to 10 V |
| RUN C | Starts or stops sequencer C by hand, equivalent to a pulse at its start or stop input; lit while running. | toggle |
| EDIT C | Points the SEQUENCE and STAGE sections at sequencer C. Pressing it again while active gives a read-only view that follows playback (lamp blinks). | edit / follow |
| START C | Start pulse for sequencer C. Meaning depends on the mode buttons; also releases an endless loop. | pulse, rising edge (edge choice is SpaceLab's) |
| STOP C | Stop pulse for sequencer C; in SAMPLE and DIRECT it is read as a stage-address voltage instead. | pulse, or CV (0 to 10 V assumed) |
| PULSE C | Pulse output of sequencer C, one per sounding stage, length set by the pulse-length buttons. | 10 V attack, 5 V sustain (system convention) |
| CV C | Voltage output of sequencer C: current stage's VOLTAGE plus CENTS. | 0 to 10 V |
| RUN D | Starts or stops sequencer D by hand, equivalent to a pulse at its start or stop input; lit while running. | toggle |
| EDIT D | Points the SEQUENCE and STAGE sections at sequencer D. Pressing it again while active gives a read-only view that follows playback (lamp blinks). | edit / follow |
| START D | Start pulse for sequencer D. Meaning depends on the mode buttons; also releases an endless loop. | pulse, rising edge (edge choice is SpaceLab's) |
| STOP D | Stop pulse for sequencer D; in SAMPLE and DIRECT it is read as a stage-address voltage instead. | pulse, or CV (0 to 10 V assumed) |
| PULSE D | Pulse output of sequencer D, one per sounding stage, length set by the pulse-length buttons. | 10 V attack, 5 V sustain (system convention) |
| CV D | Voltage output of sequencer D: current stage's VOLTAGE plus CENTS. | 0 to 10 V |
| CLOCK CV | Modulates the master clock multiplier shared by all four sequencers. | result limited to 0.5x to 1.5x |
| TEMPO | Tempo of the edited sequence; each sequence has its own. | 6 to 300 BPM (product page says 10 to 250) |
| DELAY | Wait between a start or sync event and stage 1. Fully down means none, which also changes start into resume-from-here. | none, 0.01 to 0.99 s |
| CLOCK RATE | Scales the tempo of all four sequencers together; centre is exactly 1x. | 0.5x to 1.5x |
| CLOCK CV AMT | Bipolar depth for CLOCK CV; centre is zero. | inverted to positive (scale undocumented) |
| SYNC NEXT | Flags the selected stage: arriving there resets the following sequencer to stage 1. Any number of stages may be flagged. | on / off per stage; A>B>C>D>A |
| REVERSE | Plays the edited sequence from last stage to first. | on / off |
| COPY SEQ | Copies the edited sequence: press, press the destination's EDIT button, press again to finish. | momentary sequence |
| CLEAR SEQ | Restores a sequence to defaults: press, press the target's EDIT button, press again to finish. | momentary sequence |
| END | Makes the selected stage the last one of the sequence. | one stage per sequence |
| CYCLE | Makes the sequence return to stage 1 after its last stage. Off means it plays once. | on / off |
| NORMAL | Runs from the internal tempo; start and stop pulses run and halt it. | 1 of 6 modes |
| STEP | External stepping: start goes one stage forward, stop one stage back. | 1 of 6 modes |
| JUMP | External stepping: start goes one stage forward, stop skips to the next loop-start stage, or to the beginning if none exists. | 1 of 6 modes |
| SAMPLE | A start pulse samples the voltage at the stop input and goes to the matching stage. | 1 of 6 modes |
| DIRECT | The voltage at the stop input continuously picks the stage; a start pulse holds the choice off. | 1 of 6 modes |
| MIDI | Follows host/MIDI clock and ignores the start and stop inputs. | 1 of 6 modes |
| STAGE | Picks which stage is shown and edited. | 1 to 50 (guide v1.2 says 99) |
| INTERVAL | Time the selected stage lasts, as a note value. | 1/64 to 1/1 (product page starts at 1/32) |
| VOLTAGE | Output voltage of the selected stage. | 0.0 to 10 V in 0.1 V steps (one semitone at 1.2 V/oct) |
| CENTS | Fine offset added to VOLTAGE. | 0 to 99 mV, about 1 cent per mV |
| LOOP END | Marks the selected stage as a loop end and sets how often it sends playback back. | off, 1 to 9, A (endless) |
| START COUNT | How many times the selected loop-start stage is honoured before it is passed over. | 1 to 9, A (always) |
| OFF | Selected stage sends no pulse; its voltage still changes. | pulse length |
| TRIG | Attack-only pulse without sustain. | pulse length; width undocumented |
| 1/4 | Pulse lasts a quarter of the stage interval. | pulse length |
| 1/2 | Pulse lasts half of the stage interval. | pulse length |
| 3/4 | Pulse lasts three quarters of the stage interval. | pulse length |
| FULL | Pulse lasts all of the stage interval. | pulse length |
| REST | Sets the interval to zero so the selected stage is skipped; pressing again brings the old interval back. | on / off |
| DOTTED | Lengthens the selected interval by half. | x1.5; exclusive with TRIPLET |
| TRIPLET | Shortens the selected interval to two thirds. | x2/3; exclusive with DOTTED |
| LOOP START | Marks the selected stage as a place loops return to. | on / off per stage |
| COPY STAGE | Arms stage copying; then touch the stage controls to be copied. Press again to finish. | momentary sequence |
| PASTE STAGE | Writes the chosen values to the stage selected with STAGE; hold while turning STAGE to fill a run of stages. | momentary / hold |

### Behaviour notes for DSP

- DATA MODEL: 4 independent sequencers. Per sequence: tempo, delay, reverse, mode, end stage, cycle. Per stage: interval index, none/dotted/triplet, rest flag, voltage, cents, pulse length, loop-start flag and count, loop-end count, sync-next flag. SpaceLab uses 50 stages; keep it a constant because sources disagree (50 vs 99).
- STAGE TIME: seconds = note_fraction * modifier * 4 * 60 / (tempo * clock_mult), modifier 1, 1.5 or 2/3. Assumes the tempo counts quarter notes (not stated publicly).
- MASTER CLOCK: one clock_mult for all four = clamp(CLOCK RATE + CLOCK CV AMT * CLOCK CV, 0.5, 1.5). Treat it as continuous: integrate phase and solve the crossing time so events stay exact when the CV moves. Do not latch it per stage. Apply it to internal tempo only, not to external stepping (SpaceLab choice).
- STAGE ENTRY ORDER (same event time): update CV as a step, start the pulse, fire sync-next. No slew is documented. Setting CV before the pulse is a SpaceLab choice so sampled destinations see the new value.
- PULSE: 1/4, 1/2, 3/4 and FULL are fractions of the actual stage time, so they follow the clock multiplier. TRIG is an attack without sustain. OFF is silent. Suggested levels: 10 V attack falling to 5 V sustain. With FULL, adjacent stages must still give a new 10 V attack.
- NORMAL MODE: stop holds the current stage. Start with DELAY set goes to stage 1 and begins after the delay; start with no delay continues from the current stage. CYCLE and loop returns never apply DELAY. Sync resets do.
- STEP: start = +1, stop = -1. JUMP: start = +1, stop = next loop-start stage or the beginning. Tempo does not advance these modes. For pulse length use the stage's nominal interval (SpaceLab choice).
- SAMPLE: stage is chosen from the stop-input voltage at each start edge. DIRECT: it tracks the voltage continuously, and is held while start is high. Higher voltage means a higher stage. Suggested map: stage = 1 + floor(clamp(v,0,10)/10 * last_stage), limited to last_stage, with slight hysteresis in DIRECT.
- MIDI: advance by host clock using the note intervals; ignore start and stop jacks.
- END: after the last stage's interval, CYCLE on returns to stage 1; CYCLE off stops. Clear should leave a usable default; suggested: 8 stages, 1/8 notes, 0 V, half-length pulses, 120 BPM, CYCLE on.
- LOOP END: when its stage finishes and its count is above 0, subtract 1 and go back to the nearest earlier loop-start that is still active, else stage 1. At 0, playback passes and the count reloads. So count N gives N returns and N+1 passes. A never runs out; a start pulse releases it.
- LOOP START: its count drops each time it catches a return. At 0 it is dormant and the search continues to the next earlier start. This gives nested and shifting loop patterns. Suggested reload: when playback is sent back past the marker, and on any reset to stage 1.
- One stage may hold at most one loop-start and one loop-end; both together repeat that single stage.
- REVERSE: traversal runs from the last stage to stage 1 and loop-start / loop-end swap roles, so the count on the end marker becomes the start's count. Guide warns that reverse with sync is hard to predict; define: sync always resets the target to its own first-played stage.
- SYNC NEXT: per-stage flag, chain A>B>C>D>A. The target goes to stage 1 and honours its DELAY. Rings are possible: give each sequencer at most one sync reset per event time.
- REST: zero-length stages are skipped entirely, with no pulse and no CV change. If every reachable stage is a rest, halt instead of looping forever in zero time.
- EDITING: works while running. Edits to the current stage: voltage at once, interval by rescheduling its end time (SpaceLab choice). When stopped, the output follows the stage being edited. Follow view tracks playback and blocks edits.
- COPY/CLEAR: destination EDIT button blinks between the first and last press; a different button cancels (SpaceLab choice). Stage copy transfers only the parameters touched after arming.
- PANEL MAPPING: push-knob functions on hardware become visible buttons or knobs here: six mode buttons, REST, CENTS, PASTE STAGE. Master-clock controls sit with SEQUENCE but act on all four sequencers; mark them GLOBAL in the UI.
- SETTLED 2026-12-23 - Shared across voices. Teal lamps at the four pulse outputs show the running stage's pulses.

### Open questions

- Stage count: guide v1.2 says 99, product page and documentation site say 50, one retailer says both 50 and 100. 50 chosen.
- Ranges differ: tempo 6-300 vs 10-250 BPM; shortest interval 1/64 vs 1/32; top voltage 10 vs 9.9 V. The wider guide values are used.
- SYNC NEXT: the guide makes it a per-stage flag; one documentation page describes it as firing when the sequence returns to stage 1. Per-stage covers both.
- Not documented: voltage-to-stage scaling for SAMPLE and DIRECT, whether DIRECT hold is level or edge based, clock CV scaling, trigger width, clear defaults.
- Not explicit: what happens after the last stage with CYCLE off (stop is inferred), and what a start pulse does with no delay while already running (suggest ignore, except to release an endless loop).
- Exact reload moment of loop-start counts, and loop order when start and end share a stage, are not fully specified.
- Left out on purpose: preset storage and remote enable, which are system plumbing.
- No step grid: the reference shows stage numbers, and a 128 px grid does not fit the height budget with every control kept.

### Sources

- {'title': "200e User's Guide v1.2", 'url': 'https://buchla.com/guides/200e_Users_Guide_v1.2.pdf', 'used_for': 'Modes, delay, stage parameters, loops, per-stage sync, clock range, pulse levels'}
- {'title': 'Buchla documentation site: 251e', 'url': 'https://buchlausa.github.io/buchla_doc/docs/200e/251e', 'used_for': 'Cross-check of the guide; states 50 stages'}
- {'title': 'Buchla documentation site: Buchla 251e', 'url': 'https://buchlausa.github.io/buchla_doc/docs/200e/251e-md', 'used_for': 'Jacks, buttons, loop marker rules, master clock CV with bipolar depth control'}
- {'title': 'Manufacturer product page', 'url': 'https://buchla.com/product/251e/', 'used_for': 'Alternate tempo and interval ranges, 50 stages, stopped editing'}
- {'title': 'SchneidersLaden listing', 'url': 'https://schneidersladen.de/en/buchla-u.s.a.-251e-quad-sequential-voltage-source', 'used_for': 'Independent confirmation of inputs, outputs, nested loops, 0.5 to 1.5 clock factor'}
- {'title': 'Sweetwater listing', 'url': 'https://www.sweetwater.com/store/detail/251e--buchla-251e-quad-sequential-voltage-source-module', 'used_for': 'Per-sequencer start/stop inputs and stage displays; conflicting stage counts'}

## ARC

Four attack/decay generators in two linkable pairs

Reference for function: 281e. Panel width: one unit.

### Controls, inputs and outputs

| Label | Function | Range |
| --- | --- | --- |
| ATTACK A | Rise time of generator A; the ATK A input is summed with it. | 0.001 to 10 s; knob 0 to 3/8 covers 0.001 to 0.03 s linearly, 3/8 to 1 covers 0.03 to 10 s exponentially |
| DECAY A | Fall time of generator A; the DEC A input is summed with it. | 0.001 to 10 s; knob 0 to 3/8 covers 0.001 to 0.03 s linearly, 3/8 to 1 covers 0.03 to 10 s exponentially |
| TRANS A | Transient mode for A: rise to peak, then fall at once, however long the trigger lasts. One of three exclusive buttons; pressing the lit one turns all three off, and TRIG A is then ignored. | on/off |
| SUST A | Sustained mode for A: after the rise, stay at peak until the trigger input is released, then fall. | on/off |
| CYCLE A | Cyclic mode for A: each finished fall starts a new rise. | on/off; about 2 ms to 20 s per cycle (derived from the time limits) |
| TRIG A | Starts generator A; how long it stays high sets the hold in sustained mode. | pulse input; the 200e convention is 10 V for the start and 5 V while held |
| ATK A | Voltage added to the ATTACK A setting. | system control range 0 to 10 V; scaling not documented |
| DEC A | Voltage added to the DECAY A setting. | system control range 0 to 10 V; scaling not documented |
| OUT A | Envelope of generator A at full level. | 0 to 10 V |
| END A | Short pulse when the fall of generator A completes, so once per cycle in cyclic mode. | transient pulse, 10 V by system convention |
| ATTACK B | Rise time of generator B; the ATK B input is summed with it. | 0.001 to 10 s; knob 0 to 3/8 covers 0.001 to 0.03 s linearly, 3/8 to 1 covers 0.03 to 10 s exponentially |
| DECAY B | Fall time of generator B; the DEC B input is summed with it. | 0.001 to 10 s; knob 0 to 3/8 covers 0.001 to 0.03 s linearly, 3/8 to 1 covers 0.03 to 10 s exponentially |
| TRANS B | Transient mode for B: rise to peak, then fall at once, however long the trigger lasts. One of three exclusive buttons; pressing the lit one turns all three off, and TRIG B is then ignored. | on/off |
| SUST B | Sustained mode for B: after the rise, stay at peak until the trigger input is released, then fall. | on/off |
| CYCLE B | Cyclic mode for B: each finished fall starts a new rise. | on/off; about 2 ms to 20 s per cycle (derived from the time limits) |
| TRIG B | Starts generator B; how long it stays high sets the hold in sustained mode. | pulse input; the 200e convention is 10 V for the start and 5 V while held |
| ATK B | Voltage added to the ATTACK B setting. | system control range 0 to 10 V; scaling not documented |
| DEC B | Voltage added to the DECAY B setting. | system control range 0 to 10 V; scaling not documented |
| OUT B | Envelope of generator B at full level. | 0 to 10 V |
| END B | Short pulse when the fall of generator B completes, so once per cycle in cyclic mode. | transient pulse, 10 V by system convention |
| ATTACK C | Rise time of generator C; the ATK C input is summed with it. | 0.001 to 10 s; knob 0 to 3/8 covers 0.001 to 0.03 s linearly, 3/8 to 1 covers 0.03 to 10 s exponentially |
| DECAY C | Fall time of generator C; the DEC C input is summed with it. | 0.001 to 10 s; knob 0 to 3/8 covers 0.001 to 0.03 s linearly, 3/8 to 1 covers 0.03 to 10 s exponentially |
| TRANS C | Transient mode for C: rise to peak, then fall at once, however long the trigger lasts. One of three exclusive buttons; pressing the lit one turns all three off, and TRIG C is then ignored. | on/off |
| SUST C | Sustained mode for C: after the rise, stay at peak until the trigger input is released, then fall. | on/off |
| CYCLE C | Cyclic mode for C: each finished fall starts a new rise. | on/off; about 2 ms to 20 s per cycle (derived from the time limits) |
| TRIG C | Starts generator C; how long it stays high sets the hold in sustained mode. | pulse input; the 200e convention is 10 V for the start and 5 V while held |
| ATK C | Voltage added to the ATTACK C setting. | system control range 0 to 10 V; scaling not documented |
| DEC C | Voltage added to the DECAY C setting. | system control range 0 to 10 V; scaling not documented |
| OUT C | Envelope of generator C at full level. | 0 to 10 V |
| END C | Short pulse when the fall of generator C completes, so once per cycle in cyclic mode. | transient pulse, 10 V by system convention |
| ATTACK D | Rise time of generator D; the ATK D input is summed with it. | 0.001 to 10 s; knob 0 to 3/8 covers 0.001 to 0.03 s linearly, 3/8 to 1 covers 0.03 to 10 s exponentially |
| DECAY D | Fall time of generator D; the DEC D input is summed with it. | 0.001 to 10 s; knob 0 to 3/8 covers 0.001 to 0.03 s linearly, 3/8 to 1 covers 0.03 to 10 s exponentially |
| TRANS D | Transient mode for D: rise to peak, then fall at once, however long the trigger lasts. One of three exclusive buttons; pressing the lit one turns all three off, and TRIG D is then ignored. | on/off |
| SUST D | Sustained mode for D: after the rise, stay at peak until the trigger input is released, then fall. | on/off |
| CYCLE D | Cyclic mode for D: each finished fall starts a new rise. | on/off; about 2 ms to 20 s per cycle (derived from the time limits) |
| TRIG D | Starts generator D; how long it stays high sets the hold in sustained mode. | pulse input; the 200e convention is 10 V for the start and 5 V while held |
| ATK D | Voltage added to the ATTACK D setting. | system control range 0 to 10 V; scaling not documented |
| DEC D | Voltage added to the DECAY D setting. | system control range 0 to 10 V; scaling not documented |
| OUT D | Envelope of generator D at full level. | 0 to 10 V |
| END D | Short pulse when the fall of generator D completes, so once per cycle in cyclic mode. | transient pulse, 10 V by system convention |
| QUAD AB | Links A and B into one overlapping four-stage sequence driven by the trigger and mode of A. | on/off |
| LEVEL B | Scales B on its way into the OR AB output only; OUT B stays at full level. | 0 to 1 (range assumed) |
| OR AB | Outputs whichever is higher at each instant: A at full level or B after LEVEL B. Used for ADSR-like shapes. | 0 to 10 V |
| QUAD CD | Links C and D into one overlapping four-stage sequence driven by the trigger and mode of C. | on/off |
| LEVEL D | Scales D on its way into the OR CD output only; OUT D stays at full level. | 0 to 1 (range assumed) |
| OR CD | Outputs whichever is higher at each instant: C at full level or D after LEVEL D. Used for ADSR-like shapes. | 0 to 10 V |

### Behaviour notes for DSP

- DOCUMENTED - Four generators (A, B, C, D) with identical controls, in two pairs (A+B, C+D). Every generator has its own times, mode, trigger, envelope output and end pulse.
- DOCUMENTED - Independent operation: trigger -> rise to 10 V over the attack time -> (sustained mode: hold while the trigger is held) -> fall to 0 V over the decay time -> end pulse -> (cyclic mode: rise again). With no mode selected, trigger inputs do nothing.
- DOCUMENTED time law - with x = knob plus control voltage: t = 0.001 + 0.029*(x/0.375) s for x <= 0.375; t = 0.03*(10/0.03)^((x-0.375)/0.625) s above it. The formula is our reading of the two published ranges; both pieces meet at 0.03 s.
- DESIGN CHOICE - Sum knob and voltage before the time law, 10 V = full knob travel, clamp x to 0..1. More voltage means a longer time. Negative voltages may shorten it.
- DESIGN CHOICE - Rise and fall are degree-1 polynomial segments (constant slope), matching the review's description of the contours as trapezoids. Solve each corner time exactly (sub-sample) and place the state change, end pulse and any linked start at that time. Re-solve the pending corner from the current level whenever a time changes.
- DOCUMENTED quadrature sequence - trigger on the first generator (A or C): first rises; at its peak the second (B or D) rises while the first holds; at the second's peak the first falls while the second holds; when the first reaches zero the second falls. Each stage uses its own generator's time control.
- DOCUMENTED quadrature modes - the first generator's mode governs the pair. Sustained: the first stays high until its trigger is released, and only then do the falls run in order. Cyclic: the sequence restarts when the second's fall ends. Transient: one pass.
- DERIVED - Quadrature cycle period = attack1 + attack2 + decay1 + decay2, 4 ms to 40 s; equal times give two trapezoids a quarter cycle apart.
- DOCUMENTED - OR AB = max(A, LEVEL B * B); OR CD = max(C, LEVEL D * D). It is a maximum, not a sum. Slope corners also occur where the two inputs cross: solve the crossing of the two linear segments exactly.
- DOCUMENTED use - ADSR-like shape: A transient, B sustained with LEVEL B reduced, both started by the same pulse, taken from OR AB. Individual, linked and OR outputs are all available together.
- DESIGN CHOICE - Trigger detection: start on a rising crossing; treat the input as held while it stays above a lower threshold (for example start above 2.5 V, release below 1.5 V), so any SpaceLab output works as a trigger while the 10 V / 5 V two-level pulse is still honoured.
- DESIGN CHOICE - Retrigger during a fall restarts the rise from the current level (no jump); a trigger during a rise is ignored. In cyclic mode the generator free-runs once selected.
- DIFFERENCE - The reference does not store its OR levels in presets; SpaceLab should save LEVEL B and LEVEL D with the plugin state.
- SETTLED 2026-12-23 - Per voice. Teal lamps at the four outputs show envelope level.

### Open questions

- Control-voltage scaling, polarity and clamping for attack and decay are not published; no input attenuators are mentioned, so none are included.
- Ramp curvature is not stated numerically; straight segments are inferred from the review's trapezoid description.
- Retrigger behaviour during a rise or fall, and what happens when a sustained trigger is released before the peak, are not documented.
- In quadrature it is not documented whether the second generator's trigger input and mode are ignored, or when each end pulse fires. Suggested: ignore both, and fire each END at its own generator's return to zero.
- End-pulse width is not given.
- The guide does not say how cyclic mode first starts. Suggested: free-run on selection.
- The panel's exact jack multiples are not documented in text; one jack per signal is used here.
- Left out as hardware plumbing: remote enable, preset-manager storage, module ID and firmware functions. The internal-bus note and sustain-pedal triggering is also omitted; use TRIG from SpaceLab's MIDI module.

### Sources

- {'title': "200e User's Guide v1.2 (Buchla)", 'url': 'https://buchla.com/guides/200e_Users_Guide_v1.2.pdf', 'used_for': 'Modes, trigger behaviour, time law, voltage control, OR, quadrature sequence, pulse and voltage conventions'}
- {'title': '281e product page (Buchla)', 'url': 'https://buchla.com/product/281e/', 'used_for': 'Cross-check of modes, 0 to 10 V output, time range, end pulse, pairing'}
- {'title': 'Buchla 200e: Part 2 (Sound On Sound)', 'url': 'https://www.soundonsound.com/reviews/buchla-200e-part-2', 'used_for': 'OR as highest-voltage logic, attenuation on B and D, contour shape, quadrature by mode'}
- {'title': '281 Classic Reissue product page (Buchla)', 'url': 'https://buchla.com/?p=16604', 'used_for': 'Cross-check only: related module, same modes and time range'}
- {'title': 'Model 281t manual (Tiptop Audio)', 'url': 'https://analoguehaven.com/tiptop-audio/281t/manual.pdf', 'used_for': 'Checked for differences only: its trigger button and cycle gate input belong to the 281t and are not included'}

## DOCK

Six-input stereo mixer with external input

Reference for function: 207e. Panel width: one unit.

### Controls, inputs and outputs

| Label | Function | Range |
| --- | --- | --- |
| LEVEL 1 | Sets how much of channel 1 reaches the stereo mix; stored in presets. | Not documented; proposed off to unity |
| LEVEL 2 | Sets how much of channel 2 reaches the stereo mix; stored in presets. | Not documented; proposed off to unity |
| LEVEL 3 | Sets how much of channel 3 reaches the stereo mix; stored in presets. | Not documented; proposed off to unity |
| LEVEL 4 | Sets how much of channel 4 reaches the stereo mix; stored in presets. | Not documented; proposed off to unity |
| LEVEL 5 | Sets how much of channel 5 reaches the stereo mix; stored in presets. | Not documented; proposed off to unity |
| LEVEL 6 | Sets how much of channel 6 reaches the stereo mix; stored in presets. | Not documented; proposed off to unity |
| MONITOR | Volume of the monitor copy of the stereo mix; leaves OUT L/R untouched and is excluded from presets. | Not documented; proposed off to unity |
| PAN 2 | Places channel 2 between left and right by hand; stored in presets. | full left to full right |
| PAN 3 | Places channel 3 between left and right by hand; stored in presets. | full left to full right |
| PAN 4 | Places channel 4 between left and right by hand; stored in presets. | full left to full right |
| PAN 5 | Places channel 5 between left and right by hand; stored in presets. | full left to full right |
| PAN 1 | CV position of channel 1. Unpatched, the channel sits hard left; a rising voltage carries it to the right. There is no knob for this channel. | 0 to 10 V is the 200e-wide CV span; the pan-specific span is not stated |
| PAN 6 | CV position of channel 6, mirrored: hard right when unpatched, travelling left as voltage rises. There is no knob for this channel. | 0 to 10 V is the 200e-wide CV span; the pan-specific span is not stated |
| IN 1 | Signal input of mixer channel 1. | Nominal audio about 1 V, up to about 20 dB hotter (200e-wide figure) |
| IN 2 | Signal input of mixer channel 2. | Nominal audio about 1 V, up to about 20 dB hotter (200e-wide figure) |
| IN 3 | Signal input of mixer channel 3. | Nominal audio about 1 V, up to about 20 dB hotter (200e-wide figure) |
| IN 4 | Signal input of mixer channel 4. | Nominal audio about 1 V, up to about 20 dB hotter (200e-wide figure) |
| IN 5 | Signal input of mixer channel 5. | Nominal audio about 1 V, up to about 20 dB hotter (200e-wide figure) |
| IN 6 | Signal input of mixer channel 6. | Nominal audio about 1 V, up to about 20 dB hotter (200e-wide figure) |
| METER (OUTPUT) | Unlabelled meter row: separate left and right level ladders for the mix, with a top segment warning that clipping is close. | Top segment at +10 dB, just below clipping |
| RECALL | Counterpart of the remote-enable button: lit, the module follows system-wide preset recall; unlit, it keeps its current settings. | on / off |
| OUT L | Left mix output. In SpaceLab it also feeds the host's left channel. | Nominal audio about 1 V, up to about 20 dB hotter (200e-wide figure) |
| OUT R | Right mix output. In SpaceLab it also feeds the host's right channel. | Nominal audio about 1 V, up to about 20 dB hotter (200e-wide figure) |
| MON L | Left side of the monitor feed, after MONITOR. Stands in for one half of the stereo headphone socket. | Set by MONITOR |
| MON R | Right side of the monitor feed, after MONITOR. Stands in for the other half of the stereo headphone socket. | Set by MONITOR |
| GAIN | Continuous adjustment of external input gain, working together with RANGE. Excluded from presets on the reference. | Knob span not documented |
| RANGE | Chooses the coarse amplification step of the external input. | 10, 25 or 40 dB |
| METER (EXTERNAL INPUT) | Unlabelled meter row: shows whether the external signal is low, healthy or clipping so gain can be set. | Three zones: low, normal, clip |
| EXT IN | Signal feed for the preamp, replacing the microphone connector. SpaceLab addition: with nothing patched it takes the host's external audio input. | Reference is described only as accepting a wide span of input levels |
| PRE A | Amplified external signal. | Same signal as PRE B |
| PRE B | Second copy of the amplified external signal. | Same signal as PRE A |
| ENV | Control voltage that tracks the loudness of the external signal. | Not stated; 0 to 10 V assumed from the 200e-wide CV span |

### Behaviour notes for DSP

- Mixer flow (207e docs; same mixer as 206e): IN n -> LEVEL n -> pan -> left/right sum -> OUT L/R. Meters read the sums.
- Channels 2 to 5 are panned by knob only; channels 1 and 6 are panned by CV only. Neither group has the other's control on the reference.
- Pan position p runs 0 = left to 1 = right. Proposed: p1 = clamp(V/10, 0, 1); p6 = 1 - clamp(V/10, 0, 1). An unpatched jack reads 0 V, giving hard left for channel 1 and hard right for channel 6. One CV patched to both makes them cross over.
- Design choice, not documented: equal-power pan law, gL = cos(p*pi/2), gR = sin(p*pi/2). Evaluate CV pan at audio rate with no added slew; smooth knob moves only.
- Design choice, not documented: LEVEL uses an audio taper from silence to unity, reaching unity at full rotation.
- Monitor: stereo sum times MONITOR goes to MON L/R only. It must not alter OUT L/R or the meters. Optionally expose it as a second host output bus.
- Host output: OUT L/R feed the plugin's stereo output whether or not cables are attached. Block DC and guard against overload at the host boundary only, leaving the patchable jacks DC-coupled.
- Meters: warn at +10 dB relative to nominal. With a 1 V nominal level that is about 3.16 V. Meter ballistics are a free choice.
- External input flow: host input, or EXT IN when patched -> RANGE step and GAIN -> PRE A and PRE B (identical) and -> envelope detector -> ENV. The preamp is not documented as feeding the mixer, so patch PRE A or PRE B into an IN jack to hear it.
- Design choice, not documented: treat GAIN as a trim from -10 to +10 dB around the RANGE step, so the default centre position equals the printed step. Sum a stereo host input to mono at -6 dB.
- Envelope follower: take the detector signal after gain, full-wave rectify, smooth, and output 0 to 10 V. No attack or decay control is documented for the 207e. Proposed fixed values: 2 ms attack, 100 ms release; tune by ear.
- Presets: store the six levels and four pans. Never store MONITOR or GAIN; excluding RANGE as well follows from the reference not storing mic gain. RECALL off makes the module ignore system preset recall. In a plugin, the host project state should still save every control.
- SETTLED 2026-12-23 - The RECALL switch is replaced by the header RECALL button every module has. No master level, as none is documented for the reference. DOCK is shared across voices and sums them.

### Open questions

- Phantom power is left out because it only matters for hardware microphones.
- The sources differ on preamp gain: the markdown page describes a knob plus a stepped button, while the user's guide mentions only a switch. DOCK provides both. The knob's span is undocumented.
- Envelope attack, decay and output scaling are not published for the 207e.
- Pan law, exact pan CV span, level taper and maximum channel gain are not published.
- The product page says the preamp LEDs show output level; the markdown page says input level. DOCK meters after gain.
- No master level, aux send, mute, solo or expansion input is documented for the 207e, so none was added.
- The guide says the phantom switch acts on all channels, while the product page describes a single preamp. DOCK assumes one mono preamp.
- MONITOR sits in the MIXER section beside the levels, away from its MON jacks, to stay inside the height budget.
- MON L/R as patchable jacks and EXT IN as a patchable override are SpaceLab interpretations of hardware connectors.
- No in-depth independent review was found; the third-party pages are a retailer listing and a news post that largely repeat the maker's information.

### Sources

- {'title': "200e User's Guide v1.2", 'url': 'https://buchla.com/guides/200e_Users_Guide_v1.2.pdf', 'used_for': '206e and 207e sections: mixer layout, direction of CV pan, meters; general CV and audio levels'}
- {'title': 'Buchla documentation: 207e (markdown page)', 'url': 'https://buchlausa.github.io/buchla_doc/docs/200e/207e-md', 'used_for': '207e only: gain steps plus knob, two preamp outputs, envelope output, headphone, preset storage'}
- {'title': 'Buchla documentation: Model 207e Mixer / Preamplifier', 'url': 'https://buchlausa.github.io/buchla_doc/docs/200e/207e', 'used_for': '207e: mixer equivalence to 206e, meter zones, remote enable'}
- {'title': 'Buchla documentation: 206e', 'url': 'https://buchlausa.github.io/buchla_doc/docs/200e/206e', 'used_for': '206e: cross-check that gain, pan, metering and monitor match the 207e'}
- {'title': '207e product page', 'url': 'https://buchla.com/product/207e/', 'used_for': '207e: feature list; mic gain and headset level not stored'}
- {'title': 'Schneidersladen: 207e', 'url': 'https://schneidersladen.de/en/buchla-u.s.a.-207e-mixer-preamplifier', 'used_for': '207e: retailer cross-check of pan split, summed headphone feed and preset exclusions'}
- {'title': 'Matrixsynth: 207e', 'url': 'https://www.matrixsynth.com/2012/12/buchla-207e-mixer-mic-preamplifier.html', 'used_for': '207e: secondary cross-check of the feature list'}

## VECTOR

Per-note expression, arpeggiator and voice control

SpaceLab's own module; no reference. Panel width: one unit.

### Controls, inputs and outputs

| Label | Function | Range |
| --- | --- | --- |
| SMOOTH | Slew applied to the four expression outputs. | 0 to 200 ms; default 10 ms |
| BEND RANGE | Semitones represented by full per-note bend. | 1 to 96 semitones; default 48 (the MPE default) |
| VIEW VOICE | Chooses which voice the panel lamps show. | 1 to the current voice count |
| PRESSURE | Per-note pressure (MPE channel pressure, or poly aftertouch). | 0 to 10 V, per voice |
| SLIDE | Per-note slide (MPE controller 74). | 0 to 10 V, per voice |
| BEND | Per-note pitch bend as a pitch voltage, ready to patch to a pitch input. | Bipolar, 1.2 V per octave, per voice |
| LIFT | Release velocity of the last note-off. | 0 to 10 V, held until the next note |
| RATE | Arpeggiator step rate. | HOST: 1/1 to 1/32 including dotted and triplet; FREE: 0.5 to 40 Hz |
| GATE | Step gate length as a fraction of the step. | 5% to 100%; 100% ties steps |
| OCTAVES | How many octaves the pattern spans. | 1 to 4 |
| SWING | Delays every second step. | 50% (none) to 75% |
| ORDER | Order in which held notes are played. | UP / DOWN / RANDOM |
| CLOCK | Clock source for the arpeggiator. | HOST / FREE / JACK |
| ARP ON | Turns the arpeggiator on. | On/off |
| HOLD | Keeps the held notes after the keys are released, until new notes are played. | On/off |
| LATCH | Adds new notes to the held set instead of replacing it. | On/off |
| TO BUS A | Replaces the played notes on note bus A with the arpeggiated notes. An internal route. | On/off; default on |
| CLOCK IN | External step clock, used when CLOCK is JACK. | Rising edge above 2.5 V |
| RESET | Returns the pattern to its first step. | Rising edge above 2.5 V |
| ARP PITCH | Pitch of the current step. | 1.2 V per octave |
| ARP VEL | Velocity of the current step. | 0 to 10 V |
| ARP GATE | Gate of the current step, with an activity lamp. | 10 V at the step start falling to 5 V while held |
| VOICES | Number of voices the patch runs. | 1 to 4; default 4 |
| SPREAD | Detunes voices from each other in UNISON; in other modes, offsets each voice's random seed only. | 0 to 50 cents |
| ASSIGN | How notes are given to voices. | ROTATE (next voice in turn) / LOWEST (lowest free voice) / UNISON (all voices play each note) |

### Behaviour notes for DSP

- DESIGN CHOICE - VECTOR is SpaceLab's own module. It restores the two functions lost by leaving out the reference system's touch controller (per-note expression and an arpeggiator) and holds the voice controls. Nothing here is taken from the reference's implementation; public documents describe its arpeggiator only as simple.
- DESIGN CHOICE - Polyphony: the whole patch runs once per voice. HELIX, PRISM, FLUX, SIDEBAND, APERTURE and ARC are per voice; RELAY, CADENCE, VECTOR and DOCK are shared. A cable from a per-voice output to a shared input carries the sum of the voices. With VOICES = 1 the engine does a quarter of the per-voice work.
- DESIGN CHOICE - Voice stealing when all voices are busy: take the voice whose envelope level on ARC A is lowest; ties go to the oldest note.
- DESIGN CHOICE - Expression outputs are per voice and follow the note each voice is playing. Without MPE, PRESSURE carries channel pressure on every voice and SLIDE carries controller 74.
- DESIGN CHOICE - Arpeggiator steps are placed as exact events in the signal model, so swing and gate length are sample-accurate and independent of block size. In HOST the step grid locks to the host's beat position, including after a transport jump.
- DESIGN CHOICE - With ARP ON and TO BUS A lit, note bus A carries the arpeggiated notes and the played notes are not passed. With TO BUS A dark, bus A carries the played notes and the arpeggio is available on the ARP jacks only.
- DESIGN CHOICE - RANDOM order uses the deterministic per-instance random source, so a rendered project repeats exactly.

### Open questions

- Whether four voices is the ceiling or only the default; cost grows linearly with voices.
- Whether ORDER needs more patterns (up-down, as played).
- Whether SPREAD should also spread stereo position at DOCK.

### Sources

- SpaceLab original design; MPE per-note controls as defined in the MIDI Polyphonic Expression specification (MIDI Association)

## Loops between modules (settled 2026-12-28)

A cable is a wire. Where cables form a ring, every voltage on it is settled at once, inside the tick; nothing on the ring waits.

### Finding them

- A table says which inputs each output depends on (`depends` in `src/island.blood`). Outputs, cables and inputs make a graph; a strongly connected component with a cable in it is an island; a cable with both ends in one island is an inner cable.
- Not loops: HELIX MOD SINE into MAIN FM (the modulation oscillator does not depend on MAIN FM); MAIN SINE into TIMBRE CV (the sine does not depend on TIMBRE).
- Loops: MAIN WAVE or MAIN SINE into MAIN FM; MAIN WAVE into TIMBRE CV; a module patched to itself through any pair in the table; any ring of such pairs across modules.
- Planning runs when a cable is plugged or pulled or a preset is recalled, in fixed storage. A unit that enters or leaves an island has its jacks and its listeners spliced, as any moved cable is.

### What is solved inside an island

| Unit | Inputs it is solved through | Outputs |
|---|---|---|
| HELIX principal oscillator | MAIN FM, TIMBRE CV, SYM CV | MAIN WAVE, MAIN SINE (the sine through MAIN FM only) |
| PRISM oscillator | FM, MORPH, WARP | OUT 1, OUT 2 |
| APERTURE gate A to D | IN, CV, VEL of that gate | OUT of that gate |
| FLUX filter A, B | IN, MOD, FRQ CV, WID CV, DEP CV of that filter | OUT of that filter |
| SIDEBAND balanced modulator | MOD, CAR, BLEND CV, CAR CV, CAR FM | RING 1 and 2, BLEND 1 and 2 (RING not through BLEND CV) |

- The equations are the modules' own: the 259's circuit; PRISM's tables at the sine of its phase with its 5 Hz DC blocker; the gate's level (1 ms up, 30 ms down) and the two saturating poles of its ladder; the filter's band and low states with its soft knee; the modulator's carrier phase.
- The states of all units in islands are one vector, stepped by Runge-Kutta of order four, four steps a tick. At each stage: outputs now from the states; jacks from the inner cables plus what arrives from outside, which runs straight across the tick; slopes from states and jacks. A step ends early at each of HELIX's corners, at a jump of its modulation wave, and where a gate's level turns between attack and release.
- Every output of a unit in an island is heard through the projector, sixteen ticks late and band-limited. Outside an island a gate and a filter are not delayed, and PRISM is eight ticks late.
- A voice with an island runs HELIX on the scalar path; a patch without an island is untouched and runs in lanes.

### The 40 kHz stage

An output that follows an input with no state between cannot be on a ring: the ring would have no single solution. Inside an island such an output is given one pole at 40 kHz, and the pole's state is the output:

- PRISM's outputs, while an inner cable arrives at MORPH or WARP (or at FM while table B is a scan bank and FM places its window);
- a gate in plain-gain mode;
- a filter's output, while an inner cable arrives at MOD, WID CV or DEP CV;
- RING and BLEND;
- HELIX's FINAL through its AM path, with TO AMP on.

Outside an island nothing has this stage.

### What keeps the cable that waits a tick

SIDEBAND's shifter, ARC, CADENCE, RELAY, VECTOR, DOCK (mixer and preamp), APERTURE's MIX, FLUX's noise and random voltages, the modulation oscillators of HELIX and PRISM (so also SYNC to the main oscillator), every pitch CV jack, HELIX's ORDER CV and INDEX CV, PRISM's MOD FM jack. A ring through any of these is cut where it always was and the closing cable carries the last tick. A cable from one island to another is an ordinary cable and carries the heard value.

### Safety

If a state is not finite or passes 100 V at the end of a tick, the island's states are put back to where the tick began, the outputs stand still for that tick, and the tick is counted. If the tick began past the bound, or 64 ticks in a row are held, the island starts again from rest. A ring whose gain is really above one is held this way: RING into its own MOD input with an outside carrier above 5 V, or a filter with AM into its own input.

### Cost and accuracy

- Without a loop: no extra cost.
- With one, on the build machine (Intel Xeon, 2.3 GHz): 3.2 microseconds a voice and tick for HELIX in its own FM (1.4 unsolved), 6.1 for preset 87 (2.3 unsolved). Open: bring this down.
- Four steps against thirty-two, the three reference loops and HELIX with PRISM, 55 to 1760 Hz: within 0.00002 cents and 0.003 dB in harmonics 1 to 20. Presets 86 and 87 are chaotic at several pitches and are compared by long-term spectrum (`python3 tools/b259_loops.py`).

### Open questions

- Whether pitch CV jacks should be solved inside an island (exponential FM of an oscillator by itself).
- Whether the guard's 100 V is right for FLUX's states, which pass it in a self-oscillating patch while its output stays within 10 V.
