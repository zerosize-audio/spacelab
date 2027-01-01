"""How deep the real 259's modulation oscillator swings the pitch for a given AM: the one setting that pins FM_INDEX.

    python3 tools/b259_index_fit.py                 # the model's constants against the stored cycle (tools/real_modulation.json)
    python3 tools/b259_index_fit.py clip.wav        # measure a cycle again from 259_Amp_n_Pitch_Mod, decoded to WAV, and fit it

The recording has no stated licence: keep it out of the repository. With TO PITCH and TO AMPLITUDE both on, one knob sets
both through the index vactrols. The level's curve over a cycle gives the vactrols' resistance, by the AM of the drawings;
the pitch's ramp gives the swing. FM_INDEX is the swing over the share at that resistance.
"""
import json, os, sys
import numpy as np
from scipy.signal import lfilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b259_reference as ref

SR = 44100; BINS = 48
HERE = os.path.dirname(os.path.abspath(__file__))


def track(x, hop=256, width=2048, low=14.0, high=400.0):
    """Time, pitch, level and clarity, a row every `hop` samples."""
    a = np.exp(-2 * np.pi * 1500 / SR); y = lfilter([1 - a], [1, -a], lfilter([1 - a], [1, -a], x))
    lmin, lmax = int(SR / high), int(SR / low); rows = []
    for s in range(0, len(y) - width - lmax - 1, hop):
        w = y[s:s + width]; e0 = np.dot(w, w); seg = y[s:s + width + lmax + 1]
        num = np.correlate(seg, w, "valid")[:lmax + 1]; c2 = np.cumsum(np.r_[0, seg ** 2]); den = c2[width:width + lmax + 1] - c2[:lmax + 1]
        ac = num / np.sqrt(e0 * den + 1e-20); ac[:lmin] = -1
        peaks = [l for l in range(lmin + 1, lmax) if ac[l] > ac[l - 1] and ac[l] >= ac[l + 1]]
        level = 10 * np.log10(e0 / width + 1e-12)
        if not peaks: rows.append(((s + width / 2) / SR, np.nan, level, 0.0)); continue
        best = max(ac[l] for l in peaks); l = next(l for l in peaks if ac[l] > best - 0.05)
        d = 0.5 * (ac[l - 1] - ac[l + 1]) / ((ac[l - 1] - 2 * ac[l] + ac[l + 1]) or 1)
        rows.append(((s + width / 2) / SR, SR / (l + d), level, ac[l]))
    return np.array(rows)


def fold(rows, period, start):
    t, f, level, clear = rows.T; b = ((((t - start) / period) % 1.0) * BINS).astype(int)
    pitch = np.full(BINS, np.nan); lev = np.full(BINS, np.nan)
    for k in range(BINS):
        s = b == k
        if s.sum():
            lev[k] = np.mean(level[s]); g = s & (clear > 0.85) & ~np.isnan(f)
            if g.sum() >= max(2, 0.6 * s.sum()): pitch[k] = np.median(f[g])
    return pitch, lev


def one_pole(x, hz, high):
    a = np.exp(-2 * np.pi * hz / SR); low = lfilter([1 - a], [1, -a], x); return x - low if high else low


def recorded(y, gain=3.0):
    """The recording chain of real259_harmonics.json, in time."""
    z = one_pole(y / 10.0, 10.5, True) * gain; z = z / (1 + np.abs(z) ** 2.55) ** (1 / 2.55)
    return one_pole(one_pole(one_pole(z, 24.0, True), 2200.0, False), 22000.0, False)


def share_at(ohms):
    m2 = 1 / (1 / 22e3 + 1 / (ohms + 22e3)); return m2 / (ohms + m2) * 22e3 / (ohms + 22e3)


def model_cycle(period, slope, depth, share, cycles=8):
    """The reference's sine with a falling saw of 5 to 0 V into the pitch and the balanced modulator, as recorded."""
    n = int(period * SR * cycles); m = 5.0 * (1 - (np.arange(n) / SR / period) % 1.0)
    f0 = -slope * period / 2 / depth; f = ref.frequency(f0, depth * (m - 2.5) / 2.5)
    n2 = 4 - 0.4008 * m; rg = n2 / ((15 - n2) / 30.1e3 - n2 / 20e3); gain = 5 / 3 * rg / (rg + 12e3) - 2 / 3   # [D], as in final()
    y = ref.MAKEUP * ref.SINE * (-33 / 82 + (33 / 6.28 + 1) * gain * share) * np.sin(2 * np.pi * np.cumsum(f) / SR)
    rows = track(recorded(y)); return rows[rows[:, 0] > period]


def errors(pitch, level, period, slope, depth, share):
    rows = model_cycle(period, slope, depth, share); best = None
    for start in np.arange(0, period, period / BINS):
        p, l = fold(rows, period, start); ok = ~np.isnan(pitch) & ~np.isnan(p)
        if ok.sum() < 10: continue
        ep = np.sqrt(np.mean((pitch[ok] - p[ok]) ** 2)); d = level - l; el = np.sqrt(np.mean((d - np.mean(d)) ** 2))
        if best is None or el + ep / 3 < best[0]: best = (el + ep / 3, ep, el)
    return best


def main():
    stored = json.load(open(os.path.join(HERE, "real_modulation.json")))["259"]
    period, slope = stored["period_s"], stored["slope_hz_per_s"]
    if len(sys.argv) > 1:
        from scipy.io import wavfile
        rate, x = wavfile.read(sys.argv[1]); assert rate == SR
        x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x; x /= np.abs(x).max()
        rows = track(x); rows = rows[(rows[:, 0] > 0.20) & (rows[:, 0] < 2.40)]
        start = max((s for s in np.arange(0.20, 0.20 + period, 0.002) if not np.isnan(fold(rows, period, s)[0][:8]).any()), key=lambda s: np.nanmax(fold(rows, period, s)[0]))
        pitch, level = fold(rows, period, start)
        grid = [(errors(pitch, level, period, slope, d, share_at(r)), d, r) for d in (0.84, 0.88, 0.92, 0.96, 1.0) for r in (10e3, 13e3, 16e3, 18e3, 20e3, 22e3, 25e3, 28e3, 34e3)]
        for (c, ep, el), d, r in sorted(grid)[:5]:
            print("swing %.2f of the pitch, vactrols %2.0f kilohm (share %.3f): pitch %.1f Hz, level %.1f dB; FM_INDEX %.2f" % (d, r / 1e3, share_at(r), ep, el, d / share_at(r)))
    else:
        pitch = np.array([np.nan if v is None else v for v in stored["folded"]["pitch_hz"]]); level = np.array(stored["folded"]["level_db"])
    ok = True
    for ohms in (18e3, 19e3, 20e3):
        share = share_at(ohms); depth = ref.FM_INDEX * share; c, ep, el = errors(pitch, level, period, slope, depth, share)
        good = ep <= 3.0 and el <= 2.0; ok = ok and good
        print("the model at %2.0f kilohm: share %.3f, swing %.2f of the pitch; against the real cycle: pitch %.1f Hz (limit 3), level %.1f dB (limit 2)  %s" % (ohms / 1e3, share, depth, ep, el, "PASS" if good else "FAIL"))
    was = 5.0 * (1 / 19e3) / ref.vactrol_conductance(8.0)
    print("for scale, the law before (5 times the conductance over its full value) swings the pitch by %.3f at 19 kilohm" % was)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
