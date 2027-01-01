#!/usr/bin/env python3
"""Reference model of the Buchla 259's principal oscillator, from drawings B2590-2A, -3A and -4A.

Offline and slow on purpose: 3.072 MHz, linear parts by FFT. It is the oracle that the plugin is
tested against, not code to port. Needs numpy only.

    python3 b259_reference.py golden.json      # harmonic levels of the test settings
    python3 b259_reference.py demo.wav         # a short tour of the controls

Volts, ohms, farads, seconds. Controls t, s, o, i run 0..1. [D] = read or derived from the drawing.
[P] = published (DAFx-17 paper 82). [M] = measured from recordings of a real 259 (real259_harmonics.json).
[C] = to calibrate against a real unit; the value is a guess.

Sign convention: that of the recordings, folder path positive. MEASURED = True keeps that unit's own
traits (leaning core, second harmonic, JFET distortion); False gives a perfectly trimmed 259.
"""
import json, sys, wave
import numpy as np

RATE = 96_000 * 32
TAU = 2 * np.pi
SINE = 2.5                      # [D] peak; the drawing marks sine and saw at 2.5 V
TRIANGLE = 2.27                 # [D] peak, from the marked 5 V peak-to-peak saw
DIODE_NVT, DIODE_IS = 0.0453, 2.52e-9   # [C] small-signal silicon diode
TH = np.array([0.6, 2.994, 5.46, 1.8, 4.08])                       # [D][P]
WEIGHT = np.array([-12.0, -27.7778, -21.4286, 17.6471, 36.3636])   # [D][P]
SLOPE = np.array([0.833333, 0.376811, 0.282885, 0.574316, 0.267284])  # [D][P]
A_MIN = SINE * 3.3 / 71.3 * (1 + 33 / 15)   # [D] 0.370 V: under the first fold, so TIMBRE 0 is a sine
A_MAX = 7.8                     # [M] the peak the amplifier is asked for at full TIMBRE; trimmed per unit
RAIL = 5.9                      # [M] where that amplifier clips: its supply is +-6 V
BYPASS = 0.53                   # [M] share of the treble that passes round the folder by C22A (1 as I read the drawing)
MEASURED = True
SINE_H2 = -0.05                 # [M] second harmonic of the sine itself, as cos 2 theta
JFET_H2, JFET_H3 = 0.026, 0.06  # [M] added by the half-open JFET, gone at full TIMBRE
FADE = 4.0                      # [M] 22k over the harmonics vactrol at full TIMBRE: a fifth of the sine stays
T_START = 0.10                  # [C] where TIMBRE starts to open the JFET
VACTROL_R1, VACTROL_GAMMA = 700.0, 0.9      # [C] ohms at 1 mA, and slope of log R over log I


POLE_AMP = 1 / (TAU * 33e3 * 470e-12)       # [D] 10.26 kHz: R215/C22 before the folder, R293/C28 at the output
POLE_FOLD = 1 / (TAU * 1.2e6 * 100e-12)     # [D][P] 1.326 kHz: R245/C24
POLE_COUPLING = 1.45                        # [D] Hz: 10 uF into the mixer's resistors
FM_JACK = 5 / 47e3 / 43.3e-6                # [D] 2.46: deviation over pitch for 5 V at full amount
FM_INDEX = 4.0                              # [M] the same for the modulation oscillator, per unit of the index vactrols' share
MAKEUP = 1.92                               # SpaceLab's level: 2.5 V rms at TIMBRE 0


def lowpass(x, hz):
    """One pole, zero state, by FFT over a zero-padded copy."""
    n = len(x); f = np.fft.rfftfreq(2 * n, 1 / RATE)
    return np.fft.irfft(np.fft.rfft(x, 2 * n) / (1 + 1j * f / hz), 2 * n)[:n]


def fold(v):
    """The five cells and the straight path: volts in, volts out, before the output filter."""
    y = 5.0 * v
    for th, w, g in zip(TH, WEIGHT, SLOPE):
        y = y + w * g * (v - np.clip(v, -th, th))
    return y


def _dead_zone_table():
    """Triangle through the anti-parallel diodes into R182 with R181's branch: X over T."""
    x = np.linspace(-3, 3, 24001); load = 7.67e3          # 10k || 33k
    return x + DIODE_NVT * np.arcsinh(x / (load * 2 * DIODE_IS)), x


_DZ = _dead_zone_table()


def symmetry_volts(s):          # [D] IC27a: 0 V at "even", -10.8 V with the knob at "odd"
    return -10.8 * s


def mirror_gain(s):
    """Gain of the second inverter in its inverting half cycles: +1 is the saw, -1 the M wave."""
    n1 = -6.01 - 0.294 * symmetry_volts(s)               # [D] the servo's node
    g = -((15 + n1) / 30.1e3 + n1 / 20e3) / n1           # [D] conductance the servo sets
    g = max(g, 1e-9)
    return 3 / (18e3 * g + 1) - 2


def lean_at(f0):
    """[M] The core rises faster than it falls: 10% at 55 Hz, 5% at 200 Hz, none at 600 Hz."""
    return 0.13 * np.exp(-f0 / 230) if MEASURED else 0.0


def core(theta, lean):
    """Triangle -1..1, crossing zero upwards at theta = 0; the rise takes (1 - lean) / 2 of the cycle."""
    d = (1 - lean) / 2; c = np.mod(theta / TAU + d / 2, 1.0); rising = c < d
    return np.where(rising, 2 * c / d - 1, 1 - 2 * (c - d) / (1 - d)), rising


def harmonics_wave(tri, rising, s):
    """Saw an octave up at s = 0, M wave at s = 1. Made from the triangle, not from the sine."""
    x = np.interp(TRIANGLE * tri, *_DZ)
    saw = np.where(rising, 1.47 * x, -1.424 * x)         # [D] IC26a: the two halves are not quite equal
    return -np.where(tri >= 0, saw, mirror_gain(s) * saw)    # [M] opposite in sign to the folder path


def vactrol_conductance(milliamps):
    return np.maximum(milliamps, 1e-6) ** VACTROL_GAMMA / VACTROL_R1


def final(theta, t, s, o, timbre_mod=None, index=0.0, am_mod=None, lean=0.0):
    """The FINAL output for a phase `theta` (radians). `t` may be an array: TIMBRE CV is fast.
    `timbre_mod`/`am_mod`: the modulation oscillator, 0..5 V, or None where its switch is off."""
    n = len(theta); tri, rising = core(theta, lean); unit = np.sin(np.pi / 2 * tri); h2 = SINE_H2 * MEASURED
    sine = SINE * (unit + h2 * (1 - 2 * unit ** 2))
    # TIMBRE node [D]: the knob through 39k, the modulator through the index vactrol, 33k to ground
    vp = 12 * (1 - np.broadcast_to(np.asarray(t, float), (n,)))
    if timbre_mod is not None and index > 0:
        gi = vactrol_conductance(8.0 * index)
        vp = (vp / 39e3 + timbre_mod * gi) / (1 / 39e3 + 1 / 33e3 + gi)
    else:
        vp = vp * 33 / 72
    te = np.clip(1 - vp / 5.5, 0, 1)
    # folder drive [D]: a JFET sets the gain; its conductance is linear in the control
    open_ = np.clip((te - T_START) / (1 - T_START), 0, 1)
    g = open_ * (A_MAX / (SINE * 3.3 / 71.3) - 3.2) / 33e3
    half = np.clip((A_MAX - A_MIN - 33e3 * g * SINE * 3.3 / 71.3) / 1.9, 0, 1) * np.minimum(1, open_ / 0.05) * MEASURED
    vplus = SINE * 3.3 / 71.3 * (unit + (h2 + JFET_H2 * half) * (1 - 2 * unit ** 2) + JFET_H3 * half * (3 * unit - 4 * unit ** 3))
    v_off = (15 * 130 + symmetry_volts(s) * 150) / 280   # [D] R203/R204
    i_off = v_off * g / (1 + g * (69.6e3 + 200e3))       # [D] through the twin JFET and R201A
    x = np.clip(vplus + lowpass(33e3 * (vplus * (1 / 15e3 + g) + i_off), POLE_AMP), -RAIL, RAIL)
    # C22A passes some treble straight round the folder [D], a share of BYPASS [M]
    y = BYPASS * x + lowpass(fold(x) - BYPASS * x, POLE_FOLD)
    y = np.clip(y - lowpass(y, POLE_COUPLING), -5.1, 5.1)    # [D] 10 uF coupling; diode bridge and 3.9 V zener
    # harmonics branch [D]: TIMBRE fades from the sine to the saw/M wave, by a slow vactrol
    te_slow = float(np.mean(te))
    stay = 1 / (1 + FADE * max(te_slow, 1e-6) ** VACTROL_GAMMA)              # [M] share of the sine: 1 at 0, 0.2 at full
    vb = stay * sine + (1 - stay) * harmonics_wave(tri, rising, s)
    harm = vb * (1 + 12 / 22) - sine * 12 / 22
    # ORDER [D]: two vactrols driven against each other
    share = np.clip(o, 0, 1); ge, gf = vactrol_conductance(6 * (1 - share)), vactrol_conductance(6 * share)
    mixed = (y * ge + harm * gf) / (ge + gf) * (1 + 10 / 6.8)
    # AM [D]: a balanced modulator beside the straight path
    v3 = np.zeros(n)
    if am_mod is not None and index > 0:
        n2 = 4 - 0.4008 * am_mod; rg = n2 / ((15 - n2) / 30.1e3 - n2 / 20e3)
        gain = 5 / 3 * rg / (rg + 12e3) - 2 / 3
        rh = 1 / vactrol_conductance(8.0 * index); m2 = 1 / (1 / 22e3 + 1 / (rh + 22e3))
        v3 = mixed * gain * m2 / (rh + m2) * 22e3 / (rh + 22e3)
    return MAKEUP * (lowpass(-mixed * 33 / 82 + v3 * 33 / 6.28, POLE_AMP) + v3)


def index_share(index):
    """What the index vactrols pass at an LED current of `index` of 8 mA. [D]"""
    rh = 1 / vactrol_conductance(8.0 * index); m2 = 1 / (1 / 22e3 + 1 / (rh + 22e3))
    return m2 / (rh + m2) * 22e3 / (rh + 22e3)


INDEX_A, INDEX_POWER, INDEX_OHMS = 3.464, 1.4, 1136.212   # [P] the vactrol curve of Parker and D'Angelo's gate model: ohms = A / amperes ** POWER + OHMS
INDEX_TRIMMED = 0.2830592925839673                       # the knob where that curve gives the measured setting: full AM, share 0.235


def index_ohms(knob):
    """The index vactrols' resistance with the INDEX knob at 0..1: LED current the knob's share of 8 mA [C], the published curve [P]."""
    return INDEX_A / (8e-3 * min(max(knob, 1e-6), 1.0)) ** INDEX_POWER + INDEX_OHMS


def index_grade(knob):
    """The INDEX knob as the voice takes it: the LED current, 0..1 of 8 mA, at which the voice's own vactrol law has that resistance."""
    if knob <= 0: return 0.0
    return float((VACTROL_R1 / index_ohms(knob)) ** (1 / VACTROL_GAMMA) / 8.0)


def fm_depth(index):
    """Deviation over pitch for the modulation wave's full swing, at an LED current of `index` of 8 mA. [M] at one setting."""
    return FM_INDEX * index_share(index) if index > 0 else 0.0


def frequency(f0, fm):
    """Linear FM of the exponential converter's reference current: it stops at zero, it does not reverse. [D]"""
    return f0 * np.maximum(0.0, 1.0 + fm)


def harmonic_levels(t, s, o, f0=110.0, count=32):
    n = int(RATE * 0.5); k = np.arange(n) / RATE; y = final(TAU * f0 * k, t, s, o, lean=lean_at(f0))[n // 5:]
    cycles = int(len(y) * f0 / RATE); y = y[-int(round(cycles * RATE / f0)):]; w = np.hanning(len(y)); k = np.arange(len(y)) / RATE
    return [float(2 * abs(np.sum(w * y * np.exp(-1j * TAU * h * f0 * k))) / w.sum()) for h in range(1, count + 1)]


SETTINGS = [(t, s, o) for o in (0.0, 0.5, 1.0) for s in (0.0, 1.0) for t in (0.0, 0.35, 0.7, 1.0)]


def write_wav(path, x, rate=48_000):
    q = (np.clip(x, -1, 1) * 8388607).astype(np.int32)
    with wave.open(path, "wb") as f:
        f.setnchannels(1); f.setsampwidth(3); f.setframerate(rate)
        f.writeframes(np.stack([q & 255, (q >> 8) & 255, (q >> 16) & 255], 1).astype(np.uint8).tobytes())


def to_48k(y):
    z = np.fft.rfft(y); m = len(y) // (RATE // 48_000); return np.fft.irfft(z[: m // 2 + 1], m) * m / len(y)


def demo():
    out = []
    def part(seconds, f0, t, s, o, fm=None, **kw):
        n = int(seconds * RATE); k = np.arange(n) / RATE; u = k / seconds
        f = frequency(f0, 0 if fm is None else fm(k, u)); th = TAU * np.cumsum(f * np.ones(n)) / RATE
        y = to_48k(final(th, t(u) if callable(t) else t, s, o, lean=lean_at(f0), **{a: (b(k) if callable(b) else b) for a, b in kw.items()}))
        e = np.minimum(1, np.minimum(np.arange(len(y)), np.arange(len(y))[::-1]) / 480); out.extend([y / np.sqrt(np.mean(y ** 2)) * 0.13 * e, np.zeros(9600)])
    swell = lambda u: 0.5 - 0.5 * np.cos(TAU * u)
    tri = lambda hz: (lambda k: 2.5 + 2.5 * (2 / np.pi) * np.arcsin(np.sin(TAU * hz * k)))
    part(3, 55, swell, 1.0, 0.0); part(3, 55, swell, 0.0, 0.0)
    part(3, 110, 0.8, 0.0, 1.0); part(3, 110, 0.8, 1.0, 1.0)
    part(3, 110, 0.35, 0.5, 0.0, fm=lambda k, u: 2.5 * swell(u) * (2 / np.pi) * np.arcsin(np.sin(TAU * 165 * k)))
    part(3, 82.4, 0.3, 0.3, 0.0, timbre_mod=tri(55.0), index=0.5)
    part(3, 110, 0.6, 0.5, 0.3, am_mod=tri(77.0), index=0.8)
    return np.concatenate(out)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "golden.json"
    if path.endswith(".wav"):
        write_wav(path, demo())
    else:
        json.dump({"f0": 110.0, "settings": [{"timbre": t, "symmetry": s, "order": o, "harmonics_volts": harmonic_levels(t, s, o)} for t, s, o in SETTINGS]}, open(path, "w"), indent=1)
