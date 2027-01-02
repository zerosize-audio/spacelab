#!/bin/sh
# Runs the window's shader on a CPU over the lists the unit tests wrote, and checks what it drew:
# a panel that is neither burnt out nor murky, cables with shadows, lit displays and lamps, and the
# colour schemes of the settings page. Test tooling.
# Needs build/editor_*.bin (written by `blood test`) and the raw pictures (scripts/make_assets.py).
set -e
cd "$(dirname "$0")/.."
python3 scripts/gen_shader.py > /dev/null
if command -v git > /dev/null && git rev-parse --git-dir > /dev/null 2>&1; then
  git diff --quiet -- src/shader_gen.blood || { echo "FAIL src/shader_gen.blood is out of date: run scripts/gen_shader.py"; exit 1; }
fi
sed -E 's/\.(xy|zw|yzw|rgb|xyz)\b/.\1()/g' shaders/panel.metal | grep -v '#include <metal_stdlib>' > build/panel_cpu.h
${CXX:-g++} -std=c++17 -O2 -fopenmp -fsingle-precision-constant -Ibuild tools/trace_preview.cpp -o build/trace_preview
for n in scene bare list settings rings waking scope tag colours_1 colours_2 colours_3 colours_4 colours_5; do build/trace_preview build/editor_$n.bin assets build/editor_$n.ppm; done
python3 - <<'PY'
import numpy as np
from PIL import Image
im = {n: np.asarray(Image.open('build/editor_%s.ppm' % n)).astype(int) for n in ('scene', 'bare', 'list', 'settings', 'rings', 'waking', 'scope', 'tag', *('colours_%d' % q for q in range(1, 6)))}
bad = 0
def check(what, ok, said):
    global bad
    bad += not ok; print('%s %s: %s' % ('PASS' if ok else 'FAIL', what, said))
bare, full = im['bare'], im['scene']
plate = np.median(bare[500:1480, 30:2200].mean(2)); burnt = (bare.min(2) >= 250).mean()
check('the panel', 165 < plate < 225 and burnt < 0.02, 'metal at level %.0f, %.2f%% of pixels at full white' % (plate, 100 * burnt))
d = full.sum(2) - bare.sum(2)
check('cables', 0.01 < (d != 0).mean() < 0.30 and (d < -60).sum() > 20000, '%.1f%% of the panel changed by six cables and their shadows, %d pixels darker' % (100 * (d != 0).mean(), (d < -60).sum()))
# what no cable comes near must come out the same to the last bit
check('away from the cables', np.abs(d[:40]).max() == 0, 'the case strip is %s' % ('untouched' if np.abs(d[:40]).max() == 0 else 'CHANGED'))
strip = bare[8:38, 1904:2200]; lit = strip.max(2) > 150                # the slot's number in ice blue, the preset's name in white
blue = (lit & (strip[..., 2] > strip[..., 0] + 25)).sum(); white = (lit & (np.ptp(strip, axis=2) < 12)).sum()
check('displays', blue > 80 and white > 400 and np.median(strip.sum(2)) < 165, '%d blue and %d white pixels lit on dark glass' % (blue, white))
lit, unlit = (bare[420:434, x - 10:x + 10].mean((0, 1)) for x in (97, 236))      # HELIX's TO PITCH is on, TO AMP off
check('lamps', lit[2] > 220 and lit[2] > lit[0] + 80 and unlit.max() < 110, 'a lit button at blue %.0f, red %.0f; an unlit one at %.0f' % (lit[2], lit[0], unlit.max()))
# In every scheme: CADENCE's START B (its collar at the left, the metal beside it) and a lit button.
# The collars are rendered in red, so a pink rim or glow would mean some of it was left in.
# the rings round the plugs are blue light near their sockets, the lights that run in the cables are on the cables
r = (im['rings'].sum(2) - full.sum(2)); seen = np.argwhere(r != 0)
ends = np.array([(723, 414), (723, 117), (361, 355), (656, 1012), (656, 1289), (1093, 1426), (1093, 1478), (637, 1840), (129, 1840), (234, 1840), (1001, 1199), (1050, 546)])
gap = np.sqrt(((seen[:, None] - ends[None]) ** 2).sum(2)).min(1); cable = np.pad(d != 0, 3)
near_cable = np.max([cable[3 + y:cable.shape[0] - 3 + y, 3 + x:cable.shape[1] - 3 + x] for y in (-3, 0, 3) for x in (-3, 0, 3)], axis=0).astype(bool)[seen[:, 0], seen[:, 1]]
far = gap[~near_cable].max(); runs = (r[tuple(seen[gap > 75].T)] > 60).sum()
check('lights in the cables', 1500 < runs < 40000 and (r < -60).sum() < 40 + (gap < 20).sum(), '%d pixels of them along the cables' % runs)
# half lit up: the left as it stays or brighter, the right still dark, the metal the same
w = im['waking']; q = im['rings']
box = lambda p, x0, x1: (p[8:38, x0:x1].max(2) > 150).sum()
check('lighting up', box(w, 450, 560) > 300 and box(w, 1904, 2200) == 0 and box(q, 1904, 2200) > 300 and abs(np.median(w) - np.median(q)) < 3, 'RANDOM is lit, the preset\'s name still dark, the metal the same')
check('ring lights', (r > 90).sum() > 300 and far < 75, '%d pixels lit, none further than %.0f units from a plug' % ((r > 90).sum(), far))
box = im['scope'][585:695, 452:680]; lit = box[30:].max(2) > 150
check('the scope', np.median(box) < 40 and 400 < lit.sum() < 6000 and lit.any(0).mean() > 0.9, 'a trace from side to side, %d pixels of it' % lit.sum())
box = im['tag'][440:464, 262:314]; strip = im['tag'][8:38, 950:1228]
check("a knob's tag", np.median(box) < 90 and (box.min(2) > 150).sum() > 60 and (strip.max(2) > 150).sum() > 300 and (bare[8:38, 950:1228].max(2) > 150).sum() == 0, 'its figure is lit, and its name on the case strip')
names = ('cobalt', 'amber', 'graphite', 'orange', 'yellow', 'violet'); collars = []; metal = []
for q, name in enumerate(names):
    a = im['scene' if q == 0 else 'colours_%d' % q]
    collar = a[930:937, 656:661].mean((0, 1)); collars.append(collar); metal.append(a[600:640, 1590:1610].mean((0, 1)))
    ring = a[905:965, 645:708].reshape(-1, 3); left = ((ring[:, 0] > ring[:, 1] + 14) & (ring[:, 0] > ring[:, 2] + 14)).sum()
    check('colours, ' + name, (left == 0 or name in ('orange', 'yellow')) and np.ptp(metal[-1]) < 8, 'collar %s, lit button %s, %d reddish pixels round the socket' % (collar.round().astype(int), a[424:430, 92:102].mean((0, 1)).round().astype(int), left))
apart = min(np.abs(collars[i] - collars[j]).max() for i in range(6) for j in range(i))
check('the schemes differ, the metal does not', apart > 8 and np.abs(np.array(metal) - metal[0]).max() < 1, 'collars at least %.0f levels apart' % apart)
check('pages', im['list'][60:480, 730:2190].mean() < 60 and im['settings'][60:320, 1470:2190].mean() < 60, 'the list and the settings page cover the panel')
for n in im: Image.open('build/editor_%s.ppm' % n).save('build/editor_%s.png' % n)
raise SystemExit(1 if bad else 0)
PY
