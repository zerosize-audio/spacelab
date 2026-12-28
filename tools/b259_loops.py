#!/usr/bin/env python3
"""Phase 4's acceptance: loops solved inside the tick (src/island.blood, src/island_solve.blood).

    python3 tools/b259_loops.py              # run everything with `blood test --release`, then measure
    python3 tools/b259_loops.py --measure    # measure what is already in build/b259
    python3 tools/b259_loops.py --accept     # only the six loops: steps against steps, and against the engine before
    python3 tools/b259_loops.py --clicks     # only plugging and pulling a cable that closes a loop
    python3 tools/b259_loops.py --random     # only the ten minutes of random patches
    python3 tools/b259_loops.py --cost       # only what an island costs
    python3 tools/b259_loops.py --pairs      # only the WAV files to listen to, into build/loops

The measurements are made by the tests named "render: islands, ..." and "cost: island, ..." in
src/island_accept_tests.blood, which run only while build/b259/on is there.

1. Six loops (MAIN WAVE into its own TIMBRE CV; into its own MAIN FM; the same through gate A;
   HELIX and PRISM into each other's FM; preset slots 86 and 87), HELIX at 55, 110, 220, 880 and
   1760 Hz. Two seconds to settle, the pitch counted from HELIX's phase over the second of them,
   then twenty harmonics of MAIN WAVE under a Hann window of one second. Four steps a tick against
   thirty-two: within 0.1 cents and 0.1 dB in every one of the twenty harmonics that is within
   100 dB of the strongest (below that the measurement is rounding).
   A case is chaotic when two four-step runs that start 1e-9 apart (HELIX's phase, in cycles, moved
   after 10 ms) are a thousand times further apart after three seconds: more than 1e-6 of the wave
   (rms of the difference over the last tenth of a second, over the rms of the wave). The runs of a
   case that is not chaotic stay within 1e-10. Such a case is not held
   to the harmonics; its long-term spectrum is: twenty seconds, in third-octave bands from 50 Hz to
   20 kHz, every band within 40 dB of the strongest within 1 dB.
2. Two steps against four must differ by more than four against eight: in the harmonics, and in
   the pitch where either difference is above the 1e-9 cents the pitch is counted to.
3. Clicks: the largest step from one output sample to the next in the 53 ms after a cable that
   closes a loop goes in or comes out, over the peak; with the islands solved it must not be
   larger than with every loop waiting a tick, as before.
4. Ten minutes of random patches: no sample that is not finite; the held ticks are listed.
5. Cost: one voice, a million ticks, solved and not.
"""
import os, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b259_accept as acc

OUT = acc.OUT
PAIRS = os.path.join(acc.ROOT, "build", "loops")
CASES = ["MAIN WAVE into its own TIMBRE CV (+0.6), TIMBRE 0.35", "MAIN WAVE into its own MAIN FM (0.6), TIMBRE 0.35",
         "MAIN WAVE through gate A into MAIN FM (0.6)", "HELIX and PRISM into each other's FM (0.6 each)",
         "slot 86 CROSSTALK", "slot 87 FEEDBACK BLOOM"]
PITCH = (55, 110, 220, 880, 1760)


def colour(a, r, floor_db):
    keep = r[1:] > r[1:].max() * 10 ** (-floor_db / 20)
    return float(np.max(np.abs(20 * np.log10(np.maximum(a[1:][keep], 1e-300) / r[1:][keep]))))


def cents(a, r):
    return 1200 * np.log2(a[0] / r[0]) if a[0] > 0 and r[0] > 0 else float("nan")


def bands(y):
    """Third-octave band levels, dB, 50 Hz to 20 kHz, of a run at 96 kHz."""
    n = 16384
    w = np.hanning(n)
    psd = np.zeros(n // 2 + 1)
    for k in range(0, len(y) - n, n // 2):
        psd += np.abs(np.fft.rfft(w * y[k:k + n])) ** 2
    f = np.fft.rfftfreq(n, 1 / 96000)
    out = []
    c = 50.0
    while c < 20000:
        m = (f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6))
        out.append(10 * np.log10(psd[m].sum() + 1e-300))
        c *= 2 ** (1 / 3)
    return np.array(out)


def accept():
    ok = True
    before = []
    print("1 and 2. Four steps against thirty-two; two against four and four against eight.")
    for c, name in enumerate(CASES):
        y = np.fromfile(os.path.join(OUT, "isl_%d.f64" % c)).reshape(5, 6, 21)
        print("   %s" % name)
        for p, hz in enumerate(PITCH):
            today, r32, r8, r4, r2, sep = y[p]
            chaotic = sep[0] > 1e-6
            row = "      %4d Hz (plays %8.3f Hz): apart after 3 s %.1e of the wave: %s." % (hz, r32[0], sep[0], "CHAOTIC" if chaotic else "not chaotic")
            d432 = (abs(cents(r4, r32)), colour(r4, r32, 100))
            d24 = (abs(cents(r2, r4)), colour(r2, r4, 100))
            d48 = (abs(cents(r4, r8)), colour(r4, r8, 100))
            if chaotic:
                a = bands(np.fromfile(os.path.join(OUT, "isl_long_%d_%d_4.f64" % (c, p))))
                b = bands(np.fromfile(os.path.join(OUT, "isl_long_%d_%d_32.f64" % (c, p))))
                keep = b > b.max() - 40
                worst = float(np.max(np.abs(a[keep] - b[keep])))
                good = worst <= 1.0
                row += " Long-term spectrum, 4 against 32 steps: %.2f dB (target 1 dB) %s." % (worst, "pass" if good else "FAIL")
                row += " (harmonics: %.1e cents, %.1e dB)" % d432
            else:
                good = d432[0] <= 0.1 and d432[1] <= 0.1
                row += " 4 against 32: %.1e cents, %.1e dB (targets 0.1, 0.1) %s." % (d432[0], d432[1], "pass" if good else "FAIL")
                if not good: row += " (Among the harmonics within 40 dB of the strongest: %.1e dB.)" % colour(r4, r32, 40)
                # the pitch is counted to about 1e-9 cents: below that the two differences are rounding
                conv = d24[1] > d48[1] and (d24[0] >= d48[0] or max(d24[0], d48[0]) < 1e-9)
                row += " 2 against 4: %.1e cents, %.1e dB; 4 against 8: %.1e cents, %.1e dB: %s." % (d24[0], d24[1], d48[0], d48[1], "converges" if conv else "DOES NOT SHOW CONVERGENCE")
                good = good and conv
            ok = ok and good
            print(row)
            before.append((name, hz, cents(today, r32), colour(today, r32, 40), chaotic))
    print("   The engine before (every loop waits) against the loop solved in 32 steps: cents, and the largest difference among harmonics 1-20 within 40 dB of the strongest.")
    for name, hz, c, d, chaotic in before:
        print("      %-52s %4d Hz  %+9.3f cents  %6.2f dB%s" % (name, hz, c, d, "   (chaotic: the harmonics of one second are one draw)" if chaotic else ""))
    return ok


def clicks():
    y = np.fromfile(os.path.join(OUT, "isl_clicks.f64")).reshape(4, 2, 4)
    names = ["MAIN WAVE into TIMBRE CV", "MAIN WAVE into MAIN FM", "gate A's output into MAIN FM", "MAIN WAVE into PRISM's FM, PRISM already in HELIX's"]
    ok = True
    print("3. Clicks: the largest step between two output samples over the peak, when the cable goes in, when it comes out, and while it stays in.")
    for c, name in enumerate(names):
        t, n = y[c]
        good = n[0] / n[3] <= t[0] / t[3] * 1.0001 and n[1] / n[3] <= t[1] / t[3] * 1.0001
        ok = ok and good
        print("   %-52s before: in %.4f, out %.4f, stays %.4f;  solved: in %.4f, out %.4f, stays %.4f  %s" % (name, t[0] / t[3], t[1] / t[3], t[2] / t[3], n[0] / n[3], n[1] / n[3], n[2] / n[3], "pass" if good else "FAIL"))
    return ok


def random():
    y = np.fromfile(os.path.join(OUT, "isl_random.f64"))
    with_island, bad = y[-2:]
    rows = y[:-2].reshape(-1, 6)
    held = rows[rows[:, 1] > 0]
    units = ["HELIX", "PRISM", "gate A", "gate B", "gate C", "gate D", "filter A", "filter B", "modulator"]
    print("4. %d random patches, two seconds each (%.0f minutes): %d with an island, %d samples not finite, nothing allocated (the test's budget). Ticks held: %d, in %d patches." % (len(rows), len(rows) * 2 / 60, with_island, bad, rows[:, 1].sum(), len(held)))
    for k, holds, ncab, count, mask, peak in held:
        print("      patch %3d: %6d ticks held; %2d cables, %d islands of %s; peak %.2f" % (k, holds, ncab, count, ", ".join(u for i, u in enumerate(units) if int(mask) >> i & 1), peak))
    return bad == 0


def cost():
    best = {}
    for run in range(3):
        for row in acc.engine_tests(["cost: island", "cost: engine, nothing"]).splitlines():
            part = row.split(" ms ", 1)
            if len(part) == 2 and "cost: " in part[1]:
                name = part[1].split("cost: ", 1)[1]
                best[name] = min(best.get(name, 1e9), float(part[0]))
    idle = best.pop("engine, nothing, for the time it takes to start", 0.0)
    print("5. Cost of one voice, the whole patch, the best of three runs less the %.0f ms an engine takes to start. A tick is 1/96000 s, so 104 ns a tick is 1%% of a core." % idle)
    for name in sorted(best):
        ns = best[name] - idle
        print("   %6.0f ns a tick, %5.2f%% of a core: %s" % (ns, ns * 96000 / 1e7, name.replace("island, ", "").replace(", a million ticks", "")))


def pairs():
    os.makedirs(PAIRS, exist_ok=True)
    names = ["loop_timbre_cv", "loop_main_fm_through_gate", "loop_helix_prism_fm", "loop_main_fm", "slot86_crosstalk", "slot87_feedback_bloom"]
    notes = []
    for c, name in enumerate(names):
        raw = [np.fromfile(os.path.join(OUT, "isl_pair_%d_%s.f64" % (c, w))) for w in ("before", "after")]
        held = [int(r[-1]) for r in raw]
        y = [r[:-1].reshape(-1, 2) for r in raw]
        rms = [np.sqrt(np.mean(v ** 2)) for v in y]
        gain = [1.0, rms[0] / rms[1] if rms[1] > 0 else 1.0]
        top = max(np.abs(y[0]).max() * gain[0], np.abs(y[1]).max() * gain[1])
        both = min(1.0, 0.89 / top) if top > 0 else 1.0
        for v, g, w in zip(y, gain, ("before", "after")):
            pcm = np.clip(np.round(v * g * both * 8388607), -8388608, 8388607).astype("<i4")
            data = pcm.reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
            with wave.open(os.path.join(PAIRS, "%d_%s_%s.wav" % (c + 1, name, w)), "wb") as f:
                f.setnchannels(2); f.setsampwidth(3); f.setframerate(48000); f.writeframes(data)
        notes.append("%d_%s: rms before %.1f dBFS, after %.1f dBFS; the 'after' file is turned by %+.2f dB to match, then both by %+.2f dB. Ticks held by the guard in 'after': %d." % (c + 1, name, 20 * np.log10(rms[0] + 1e-30), 20 * np.log10(rms[1] + 1e-30), 20 * np.log10(gain[1]), 20 * np.log10(both), held[1]))
    text = open(os.path.join(HERE, "loops_listening.txt")).read() if os.path.exists(os.path.join(HERE, "loops_listening.txt")) else ""
    open(os.path.join(PAIRS, "LISTEN.txt"), "w").write(text + "\nLevels\n" + "\n".join(notes) + "\n")
    print("wrote %d WAV files and LISTEN.txt to %s" % (2 * len(names), PAIRS))
    for n in notes: print("   " + n)


if __name__ == "__main__":
    only = [a for a in ("--accept", "--clicks", "--random", "--cost", "--pairs") if a in sys.argv]
    want = lambda a: not only or a in only
    if "--measure" not in sys.argv:
        pattern = []
        if want("--accept"): pattern += ["render: islands, MAIN", "render: islands, HELIX", "render: islands, slot"]
        if want("--clicks"): pattern += ["render: islands, clicks"]
        if want("--random"): pattern += ["render: islands, ten minutes"]
        if want("--pairs"): pattern += ["render: islands, the pairs"]
        if pattern: acc.engine_tests(pattern)
    results = []
    if want("--accept"): results.append(accept())
    if want("--clicks"): results.append(clicks())
    if want("--random"): results.append(random())
    if want("--cost") and "--measure" not in sys.argv: cost()
    if want("--pairs"): pairs()
    print("RESULT %s" % ("ok" if all(results) else "FAILED"))
    sys.exit(0 if all(results) else 1)
