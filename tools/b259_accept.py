#!/usr/bin/env python3
"""Measures HELIX's 259 voice (src/b259_voice.blood) against tools/b259_reference.py.

    python3 tools/b259_accept.py             # render with `blood test --release`, then measure
    python3 tools/b259_accept.py --measure   # measure the renders already in build/b259
    python3 tools/b259_accept.py --cost      # what a tick costs, alone and in the engine, from a release build
    python3 tools/b259_accept.py --presets   # every factory preset's level against tools/helix_levels_before.json
    python3 tools/b259_accept.py --am        # HELIX's level with TO AMPLITUDE off and on
    python3 tools/b259_accept.py --loops     # loops through HELIX: today's delay, and closed in the tick
    python3 tools/b259_accept.py --fixture   # write src/b259_golden_tests.blood from the reference

The renders are made by the tests named "render: ..." in src/b259_accept_tests.blood, which run
only while build/b259/on is there. Needs numpy and the Blood toolchain on the PATH.

What is measured, and against what:

1. The reference's 24 settings at 110 Hz, with its own estimator (a Hann window over the 44 cycles
   from 0.1 s to 0.5 s after the start from rest): every harmonic within 40 dB of the strongest
   within 0.3 dB, within 50 dB within 0.5 dB.
2. Full fold, saw and M wave at 1.3 and 3.5 kHz: over one second of the steady wave, the strongest
   line below 20 kHz that is not a harmonic, against the strongest harmonic. At least 115 dB down
   at 1.3 kHz and 95 dB at 3.5 kHz.
3. TIMBRE swung by 0.35 round 0.5 at 82, 440 and 1760 Hz on 110 Hz: the difference between the
   voice and the reference below 20 kHz over the half second from 1.0 s, against the reference
   there. At least 50 dB down. The voice takes TIMBRE once a tick and runs it straight between;
   the reference is run with that same TIMBRE, and with the smooth sine for comparison.
"""
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "build", "b259")
sys.path.insert(0, HERE)
import b259_reference as ref

TICK = 96_000
LATE = 16                       # the heard output is this many ticks late


def cost():
    """Nanoseconds a tick, from a million ticks of each `cost:` test in a release build."""
    os.makedirs(OUT, exist_ok=True)
    mark = os.path.join(OUT, "on")
    open(mark, "w").write("on\n")
    try:
        env = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")
        best = {}
        for run in range(3):
            r = subprocess.run(["blood", "test", "--release", "-k", "cost:", "--slowest", "40"], cwd=ROOT, env=env, capture_output=True, text=True)
            for row in r.stdout.splitlines():
                part = row.split(" ms ", 1)
                if len(part) == 2 and "cost: " in part[1] and "cost: engine" not in part[1]:
                    name = part[1].split("cost: ", 1)[1]
                    best[name] = min(best.get(name, 1e9), float(part[0]))
    finally:
        os.remove(mark)
    idle = best.pop("nothing, for the time a test takes to start", 0.0)
    print("cost a voice and tick, the best of three runs of a million ticks, less the %.0f ms a test takes to start:" % idle)
    print("   alone  in lanes  lanes/alone")
    for name, ms in sorted(best.items()):
        if not name.startswith("lanes, "):
            pair = best.get("lanes, " + name)
            if pair is None:
                print("   %5.0f ns                     %s" % (ms - idle, name))
            else:
                print("   %5.0f ns %5.0f ns   %.2f     %s" % (ms - idle, (pair - idle) / 2, (pair - idle) / 2 / (ms - idle), name))


def engine_tests(pattern):
    """Runs the marked tests of src/engine_accept_tests.blood in a release build."""
    os.makedirs(OUT, exist_ok=True)
    mark = os.path.join(OUT, "on")
    open(mark, "w").write("on\n")
    try:
        env = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")
        args = ["blood", "test", "--release", "--timeout", "900", "--slowest", "20"]
        for k in pattern: args += ["-k", k]
        r = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(r.stdout + r.stderr)
        return r.stdout
    finally:
        os.remove(mark)


def trims():
    """The table of DOCK trims in src/presets.blood, dB a slot."""
    text = open(os.path.join(ROOT, "src", "presets.blood")).read()
    body = text.split("const HELIX_TRIM_DB: [f64; 100] = [", 1)[1].split("]", 1)[0]
    return np.array([float(x) for x in body.replace("\n", " ").split(",") if x.strip()])


def presets(measure=True):
    """Every factory preset's level against what it was before HELIX became the 259's circuit."""
    if measure:
        engine_tests(["render: levels"])
    was = json.load(open(os.path.join(HERE, "helix_levels_before.json")))
    a = np.concatenate([np.fromfile(os.path.join(OUT, "levels_%d.f64" % i)) for i in range(5)]).reshape(100, 5)
    now = 10 * np.log10(np.maximum(a[:, 0], 1e-30)); trim = trims()
    print("presets: level in dB re full scale (mean square of both channels; a played preset holds A3 for 3 s, one that plays by itself runs 4 s)")
    print("  slot  before   now  diff  DOCK trim  peak")
    ok = True
    for i in range(100):
        diff = now[i] - was["db"][i]
        if abs(diff) > 0.05 or trim[i] != 0.0:
            good = abs(diff) <= 1.5; ok = ok and good
            print("  %4d  %6.1f %6.1f %+5.1f  %+8.1f  %5.2f%s%s" % (i + 1, was["db"][i], now[i], diff, trim[i], a[i, 1], "  TO AMPLITUDE on" if a[i, 2] else "", "" if good else "  OUTSIDE 1.5 dB"))
    print("  %d presets as loud as before to 0.05 dB and not listed; %s" % (int(np.sum((abs(now - np.array(was["db"])) <= 0.05) & (trim == 0))), "all within 1.5 dB" if ok else "SOME OUTSIDE 1.5 dB"))
    return ok


def am(measure=True):
    """HELIX's MAIN WAVE with TO AMPLITUDE off and on, and what it was before the 259's circuit."""
    if measure:
        engine_tests(["render: HELIX"])
    now = np.fromfile(os.path.join(OUT, "am.f64")).reshape(3, 4)
    was = np.array(json.load(open(os.path.join(HERE, "helix_levels_before.json")))["am"])
    print("HELIX's MAIN WAVE alone, V rms, modulation oscillator a triangle in HIGH at its default pitch:")
    print("  TIMBRE   off   on at INDEX 0   0.5 (against off)   1 (against off)    before: off, on at INDEX 0.5, 1")
    for i, t in enumerate((0.0, 0.5, 1.0)):
        r = now[i]
        print("  %5.1f  %5.2f  %12.2f  %5.2f (%+5.1f dB)   %5.2f (%+5.1f dB)       %5.2f %5.2f %5.2f" % (t, r[0], r[1], r[2], 20 * np.log10(r[2] / r[0]), r[3], 20 * np.log10(r[3] / r[0]), was[i][0], was[i][2], was[i][3]))
    a = np.concatenate([np.fromfile(os.path.join(OUT, "levels_%d.f64" % i)) for i in range(5)]).reshape(100, 5)
    for i in np.flatnonzero(a[:, 2]):
        print("  preset %d holds TO AMPLITUDE: %.1f dB re full scale with it on, %.1f dB with it switched off" % (i + 1, 10 * np.log10(a[i, 0]), 10 * np.log10(a[i, 3])))


def engine_cost():
    out = {}
    for run in range(3):
        for row in engine_tests(["cost: engine"]).splitlines():
            part = row.split(" ms ", 1)
            if len(part) == 2 and "cost: engine, " in part[1]:
                name = part[1].split("cost: engine, ", 1)[1]
                out[name] = min(out.get(name, 1e9), float(part[0]))
    idle = out.pop("nothing, for the time it takes to start", 0.0)
    print("in the engine, the best of three runs, less the %.0f ms an engine takes to start:" % idle)
    for name, ms in out.items():
        if "pair" in name:
            print("   %5.0f ns a voice and tick: %s" % ((ms - idle) / 2, name))
        elif "million" in name:
            print("   %5.0f ns a tick: %s" % (ms - idle, name))
        else:
            print("   %5.0f ms, %.0f%% of real time: %s" % (ms - idle, (ms - idle) / 100.0, name))


def loops(measure=True):
    """Loops through HELIX: today's delayed loop, and the loop closed inside the tick in 2, 4, 8 and 64
    steps, each against the same loop closed in 32 steps."""
    if measure:
        engine_tests(["render: loops"])
    def colour(a, r):
        keep = r[1:] > r[1:].max() * 10 ** (-40 / 20)
        return np.max(np.abs(20 * np.log10(a[1:][keep] / r[1:][keep])))
    for name, path in (("MAIN WAVE into its own MAIN FM, amount 0.6, TIMBRE 0.35", "loop_fm.f64"), ("MAIN WAVE into its own TIMBRE CV, amount +0.6, TIMBRE 0.35", "loop_timbre.f64")):
        y = np.fromfile(os.path.join(OUT, path)).reshape(5, 6, 21)
        print("loop: %s. Cents and the largest difference among harmonics 1-20 within 40 dB of the strongest, against 32 steps closed in the tick:" % name)
        print("   pitch set   32 steps plays    today (17 ticks late)       2 steps            4 steps            8 steps           64 steps")
        for p, hz in enumerate((55, 110, 220, 880, 1760)):
            r = y[p][1]
            row = "   %5d Hz   %9.3f Hz  " % (hz, r[0])
            for i in (0, 4, 3, 2, 5):
                row += "  %+9.3f c %6.3f dB" % (1200 * np.log2(y[p][i][0] / r[0]), colour(y[p][i], r))
            print(row)
        print("   the same in full: 4 steps against 32, and whether the method converges (2 against 4 must differ by more than 4 against 8):")
        for p, hz in enumerate((55, 110, 220, 880, 1760)):
            c = lambda i, j: abs(1200 * np.log2(y[p][i][0] / y[p][j][0]))
            print("   %5d Hz   4 against 32: %.1e cents, %.1e dB;   2 against 4: %.1e cents, %.1e dB;   4 against 8: %.1e cents, %.1e dB" % (hz, c(3, 1), colour(y[p][3], y[p][1]), c(4, 3), colour(y[p][4], y[p][3]), c(3, 2), colour(y[p][3], y[p][2])))


def render():
    os.makedirs(OUT, exist_ok=True)
    mark = os.path.join(OUT, "on")
    open(mark, "w").write("on\n")
    try:
        env = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")
        args = ["blood", "test", "--release", "--timeout", "900"]
        for k in ("render: the reference", "render: full fold", "render: TIMBRE swung", "render: the modulation oscillator", "render: lanes"): args += ["-k", k]
        r = subprocess.run(args, cwd=ROOT, env=env, capture_output=True, text=True)
        print((r.stdout.strip().splitlines() or [r.stderr.strip()])[-1])
        if r.returncode != 0:
            sys.exit(r.stdout + r.stderr)
    finally:
        os.remove(mark)


def golden():
    """The reference's harmonic levels: 24 settings by 32 harmonics, volts."""
    path = os.path.join(OUT, "golden.json")
    if not os.path.exists(path):
        os.makedirs(OUT, exist_ok=True)
        rows = [ref.harmonic_levels(t, s, o) for t, s, o in ref.SETTINGS]
        json.dump(rows, open(path, "w"))
    return np.array(json.load(open(path)))


def levels(y, f0=110.0, count=32):
    """The reference's estimator at the tick rate. `y` starts at the voice's start."""
    n = TICK // 2
    y = y[LATE - 1:][n // 5:n]              # sample k of the render is the wave at (k + 1 - LATE) ticks
    w = np.hanning(len(y)); k = (np.arange(len(y)) + n // 5) / TICK
    return np.array([2 * abs(np.sum(w * y * np.exp(-2j * np.pi * h * f0 * k))) / w.sum() for h in range(1, count + 1)])


# The renders: the voice alone, then each lane of a pair. A lane-1 row holds another case than
# its number: the Blood tests run lane 1 that many cases on.
PATHS = (("the voice alone", "", 0), ("in lanes, lane 0", "_lane0", 0), ("in lanes, lane 1", "_lane1", 1))


def test_golden():
    return all([golden_one(*p) for p in PATHS])


def golden_one(name, suffix, shifted):
    want = golden()
    rows = np.fromfile(os.path.join(OUT, "golden%s.f64" % suffix)).reshape(24, -1)
    y = np.empty_like(rows)
    for j in range(24): y[(j + 7 * shifted) % 24] = rows[j]
    worst40 = (0.0, None); worst50 = (0.0, None)
    for i, (t, s, o) in enumerate(ref.SETTINGS):
        got = levels(y[i]); top = want[i].max()
        for h in range(32):
            rel = 20 * np.log10(want[i][h] / top); err = abs(20 * np.log10(got[h] / want[i][h]))
            where = "TIMBRE %.2f SYMMETRY %.0f ORDER %.1f, harmonic %d (%.1f dB under the strongest)" % (t, s, o, h + 1, -rel)
            if rel >= -40 and err > worst40[0]: worst40 = (err, where)
            if -50 <= rel < -40 and err > worst50[0]: worst50 = (err, where)
    ok = worst40[0] <= 0.3 and worst50[0] <= 0.5
    print("1. golden, %s, harmonics within 40 dB of the strongest: worst %.3f dB (target 0.3) at %s" % ((name,) + worst40))
    print("   golden, %s, harmonics 40 to 50 dB under it:          worst %.3f dB (target 0.5) at %s" % ((name,) + worst50))
    print("   %s" % ("PASS" if ok else "FAIL"))
    return ok


def test_alias():
    return all([alias_one(*p) for p in PATHS])


def alias_one(label, suffix, shifted):
    rows = np.fromfile(os.path.join(OUT, "alias%s.f64" % suffix)).reshape(6, TICK)
    y = np.empty_like(rows)
    for c in range(6): y[(c + 3 * shifted) % 6] = rows[c]
    ok = True
    print("2. %s: the strongest line below 20 kHz that is not a harmonic, against the strongest harmonic:" % label)
    for f, (hz, target) in enumerate(((1300, 115.0), (3500, 95.0))):
        for w, name in enumerate(("full fold", "saw", "M wave")):
            a = np.abs(np.fft.rfft(y[f * 3 + w])) / (TICK / 2)
            a[0] /= 2
            harmonic = np.zeros(len(a), bool); harmonic[::hz] = True
            band = np.arange(len(a)) < 20000
            top = a[harmonic & band][1:].max()
            between = a[~harmonic & band]; at = np.flatnonzero(~harmonic & band)[between.argmax()]
            down = 20 * np.log10(top / between.max())
            rms = 20 * np.log10(top / np.sqrt(np.sum(between ** 2)))
            good = down >= target; ok = ok and good
            print("   %4d Hz %-9s %6.1f dB down at %5d Hz (target %.0f); all of them together %6.1f dB down  %s" % (hz, name, down, at, target, rms, "PASS" if good else "FAIL"))
    return ok


def reference_swing(hz, straight, seconds=1.5):
    n = int(ref.RATE * seconds); k = np.arange(n) / ref.RATE
    if straight:
        ticks = np.arange(int(TICK * seconds) + 2) / TICK
        t = np.interp(k, ticks, 0.5 + 0.35 * np.sin(ref.TAU * hz * ticks))
    else:
        t = 0.5 + 0.35 * np.sin(ref.TAU * hz * k)
    return ref.final(ref.TAU * 110.0 * k, t, 0.0, 0.0, lean=ref.lean_at(110.0))


def test_swing():
    want = {}
    for hz in (82, 440, 1760):
        for straight in (True, False):
            r = reference_swing(hz, straight)[ref.RATE:ref.RATE + ref.RATE // 2]
            want[hz, straight] = np.fft.rfft(r)[:10000] / len(r)
    ok = True
    for label, suffix, shifted in PATHS:
        rows = np.fromfile(os.path.join(OUT, "swing%s.f64" % suffix)).reshape(3, -1)
        y = np.empty_like(rows)
        for c in range(3): y[(c + shifted) % 3] = rows[c]
        print("3. %s: TIMBRE swung by 0.35 round 0.5 on 110 Hz: voice less reference below 20 kHz, against the reference:" % label)
        for i, hz in enumerate((82, 440, 1760)):
            got = y[i][LATE - 1:][TICK:TICK + TICK // 2]
            g = np.fft.rfft(got)[:10000] / len(got)
            line = [-20 * np.log10(np.sqrt(np.sum(abs(g - want[hz, straight]) ** 2) / np.sum(abs(want[hz, straight]) ** 2))) for straight in (True, False)]
            good = line[0] >= 50.0; ok = ok and good
            print("   %4d Hz: %5.1f dB down (target 50) with the same TIMBRE, a value a tick and straight between; %5.1f dB against the reference with the smooth sine  %s" % (hz, line[0], line[1], "PASS" if good else "FAIL"))
    return ok


def test_mod():
    """Not acceptance tests: the modulation oscillator's three ways, which the 24 settings leave out."""
    y = np.fromfile(os.path.join(OUT, "mod.f64")).reshape(2, -1)
    n = int(ref.RATE * 1.5); k = np.arange(n) / ref.RATE
    ticks = np.arange(int(TICK * 1.5) + 2)
    m = np.interp(k, ticks / TICK, np.where(ticks % 1200 <= 600, ticks % 1200, 1200 - ticks % 1200) / 120.0)
    lean = ref.lean_at(110.0)
    both = ref.final(ref.TAU * 110.0 * k, 0.3, 0.3, 0.0, timbre_mod=m, index=0.7, am_mod=m, lean=lean)
    # the reference's FM: the frequency stops at zero; full LED current is 3.94 times the pitch for 2.5 V
    theta = ref.TAU * np.cumsum(ref.frequency(110.0, ref.fm_depth(1.0) * (m - 2.5) / 2.5)) / ref.RATE
    theta = np.concatenate(([0.0], theta[:-1]))
    fm = ref.final(theta, 0.3, 0.3, 0.0, lean=lean)
    print("more: the modulation oscillator, a triangle of 80 Hz, on 110 Hz: voice less reference below 20 kHz, against the reference:")
    for i, (r, name) in enumerate(((both, "into TIMBRE and AM, INDEX 0.7"), (fm, "into the pitch in LOW, full LED current (the frequency stops for 37% of the time)"))):
        got = y[i][LATE - 1:][TICK:TICK + TICK // 2]
        g = np.fft.rfft(got)[:10000] / len(got)
        r = r[ref.RATE:ref.RATE + ref.RATE // 2]
        w = np.fft.rfft(r)[:10000] / len(r)
        print("   %s: %5.1f dB down; peak %.1f V" % (name, -20 * np.log10(np.sqrt(np.sum(abs(g - w) ** 2) / np.sum(abs(w) ** 2))), abs(got).max()))


SWING_FROM, SWING_EVERY, SWING_COUNT = 1600, 16, 128


def fixture():
    """The numbers the regular test suite checks the voice against, as Blood source."""
    want = golden()
    lines = ["namespace spacelab.b259", "",
             "// Generated by `python3 tools/b259_accept.py --fixture` from tools/b259_reference.py: do not edit.", "",
             "/// The reference's harmonic levels, volts: `GOLDEN[setting * 32 + harmonic - 1]` at 110 Hz, the",
             "/// settings in the order of its SETTINGS (ORDER 0, 0.5, 1; within it SYMMETRY 0, 1; within that",
             "/// TIMBRE 0, 0.35, 0.7, 1).",
             "const GOLDEN: [f64; 768] = ["]
    for row in want:
        for i in range(0, 32, 4):
            lines.append("    " + ", ".join(repr(float(x)) for x in row[i:i + 4]) + ",")
    lines += ["]", "",
              "/// The reference's FINAL, volts, with TIMBRE swung by 0.35 round 0.5 at 82, 440 and 1760 Hz on",
              "/// 110 Hz from rest: `SWING[rate * %d + i]` is the wave %d + %d i ticks of 96 kHz after the start." % (SWING_COUNT, SWING_FROM, SWING_EVERY),
              "/// TIMBRE takes its value at each tick and runs straight between.",
              "const SWING: [f64; %d] = [" % (3 * SWING_COUNT)]
    for hz in (82, 440, 1760):
        # a second and a half, though only its start is kept: the reference's filters wrap round the end of a short run
        r = reference_swing(hz, True)
        row = r[(SWING_FROM + SWING_EVERY * np.arange(SWING_COUNT)) * (ref.RATE // TICK)]
        for i in range(0, SWING_COUNT, 4):
            lines.append("    " + ", ".join(repr(float(x)) for x in row[i:i + 4]) + ",")
    lines.append("]")
    open(os.path.join(ROOT, "src", "b259_golden_tests.blood"), "w").write("\n".join(lines) + "\n")
    print("wrote src/b259_golden_tests.blood")


if __name__ == "__main__":
    if "--fixture" in sys.argv:
        fixture(); sys.exit(0)
    if "--presets" in sys.argv:
        sys.exit(0 if presets("--measure" not in sys.argv) else 1)
    if "--loops" in sys.argv:
        loops("--measure" not in sys.argv); sys.exit(0)
    if "--am" in sys.argv:
        am("--measure" not in sys.argv); sys.exit(0)
    if "--cost" in sys.argv:
        cost(); engine_cost(); sys.exit(0)
    if "--measure" not in sys.argv:
        render()
    results = [test_golden(), test_alias(), test_swing()]
    test_mod()
    print("RESULT %s" % ("ok" if all(results) else "FAILED"))
    sys.exit(0 if all(results) else 1)
